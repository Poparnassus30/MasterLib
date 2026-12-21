"""Client public pour qu'un processus métier parle au broker MasterBus local."""

from __future__ import annotations

from contextlib import contextmanager
from dataclasses import replace
import logging
import os
import threading
import time
from collections import deque
from pathlib import Path
from typing import Any, Iterable

from masterbus.envelope import BusEnvelope
from masterservice.errors.codes import ErrorCodes
from masterservice.errors.exceptions import MasterLibError
from masterservice.transport.ipc.transport_ipc import TransportIpc, TransportIpcSession


class MasterBusClient:
    """Client IPC avec réception bloquante et publication synchrone."""

    def __init__(
        self,
        endpoint_file: str | Path,
        component_id: str,
        *,
        node_id: str | None = None,
        timeout: float = 2.0,
        credential: str | None = None,
        credential_profile: str | None = None,
    ) -> None:
        """Configure le client avec l'endpoint et l'identité de son composant."""
        if not isinstance(component_id, str) or not component_id.strip():
            raise ValueError("component_id doit être une chaîne non vide.")
        self.endpoint_file = Path(endpoint_file)
        self.component_id = component_id.strip()
        self.node_id = node_id
        self.timeout = timeout
        if credential is not None and credential_profile is not None:
            raise ValueError("Choisir un jeton ou un profil local, pas les deux.")
        self._credential_profile = credential_profile
        self._credential = credential if credential is not None else os.environ.get("MASTERLIB_BUS_CREDENTIAL")
        self._connected = False
        self._connection_generation = 0
        self._subscriptions: list[str] | None = None
        self._pending_messages: deque[BusEnvelope] = deque()
        self._receive_lock = threading.Lock()
        self._receive_session: TransportIpcSession | None = None

    @property
    def connection_generation(self) -> int:
        """Nombre d'inscriptions réussies, y compris les reconnexions automatiques."""
        return self._connection_generation

    @classmethod
    def from_environment(cls, *, timeout: float = 2.0) -> "MasterBusClient":
        """Crée le client depuis les variables injectées par le Kernel au processus métier."""
        endpoint = os.environ.get("MASTERLIB_BUS_ENDPOINT_FILE")
        component_id = os.environ.get("MASTERLIB_COMPONENT_ID")
        node_id = os.environ.get("MASTERLIB_NODE_ID")
        if not endpoint or not component_id:
            raise MasterLibError(
                ErrorCodes.KERNEL_BUS_CLIENT_CONFIGURATION_INVALID,
                "Les paramètres MasterBus du processus sont absents de l'environnement.",
                component="masterbus.client",
                operation="from_environment",
                context={"endpoint_configured": bool(endpoint), "component_configured": bool(component_id)},
            )
        return cls(endpoint, component_id, node_id=node_id, timeout=timeout)

    def _call(
        self,
        topic: str,
        data: dict[str, Any],
        *,
        timeout: float | None = None,
    ) -> dict[str, Any]:
        """Envoie une commande au broker et convertit ses erreurs en MasterLibError."""
        try:
            response = TransportIpc.request(
                self.endpoint_file,
                {"topic": topic, "source": self.component_id, "data": data, "credential": self._credential},
                timeout=self.timeout if timeout is None and topic != "bus.receive" else timeout,
            )
        except MasterLibError as exc:
            if exc.retryable or exc.code in {
                ErrorCodes.KERNEL_IPC_ENDPOINT_INVALID,
                ErrorCodes.KERNEL_IPC_CONNECTION_FAILED,
            }:
                self._connected = False
            raise
        if not response.get("ok", False):
            error = response.get("error")
            if isinstance(error, dict):
                error_code = str(error.get("code") or ErrorCodes.KERNEL_BUS_HANDLER_FAILED)
                if error_code == ErrorCodes.KERNEL_BUS_CLIENT_NOT_REGISTERED:
                    self._connected = False
                    if self._subscriptions is not None and topic != "bus.register":
                        self.connect(self._subscriptions)
                        return self._call(topic, data)
                raise MasterLibError(
                    error_code,
                    str(error.get("message") or "La commande MasterBus a échoué."),
                    component=str(error.get("component") or "masterbus.client"),
                    operation=str(error.get("operation") or topic),
                    retryable=bool(error.get("retryable", False)),
                    context=error.get("context") if isinstance(error.get("context"), dict) else {},
                )
            raise MasterLibError(
                ErrorCodes.KERNEL_BUS_HANDLER_FAILED,
                str(error or "La commande MasterBus a échoué."),
                component="masterbus.client",
                operation=topic,
            )
        return response

    def connect(self, subscriptions: Iterable[str] = ()) -> str:
        """Enregistre ce composant auprès du broker et retourne l'UUID du nœud local."""
        self._subscriptions = list(subscriptions)
        if self._credential_profile is not None:
            from masterbus.security import load_local_credential
            self._credential = load_local_credential(self.endpoint_file, self._credential_profile)
        response = self._call(
            "bus.register",
            {
                "component_id": self.component_id,
                "pid": os.getpid(),
                "subscriptions": self._subscriptions,
            },
        )
        self.node_id = response.get("node_id") or self.node_id
        if not self.node_id:
            raise MasterLibError(
                ErrorCodes.KERNEL_BUS_MESSAGE_INVALID,
                "Le Kernel n'a pas fourni l'identité du nœud MasterBus.",
                component="masterbus.client",
                operation="connect",
            )
        self._connected = True
        self._connection_generation += 1
        return self.node_id

    def rich_monitors(self) -> list[dict[str, Any]]:
        """Retourne les moniteurs Rich inscrits au broker local."""
        self._require_connection()
        response = self._call(
            "bus.rich_monitors", {"component_id": self.component_id, "pid": os.getpid()}
        )
        return response["monitors"]

    def publish(
        self, topic: str, payload: dict[str, Any] | None = None, *,
        parent: BusEnvelope | None = None,
    ) -> int:
        """Publie un événement aux composants locaux abonnés au topic."""
        self._require_connection()
        message = self._new_envelope("event", topic, payload, parent=parent)
        response = self._call("bus.publish", {"envelope": message.to_dict()})
        failures = response.get("failed")
        if failures:
            first_failure = failures[0] if isinstance(failures[0], dict) else {}
            raise MasterLibError(
                str(first_failure.get("code") or ErrorCodes.KERNEL_BUS_MAILBOX_FULL),
                "Une ou plusieurs boîtes MasterBus n'ont pas accepté l'événement.",
                component="masterbus.client",
                operation="publish",
                retryable=True,
                context={
                    "delivered": response.get("delivered", 0),
                    "failed_recipients": failures,
                },
            )
        return int(response.get("delivered", 0))

    def send(
        self,
        destination_component_id: str,
        topic: str,
        payload: dict[str, Any] | None = None, *,
        parent: BusEnvelope | None = None,
    ) -> str:
        """Envoie une requête asynchrone ciblée; retourne son message_id."""
        self._require_connection()
        message = self._new_envelope(
            "request", topic, payload, destination_component_id=destination_component_id, parent=parent
        )
        self._call("bus.send", {"envelope": message.to_dict()})
        return message.message_id

    def receive(self, timeout: float | None = None) -> BusEnvelope | None:
        """Attend le prochain message; ``timeout=0`` conserve le mode sans attente."""
        self._require_connection()
        if timeout is not None and timeout < 0:
            raise ValueError("timeout doit être positif ou None.")
        with self._receive_lock:
            if self._pending_messages:
                return self._pending_messages.popleft()
            return self._receive_from_broker(timeout=timeout)

    def request(
        self,
        destination_component_id: str,
        topic: str,
        payload: dict[str, Any] | None = None,
        *,
        timeout: float | None = None,
        parent: BusEnvelope | None = None,
    ) -> dict[str, Any]:
        """Envoie une requête et attend sa réponse corrélée jusqu'au délai prévu."""
        self._require_connection()
        wait_seconds = self.timeout if timeout is None else timeout
        if wait_seconds <= 0:
            raise ValueError("timeout doit être supérieur à zéro.")

        with self._receive_lock:
            request = self._new_envelope(
                "request", topic, payload,
                destination_component_id=destination_component_id, parent=parent,
            )
            self._call("bus.send", {"envelope": request.to_dict()})
            deadline = time.monotonic() + wait_seconds
            while time.monotonic() < deadline:
                remaining = deadline - time.monotonic()
                response = self._receive_from_broker(timeout=remaining)
                if response is None:
                    break
                if response.correlation_id == request.message_id:
                    if (response.kind != "response"
                            or response.source_component_id != destination_component_id):
                        raise MasterLibError(
                            ErrorCodes.KERNEL_BUS_ENVELOPE_INVALID,
                            "La réponse MasterBus ne correspond pas au destinataire attendu.",
                            component="masterbus.client",
                            operation="request",
                            context={"destination_component_id": destination_component_id},
                        )
                    return response.payload
                self._pending_messages.append(response)

        raise MasterLibError(
            ErrorCodes.KERNEL_BUS_REQUEST_TIMEOUT,
            ErrorCodes.describe(ErrorCodes.KERNEL_BUS_REQUEST_TIMEOUT),
            component="masterbus.client",
            operation="request",
            retryable=True,
            context={
                "destination_component_id": destination_component_id,
                "topic": topic,
                "timeout_seconds": wait_seconds,
                "correlation_id": request.message_id,
            },
        )

    def _receive_from_broker(self, *, timeout: float | None = None) -> BusEnvelope | None:
        """Attend sur la boîte avec une session IPC conservée entre les messages."""
        transport_timeout = None if timeout is None else timeout + 1.0
        if self._receive_session is None:
            self._receive_session = TransportIpc.open_session(
                self.endpoint_file, timeout=self.timeout
            )
        try:
            response = self._receive_session.request(
                {"topic": "bus.receive", "source": self.component_id, "credential": self._credential,
                 "data": {"timeout": timeout}},
                timeout=transport_timeout,
            )
        except MasterLibError as exc:
            self._connected = False
            self._receive_session.close()
            self._receive_session = None
            raise exc
        if not response.get("ok", False):
            error = response.get("error")
            if isinstance(error, dict):
                error_code = str(error.get("code") or ErrorCodes.KERNEL_BUS_HANDLER_FAILED)
                if error_code == ErrorCodes.KERNEL_BUS_CLIENT_NOT_REGISTERED:
                    self._connected = False
                    if self._subscriptions is not None:
                        self.connect(self._subscriptions)
                        return self._receive_from_broker(timeout=timeout)
                raise MasterLibError(
                    error_code,
                    str(error.get("message") or "La réception MasterBus a échoué."),
                    component=str(error.get("component") or "masterbus.client"),
                    operation=str(error.get("operation") or "receive"),
                    retryable=bool(error.get("retryable", False)),
                    context=error.get("context") if isinstance(error.get("context"), dict) else {},
                )
            raise MasterLibError(
                ErrorCodes.KERNEL_BUS_HANDLER_FAILED,
                str(error or "La réception MasterBus a échoué."),
                component="masterbus.client",
                operation="receive",
            )
        raw_message = response.get("message")
        if raw_message is None:
            return None
        message = BusEnvelope.from_dict(raw_message)
        session = response.get("trace_session")
        return replace(message, _trace_session=session) if isinstance(session, str) else message

    def set_trace(self, enabled: bool) -> dict:
        """Réservé au contrôleur du noyau ; le broker vérifie le profil signé."""
        self._require_connection()
        return self._call("bus.trace.set", {"enabled": enabled})

    def read_trace(
        self, *, after: int = 0, session_id: str | None = None, limit: int = 200,
    ) -> dict[str, Any]:
        """Lit le journal local sans produire de message métier ni de trace récursive."""
        self._require_connection()
        return self._call("bus.trace.read", {
            "after": after, "session_id": session_id, "limit": limit,
        })

    def _trace_progress(self, message: BusEnvelope, state: str) -> None:
        """L'observation ne doit pas bloquer un traitement en cas de panne du journal."""
        if not self._connected or not message._trace_session:
            return
        try:
            TransportIpc.request(
                self.endpoint_file,
                {"topic": "bus.trace.progress", "source": self.component_id, "credential": self._credential,
                 "data": {"component_id": self.component_id, "pid": os.getpid(),
                          "message_id": message.message_id, "state": state,
                          "session_id": message._trace_session}},
                timeout=min(self.timeout, 0.25),
            )
        except Exception:
            logging.getLogger(__name__).debug("Progression de trace indisponible.", exc_info=True)

    @contextmanager
    def processing(self, message: BusEnvelope):
        """Signale le début et la fin réels d'un gestionnaire instrumenté."""
        self._trace_progress(message, "processing")
        try:
            yield
        except BaseException:
            self._trace_progress(message, "failed")
            raise
        else:
            self._trace_progress(message, "handled")

    def ignore(self, message: BusEnvelope) -> None:
        """Signale qu'un message reçu n'est pas pris en charge."""
        self._trace_progress(message, "ignored")

    def wake(self) -> None:
        """Interrompt une réception bloquante, par exemple lors de l'arrêt du client."""
        if not self._connected:
            return
        self._call("bus.wake", {"component_id": self.component_id, "pid": os.getpid()})

    def reply(
        self,
        request: BusEnvelope,
        payload: dict[str, Any] | None = None,
    ) -> str:
        """Répond à une requête reçue, en corrélant la réponse au message d'origine."""
        self._require_connection()
        if request.kind != "request":
            raise ValueError("reply() exige une enveloppe de type request.")
        message = self._new_envelope(
            "response",
            request.topic,
            payload,
            destination_component_id=request.source_component_id,
            correlation_id=request.message_id, parent=request,
        )
        self._call("bus.send", {"envelope": message.to_dict()})
        return message.message_id

    def close(self) -> None:
        """Désenregistre proprement le composant et vide sa boîte de réception."""
        if not self._connected:
            if self._receive_session is not None:
                self._receive_session.close()
                self._receive_session = None
            return
        try:
            self.wake()
            self._call("bus.unregister", {"component_id": self.component_id, "pid": os.getpid()})
        finally:
            self._connected = False
            self._subscriptions = None
            if self._receive_session is not None:
                self._receive_session.close()
                self._receive_session = None

    def _new_envelope(
        self,
        kind: str,
        topic: str,
        payload: dict[str, Any] | None,
        *,
        destination_component_id: str | None = None,
        correlation_id: str | None = None,
        parent: BusEnvelope | None = None,
    ) -> BusEnvelope:
        """Crée une enveloppe en liant les données à l'identité de ce composant."""
        if not self.node_id:
            raise MasterLibError(
                ErrorCodes.KERNEL_BUS_CLIENT_NOT_REGISTERED,
                "L'identité du nœud n'est pas encore connue; appeler connect() d'abord.",
                component="masterbus.client",
                operation="create_message",
            )
        return BusEnvelope.create(
            kind=kind,
            topic=topic,
            source_node_id=self.node_id,
            source_component_id=self.component_id,
            payload=payload,
            destination_component_id=destination_component_id,
            correlation_id=correlation_id,
            trace_id=parent.trace_id if parent else None,
            causation_id=parent.message_id if parent else None,
        )

    def _require_connection(self) -> None:
        """Refait l'inscription après une perte du broker si ce client était actif."""
        if self._connected:
            return
        if self._subscriptions is not None:
            # Le broker peut avoir redémarré : réenregistrement et abonnements rétablis.
            self.connect(self._subscriptions)
            return
        raise MasterLibError(
            ErrorCodes.KERNEL_BUS_CLIENT_NOT_REGISTERED,
            "Le composant n'est pas connecté au MasterBus; appeler connect() d'abord.",
            component="masterbus.client",
            operation="send",
            context={"component_id": self.component_id},
        )
