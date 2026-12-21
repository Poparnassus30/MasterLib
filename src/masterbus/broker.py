"""Broker local MasterBus, exécuté dans un processus enfant du Kernel."""

from __future__ import annotations

import logging
import hmac
from fnmatch import fnmatchcase
import os
import queue
import threading
import time
from typing import Any

import psutil

from masterbus.envelope import BusEnvelope
from masterbus.security import BusAuthority, PROFILES
from masterbus.trace import BusTraceJournal
from masterservice.errors.codes import ErrorCodes
from masterservice.errors.exceptions import MasterLibError
from masterservice.transport.ipc.transport_ipc import TransportIpc


class _BrokerErrors:
    """Adaptateur minimal d'erreurs nécessaire au transport IPC autonome."""

    def __init__(self, logger: logging.Logger) -> None:
        """Garde le logger utilisé pour les incidents du transport."""
        self.logger = logger

    def report(self, error: Exception, **fields: Any) -> None:
        """Écrit un incident du transport dans le journal du broker."""
        self.logger.error("MasterBus IPC: %s (%s)", error, fields.get("code", "unknown"))

    def to_response(self, error: Exception, **fields: Any) -> dict[str, Any]:
        """Sérialise une erreur dans le format de réponse utilisé par les clients."""
        if isinstance(error, MasterLibError):
            info = {
                "code": error.code,
                "message": error.message,
                "component": error.component,
                "operation": error.operation,
                "severity": error.severity,
                "retryable": error.retryable,
                "context": error.context,
            }
        else:
            info = {
                "code": fields.get("code", ErrorCodes.KERNEL_BUS_HANDLER_FAILED),
                "message": str(error),
                "component": fields.get("component", "masterbus.broker"),
                "operation": fields.get("operation"),
                "severity": fields.get("severity", "error"),
                "retryable": bool(fields.get("retryable", False)),
                "context": fields.get("context", {}),
            }
        self.logger.error("[%s] %s", info["code"], info["message"])
        return {"ok": False, "error": info}


class _BrokerThreadManager:
    """Fournit au transport IPC un thread local, sans registre du Kernel."""

    def __init__(self, logger: logging.Logger) -> None:
        """Prépare un adaptateur thread minimal pour le transport IPC."""
        self.system = type("BrokerSystem", (), {})()
        self.system.errors = _BrokerErrors(logger)
        self.registre = None
        self._threads: dict[str, threading.Thread] = {}

    def run(self, name: str, target, *args, **kwargs) -> threading.Thread:
        """Démarre le thread de service IPC dans le processus du broker."""
        thread = threading.Thread(target=target, args=args, name=name, daemon=True)
        self._threads[name] = thread
        thread.start()
        return thread

    def request_stop(self, _name: str) -> None:
        """Respecte l'interface du gestionnaire; l'arrêt est piloté par le broker."""
        return None

    def join(self, name: str, timeout: float | None = None) -> None:
        """Attend le thread IPC et retire sa référence locale."""
        thread = self._threads.get(name)
        if thread is not None and thread is not threading.current_thread():
            thread.join(timeout)
        self._threads.pop(name, None)


