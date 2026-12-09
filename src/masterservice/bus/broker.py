"""Broker local MasterBus, exécuté dans un processus enfant du Kernel."""

from __future__ import annotations

import logging
import os
import queue
import threading
from typing import Any

from masterservice.bus.envelope import BusEnvelope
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
                "component": fields.get("component", "masterservice.bus.broker"),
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

    def __init__(self, endpoint_file: str, node_id: str, *, mailbox_limit: int = 1000) -> None:
        """Crée le broker, ses boîtes temporaires et son endpoint local."""
        self.endpoint_file = endpoint_file
        self.node_id = node_id
        self.logger = logging.getLogger("MasterBus")
        self._clients: dict[str, dict[str, Any]] = {}
        self._lock = threading.RLock()
        self._mailbox_limit = mailbox_limit
        self._stop = threading.Event()
        self._thread_manager = _BrokerThreadManager(self.logger)
        self.transport = TransportIpc(endpoint_file, thread_manager=self._thread_manager)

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
            "code": code, "message": message, "component": "masterservice.bus.broker",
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
                    component="masterservice.bus.broker", operation=operation,
                    context={"component_id": component_id},
                )
            if not self._alive(client["pid"]):
                self._clients.pop(component_id, None)
                raise MasterLibError(
                    ErrorCodes.KERNEL_BUS_CLIENT_NOT_REGISTERED,
                    "Le processus du composant n'est plus actif.",
                    component="masterservice.bus.broker", operation=operation,
                    context={"component_id": component_id, "pid": client["pid"]},
                )
            if data.get("component_id", component_id) != component_id or data.get("pid", client["pid"]) != client["pid"]:
                raise MasterLibError(
                    ErrorCodes.KERNEL_BUS_CLIENT_NOT_REGISTERED,
                    "L'identité ne correspond pas à l'enregistrement MasterBus.",
                    component="masterservice.bus.broker", operation=operation,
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
                component="masterservice.bus.broker", operation="register",
            )
        with self._lock:
            old = self._clients.get(component_id)
            if old and old["pid"] != pid and self._alive(old["pid"]):
                raise MasterLibError(
                    ErrorCodes.KERNEL_BUS_CLIENT_ID_CONFLICT,
                    "Un processus actif utilise déjà cet identifiant MasterBus.",
                    component="masterservice.bus.broker", operation="register",
                    context={"component_id": component_id, "existing_pid": old["pid"], "requested_pid": pid},
                )
            inbox = old["inbox"] if old and old["pid"] == pid else queue.Queue(self._mailbox_limit)
            self._clients[component_id] = {"pid": pid, "subscriptions": set(subscriptions), "inbox": inbox}
        return {"registered": True, "node_id": self.node_id}

    def _unregister(self, message: dict[str, Any]) -> dict[str, Any]:
        """Retire un composant qui ferme proprement sa connexion au broker."""
        component_id, client = self._client(message, "unregister")
        with self._lock:
            if self._clients.get(component_id) is client:
                self._clients.pop(component_id, None)
        return {"registered": False}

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
                component="masterservice.bus.broker", operation=operation,
                context={"detail": str(exc)},
            ) from exc
        if envelope.source_component_id != component_id or envelope.source_node_id != self.node_id:
            raise MasterLibError(
                ErrorCodes.KERNEL_BUS_ENVELOPE_INVALID,
                "La source de l'enveloppe ne correspond pas au client IPC.",
                component="masterservice.bus.broker", operation=operation,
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
                raise MasterLibError(
                    ErrorCodes.KERNEL_BUS_DESTINATION_UNAVAILABLE,
                    "Le destinataire MasterBus n'est pas enregistré ou actif.",
                    component="masterservice.bus.broker", operation="route",
                    context={"destination_component_id": destination},
                )
            try:
                client["inbox"].put_nowait(envelope.to_dict())
            except queue.Full as exc:
                raise MasterLibError(
                    ErrorCodes.KERNEL_BUS_MAILBOX_FULL,
                    "La boîte de réception MasterBus est pleine.",
                    component="masterservice.bus.broker", operation="route",
                    context={"destination_component_id": destination, "limit": self._mailbox_limit},
                ) from exc

    def _publish(self, message: dict[str, Any]) -> dict[str, Any]:
        """Diffuse un événement aux abonnés du topic et aux abonnés globaux."""
        source, envelope = self._envelope(message, "publish")
        if envelope.kind != "event" or envelope.destination_component_id is not None:
            raise MasterLibError(ErrorCodes.KERNEL_BUS_ENVELOPE_INVALID,
                                 "bus.publish exige un événement sans destinataire.",
                                 component="masterservice.bus.broker", operation="publish")
        with self._lock:
            recipients = [
                (name, client) for name, client in self._clients.items()
                if name != source and (envelope.topic in client["subscriptions"] or "*" in client["subscriptions"])
                and self._alive(client["pid"])
            ]
        for name, _client in recipients:
            self._enqueue(name, envelope)
        return {"delivered": len(recipients), "message_id": envelope.message_id}

    def _send(self, message: dict[str, Any]) -> dict[str, Any]:
        """Route une requête ou réponse vers un composant précis."""
        _source, envelope = self._envelope(message, "send")
        if envelope.kind not in {"request", "response"} or not envelope.destination_component_id:
            raise MasterLibError(ErrorCodes.KERNEL_BUS_ENVELOPE_INVALID,
                                 "bus.send exige une requête ou réponse avec destinataire.",
                                 component="masterservice.bus.broker", operation="send")
        self._enqueue(envelope.destination_component_id, envelope)
        return {"accepted": True, "message_id": envelope.message_id}

    def _receive(self, message: dict[str, Any]) -> dict[str, Any]:
        """Retire sans attente le premier message de la boîte du client."""
        component_id, client = self._client(message, "receive")
        try:
            result = client["inbox"].get_nowait()
        except queue.Empty:
            result = None
        return {"message": result}
