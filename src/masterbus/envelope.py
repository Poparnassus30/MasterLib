"""Enveloppe versionnée des messages échangés par MasterBus."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, ClassVar
import uuid


@dataclass(frozen=True)
class BusEnvelope:
    """Message stable, indépendant du transport utilisé."""

    schema_version: int
    message_id: str
    kind: str
    topic: str
    source_node_id: str
    source_component_id: str
    timestamp: str
    payload: dict[str, Any]
    destination_component_id: str | None = None
    correlation_id: str | None = None
    trace_id: str | None = None
    causation_id: str | None = None

    # Indication locale fournie au dépilage par le broker, jamais sérialisée.
    _trace_session: str | None = field(default=None, repr=False, compare=False)

    CURRENT_SCHEMA_VERSION: ClassVar[int] = 1
    VALID_KINDS: ClassVar[frozenset[str]] = frozenset({"event", "request", "response"})

    @classmethod
    def create(
        cls,
        *,
        kind: str,
        topic: str,
        source_node_id: str,
        source_component_id: str,
        payload: dict[str, Any] | None = None,
        destination_component_id: str | None = None,
        correlation_id: str | None = None,
        trace_id: str | None = None,
        causation_id: str | None = None,
    ) -> "BusEnvelope":
        """Construit un message neuf et lui attribue son identifiant et son horodatage."""
        if kind not in cls.VALID_KINDS:
            raise ValueError(f"Type de message MasterBus invalide : {kind!r}")
        if not isinstance(topic, str) or not topic.strip():
            raise ValueError("Le topic MasterBus doit être une chaîne non vide.")
        if (not isinstance(source_node_id, str) or not source_node_id.strip()
                or not isinstance(source_component_id, str) or not source_component_id.strip()):
            raise ValueError("Le message doit identifier son nœud et son composant source.")
        if destination_component_id is not None and not isinstance(destination_component_id, str):
            raise ValueError("Le composant destinataire doit être une chaîne.")
        if correlation_id is not None and not isinstance(correlation_id, str):
            raise ValueError("L'identifiant de corrélation doit être une chaîne.")
        if payload is not None and not isinstance(payload, dict):
            raise ValueError("Le payload MasterBus doit être un dictionnaire.")
        if destination_component_id is not None and not destination_component_id.strip():
            raise ValueError("Le composant destinataire ne peut pas être vide.")
        for label in (trace_id, causation_id):
            if label is not None and (not isinstance(label, str) or not 0 < len(label) <= 128):
                raise ValueError("Identifiant de trace ou de causalité invalide.")
        message_id = str(uuid.uuid4())
        return cls(
            schema_version=cls.CURRENT_SCHEMA_VERSION,
            message_id=message_id,
            kind=kind,
            topic=topic.strip(),
            source_node_id=source_node_id,
            source_component_id=source_component_id,
            timestamp=datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z"),
            payload=payload or {},
            destination_component_id=destination_component_id,
            correlation_id=correlation_id,
            trace_id=trace_id or message_id,
            causation_id=causation_id,
        )

    def to_dict(self) -> dict[str, Any]:
        """Sérialise l'enveloppe en objet compatible JSON."""
        return {
            "schema_version": self.schema_version,
            "message_id": self.message_id,
            "correlation_id": self.correlation_id,
            "trace_id": self.trace_id,
            "causation_id": self.causation_id,
            "kind": self.kind,
            "topic": self.topic,
            "source_node_id": self.source_node_id,
            "source_component_id": self.source_component_id,
            "destination_component_id": self.destination_component_id,
            "timestamp": self.timestamp,
            "payload": self.payload,
        }

    @classmethod
    def from_dict(cls, value: dict[str, Any]) -> "BusEnvelope":
        """Valide et reconstruit une enveloppe reçue d'un transport."""
        if not isinstance(value, dict):
            raise ValueError("L'enveloppe MasterBus doit être un objet.")
        if value.get("schema_version") != cls.CURRENT_SCHEMA_VERSION:
            raise ValueError(f"Version d'enveloppe MasterBus non prise en charge : {value.get('schema_version')!r}")
        kind = value.get("kind")
        if kind not in cls.VALID_KINDS:
            raise ValueError(f"Type de message MasterBus invalide : {kind!r}")
        required_strings = ("message_id", "topic", "source_node_id", "source_component_id", "timestamp")
        if any(not isinstance(value.get(key), str) or not value[key].strip() for key in required_strings):
            raise ValueError("Un champ obligatoire de l'enveloppe MasterBus est absent ou invalide.")
        payload = value.get("payload", {})
        if not isinstance(payload, dict):
            raise ValueError("Le payload MasterBus doit être un dictionnaire.")
        destination = value.get("destination_component_id")
        correlation = value.get("correlation_id")
        if destination is not None and (not isinstance(destination, str) or not destination.strip()):
            raise ValueError("Le destinataire MasterBus est invalide.")
        if correlation is not None and (not isinstance(correlation, str) or not correlation.strip()):
            raise ValueError("L'identifiant de corrélation MasterBus est invalide.")
        trace_id = value.get("trace_id") or value["message_id"]
        causation_id = value.get("causation_id")
        if (not isinstance(trace_id, str) or not 0 < len(trace_id) <= 128
                or (causation_id is not None and
                    (not isinstance(causation_id, str) or not 0 < len(causation_id) <= 128))):
            raise ValueError("Identifiant de trace ou de causalité invalide.")
        return cls(
            schema_version=cls.CURRENT_SCHEMA_VERSION,
            message_id=value["message_id"],
            correlation_id=correlation,
            trace_id=trace_id,
            causation_id=causation_id,
            kind=kind,
            topic=value["topic"],
            source_node_id=value["source_node_id"],
            source_component_id=value["source_component_id"],
            destination_component_id=destination,
            timestamp=value["timestamp"],
            payload=payload,
        )
