"""Flux de supervision partagé par les onglets web, alimenté par MasterBus."""

from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import logging
import threading
import time

from masterbus import MasterBusClient
from masterihm.service_ihm import ServiceIhm
from masterihm.synchronization import SnapshotSync


class WebSnapshotFeed:
    """Un seul abonnement MasterBus pour le serveur, quel que soit le nombre d'onglets."""

    METRICS_MAX_AGE = 5.0

    def __init__(self):
        self._lock = threading.Lock()
        self._stop = threading.Event()
        self._thread = None
        self._client = None
        self._state: dict = {}
        self._connected = False
        self._last_metrics = 0.0

    @classmethod
    def _sample_is_fresh(cls, metrics: dict) -> bool:
        try:
            stamp = datetime.fromisoformat(metrics["sampled_at"].replace("Z", "+00:00"))
            age = (datetime.now(timezone.utc) - stamp).total_seconds()
            return -cls.METRICS_MAX_AGE <= age <= cls.METRICS_MAX_AGE
        except (KeyError, AttributeError, TypeError, ValueError):
            return False

    @staticmethod
    def _close(client) -> None:
        if client is not None:
            try:
                client.close()
            except Exception:
                logging.getLogger(__name__).debug("Fermeture du client web impossible.")

    def _open(self):
        client = MasterBusClient.from_environment(timeout=1.5)
        sync = SnapshotSync(ServiceIhm.SNAPSHOT_SCHEMA_VERSION)
        try:
            client.connect((ServiceIhm.TOPIC_CHANGED, ServiceIhm.TOPIC_METRICS))
            response = client.request(ServiceIhm.COMPONENT_ID, ServiceIhm.TOPIC, {}, timeout=2)
            if not response.get("ok"):
                raise RuntimeError("Snapshot ServiceIhm indisponible.")
            sync.install(response)
            if not self._sample_is_fresh(sync.state["metrics"]):
                raise RuntimeError("Les métriques du snapshot sont périmées.")
        except Exception:
            self._close(client)
            raise
        self._client = client
        self._publish(sync, metrics_received=True)
        return sync

    def _publish(self, sync: SnapshotSync, *, metrics_received=False) -> None:
        # Les objets reçus ne sont plus modifiés après leur publication.
        with self._lock:
            self._state = dict(sync.state)
            self._connected = True
            if metrics_received:
                self._last_metrics = time.monotonic()

    def start(self) -> None:
        """Charge un snapshot valide avant d'annoncer le serveur disponible."""
        sync = self._open()
        self._thread = threading.Thread(
            target=self._consume, args=(sync,), name="web.snapshot", daemon=True
        )
        self._thread.start()

    def _consume(self, sync: SnapshotSync) -> None:
        retry = 0.5
        try:
            while not self._stop.is_set():
                try:
                    if self._client is None:
                        sync = self._open()
                        retry = 0.5
                    generation = self._client.connection_generation
                    message = self._client.receive(timeout=0.75)
                    if self._client.connection_generation != generation:
                        raise RuntimeError("MasterBus a reconnecté le client.")
                    if time.monotonic() - self._last_metrics > self.METRICS_MAX_AGE:
                        raise RuntimeError("Les métriques ne sont plus reçues.")
                    if message is None:
                        continue
                    if (message.kind != "event"
                            or (message.topic == ServiceIhm.TOPIC_CHANGED
                                and message.source_component_id != ServiceIhm.COMPONENT_ID)
                            or (message.topic == ServiceIhm.TOPIC_METRICS
                                and message.source_component_id != ServiceIhm.METRICS_COMPONENT_ID)
                            or message.topic not in (ServiceIhm.TOPIC_CHANGED, ServiceIhm.TOPIC_METRICS)):
                        self._client.ignore(message)
                        continue
                    with self._client.processing(message):
                        if message.topic == ServiceIhm.TOPIC_CHANGED:
                            outcome = sync.apply_change(message.payload)
                        else:
                            outcome = sync.apply_metrics(message.payload)
                    if outcome == "resync":
                        raise RuntimeError("Écart dans le flux de supervision.")
                    if outcome == "applied":
                        if (message.topic == ServiceIhm.TOPIC_METRICS
                                and not self._sample_is_fresh(sync.state["metrics"])):
                            raise RuntimeError("Les métriques reçues sont périmées.")
                        self._publish(sync, metrics_received=message.topic == ServiceIhm.TOPIC_METRICS)
                except Exception:
                    with self._lock:
                        self._connected = False
                    self._close(self._client)
                    self._client = None
                    if self._stop.wait(retry):
                        break
                    retry = min(retry * 2, 5.0)
        finally:
            self._close(self._client)
            self._client = None
            with self._lock:
                self._connected = False

    def current(self) -> tuple[dict | None, str | None]:
        """Retourne le dernier état et un ETag qui tient compte des métriques et de la fraîcheur."""
        with self._lock:
            if not self._state:
                return None, None
            stale = (not self._connected
                     or time.monotonic() - self._last_metrics > self.METRICS_MAX_AGE
                     or not self._sample_is_fresh(self._state["metrics"]))
            data = {"ok": True, **self._state, "availability": {
                "connected": self._connected, "stale": stale,
            }}
            position = (data.get("stream_id"), data.get("revision"),
                        data["metrics"].get("metrics_sequence"), self._connected, stale)
            etag = '"' + hashlib.sha256(repr(position).encode()).hexdigest() + '"'
            return data, etag

    def stop(self) -> None:
        self._stop.set()
        if self._thread is not None:
            self._thread.join(timeout=4)
        else:
            self._close(self._client)
            self._client = None
