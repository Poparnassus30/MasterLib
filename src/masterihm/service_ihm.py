#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Service de supervision en lecture seule, accessible via MasterBus."""

from __future__ import annotations

import threading
from datetime import datetime, timezone
from typing import Any, Callable

import psutil

from masterbus import BusEnvelope, MasterBusClient
from masterservice.errors import ErrorCodes, MasterLibError


class ServiceIhm:
    """Publie un snapshot de supervision sans exposer de commande de pilotage."""

    COMPONENT_ID = "masterihm.service"
    TOPIC = "ihm.snapshot"
    SNAPSHOT_SCHEMA_VERSION = 2
    REGISTRY_FIELDS = (
        "id", "nom", "type", "pid", "tid", "parent_entry_id", "ppid",
        "relations", "desired_state", "state", "restart_policy",
        "restart_count", "last_error_code", "last_error_id", "created_at",
        "updated_at", "started_at", "finished_at",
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
        self._stop_event = threading.Event()
        self._thread = None
        self._last_bus_error: tuple[str, str] | None = None
        self._process_handles: dict[int, psutil.Process] = {}

    @property
    def is_running(self) -> bool:
        return bool(self._thread and self._thread.is_alive())

    def start(self, thread_manager, *, parent_entry_id: str | None = None) -> None:
        """S'inscrit au broker puis démarre le worker de réponse dans un thread géré."""
        if self.is_running:
            return
        client = MasterBusClient(
            self.bus_endpoint,
            self.COMPONENT_ID,
            node_id=str(self.system.uuid_noeud),
            timeout=0.25,
        )
        client.connect()
        # Initialise l'échantillonnage non bloquant avant le premier snapshot.
        psutil.cpu_percent(interval=None)
        self._stop_event.clear()
        self.client = client
        try:
            self._thread = thread_manager.run(
                "service.ihm.bus",
                self._serve,
                client,
                owner_name="kernel",
                parent_entry_id=parent_entry_id,
            )
        except Exception:
            self.client = None
            try:
                client.close()
            except Exception:
                pass
            raise

    def stop(self) -> None:
        """Demande l'arrêt coopératif du worker avant l'arrêt du broker."""
        self._stop_event.set()

    def _serve(self, client: MasterBusClient) -> None:
        """Traite les requêtes d'IHM reçues sur MasterBus; aucune action de contrôle."""
        try:
            while not self._stop_event.is_set():
                try:
                    message = client.receive()
                except Exception as exc:
                    if self._stop_event.is_set():
                        break
                    self._report_bus_error(exc)
                    self._stop_event.wait(0.1)
                    continue

                if message is None:
                    self._stop_event.wait(0.025)
                    continue
                self._last_bus_error = None
                if message.kind != "request":
                    continue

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
                        error,
                        correlation_id=message.message_id,
                        component="masterihm.service_ihm",
                    )
                try:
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

    def _report_bus_error(self, exc: Exception) -> None:
        """Évite de créer un incident à chaque polling pendant une perte du broker."""
        code = getattr(exc, "code", ErrorCodes.KERNEL_BUS_HANDLER_FAILED)
        signature = (type(exc).__name__, str(code))
        if signature == self._last_bus_error:
            return
        self._last_bus_error = signature
        self.system.errors.report(
            exc,
            code=code,
            component="masterihm.service_ihm",
            operation="masterbus_receive",
            severity="warning",
        )

    @staticmethod
    def _system_resources_snapshot() -> dict[str, Any]:
        """Retourne les mesures CPU/RAM de l'hôte sans bloquer le service."""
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

            # psutil's first non-blocking sample is only a baseline, not a reading.
            cpu_percent = process.cpu_percent(interval=None)
            if is_new_sample:
                cpu_percent = None
            memory_rss_bytes = process.memory_info().rss
            return {
                "cpu_percent": cpu_percent,
                "memory_rss_bytes": memory_rss_bytes,
            }
        except psutil.Error:
            self._process_handles.pop(pid, None)
            return {"cpu_percent": None, "memory_rss_bytes": None}

    def _registry_snapshot(self, registry: dict[str, Any]) -> dict[str, dict[str, Any]]:
        """Filtre les champs exposés et ajoute des métriques aux entrées processus."""
        if not isinstance(registry, dict):
            return {}
        snapshot = {}
        active_pids = set()
        for entry_id, entry in registry.items():
            if not isinstance(entry, dict):
                continue
            item = {
                field: entry.get(field)
                for field in self.REGISTRY_FIELDS
                if field in entry
            }
            resources = self._process_resources_snapshot(entry)
            if resources is not None:
                item["resources"] = resources
                try:
                    active_pids.add(int(entry.get("pid")))
                except (TypeError, ValueError):
                    pass
            snapshot[str(entry_id)] = item

        # Évite de conserver les handles des processus qui ne figurent plus au registre.
        for pid in self._process_handles.keys() - active_pids:
            self._process_handles.pop(pid, None)
        return snapshot

    @classmethod
    def _errors_snapshot(cls, errors: list[dict[str, Any]]) -> list[dict[str, Any]]:
        """Exclut les contextes internes et ne conserve que les champs affichables."""
        return [
            {field: error.get(field) for field in cls.ERROR_FIELDS if field in error}
            for error in errors
            if isinstance(error, dict)
        ]

    def handle_snapshot(self, message: BusEnvelope | dict[str, Any]) -> dict[str, Any]:
        """Construit une vue publique réduite du runtime, du registre et des incidents."""
        correlation_id = (
            message.message_id if isinstance(message, BusEnvelope)
            else message.get("id")
        )
        try:
            snapshot = {
                "schema_version": self.SNAPSHOT_SCHEMA_VERSION,
                "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"),
                "app": self.system.app_name,
                "identity": {"node_id": self.system.uuid_noeud},
                "kernel": self.kernel_status_provider(),
                "transport": self.transport_provider(),
                "resources": self._system_resources_snapshot(),
                "registry": {
                    "entries": self._registry_snapshot(self.system.registre.to_dict())
                },
                "errors": self._errors_snapshot(self.system.errors.snapshot()),
            }
            return {"ok": True, "snapshot": snapshot}
        except Exception as exc:
            error = MasterLibError(
                ErrorCodes.KERNEL_IHM_SNAPSHOT_UNAVAILABLE,
                "Le snapshot de supervision est indisponible.",
                component="masterihm.service_ihm",
                operation="snapshot",
                context={"exception_type": type(exc).__name__},
            )
            return self.system.errors.to_response(
                error,
                correlation_id=correlation_id,
                component="masterihm.service_ihm",
                cause=exc,
            )
