#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Service de supervision en lecture seule, accessible via MasterBus."""

from __future__ import annotations

import copy
import json
import threading
import time
import uuid
from datetime import datetime, timezone
from typing import Any, Callable

import psutil

from masterbus import BusEnvelope, MasterBusClient
from masterihm.model_links import project_model_links
from masterservice.errors import ErrorCodes, MasterLibError


class ServiceIhm:
    """Publie l'état applicatif sur changement et les métriques à part."""

    COMPONENT_ID = "masterihm.service"
    METRICS_COMPONENT_ID = "masterihm.metrics"
    TOPIC = "ihm.snapshot"
    TOPIC_CHANGED = "ihm.snapshot.changed"
    TOPIC_METRICS = "ihm.metrics"
    SNAPSHOT_SCHEMA_VERSION = 6
    METRICS_INTERVAL_SECONDS = 1.0
    REGISTRY_FIELDS = (
        "id", "nom", "type", "pid", "tid", "parent_entry_id", "ppid",
        "relations", "desired_state", "state", "restart_policy",
        "restart_count", "last_error_code", "last_error_id", "created_at",
        "updated_at", "started_at", "finished_at", "execution_mode",
        "module_nom", "job_type", "status", "service_mode",
    )
    ERROR_FIELDS = (
        "error_id", "code", "severity", "message", "component",
        "operation", "occurred_at",
    )

    def __init__(
        self,
        system,
        kernel_status_provider: Callable[[], dict[str, Any]],
        transport_provider: Callable[[], dict[str, Any]],
        bus_endpoint,
    ) -> None:
        self.system = system
        self.kernel_status_provider = kernel_status_provider
        self.transport_provider = transport_provider
        self.bus_endpoint = bus_endpoint
        self.client: MasterBusClient | None = None
        self.metrics_client: MasterBusClient | None = None
        self._stop_event = threading.Event()
        self._lifecycle_lock = threading.RLock()
        self._state_dirty = threading.Event()
        self._wake_event = threading.Event()
        self._change_lock = threading.Lock()
        self._thread = None
        self._notify_thread = None
        self._metrics_thread = None
        self._last_bus_error: tuple[str, str] | None = None
        self._process_handles: dict[int, psutil.Process] = {}
        self._metrics_lock = threading.Lock()
        self._metrics_sequence = 0
        self._state_lock = threading.RLock()
        self._stream_id = str(uuid.uuid4())
        self._revision = 0
        self._state_signature: str | None = None
        self._state_snapshot: dict[str, Any] | None = None
        self._pending_revision: int | None = None

    @property
    def worker_health(self) -> dict[str, bool]:
        """État de chaque worker requis, utile au diagnostic du Kernel."""
        return {
            "bus": bool(self._thread and self._thread.is_alive()),
            "notify": bool(self._notify_thread and self._notify_thread.is_alive()),
            "metrics": bool(self._metrics_thread and self._metrics_thread.is_alive()),
        }

    @property
    def is_running(self) -> bool:
        return not self._stop_event.is_set() and all(self.worker_health.values())

    @property
    def has_live_workers(self) -> bool:
        return any(self.worker_health.values())

    @property
    def needs_cleanup(self) -> bool:
        return self._thread is not None and not self._stop_event.is_set() and not self.is_running

    @property
    def stop_requested(self) -> bool:
        return self._stop_event.is_set()

    def start(self, thread_manager, *, parent_entry_id: str | None = None) -> None:
        """Ne crée jamais de seconde génération tant qu'un ancien worker vit."""
        with self._lifecycle_lock:
            if self.is_running:
                return
            if self.has_live_workers:
                raise RuntimeError("Les anciens workers ServiceIhm sont encore actifs.")
            if self.needs_cleanup:
                self.stop()
            self._start_locked(thread_manager, parent_entry_id=parent_entry_id)

    def _start_locked(self, thread_manager, *, parent_entry_id: str | None = None) -> None:
        """Inscrit les producteurs et démarre les consommateurs supervisés."""
        client = MasterBusClient(
            self.bus_endpoint, self.COMPONENT_ID,
            credential=self.system.bus_authority.issue(self.COMPONENT_ID, "ihm"),
            node_id=str(self.system.uuid_noeud), timeout=2.0,
        )
        metrics_client = MasterBusClient(
            self.bus_endpoint, self.METRICS_COMPONENT_ID,
            credential=self.system.bus_authority.issue(self.METRICS_COMPONENT_ID, "metrics"),
            node_id=str(self.system.uuid_noeud), timeout=2.0,
        )
        client.connect()
        try:
            metrics_client.connect()
            # Initialise la base psutil; le prochain relevé fournira le premier % CPU.
            psutil.cpu_percent(interval=None)
            self._stop_event.clear()
            # Chaque génération possède son propre espace de révisions.
            with self._state_lock:
                self._stream_id = str(uuid.uuid4())
                self._revision = 0
                self._state_signature = None
                self._state_snapshot = None
                self._pending_revision = None
            with self._metrics_lock:
                self._metrics_sequence = 0
            self._state_dirty.set()
            self._wake_event.clear()
            self.client = client
            self.metrics_client = metrics_client
            self.system.registre.add_change_listener(self._on_application_change)
            self.system.errors.add_change_listener(self._on_application_change)
            self._thread = thread_manager.run(
                "service.ihm.bus", self._serve, client,
                owner_name="kernel", parent_entry_id=parent_entry_id,
            )
            self._notify_thread = thread_manager.run(
                "service.ihm.notify", self._serve_notifier, client,
                owner_name="kernel", parent_entry_id=parent_entry_id,
            )
            self._metrics_thread = thread_manager.run(
                "service.ihm.metrics", self._serve_metrics, metrics_client,
                owner_name="kernel", parent_entry_id=parent_entry_id,
            )
        except Exception:
            self.system.registre.remove_change_listener(self._on_application_change)
            self.system.errors.remove_change_listener(self._on_application_change)
            self._stop_event.set()
            self._wake_event.set()
            try:
                client.close()
            except Exception:
                pass
            try:
                metrics_client.close()
            except Exception:
                pass
            self.client = None
            self.metrics_client = None
            raise

    def stop(self) -> None:
        """Demande l'arrêt une seule fois sans attendre un worker du Kernel."""
        with self._lifecycle_lock:
            if self._stop_event.is_set():
                return
            self._stop_locked()

    def _stop_locked(self) -> None:
        """Arrête l'échantillonneur et réveille le consommateur en attente."""
        self.system.logger.info("Arrêt ServiceIhm : signalement des événements.")
        self._stop_event.set()
        self._wake_event.set()
        self.system.logger.info("Arrêt ServiceIhm : avant retrait du listener registre.")
        self.system.registre.remove_change_listener(self._on_application_change)
        self.system.logger.info("Arrêt ServiceIhm : listener registre retiré.")
        self.system.logger.info("Arrêt ServiceIhm : avant retrait du listener incidents.")
        self.system.errors.remove_change_listener(self._on_application_change)
        self.system.logger.info("Arrêt ServiceIhm : listeners retirés.")
        self.system.logger.info("Arrêt ServiceIhm : réveil IPC délégué au notifier.")

    def _on_application_change(self) -> None:
        """Signale un changement métier sans construire le snapshot dans le callback."""
        with self._change_lock:
            should_wake = not self._state_dirty.is_set()
            self._state_dirty.set()
        if should_wake:
            self._wake_event.set()

    def _serve_notifier(self, client: MasterBusClient) -> None:
        """Réveille le lecteur bus depuis un thread, sans bloquer le registre."""
        while True:
            self._wake_event.wait()
            self._wake_event.clear()
            stopping = self._stop_event.is_set()
            try:
                client.wake()
            except Exception as exc:
                if stopping:
                    self.system.logger.debug(
                        "Réveil MasterBus ignoré pendant l'arrêt de ServiceIhm : %s", exc
                    )
                else:
                    self._report_bus_error(exc)
            if stopping:
                return

    def _serve(self, client: MasterBusClient) -> None:
        """Traite les requêtes et publie les transitions, sans polling à vide."""
        retry_at = 0.0
        try:
            while not self._stop_event.is_set():
                # Traite aussi les changements si la boîte reste occupée.
                with self._change_lock:
                    state_changed = self._state_dirty.is_set()
                    self._state_dirty.clear()
                if state_changed:
                    try:
                        with self._state_lock:
                            self._refresh_state_locked()
                    except Exception as exc:
                        self._state_dirty.set()
                        self._report_bus_error(exc)
                if time.monotonic() >= retry_at:
                    try:
                        self._publish_pending(client)
                        retry_at = 0.0
                    except Exception as exc:
                        # Une diffusion partielle peut déjà avoir atteint certains lecteurs.
                        # Le dernier état sera réémis et dédupliqué par les lecteurs.
                        retry_at = time.monotonic() + 1.0
                        self._report_bus_error(exc)
                try:
                    # Une échéance borne aussi l'arrêt si le notifier est tombé.
                    message = client.receive(timeout=1.0)
                except Exception as exc:
                    if self._stop_event.is_set():
                        break
                    self._report_bus_error(exc)
                    if self._stop_event.wait(0.2):
                        break
                    try:
                        client.connect()
                    except Exception as reconnect_error:
                        self._report_bus_error(reconnect_error)
                    continue

                if message is None:
                    if self._stop_event.is_set():
                        break
                    continue
                self._last_bus_error = None
                if message.kind != "request":
                    client.ignore(message)
                    continue

                try:
                    with client.processing(message):
                        if message.topic == self.TOPIC:
                            response = self.handle_snapshot(message)
                        else:
                            error = MasterLibError(
                                ErrorCodes.KERNEL_BUS_HANDLER_UNAVAILABLE,
                                "Le service IHM ne traite pas ce sujet.",
                                component="masterihm.service_ihm",
                                operation="dispatch",
                                context={"topic": message.topic},
                            )
                            response = self.system.errors.to_response(
                                error, correlation_id=message.message_id,
                                component="masterihm.service_ihm",
                            )
                        client.reply(message, response)
                except Exception as exc:
                    self._report_bus_error(exc)
        finally:
            try:
                client.close()
            except Exception as exc:
                if not self._stop_event.is_set():
                    self._report_bus_error(exc)
            self.client = None

    def _serve_metrics(self, client: MasterBusClient) -> None:
        """Échantillonne les ressources système sans modifier la révision applicative."""
        try:
            while not self._stop_event.wait(self.METRICS_INTERVAL_SECONDS):
                try:
                    client.publish(self.TOPIC_METRICS, self._metrics_snapshot())
                except Exception as exc:
                    if not self._stop_event.is_set():
                        self._report_bus_error(exc)
                        try:
                            client.connect()
                        except Exception as reconnect_error:
                            self._report_bus_error(reconnect_error)
        finally:
            try:
                client.close()
            except Exception as exc:
                if not self._stop_event.is_set():
                    self._report_bus_error(exc)
            self.metrics_client = None

    def _report_bus_error(self, exc: Exception) -> None:
        """Évite de créer un incident à chaque répétition d'une panne du broker."""
        code = getattr(exc, "code", ErrorCodes.KERNEL_BUS_HANDLER_FAILED)
        signature = (type(exc).__name__, str(code))
        if signature == self._last_bus_error:
            return
        self._last_bus_error = signature
        self.system.errors.report(
            exc, code=code, component="masterihm.service_ihm",
            operation="masterbus_receive", severity="warning",
        )

    @staticmethod
    def _system_resources_snapshot() -> dict[str, Any]:
        """Retourne les mesures de l'hôte sans bloquer sur un intervalle CPU."""
        try:
            cpu_percent = psutil.cpu_percent(interval=None)
        except psutil.Error:
            cpu_percent = None
        try:
            memory = psutil.virtual_memory()
        except psutil.Error:
            return {
                "cpu_percent": cpu_percent,
                "memory_total_bytes": None,
                "memory_used_bytes": None,
                "memory_available_bytes": None,
                "memory_percent": None,
            }
        return {
            "cpu_percent": cpu_percent,
            "memory_total_bytes": memory.total,
            "memory_used_bytes": memory.used,
            "memory_available_bytes": memory.available,
            "memory_percent": memory.percent,
        }

    def _process_resources_snapshot(self, entry: dict[str, Any]) -> dict[str, Any] | None:
        """Retourne CPU et RSS pour un processus, sans dupliquer les métriques par thread."""
        if entry.get("type") == "thread":
            return None
        try:
            pid = int(entry.get("pid"))
        except (TypeError, ValueError):
            return None
        if pid <= 0:
            return None
        process = self._process_handles.get(pid)
        is_new_sample = process is None
        try:
            if process is not None and not process.is_running():
                self._process_handles.pop(pid, None)
                process = None
                is_new_sample = True
            if process is None:
                process = psutil.Process(pid)
                self._process_handles[pid] = process
            cpu_percent = process.cpu_percent(interval=None)
            if is_new_sample:
                cpu_percent = None
            return {
                "cpu_percent": cpu_percent,
                "memory_rss_bytes": process.memory_info().rss,
            }
        except psutil.Error:
            self._process_handles.pop(pid, None)
            return {"cpu_percent": None, "memory_rss_bytes": None}

    def _metrics_snapshot(self) -> dict[str, Any]:
        """Construit un relevé autonome; ces données ne sont pas dans l'état métier."""
        with self._metrics_lock:
            metrics = self._build_metrics_snapshot()
            self._metrics_sequence += 1
            metrics["metrics_sequence"] = self._metrics_sequence
            with self._state_lock:
                metrics["state_stream_id"] = self._stream_id
                metrics["state_revision"] = self._revision
            return metrics

    def _build_metrics_snapshot(self) -> dict[str, Any]:
        entries = self.system.registre.to_dict()
        processes = {}
        active_pids = set()
        for entry_id, entry in entries.items():
            if not isinstance(entry, dict):
                continue
            resources = self._process_resources_snapshot(entry)
            if resources is not None:
                processes[str(entry_id)] = resources
                try:
                    active_pids.add(int(entry.get("pid")))
                except (TypeError, ValueError):
                    pass
        for pid in self._process_handles.keys() - active_pids:
            self._process_handles.pop(pid, None)
        return {
            "sampled_at": datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z"),
            "system": self._system_resources_snapshot(),
            "processes": processes,
        }

    @staticmethod
    def _public_links(entry: dict[str, Any]) -> dict[str, Any]:
        """Projette les identifiants utiles sans exposer les métadonnées ni les chemins."""
        public: dict[str, Any] = {}
        meta = entry.get("meta")
        if isinstance(meta, dict):
            for field in ("job_id", "module_id"):
                value = meta.get(field)
                if isinstance(value, str) and 0 < len(value) <= 128:
                    public[field] = value
            if entry.get("type") == "job" and meta.get("action") == "uml.refresh":
                public["action"] = "uml.refresh"
            context = meta.get("request_context")
            if (isinstance(context, dict) and isinstance(context.get("origin"), str)
                    and context["origin"] in {
                        "user.manual", "system.manual", "system.ai", "system.sequence",
                    }):
                public["request_origin"] = context["origin"]

        result = entry.get("result")
        artifacts = result.get("artifacts") if isinstance(result, dict) else None
        if isinstance(artifacts, list):
            safe = []
            for artifact in artifacts[:256]:
                if not isinstance(artifact, dict):
                    continue
                name, fmt = artifact.get("name"), artifact.get("format")
                if (not isinstance(name, str) or not 0 < len(name) <= 255
                        or name in {".", ".."} or any(c in name for c in ("/", "\\", "\x00", ":"))):
                    continue
                if isinstance(fmt, str) and 0 < len(fmt) <= 32 and fmt.isalnum():
                    safe.append({"name": name, "format": fmt})
            public["artifacts"] = safe
        return public

    def _registry_snapshot(self, registry: dict[str, Any]) -> dict[str, dict[str, Any]]:
        """Filtre le registre aux champs nécessaires à la supervision."""
        if not isinstance(registry, dict):
            return {}
        projected = {}
        for entry_id, entry in registry.items():
            if not isinstance(entry, dict):
                continue
            fields = {field: entry[field] for field in self.REGISTRY_FIELDS if field in entry}
            fields.update(self._public_links(entry))
            projected[str(entry_id)] = fields
        project_model_links({str(key): value for key, value in registry.items()}, projected)
        return projected

    @classmethod
    def _errors_snapshot(cls, errors: list[dict[str, Any]]) -> list[dict[str, Any]]:
        """Exclut les contextes internes et ne conserve que les champs affichables."""
        return [
            {field: error.get(field) for field in cls.ERROR_FIELDS if field in error}
            for error in errors
            if isinstance(error, dict)
        ]

    @staticmethod
    def _process_summary(entries: dict[str, dict[str, Any]], rich_available: bool) -> dict[str, Any]:
        """Compte les PID actifs distincts, sans compter plusieurs fois leurs threads."""
        active_states = {"STARTING", "RUNNING", "STOPPING", "RESTARTING"}
        pids = {
            entry["pid"] for entry in entries.values()
            if entry.get("type") in {"kernel", "subprocess", "observer"}
            and entry.get("state") in active_states
            and type(entry.get("pid")) is int and entry["pid"] > 0
        }
        monitors = {
            entry["pid"] for entry in entries.values()
            if entry.get("type") == "observer" and entry.get("nom") == "ihm.rich"
            and entry.get("state") == "RUNNING"
            and type(entry.get("pid")) is int and entry["pid"] > 0
        }
        return {
            "active_pid_count": len(pids),
            "rich_monitor_count": len(monitors) if rich_available else None,
        }

    def _application_snapshot(self) -> dict[str, Any]:
        """Construit uniquement l'état applicatif, sans mesures système volatiles."""
        entries = self._registry_snapshot(self.system.registre.to_dict())
        kernel = self.kernel_status_provider()
        return {
            "schema_version": self.SNAPSHOT_SCHEMA_VERSION,
            "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"),
            "app": self.system.app_name,
            "identity": {"node_id": self.system.uuid_noeud},
            "kernel": kernel,
            "transport": self.transport_provider(),
            "registry": {"entries": entries},
            "process_summary": self._process_summary(
                entries, bool(kernel.get("rich_observation_available"))
            ),
            "errors": self._errors_snapshot(self.system.errors.snapshot()),
        }

    @staticmethod
    def _signature(snapshot: dict[str, Any]) -> str:
        """Ignore l'heure de génération pour détecter les vrais changements d'état."""
        stable = {key: value for key, value in snapshot.items() if key != "generated_at"}
        return json.dumps(stable, sort_keys=True, ensure_ascii=False, default=str)

    def _refresh_state_locked(self) -> None:
        """Associe une révision unique à une copie stable de l'état projeté."""
        snapshot = copy.deepcopy(self._application_snapshot())
        signature = self._signature(snapshot)
        if signature == self._state_signature:
            return
        self._revision += 1
        self._state_signature = signature
        self._state_snapshot = snapshot
        self._pending_revision = self._revision

    def _publish_pending(self, client: MasterBusClient) -> None:
        """Réessaie la dernière révision tant que sa diffusion n'a pas réussi."""
        with self._state_lock:
            revision = self._pending_revision
            if revision is None:
                return
            payload = {
                "stream_id": self._stream_id,
                "revision": revision,
                "snapshot": self._state_snapshot,
            }
        client.publish(self.TOPIC_CHANGED, payload)
        with self._state_lock:
            if self._pending_revision == revision:
                self._pending_revision = None

    def handle_snapshot(self, message: BusEnvelope | dict[str, Any]) -> dict[str, Any]:
        """Retourne l'état initial et un premier relevé métrique séparé."""
        correlation_id = (
            message.message_id if isinstance(message, BusEnvelope)
            else message.get("id")
        )
        try:
            with self._state_lock:
                self._refresh_state_locked()
                state = {
                    "stream_id": self._stream_id,
                    "revision": self._revision,
                    "snapshot": copy.deepcopy(self._state_snapshot),
                }
            return {"ok": True, **state, "metrics": self._metrics_snapshot()}
        except Exception as exc:
            error = MasterLibError(
                ErrorCodes.KERNEL_IHM_SNAPSHOT_UNAVAILABLE,
                "Le snapshot de supervision est indisponible.",
                component="masterihm.service_ihm",
                operation="snapshot",
                context={"exception_type": type(exc).__name__},
            )
            return self.system.errors.to_response(
                error, correlation_id=correlation_id,
                component="masterihm.service_ihm", cause=exc,
            )
