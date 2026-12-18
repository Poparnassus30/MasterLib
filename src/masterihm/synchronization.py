"""Synchronisation des snapshots de supervision reçus via MasterBus."""

from __future__ import annotations

from typing import Any


class SnapshotSync:
    """Applique les révisions d'un seul flux et détecte les pertes de notification."""

    def __init__(self, schema_version: int) -> None:
        self.schema_version = schema_version
        self.state: dict[str, Any] = {}

    @staticmethod
    def _valid_position(stream_id: Any, revision: Any) -> bool:
        return (
            isinstance(stream_id, str) and bool(stream_id)
            and type(revision) is int and revision >= 1
        )

    def _valid_snapshot(self, snapshot: Any) -> bool:
        return (
            isinstance(snapshot, dict)
            and snapshot.get("schema_version") == self.schema_version
        )

    def install(self, response: dict[str, Any]) -> dict[str, Any]:
        """Installe un snapshot obtenu après inscription aux événements."""
        stream_id = response.get("stream_id")
        revision = response.get("revision")
        snapshot = response.get("snapshot")
        metrics = response.get("metrics")
        if (
            not self._valid_position(stream_id, revision)
            or not self._valid_snapshot(snapshot)
            or not isinstance(metrics, dict)
        ):
            raise ValueError("Snapshot de supervision invalide ou incompatible.")
        self.state = {
            "stream_id": stream_id, "revision": revision,
            "snapshot": snapshot, "metrics": metrics,
        }
        if self.apply_metrics(metrics) == "resync":
            raise ValueError("Les métriques indiquent un snapshot déjà dépassé.")
        return self.state

    def apply_change(self, payload: dict[str, Any]) -> str:
        """Retourne applied, ignored ou resync sans appliquer un flux incomplet."""
        if not isinstance(payload, dict):
            return "resync"
        stream_id, revision = payload.get("stream_id"), payload.get("revision")
        snapshot = payload.get("snapshot")
        if (
            not self._valid_position(stream_id, revision)
            or not self._valid_snapshot(snapshot)
            or stream_id != self.state.get("stream_id")
        ):
            return "resync"
        current = self.state.get("revision", 0)
        if revision <= current:
            return "ignored"
        if revision != current + 1:
            return "resync"
        self.state.update(revision=revision, snapshot=snapshot)
        return "applied"

    def apply_metrics(self, payload: dict[str, Any]) -> str:
        """Le relevé signale la dernière révision, même si sa notification a été perdue."""
        if not isinstance(payload, dict):
            return "resync"
        stream_id = payload.get("state_stream_id")
        revision = payload.get("state_revision")
        if (
            not self._valid_position(stream_id, revision)
            or stream_id != self.state.get("stream_id")
            or revision > self.state.get("revision", 0)
        ):
            return "resync"
        previous = self.state.get("metrics", {}).get("metrics_sequence")
        sequence = payload.get("metrics_sequence")
        sampled_at = payload.get("sampled_at")
        if (type(sequence) is not int or sequence < 1
                or not isinstance(sampled_at, str) or not sampled_at):
            return "resync"
        if type(previous) is int and sequence <= previous:
            return "ignored"
        self.state["metrics"] = payload
        return "applied"
