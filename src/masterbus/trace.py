"""Journal borné des étapes observables de MasterBus, sans contenu des messages."""

from collections import OrderedDict, deque
from datetime import datetime, timezone
import hashlib
import json
import threading
import uuid

from masterbus.envelope import BusEnvelope


def _label(value: str | None) -> str | None:
    """Borne les métadonnées fournies par les clients."""
    if value is None or len(value) <= 256:
        return value
    digest = hashlib.sha256(value.encode("utf-8")).hexdigest()
    return value[:180] + "#" + digest


class BusTraceJournal:
    """Historique en mémoire d'une incarnation du broker, avec curseur de lecture."""

    TRANSITIONS = {
        "dequeued": frozenset({"processing", "ignored"}),
        "processing": frozenset({"handled", "failed"}),
    }

    def __init__(self, capacity: int = 4096, *, enabled: bool = True) -> None:
        if isinstance(capacity, bool) or not isinstance(capacity, int) or capacity < 0:
            raise ValueError("La capacité de trace doit être un entier positif ou nul.")
        self.capacity = capacity
        self.enabled = bool(capacity and enabled)
        self.session_id = str(uuid.uuid4())
        self._events = deque(maxlen=capacity)
        self._states = OrderedDict()
        self._sequence = 0
        self._lock = threading.RLock()

    def configure(self, enabled: bool) -> dict:
        """Change de génération uniquement si l'état effectif change."""
        if type(enabled) is not bool or (enabled and not self.capacity):
            raise ValueError("État de trace indisponible ou invalide.")
        with self._lock:
            if enabled != self.enabled:
                self.enabled = enabled
                self.session_id = str(uuid.uuid4())
                self._events.clear()
                self._states.clear()
                self._sequence = 0
            return {"enabled": self.enabled, "session_id": self.session_id}

    def _append(self, event: dict) -> None:
        self._sequence += 1
        event = {
            **event,
            "sequence": self._sequence,
            "timestamp": datetime.now(timezone.utc).isoformat(timespec="milliseconds"),
        }
        self._events.append(event)
        recipient = event.get("recipient")
        if recipient is not None:
            key = (event["message_id"], recipient)
            self._states[key] = event
            self._states.move_to_end(key)
            while len(self._states) > self.capacity:
                self._states.popitem(last=False)

    def record(
        self, envelope: BusEnvelope, recipient: str | None, state: str,
        *, code: str | None = None,
    ) -> str | None:
        """Enregistre une étape ; retourne sa génération ou None si OFF."""
        if not self.enabled:
            return None
        generation = self.session_id
        job_id = envelope.payload.get("job_id")
        try:
            job_id = str(uuid.UUID(job_id)) if isinstance(job_id, str) and len(job_id) <= 36 else None
        except ValueError:
            job_id = None
        event = {
            "job_id": job_id,
            "message_id": _label(envelope.message_id),
            "trace_id": _label(envelope.trace_id),
            "causation_id": _label(envelope.causation_id),
            "correlation_id": _label(envelope.correlation_id),
            "kind": _label(envelope.kind),
            "topic": _label(envelope.topic),
            "source": _label(envelope.source_component_id),
            "source_node_id": _label(envelope.source_node_id),
            "recipient": _label(recipient),
            "state": state,
            "code": _label(code),
        }
        with self._lock:
            if not self.enabled or self.session_id != generation:
                return None
            self._append(event)
            return self.session_id

    def progress(self, message_id: str, recipient: str, state: str, session_id: str) -> bool:
        """Accepte uniquement une transition connue pour ce destinataire."""
        if not self.enabled:
            return False
        key = (_label(message_id), _label(recipient))
        with self._lock:
            if not self.enabled or session_id != self.session_id:
                return False
            previous = self._states.get(key)
            if previous is None or state not in self.TRANSITIONS.get(previous["state"], ()):
                return False
            event = {
                k: v for k, v in previous.items()
                if k not in ("sequence", "timestamp")
            }
            event["state"] = state
            self._append(event)
            return True

    def read(self, after: int = 0, session_id: str | None = None, limit: int = 200) -> dict:
        """Lit les événements après le curseur et signale les trous ou redémarrages."""
        if (isinstance(after, bool) or not isinstance(after, int) or after < 0
                or isinstance(limit, bool) or not isinstance(limit, int)
                or not 1 <= limit <= 500
                or (session_id is not None and not isinstance(session_id, str))):
            raise ValueError("Curseur ou limite de trace invalide.")
        with self._lock:
            oldest = self._events[0]["sequence"] if self._events else self._sequence + 1
            changed = session_id is not None and session_id != self.session_id
            gap = changed or after < oldest - 1 or after > self._sequence
            start = oldest - 1 if gap else after
            events = []
            size = 0
            for event in self._events:
                if event["sequence"] <= start:
                    continue
                encoded_size = len(json.dumps(event, ensure_ascii=True)) + 2
                if events and (len(events) >= limit or size + encoded_size > 512 * 1024):
                    break
                events.append(dict(event))
                size += encoded_size
            cursor = events[-1]["sequence"] if events else start
            return {
                "schema_version": 1,
                "session_id": self.session_id,
                "enabled": self.enabled,
                "capacity": self.capacity,
                "oldest_sequence": oldest,
                "latest_sequence": self._sequence,
                "gap": gap,
                "next_cursor": cursor,
                "has_more": cursor < self._sequence,
                "events": events,
            }
