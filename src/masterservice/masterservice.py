"""Routage central des demandes de services vers leurs contrôleurs."""

from __future__ import annotations

import threading

from masterbus import MasterBusClient
from masterkernel.system.system_registre import (
    DesiredState,
    EntryState,
    ServiceMode,
)


class MasterService:
    """Reçoit les demandes publiques et les transmet au contrôleur compétent."""

    COMPONENT_ID = "masterkernel.service.manager"
    REQUEST_TOPIC = "masterservice.module.job.submit"
    STATUS_TOPIC = "masterservice.module.job.status"
    MODULE_STATUS_TOPIC = "module.job.status"
    MODULE_CONTROLLER_ID = "masterkernel.modules"
    MODULE_SUBMIT_TOPIC = "module.job.submit"
    UML_REFRESH_TOPIC = "masterservice.uml.refresh"
    TRACE_SET_TOPIC = "masterservice.trace.set"
    MODULE_UML_REFRESH_TOPIC = "module.uml.refresh"

    def __init__(self, system, kernel_entry, bus_endpoint, *, trace_control=None) -> None:
        self.system = system
        self.bus_endpoint = bus_endpoint
        self._trace_control = trace_control
        self.entry = self.system.registre.creer_composant_runtime(
            "masterservice", "service", source="kernel",
            parent_id=kernel_entry.id,
            service_mode=ServiceMode.AUTO,
            meta={
                "managed_by": "MasterKernel",
                "role": "service_request_router",
                "transport": "MasterBus",
            },
        )
        self.client: MasterBusClient | None = None
        self.forwarder: MasterBusClient | None = None
        self._stop_event = threading.Event()
        self._state_lock = threading.Lock()
        self._thread = None

    @property
    def is_running(self) -> bool:
        return bool(self._thread and self._thread.is_alive())

    def start(self, thread_manager, *, parent_entry_id: str | None = None) -> None:
        """Inscrit le routeur sur MasterBus et démarre son consommateur supervisé."""
        if self.is_running:
            return

        client = MasterBusClient(
            self.bus_endpoint,
            f"{self.COMPONENT_ID}.bus",
            credential=self.system.bus_authority.issue(f"{self.COMPONENT_ID}.bus", "service"),
            node_id=str(self.system.uuid_noeud),
            timeout=2.0,
        )
        forwarder = MasterBusClient(
            self.bus_endpoint,
            f"{self.COMPONENT_ID}.forwarder",
            credential=self.system.bus_authority.issue(f"{self.COMPONENT_ID}.forwarder", "forwarder"),
            node_id=str(self.system.uuid_noeud),
            timeout=10.0,
        )
        try:
            client.connect((self.REQUEST_TOPIC, self.STATUS_TOPIC, self.UML_REFRESH_TOPIC, self.TRACE_SET_TOPIC))
            forwarder.connect()
            self.client = client
            self.forwarder = forwarder
            self._stop_event.clear()
            self.entry.set_desired(DesiredState.RUNNING)
            self.entry.set_state(EntryState.RUNNING)
            self._thread = thread_manager.run(
                "masterservice.bus",
                self._serve,
                owner_name="kernel",
                parent_entry_id=parent_entry_id or self.entry.id,
            )
        except Exception:
            self.client = None
            self.forwarder = None
            for active_client in (client, forwarder):
                try:
                    active_client.close()
                except Exception:
                    pass
            self.entry.set_state(EntryState.CRASHED)
            raise

    def stop(self) -> None:
        """Arrête l'admission des demandes et réveille le consommateur."""
        # Publier la demande avant de libérer le consommateur : il peut
        # terminer pendant wake() et doit rester l'auteur de l'état terminal.
        with self._state_lock:
            if self._stop_event.is_set():
                return
            self.entry.set_desired(DesiredState.STOPPED)
            if self.entry.state not in (EntryState.STOPPED.value,
                                        EntryState.CRASHED.value, EntryState.ERROR.value):
                self.entry.set_state(EntryState.STOPPING if self.is_running else EntryState.STOPPED)
            self._stop_event.set()
        client = self.client
        if client is not None:
            try:
                client.wake()
            except Exception:
                pass

    def _serve(self) -> None:
        client = self.client
        if client is None:
            return
        last_bus_error = None
        try:
            while not self._stop_event.is_set():
                try:
                    message = client.receive()
                except Exception as exc:
                    if self._stop_event.is_set():
                        break
                    signature = (type(exc).__name__, str(getattr(exc, "code", "unknown")))
                    if signature != last_bus_error:
                        last_bus_error = signature
                        self.system.logger.exception(
                            "Réception MasterBus échouée dans MasterService; nouvelle tentative."
                        )
                    self._stop_event.wait(0.2)
                    try:
                        client.connect((self.REQUEST_TOPIC, self.STATUS_TOPIC, self.UML_REFRESH_TOPIC, self.TRACE_SET_TOPIC))
                    except Exception:
                        continue
                    continue

                last_bus_error = None
                if message is None:
                    continue
                if message.kind != "request" or message.topic not in (self.REQUEST_TOPIC, self.STATUS_TOPIC, self.UML_REFRESH_TOPIC, self.TRACE_SET_TOPIC):
                    client.ignore(message)
                    continue
                with client.processing(message):
                    self._forward_request(client, message)
        finally:
            for active_client in (self.client, self.forwarder):
                if active_client is not None:
                    try:
                        active_client.close()
                    except Exception:
                        pass
            self.client = None
            self.forwarder = None
            with self._state_lock:
                if self._stop_event.is_set():
                    self.entry.set_state(EntryState.STOPPED)
                else:
                    self.entry.set_state(EntryState.CRASHED)

    def _forward_request(self, client: MasterBusClient, message) -> None:
        """Transmet une soumission de job au ModuleController et relaie son accusé."""
        payload = message.payload
        if not isinstance(payload, dict):
            client.reply(message, {
                "accepted": False,
                "error": "La demande de service doit être un objet.",
            })
            return

        if message.topic == self.TRACE_SET_TOPIC:
            if (message.source_component_id != f"{self.system.app_name}.masterihm.web.trace.control"
                    or set(payload) != {"enabled"} or type(payload["enabled"]) is not bool
                    or self._stop_event.is_set() or self._trace_control is None):
                result = {"accepted": False, "error": "Action trace non autorisée."}
            else:
                try:
                    result = self._trace_control(payload["enabled"])
                except Exception:
                    self.system.logger.exception("Contrôle du journal MasterBus non confirmé.")
                    result = {"accepted": False, "uncertain": True}
            try:
                client.reply(message, result)
            except Exception:
                self.system.logger.exception("Réponse de contrôle du journal MasterBus impossible.")
            return

        forwarded_payload = dict(payload)
        is_status = message.topic == self.STATUS_TOPIC
        is_uml = message.topic == self.UML_REFRESH_TOPIC
        if is_uml:
            # Aucun chemin, commande, acteur ou argument choisi par le navigateur.
            if payload or message.source_component_id != f"{self.system.app_name}.masterihm.web.uml":
                client.reply(message, {"accepted": False, "error": "Action UML non autorisée."})
                return
            forwarded_payload = {"actor_id": message.source_component_id}
        elif not is_status:
            requester_id = str(
                getattr(message, "source_component_id", "") or "unknown"
            )
            raw_context = forwarded_payload.get("request_context")
            request_context = dict(raw_context) if isinstance(raw_context, dict) else {}
            # Le transport authentifie le composant émetteur. L'origine métier
            # proposée par l'app reste déclarative dans les limites ci-dessous.
            if requester_id.startswith("masterboot.cli.module."):
                request_context["origin"] = "user.manual"
            else:
                origin = request_context.get("origin")
                if not isinstance(origin, str) or origin not in {"system.manual", "system.ai", "system.sequence"}:
                    request_context["origin"] = "system.manual"
            request_context["actor_id"] = requester_id
            forwarded_payload["request_context"] = request_context

        try:
            forwarder = self.forwarder
            if forwarder is None:
                raise RuntimeError("Le client de transfert MasterService n'est pas prêt.")
            response = forwarder.request(
                self.MODULE_CONTROLLER_ID,
                (self.MODULE_UML_REFRESH_TOPIC if is_uml else
                 self.MODULE_STATUS_TOPIC if is_status else self.MODULE_SUBMIT_TOPIC),
                forwarded_payload,
                timeout=10.0, parent=message,
            )
            client.reply(message, response)
        except Exception as exc:
            self.system.logger.exception(
                "Transmission de la demande au ModuleController impossible."
            )
            try:
                client.reply(message, {
                    "accepted": False,
                    **({"uncertain": True} if is_uml else {}),
                    "error": ("Admission UML non confirmée." if is_uml else str(exc)),
                })
            except Exception:
                self.system.logger.exception(
                    "La réponse d'échec MasterService n'a pas pu être envoyée."
                )
