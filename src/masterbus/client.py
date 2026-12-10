"""Client public pour qu'un processus métier parle au broker MasterBus local."""

from __future__ import annotations

import os
import threading
import time
from collections import deque
from pathlib import Path
from typing import Any, Iterable

from masterbus.envelope import BusEnvelope
from masterservice.errors.codes import ErrorCodes
from masterservice.errors.exceptions import MasterLibError
from masterservice.transport.ipc.transport_ipc import TransportIpc


class MasterBusClient:
    """Client IPC synchrone; la boucle métier décide quand lire les messages reçus."""

    def __init__(
        self,
        endpoint_file: str | Path,
        component_id: str,
        *,
        node_id: str | None = None,
        timeout: float = 2.0,
    ) -> None:
        """Configure le client avec l'endpoint et l'identité de son composant."""
        if not isinstance(component_id, str) or not component_id.strip():
            raise ValueError("component_id doit être une chaîne non vide.")
        self.endpoint_file = Path(endpoint_file)
        self.component_id = component_id.strip()
        self.node_id = node_id
        self.timeout = timeout
        self._connected = False
        self._subscriptions: list[str] | None = None
        self._pending_messages: deque[BusEnvelope] = deque()
        self._receive_lock = threading.Lock()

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

    def _call(self, topic: str, data: dict[str, Any]) -> dict[str, Any]:
        """Envoie une commande au broker et convertit ses erreurs en MasterLibError."""
        try:
            response = TransportIpc.request(
                self.endpoint_file,
                {"topic": topic, "source": self.component_id, "data": data},
                timeout=self.timeout,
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
        return self.node_id

    def publish(self, topic: str, payload: dict[str, Any] | None = None) -> int:
        """Publie un événement aux composants locaux abonnés au topic."""
        self._require_connection()
        message = self._new_envelope("event", topic, payload)
        response = self._call("bus.publish", {"envelope": message.to_dict()})
        return int(response.get("delivered", 0))

    def send(
        self,
        destination_component_id: str,
        topic: str,
        payload: dict[str, Any] | None = None,
    ) -> str:
        """Envoie une requête asynchrone ciblée; retourne son message_id."""
        self._require_connection()
        message = self._new_envelope(
            "request", topic, payload, destination_component_id=destination_component_id
        )
        self._call("bus.send", {"envelope": message.to_dict()})
        return message.message_id

    def receive(self) -> BusEnvelope | None:
        """Récupère sans attente le prochain événement, requête ou réponse de sa boîte."""
        self._require_connection()
        with self._receive_lock:
            if self._pending_messages:
                return self._pending_messages.popleft()
            return self._receive_from_broker()

    def request(
        self,
        destination_component_id: str,
        topic: str,
        payload: dict[str, Any] | None = None,
        *,
        timeout: float | None = None,
    ) -> dict[str, Any]:
        """Envoie une requête et attend sa réponse corrélée jusqu'au délai prévu."""
        self._require_connection()
        wait_seconds = self.timeout if timeout is None else timeout
        if wait_seconds <= 0:
            raise ValueError("timeout doit être supérieur à zéro.")

        with self._receive_lock:
            request = self._new_envelope(
                "request", topic, payload,
                destination_component_id=destination_component_id,
            )
            self._call("bus.send", {"envelope": request.to_dict()})
            deadline = time.monotonic() + wait_seconds
            while time.monotonic() < deadline:
                response = self._receive_from_broker()
                if response is None:
                    time.sleep(min(0.02, max(0.0, deadline - time.monotonic())))
                    continue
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

    def _receive_from_broker(self) -> BusEnvelope | None:
        """Lit directement une entrée de la boîte sans consommer les messages en attente."""
        response = self._call("bus.receive", {})
        raw_message = response.get("message")
        return BusEnvelope.from_dict(raw_message) if raw_message is not None else None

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
            correlation_id=request.message_id,
        )
        self._call("bus.send", {"envelope": message.to_dict()})
        return message.message_id

    def close(self) -> None:
        """Désenregistre proprement le composant et vide sa boîte de réception."""
        if not self._connected:
            return
        try:
            self._call("bus.unregister", {"component_id": self.component_id, "pid": os.getpid()})
        finally:
            self._connected = False
            self._subscriptions = None

    def _new_envelope(
        self,
        kind: str,
        topic: str,
        payload: dict[str, Any] | None,
        *,
        destination_component_id: str | None = None,
        correlation_id: str | None = None,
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