class MasterBusBroker:
    """Route les messages locaux; ne lance aucun traitement métier."""

    def __init__(self, endpoint_file: str, node_id: str, *, authority: BusAuthority, mailbox_limit: int = 1000, trace_capacity: int = 4096, trace_enabled: bool = True) -> None:
        """Crée le broker, ses boîtes temporaires et son endpoint local."""
        self.endpoint_file = endpoint_file
        self.node_id = str(node_id)
        if authority.node_id != self.node_id:
            raise ValueError("Le nœud de l’autorité MasterBus ne correspond pas au broker.")
        self.authority = authority
        self._pending_requests: dict[str, tuple[str, str, str, float]] = {}
        self.logger = logging.getLogger("MasterBus")
        self._clients: dict[str, dict[str, Any]] = {}
        self._lock = threading.RLock()
        self._mailbox_limit = mailbox_limit
        self.trace = BusTraceJournal(trace_capacity, enabled=trace_enabled)
        self._stop = threading.Event()
        self._thread_manager = _BrokerThreadManager(self.logger)
        self.transport = TransportIpc(
            endpoint_file,
            thread_manager=self._thread_manager,
            concurrent_clients=True,
            max_client_workers=512,
        )

    def serve_forever(self) -> None:
        """Démarre l'endpoint dédié et attend l'ordre d'arrêt du Kernel."""
        self.transport.start(self.handle)
        self.logger.info("MasterBus prêt sur %s", self.endpoint_file)
        try:
            self._stop.wait()
        finally:
            self.transport.stop()

    def stop(self) -> None:
        """Demande l'arrêt propre du broker et de son endpoint IPC."""
        self._stop.set()

    def handle(self, message: dict[str, Any]) -> dict[str, Any]:
        """Dispatch les opérations de contrôle et de messagerie du client."""
        topic = message.get("topic")
        handlers = {
            "bus.ping": self._ping,
            "bus.register": self._register,
            "bus.unregister": self._unregister,
            "bus.publish": self._publish,
            "bus.send": self._send,
            "bus.receive": self._receive,
            "bus.wake": self._wake,
            "bus.rich_monitors": self._rich_monitors,
            "bus.trace.read": self._trace_read,
            "bus.trace.set": self._trace_set,
            "bus.trace.progress": self._trace_progress,
        }
        handler = handlers.get(topic)
        if handler is None:
            return self._error(ErrorCodes.KERNEL_BUS_HANDLER_UNAVAILABLE,
                               "Opération MasterBus inconnue.", "dispatch", topic=topic)
        try:
            result = handler(message)
            return {"ok": True, "node_id": self.node_id, **result}
        except MasterLibError as exc:
            return self._error(exc.code, exc.message, exc.operation or "dispatch", **exc.context)
        except Exception as exc:
            self.logger.exception("Erreur inattendue dans le broker MasterBus.")
            return self._error(ErrorCodes.KERNEL_BUS_HANDLER_FAILED, str(exc), "dispatch")

    @staticmethod
    def _error(code: str, message: str, operation: str, **context: Any) -> dict[str, Any]:
        """Construit une réponse d'erreur stable, avec code et contexte."""
        return {"ok": False, "error": {
            "code": code, "message": message, "component": "masterbus.broker",
            "operation": operation, "severity": "error", "retryable": False,
            "context": context,
        }}

    @staticmethod
    def _alive(pid: int) -> bool:
        """Vérifie si un processus local existe sans lui envoyer de signal."""
        try:
            os.kill(pid, 0)
        except ProcessLookupError:
            return False
        except PermissionError:
            return True
        except OSError:
            return False
        return True

    def _client(self, message: dict[str, Any], operation: str) -> tuple[str, dict[str, Any]]:
        """Valide le client inscrit et élimine les inscriptions de PID morts."""
        component_id = message.get("source")
        data = message.get("data")
        if not isinstance(data, dict):
            data = {}
        with self._lock:
            if not isinstance(component_id, str) or not component_id:
                client = None
            else:
                client = self._clients.get(component_id)
            if client is None:
                raise MasterLibError(
                    ErrorCodes.KERNEL_BUS_CLIENT_NOT_REGISTERED,
                    "Le composant doit s'enregistrer avant d'utiliser MasterBus.",
                    component="masterbus.broker", operation=operation,
                    context={"component_id": component_id},
                )
            credential = message.get("credential")
            if (not isinstance(credential, str) or not credential.isascii()
                    or not hmac.compare_digest(credential, client["credential"])):
                raise self._denied("authentication")
            if not self._alive(client["pid"]):
                self._clients.pop(component_id, None)
                self._discard_inbox(component_id, client)
                raise MasterLibError(
                    ErrorCodes.KERNEL_BUS_CLIENT_NOT_REGISTERED,
                    "Le processus du composant n'est plus actif.",
                    component="masterbus.broker", operation=operation,
                    context={"component_id": component_id, "pid": client["pid"]},
                )
            if data.get("component_id", component_id) != component_id or data.get("pid", client["pid"]) != client["pid"]:
                raise MasterLibError(
                    ErrorCodes.KERNEL_BUS_CLIENT_NOT_REGISTERED,
                    "L'identité ne correspond pas à l'enregistrement MasterBus.",
                    component="masterbus.broker", operation=operation,
                    context={"component_id": component_id},
                )
            return component_id, client

    def _ping(self, _message: dict[str, Any]) -> dict[str, Any]:
        """Confirme au Kernel la disponibilité et l'identité du thread IPC."""
        return {
            "ready": True,
            "pid": os.getpid(),
            "tid": threading.get_native_id(),
        }

    def _register(self, message: dict[str, Any]) -> dict[str, Any]:
        """Enregistre un composant, ses abonnements et sa boîte de réception."""
        data = message.get("data")
        if not isinstance(data, dict):
            data = {}
        component_id, pid = data.get("component_id"), data.get("pid")
        subscriptions = data.get("subscriptions", [])
        if (not isinstance(component_id, str) or not component_id.strip()
                or message.get("source") != component_id
                or not isinstance(pid, int) or pid <= 0
                or not isinstance(subscriptions, list)
                or any(not isinstance(topic, str) or not topic.strip() for topic in subscriptions)):
            raise MasterLibError(
                ErrorCodes.KERNEL_BUS_ENVELOPE_INVALID,
                "Les paramètres d'enregistrement MasterBus sont invalides.",
                component="masterbus.broker", operation="register",
            )
        credential = message.get("credential")
        profile = self.authority.verify(credential, component_id, pid)
        if profile is None:
            raise self._denied("authentication")
        permissions = PROFILES[profile]
        if any(topic not in permissions["subscribe"] and "*" not in permissions["subscribe"]
               for topic in subscriptions):
            raise self._denied("subscribe")
        if not self._alive(pid):
            raise self._denied("process")
        # Une identité Rich est liée à une incarnation du processus, pas au seul PID.
        rich_created_at = None
        if component_id == f"masterihm.rich.{pid}":
            try:
                rich_created_at = psutil.Process(pid).create_time()
            except (psutil.Error, OSError, OverflowError) as exc:
                raise MasterLibError(
                    ErrorCodes.KERNEL_BUS_CLIENT_NOT_REGISTERED,
                    "Impossible de vérifier le processus Rich.",
                    component="masterbus.broker", operation="register",
                ) from exc
        with self._lock:
            old = self._clients.get(component_id)
            if old and old["pid"] == pid and not hmac.compare_digest(old["credential"], credential):
                raise self._denied("register")
            if old and old["pid"] != pid and self._alive(old["pid"]):
                raise MasterLibError(
                    ErrorCodes.KERNEL_BUS_CLIENT_ID_CONFLICT,
                    "Un processus actif utilise déjà cet identifiant MasterBus.",
                    component="masterbus.broker", operation="register",
                    context={"component_id": component_id, "existing_pid": old["pid"], "requested_pid": pid},
                )
            if old and old["pid"] != pid:
                self._discard_inbox(component_id, old)
            inbox = old["inbox"] if old and old["pid"] == pid else queue.Queue(self._mailbox_limit)
            self._clients[component_id] = {
                "pid": pid, "subscriptions": set(subscriptions), "inbox": inbox,
                "rich_created_at": rich_created_at, "credential": credential, "profile": profile,
                "subject": component_id,
            }
        return {"registered": True, "node_id": self.node_id, "trace_enabled": self.trace.enabled}

    @staticmethod
    def _denied(operation: str) -> MasterLibError:
        """Refuse une identité ou une opération sans divulguer le jeton."""
        return MasterLibError(
            ErrorCodes.KERNEL_BUS_PERMISSION_DENIED,
            "Identité ou permission MasterBus refusée.",
            component="masterbus.broker", operation=operation,
        )

    @staticmethod
    def _permits(patterns, value: str) -> bool:
        return any(fnmatchcase(value, pattern) for pattern in patterns)

    def _require(self, client: dict, operation: str, *, topic: str = "", destination: str = "") -> None:
        permissions = PROFILES[client["profile"]]
        allowed = False
        if operation == "send":
            allowed = any(fnmatchcase(topic, t) and fnmatchcase(destination, d)
                          for t, d in permissions["send"])
            if client["profile"] == "job":
                allowed = allowed and destination.endswith("." + client["subject"].rsplit(".", 1)[-1])
        elif operation == "publish":
            allowed = self._permits(permissions["publish"], topic)
        elif operation in ("reply", "trace", "trace_control", "observers"):
            allowed = permissions[operation]
        if not allowed:
            raise self._denied(operation)

    def _rich_monitors(self, message: dict[str, Any]) -> dict[str, Any]:
        """Liste les moniteurs inscrits dont le processus local existe encore."""
        _, client = self._client(message, "rich_monitors")
        self._require(client, "observers")
        monitors = []
        with self._lock:
            clients = list(self._clients.items())
        for component_id, client in clients:
            created_at = client.get("rich_created_at")
            if created_at is None:
                continue
            pid = client["pid"]
            try:
                process = psutil.Process(pid)
                alive = process.create_time() == created_at and process.status() != psutil.STATUS_ZOMBIE
                if alive:
                    monitors.append({
                        "component_id": component_id, "pid": pid,
                        "ppid": process.ppid(), "created_at": created_at,
                    })
                    continue
            except psutil.NoSuchProcess:
                pass
            except (psutil.AccessDenied, OSError) as exc:
                raise MasterLibError(
                    ErrorCodes.KERNEL_BUS_HANDLER_FAILED,
                    "Impossible de vérifier un processus Rich inscrit.",
                    component="masterbus.broker", operation="rich_monitors",
                    retryable=True, context={"pid": pid},
                ) from exc
            with self._lock:
                if self._clients.get(component_id) is client:
                    self._clients.pop(component_id, None)
                    self._discard_inbox(component_id, client)
        return {"monitors": sorted(monitors, key=lambda item: item["pid"])}

    def _unregister(self, message: dict[str, Any]) -> dict[str, Any]:
        """Retire un composant qui ferme proprement sa connexion au broker."""
        component_id, client = self._client(message, "unregister")
        with self._lock:
            if self._clients.get(component_id) is client:
                self._clients.pop(component_id, None)
                self._discard_inbox(component_id, client)
                self._pending_requests = {
                    key: value for key, value in self._pending_requests.items()
                    if component_id not in value[:2]
                }
        return {"registered": False}

    def _discard_inbox(self, component_id: str, client: dict[str, Any]) -> None:
        """Note les messages encore en boîte lorsqu'un client disparaît."""
        while True:
            try:
                item = client["inbox"].get_nowait()
            except queue.Empty:
                return
            if self.trace.enabled and isinstance(item, dict) and "_masterbus_control" not in item:
                self.trace.record(BusEnvelope.from_dict(item), component_id, "discarded")

    def _trace_set(self, message: dict[str, Any]) -> dict[str, Any]:
        component, client = self._client(message, "trace.set")
        self._require(client, "trace_control")
        if component != "masterkernel.trace.control":
            raise self._denied("trace.set")
        data = message.get("data")
        if not isinstance(data, dict) or set(data) != {"enabled"} or type(data["enabled"]) is not bool:
            raise MasterLibError(ErrorCodes.KERNEL_BUS_ENVELOPE_INVALID,
                                 "État de trace invalide.", component="masterbus.broker",
                                 operation="trace.set")
        with self._lock:
            return self.trace.configure(data["enabled"])

    def _trace_read(self, message: dict[str, Any]) -> dict[str, Any]:
        _, client = self._client(message, "trace.read")
        self._require(client, "trace")
        data = message.get("data") or {}
        if not isinstance(data, dict):
            raise ValueError("Paramètres de lecture de trace invalides.")
        try:
            return self.trace.read(
                after=data.get("after", 0), session_id=data.get("session_id"),
                limit=data.get("limit", 200),
            )
        except ValueError as exc:
            raise MasterLibError(
                ErrorCodes.KERNEL_BUS_ENVELOPE_INVALID, str(exc),
                component="masterbus.broker", operation="trace.read",
            ) from exc

    def _trace_progress(self, message: dict[str, Any]) -> dict[str, Any]:
        component_id, _ = self._client(message, "trace.progress")
        data = message.get("data") or {}
        if not isinstance(data, dict):
            raise ValueError("Paramètres de progression invalides.")
        message_id, state = data.get("message_id"), data.get("state")
        if (not isinstance(message_id, str) or not 0 < len(message_id) <= 128
                or not isinstance(state, str) or state not in {"processing", "handled", "failed", "ignored"}):
            raise MasterLibError(
                ErrorCodes.KERNEL_BUS_ENVELOPE_INVALID, "Progression de trace invalide.",
                component="masterbus.broker", operation="trace.progress",
            )
        session_id = data.get("session_id")
        if not isinstance(session_id, str) or len(session_id) != 36:
            return {"recorded": False}
        return {"recorded": self.trace.progress(message_id, component_id, state, session_id)}

    def _envelope(self, message: dict[str, Any], operation: str) -> tuple[str, BusEnvelope]:
        """Valide le message et vérifie que sa source correspond au client inscrit."""
        component_id, _ = self._client(message, operation)
        data = message.get("data")
        if not isinstance(data, dict):
            data = {}
        try:
            envelope = BusEnvelope.from_dict(data.get("envelope"))
        except (TypeError, ValueError) as exc:
            raise MasterLibError(
                ErrorCodes.KERNEL_BUS_ENVELOPE_INVALID,
                "L'enveloppe MasterBus reçue n'est pas valide.",
                component="masterbus.broker", operation=operation,
                context={"detail": str(exc)},
            ) from exc
        if envelope.source_component_id != component_id or envelope.source_node_id != self.node_id:
            raise MasterLibError(
                ErrorCodes.KERNEL_BUS_ENVELOPE_INVALID,
                "La source de l'enveloppe ne correspond pas au client IPC.",
                component="masterbus.broker", operation=operation,
                context={"component_id": component_id},
            )
        return component_id, envelope

    def _enqueue(self, destination: str, envelope: BusEnvelope) -> None:
        """Ajoute le message à la file bornée du destinataire local."""
        with self._lock:
            client = self._clients.get(destination)
            if client is None or not self._alive(client["pid"]):
                if client is not None:
                    self._clients.pop(destination, None)
                    self._discard_inbox(destination, client)
                raise MasterLibError(
                    ErrorCodes.KERNEL_BUS_DESTINATION_UNAVAILABLE,
                    "Le destinataire MasterBus n'est pas enregistré ou actif.",
                    component="masterbus.broker", operation="route",
                    context={"destination_component_id": destination},
                )
            try:
                client["inbox"].put_nowait(envelope.to_dict())
                self.trace.record(envelope, destination, "queued")
            except queue.Full as exc:
                raise MasterLibError(
                    ErrorCodes.KERNEL_BUS_MAILBOX_FULL,
                    "La boîte de réception MasterBus est pleine.",
                    component="masterbus.broker", operation="route",
                    context={"destination_component_id": destination, "limit": self._mailbox_limit},
                ) from exc

    def _route(self, destination: str, envelope: BusEnvelope) -> None:
        try:
            self._enqueue(destination, envelope)
        except MasterLibError as exc:
            self.trace.record(envelope, destination, "rejected", code=exc.code)
            raise

    def _publish(self, message: dict[str, Any]) -> dict[str, Any]:
        """Diffuse un événement aux abonnés du topic et aux abonnés globaux."""
        source, envelope = self._envelope(message, "publish")
        if envelope.kind != "event" or envelope.destination_component_id is not None:
            raise MasterLibError(ErrorCodes.KERNEL_BUS_ENVELOPE_INVALID,
                                 "bus.publish exige un événement sans destinataire.",
                                 component="masterbus.broker", operation="publish")
        _, client = self._client(message, "publish")
        self._require(client, "publish", topic=envelope.topic)
        with self._lock:
            recipients = [
                (name, client) for name, client in self._clients.items()
                if name != source and (envelope.topic in client["subscriptions"] or "*" in client["subscriptions"])
                and self._alive(client["pid"])
            ]
        if not recipients:
            self.trace.record(envelope, None, "no_subscribers")
        failures = []
        delivered = 0
        for name, _client in recipients:
            try:
                self._route(name, envelope)
                delivered += 1
            except MasterLibError as exc:
                # Une boîte pleine ou un destinataire parti ne doit pas
                # empêcher la livraison aux autres abonnés.
                failures.append({"component_id": name, "code": exc.code})
        return {
            "delivered": delivered,
            "failed": failures,
            "message_id": envelope.message_id,
        }

    def _send(self, message: dict[str, Any]) -> dict[str, Any]:
        """Route une requête ou réponse vers un composant précis."""
        _source, envelope = self._envelope(message, "send")
        if envelope.kind not in {"request", "response"} or not envelope.destination_component_id:
            raise MasterLibError(ErrorCodes.KERNEL_BUS_ENVELOPE_INVALID,
                                 "bus.send exige une requête ou réponse avec destinataire.",
                                 component="masterbus.broker", operation="send")
        source, client = self._client(message, "send")
        destination = envelope.destination_component_id
        with self._lock:
            now = time.monotonic()
            # Le dictionnaire conserve l'ordre d'insertion des demandes.
            while self._pending_requests:
                oldest = next(iter(self._pending_requests))
                if now - self._pending_requests[oldest][3] < 3600:
                    break
                self._pending_requests.pop(oldest)
            if envelope.kind == "request":
                self._require(client, "send", topic=envelope.topic, destination=destination)
                if envelope.message_id in self._pending_requests or len(self._pending_requests) >= 16384:
                    raise self._denied("pending_requests")
                self._route(destination, envelope)
                self._pending_requests[envelope.message_id] = (source, destination, envelope.topic, now)
            else:
                self._require(client, "reply")
                pending = self._pending_requests.get(envelope.correlation_id)
                if pending is None or pending[:3] != (destination, source, envelope.topic):
                    raise self._denied("reply")
                self._route(destination, envelope)
                self._pending_requests.pop(envelope.correlation_id, None)
        return {"accepted": True, "message_id": envelope.message_id}

    def _receive(self, message: dict[str, Any]) -> dict[str, Any]:
        """Attend un message dans la boîte du client sans bloquer le listener."""
        component_id, client = self._client(message, "receive")
        data = message.get("data")
        data = data if isinstance(data, dict) else {}
        timeout = data.get("timeout")
        if timeout is not None and (
            isinstance(timeout, bool) or not isinstance(timeout, (int, float)) or timeout < 0
        ):
            raise MasterLibError(
                ErrorCodes.KERNEL_BUS_ENVELOPE_INVALID,
                "Le délai de réception MasterBus est invalide.",
                component="masterbus.broker", operation="receive",
                context={"timeout": timeout},
            )
        # None côté client signifie attente indéfinie. Le délai maximal évite
        # qu'une requête mal formée immobilise un worker du broker.
        if timeout is not None:
            timeout = min(float(timeout), 3600.0)
        deadline = None if timeout is None else time.monotonic() + timeout
        while True:
            if deadline is None:
                wait_seconds = 1.0
            else:
                wait_seconds = max(0.0, min(1.0, deadline - time.monotonic()))
            try:
                result = (
                    client["inbox"].get_nowait()
                    if wait_seconds == 0
                    else client["inbox"].get(timeout=wait_seconds)
                )
                break
            except queue.Empty:
                if self._stop.is_set():
                    return {"message": None, "woken": True}
                with self._lock:
                    still_registered = self._clients.get(component_id) is client
                if not still_registered or not self._alive(client["pid"]):
                    return {"message": None, "woken": True}
                if deadline is not None and time.monotonic() >= deadline:
                    result = None
                    break
        if isinstance(result, dict) and result.get("_masterbus_control") == "wake":
            return {"message": None, "woken": True}
        trace_session = None
        if isinstance(result, dict) and self.trace.enabled:
            # La boîte est dépilée. Le traitement applicatif reste inconnu
            # tant que le destinataire ne le signale pas explicitement.
            with self._lock:
                if self.trace.enabled:
                    trace_session = self.trace.record(BusEnvelope.from_dict(result), component_id, "dequeued")
        return {"message": result, "woken": False, "trace_session": trace_session}

    def _wake(self, message: dict[str, Any]) -> dict[str, Any]:
        """Réveille le consommateur inscrit pour lui permettre de s'arrêter."""
        component_id, client = self._client(message, "wake")
        try:
            client["inbox"].put_nowait({"_masterbus_control": "wake"})
        except queue.Full:
            # Une boîte pleine contient déjà un message qui réveillera le lecteur.
            pass
        return {"woken": True, "component_id": component_id}
