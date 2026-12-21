#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MasterKernel : registre local, KernelBus et supervision minimale."""

from __future__ import annotations

import logging
import subprocess
import os
import threading
import time
from pathlib import Path
from datetime import datetime, timezone

from masterkernel.kernel.kernel_bus import KernelBus
from masterkernel.system.system_registre import DesiredState, EntryState, RegistreEntry
from masterbus import MasterBusClient
from masterbus.security import BusAuthority
from masterservice.transport.ipc.transport_ipc import TransportIpc
from masterservice.masterservice import MasterService
from masterihm import ServiceIhm
from masterihm.web.supervisor import WebIhmSupervisor
from mastermodule.controller import ModuleController
from masterservice.errors.codes import ErrorCodes
from masterservice.errors.exceptions import MasterLibError


class Kernel:
    """Démarre les composants essentiels d'une instance MasterLib."""

    def __init__(self, ctx) -> None:
        self.ctx = ctx
        self.system = getattr(ctx, "system", None)
        self.paths = getattr(ctx, "paths", None)
        self.app_core = getattr(ctx, "app_core", None)
        if isinstance(ctx, dict):
            self.system = self.system or ctx.get("system")
            self.paths = self.paths or ctx.get("paths")
        if self.system is None or self.paths is None:
            raise MasterLibError(
                ErrorCodes.KERNEL_CONTEXT_INVALID,
                "runtime doit fournir ctx.system et ctx.paths.",
                component="masterkernel.kernel",
                operation="initialize",
            )

        self.logger = getattr(self.system, "logger", logging.getLogger("MasterKernel"))
        app_entrypoint = getattr(self.app_core, "entrypoint", None)
        self.app_core_entrypoint = Path(app_entrypoint).resolve() if app_entrypoint else None
        self.app_core_name = getattr(self.app_core, "name", self.system.app_name)
        self._app_core_process_key = "app_core"
        self._app_core_process = None
        self._app_core_entry = None
        self._app_restart_times: list[float] = []
        self._app_restart_deadline: float | None = None
        self._app_supervisor_exhausted = False
        self._app_restart_limit = 3
        self._app_restart_window = 60.0
        self._app_restart_delays = (1.0, 2.0, 4.0)
        # MasterBus est un processus enfant distinct, supervisé par le Kernel.
        self._trace_control_lock = threading.Lock()
        self._trace_requested = False
        self._masterbus_process_key = "masterbus"
        self._masterbus_process = None
        self._masterbus_entry = None
        self._masterbus_thread_entry = None
        self._masterbus_restart_times: list[float] = []
        self._masterbus_restart_deadline: float | None = None
        self._masterbus_supervisor_exhausted = False
        self._masterbus_restart_limit = 3
        self._masterbus_restart_window = 60.0
        self._masterbus_restart_delays = (1.0, 2.0, 4.0)
        self._masterbus_ready = False
        self._masterbus_ready_deadline: float | None = None
        self._masterbus_startup_kill_requested = False
        self._masterbus_healthcheck_at = 0.0
        self._masterbus_healthcheck_failures = 0
        self._ihm_start_retry_at = 0.0
        self._module_start_retry_at = 0.0
        self._master_service_start_retry_at = 0.0
        self.masterbus_entrypoint = Path(__file__).resolve().parents[2] / "masterbus" / "runtime.py"
        self.masterbus_endpoint = self.paths.master_endpoint.with_name(
            f"{self.system.app_name}.bus.endpoint.json"
        )
        # Le gestionnaire de processus transmettra l'endpoint aux subprocess métier.
        self.system.masterbus_endpoint = self.masterbus_endpoint
        self.system.bus_authority = BusAuthority(str(self.system.uuid_noeud))
        self.running = False
        self.stopping = False
        self.started_at: str | None = None
        self.status_update_config = "RAS"
        self._shutdown_event = threading.Event()
        self._shutdown_complete_event = threading.Event()
        self._stop_lock = threading.Lock()
        self._shutdown_error = None
        self._rich_observation_available = False
        self.system.shutdown_cb = self.stop

        kernel_entries = self.system.registre.get_by_name("kernel")
        if not kernel_entries:
            raise MasterLibError(
                ErrorCodes.KERNEL_REGISTRY_ENTRY_MISSING,
                "Entrée 'kernel' absente du registre.",
                component="masterkernel.kernel",
                operation="initialize",
                context={"entry_name": "kernel"},
            )
        self.kernel_entry = kernel_entries[0]
        self.kernel_entry.pid = os.getpid()
        self.kernel_entry.tid = None  # Le PID appartient au processus; le thread principal aura sa propre ligne.
        self.kernel_entry.set_desired(DesiredState.RUNNING)

        self.main_thread_entry = self.system.thread_manager.adopt_current(
            "kernel.main", owner_name="kernel",
            parent_entry_id=self.kernel_entry.id,
        )

        self.bus = KernelBus(system=self.system, registre=self.system.registre)
        self.bus.register_handler("kernel.ping", lambda _message: {"pong": True})
        self.bus.register_handler("kernel.status", self._handle_status)
        self.bus.register_handler("registry.snapshot", self._handle_registry_snapshot)
        self.bus.register_handler("kernel.shutdown", self._handle_shutdown)

        self.transport_entry = self.system.registre.creer_composant_runtime(
            "transport.ipc", "transport", source="kernel",
            parent_id=self.kernel_entry.id,
            meta={
                "name": "ipc.tcp_loopback",
                "endpoint": str(self.paths.master_endpoint),
                "protocol": "json-lines",
            },
        )

        self.transport = TransportIpc(
            self.paths.master_endpoint,
            thread_manager=self.system.thread_manager,
            parent_entry_id=self.transport_entry.id,
        )
        self.bus.register_transport(self.transport)

        self.ihm_entry = self.system.registre.creer_composant_runtime(
            "service.ihm", "service", source="kernel",
            parent_id=self.kernel_entry.id,
            meta={"service": "ServiceIhm", "transport": "masterbus"},
        )

        self.ihm_service = ServiceIhm(
            self.system,
            kernel_status_provider=lambda: self._handle_status({}),
            transport_provider=self._handle_transport_status,
            bus_endpoint=self.masterbus_endpoint,
        )
        self.module_controller = ModuleController(
            self.system, self.paths, self.kernel_entry, self.masterbus_endpoint,
        )
        self.web_ihm = WebIhmSupervisor(
            self.system, self.masterbus_endpoint, self.kernel_entry.id, self.paths.data_dir,
            self.paths.app_root, self.app_core_name,
        )
        self.master_service = MasterService(
            self.system, self.kernel_entry, self.masterbus_endpoint,
            trace_control=self._set_masterbus_trace,
        )

        self.logger.info("Démarrage du KernelBus et du transport local.")
        try:
            self.bus.start()
        except Exception as exc:
            self.system.errors.report(
                exc,
                code=ErrorCodes.KERNEL_STARTUP_FAILED,
                component="masterkernel.kernel",
                operation="start_bus",
                entry=self.kernel_entry,
                state=EntryState.CRASHED.value,
                context={"transport": self.transport.name},
            )
            self.transport_entry.set_state(EntryState.CRASHED, error=str(exc),
                                           error_code=getattr(exc, "_masterlib_error_envelope", None).code
                                           if getattr(exc, "_masterlib_error_envelope", None) else ErrorCodes.KERNEL_STARTUP_FAILED)
            self.ihm_entry.set_state(EntryState.CRASHED, error=str(exc),
                                     error_code=ErrorCodes.KERNEL_STARTUP_FAILED)
            raise
        self.transport_entry.set_state(EntryState.RUNNING)
        self.ihm_entry.set_state(EntryState.STARTING)
        self.logger.info("Transport IPC prêt : %s", self.paths.master_endpoint)

    def _ensure_ihm_service(self) -> None:
        """Démarre ou relance le worker de supervision une fois MasterBus prêt."""
        if self.stopping or self.ihm_service.is_running:
            return
        if self.ihm_service.needs_cleanup:
            self.system.errors.report(
                RuntimeError(f"Workers ServiceIhm dégradés : {self.ihm_service.worker_health}"),
                code=ErrorCodes.KERNEL_IHM_SERVICE_START_FAILED,
                component="masterkernel.service_ihm", operation="recover_workers",
                entry=self.ihm_entry, state=EntryState.ERROR.value,
            )
            self.ihm_service.stop()
            return
        if self.ihm_service.has_live_workers:
            # La génération précédente termine encore. Réessayer au prochain tour.
            return
        now = time.monotonic()
        if now < self._ihm_start_retry_at:
            return
        try:
            self.ihm_service.start(
                self.system.thread_manager,
                parent_entry_id=self.ihm_entry.id,
            )
            self.ihm_entry.set_desired(DesiredState.RUNNING)
            self.ihm_entry.set_state(EntryState.RUNNING)
            self._ihm_start_retry_at = 0.0
            self.logger.info("ServiceIhm inscrit auprès de MasterBus (lecture seule).")
        except Exception as exc:
            self._ihm_start_retry_at = now + 1.0
            self.system.errors.report(
                exc,
                code=ErrorCodes.KERNEL_IHM_SERVICE_START_FAILED,
                component="masterkernel.service_ihm",
                operation="connect_masterbus",
                entry=self.ihm_entry,
                state=EntryState.CRASHED.value,
            )

    def _ensure_module_controller(self) -> None:
        """Inscrit le contrôleur MasterModule après la disponibilité du broker."""
        if self.module_controller.is_running:
            return
        now = time.monotonic()
        if now < self._module_start_retry_at:
            return
        try:
            self.module_controller.start(
                self.system.thread_manager,
                parent_entry_id=self.kernel_entry.id,
            )
            self._module_start_retry_at = 0.0
            self.logger.info("Contrôleur MasterModule inscrit auprès de MasterBus.")
        except Exception as exc:
            self._module_start_retry_at = now + 1.0
            self.system.errors.report(
                exc,
                code=ErrorCodes.KERNEL_MODULE_SCAN_FAILED,
                component="masterkernel.modules",
                operation="connect_masterbus",
                entry=self.module_controller.entry,
                state=EntryState.CRASHED.value,
            )

    def _ensure_master_service(self) -> None:
        """Démarre le routeur après que le ModuleController soit inscrit."""
        if self.master_service.is_running or not self.module_controller.is_running:
            return
        now = time.monotonic()
        if now < self._master_service_start_retry_at:
            return
        try:
            self.master_service.start(
                self.system.thread_manager,
                parent_entry_id=self.master_service.entry.id,
            )
            self._master_service_start_retry_at = 0.0
            self.logger.info("MasterService inscrit auprès de MasterBus.")
        except Exception as exc:
            self._master_service_start_retry_at = now + 1.0
            self.system.errors.report(
                exc,
                code=ErrorCodes.KERNEL_STARTUP_FAILED,
                component="masterservice",
                operation="connect_masterbus",
                entry=self.master_service.entry,
                state=EntryState.CRASHED.value,
            )

    def _handle_status(self, _message: dict) -> dict:
        return {
            "app": self.system.app_name,
            "pid": self.kernel_entry.pid,
            "state": self.kernel_entry.state,
            "running": self.running,
            "stopping": self.stopping,
            "masterbus_ready": self._masterbus_ready,
            "service_ihm_ready": bool(self._masterbus_ready and self.ihm_service.is_running),
            "service_ihm_workers": self.ihm_service.worker_health,
            "rich_observation_available": self._rich_observation_available,
            "masterservice_ready": bool(self._masterbus_ready and self.master_service.is_running),
            "web_ihm_ready": bool(self._masterbus_ready and self.ihm_service.is_running and self.web_ihm.ready),
            "started_at": self.started_at,
            "config_status": self.status_update_config,
        }

    def _handle_registry_snapshot(self, _message: dict) -> dict:
        """Retourne l'état supervisé courant sans lancer de contrôle runtime."""
        return {"entries": self.system.registre.to_dict()}

    def _handle_transport_status(self) -> dict:
        return {
            "name": "ipc.tcp_loopback",
            "endpoint": str(self.paths.master_endpoint),
            "protocol": "json-lines",
            "state": self.transport_entry.state,
        }

    def _handle_shutdown(self, message: dict) -> dict:
        data = message.get("data") or {}
        reason = data.get("reason", "ipc_shutdown")
        # Laisse le transport envoyer l'accusé de réception avant de le fermer.
        self.system.thread_manager.run(
            "kernel.shutdown", self._stop_after_reply, reason,
            owner_name="kernel", parent_entry_id=self.kernel_entry.id,
        )
        return {"shutdown": "accepted", "reason": reason}

    def _stop_after_reply(self, reason: str) -> None:
        self._shutdown_event.wait(0.2)
        self.stop(reason=reason)

    def _set_masterbus_trace(self, enabled: bool) -> dict:
        """Décision locale du noyau ; le broker reste propriétaire du journal."""
        with self._trace_control_lock:
            if type(enabled) is not bool or self.stopping or not self._masterbus_ready:
                return {"accepted": False, "error": "Contrôle du traçage indisponible."}
            process = self._masterbus_process
            if process is None or process.poll() is not None:
                return {"accepted": False, "error": "Broker indisponible."}
            client = MasterBusClient(
                self.masterbus_endpoint, "masterkernel.trace.control",
                credential=self.system.bus_authority.issue("masterkernel.trace.control", "kernel_trace"),
                timeout=1.5,
            )
            try:
                client.connect()
                result = client.set_trace(enabled)
                if (result.get("enabled") is not enabled or process is not self._masterbus_process
                        or process.poll() is not None):
                    raise RuntimeError("État du traçage non confirmé.")
                self._trace_requested = enabled
                return {"accepted": True, "enabled": enabled, "session_id": result["session_id"]}
            finally:
                try:
                    client.close()
                except Exception:
                    self.logger.debug("Fermeture du contrôleur de trace impossible.")

    def _launch_masterbus(self) -> None:
        """Sérialise la création du broker et la décision de contrôle du journal."""
        with self._trace_control_lock:
            self._launch_masterbus_locked()

    def _launch_masterbus_locked(self) -> None:
        """Lance le broker sans bloquer la boucle principale sur son initialisation."""
        try:
            self.system.bus_authority.write_local_access(self.masterbus_endpoint)
            process, entry = self.system.process_manager.run_script(
                self._masterbus_process_key,
                self.masterbus_entrypoint,
                entry_name="masterbus",
                cwd=self.paths.app_root,
                parent_entry_id=self.kernel_entry.id,
                restart_count=max(0, len(self._masterbus_restart_times)),
                env={
                    "MASTERLIB_BUS_ENDPOINT_FILE": str(self.masterbus_endpoint),
                    "MASTERLIB_NODE_ID": str(self.system.uuid_noeud),
                    "MASTERLIB_BUS_AUTHORITY_KEY": self.system.bus_authority.key,
                    "MASTERLIB_TRACE_ENABLED": "1" if self._trace_requested else "0",
                },
            )
            self._masterbus_process = process
            self._masterbus_entry = entry
            self._masterbus_ready = False
            self._masterbus_startup_kill_requested = False
            self._masterbus_healthcheck_at = 0.0
            self._masterbus_healthcheck_failures = 0
            self._masterbus_ready_deadline = time.monotonic() + 5.0
            entry.meta.update({
                "managed_by": "MasterKernel",
                "endpoint": str(self.masterbus_endpoint),
                "node_id": str(self.system.uuid_noeud),
            })
            entry.set_state(EntryState.STARTING)
            self.logger.info("Démarrage du broker MasterBus (PID %s).", process.pid)
        except Exception as exc:
            self._masterbus_entry = self.system.process_manager.entry_registry.get(
                self._masterbus_process_key
            )
            self.logger.exception("Échec du lancement du subprocess MasterBus.")
            self.system.errors.report(
                exc,
                code=ErrorCodes.KERNEL_BUS_BROKER_START_FAILED,
                component="masterkernel.masterbus",
                operation="start_broker",
                entry=self._masterbus_entry,
                state=EntryState.CRASHED.value,
            )
            self._schedule_masterbus_restart(self._masterbus_entry)

    def _record_masterbus_thread(self, status: dict) -> None:
        """Expose dans le registre le thread IPC interne au processus broker."""
        tid = status.get("tid")
        pid = status.get("pid")
        if not isinstance(tid, int) or not isinstance(pid, int) or self._masterbus_entry is None:
            return
        if self._masterbus_thread_entry is None:
            self._masterbus_thread_entry = self.system.registre.creer_composant_runtime(
                "masterbus.transport.ipc", "thread", source="masterbus",
                parent_id=self._masterbus_entry.id,
                meta={"managed_by": "MasterBusBroker", "thread_name": "ipc.listener"},
            )
        self._masterbus_thread_entry.pid = pid
        self._masterbus_thread_entry.tid = tid
        self._masterbus_thread_entry.set_desired(DesiredState.RUNNING)
        self._masterbus_thread_entry.set_state(EntryState.RUNNING)

    def _retire_masterbus_thread(self, *, failed: bool = False) -> None:
        """Termine la représentation du thread après la sortie confirmée du broker."""
        entry = self._masterbus_thread_entry
        if entry is None:
            return
        entry.set_desired(DesiredState.STOPPED)
        if failed:
            entry.set_state(EntryState.CRASHED)
        elif entry.state != EntryState.CRASHED.value:
            entry.set_state(EntryState.STOPPED)

    def _schedule_masterbus_restart(self, entry) -> None:
        """Planifie une relance bornée du broker après une sortie ou un échec."""
        now = time.monotonic()
        self._masterbus_restart_times = [
            started for started in self._masterbus_restart_times
            if now - started <= self._masterbus_restart_window
        ]
        self._masterbus_restart_times.append(now)
        restart_count = len(self._masterbus_restart_times)
        if restart_count > self._masterbus_restart_limit:
            error = RuntimeError("La limite de relances du broker MasterBus est atteinte.")
            self.system.errors.report(
                error,
                code=ErrorCodes.KERNEL_BUS_SUPERVISION_RESTART_LIMIT_REACHED,
                component="masterkernel.masterbus",
                operation="restart_limit",
                entry=entry,
                state=EntryState.ERROR.value,
                context={"restart_count": restart_count,
                         "restart_limit": self._masterbus_restart_limit,
                         "window_seconds": self._masterbus_restart_window},
            )
            self._masterbus_supervisor_exhausted = True
            self._masterbus_restart_deadline = None
            return
        if entry is not None:
            entry.restart_count = restart_count
            entry.set_state(EntryState.RESTARTING)
        delay = self._masterbus_restart_delays[min(restart_count - 1, len(self._masterbus_restart_delays) - 1)]
        self._masterbus_restart_deadline = now + delay
        self.logger.warning("Relance MasterBus %s/%s planifiée dans %.0f s.",
                            restart_count, self._masterbus_restart_limit, delay)

    def _supervise_masterbus(self) -> None:
        """Observe le broker, confirme sa disponibilité et traite ses arrêts inattendus."""
        if self._masterbus_supervisor_exhausted:
            return
        process = self._masterbus_process
        if process is None:
            if self._masterbus_restart_deadline is not None and time.monotonic() >= self._masterbus_restart_deadline:
                self._launch_masterbus()
            return

        return_code = process.poll()
        if return_code is not None:
            was_ready = self._masterbus_ready
            self._masterbus_process = None
            self._masterbus_ready = False
            self._masterbus_ready_deadline = None
            self._masterbus_startup_kill_requested = False
            self._masterbus_healthcheck_failures = 0
            self._masterbus_entry = self.system.process_manager.entry_registry.get(self._masterbus_process_key)
            self._retire_masterbus_thread(failed=not self.stopping)
            if not self.stopping:
                self.logger.warning(
                    "Le broker MasterBus s'est arrêté (code %s, prêt=%s).", return_code, was_ready,
                )
                self._schedule_masterbus_restart(self._masterbus_entry)
            return

        if self._masterbus_startup_kill_requested:
            return

        if not self._masterbus_ready:
            try:
                response = TransportIpc.request(
                    self.masterbus_endpoint,
                    {"topic": "bus.ping", "source": "kernel", "data": {}},
                    timeout=0.1,
                )
                if response.get("ok") and response.get("ready"):
                    self._masterbus_ready = True
                    self._masterbus_ready_deadline = None
                    self._masterbus_restart_deadline = None
                    self._masterbus_healthcheck_at = time.monotonic()
                    self._masterbus_healthcheck_failures = 0
                    self._masterbus_entry.set_state(EntryState.RUNNING)
                    self._record_masterbus_thread(response)
                    self.logger.info("MasterBus prêt (PID %s, TID IPC %s).", process.pid, response.get("tid"))
                    self._ensure_ihm_service()
                    self._ensure_module_controller()
                    self._ensure_master_service()
                    if (self.app_core_entrypoint is not None
                            and self._app_core_process is None
                            and self.master_service.is_running):
                        self._launch_app_core()
                    return
            except Exception:
                pass

            if (self._masterbus_ready_deadline is not None
                    and time.monotonic() >= self._masterbus_ready_deadline):
                error = TimeoutError("MasterBus n'a pas répondu au contrôle de disponibilité sous 5 secondes.")
                self.system.errors.report(
                    error,
                    code=ErrorCodes.KERNEL_BUS_BROKER_START_FAILED,
                    component="masterkernel.masterbus",
                    operation="readiness_check",
                    entry=self._masterbus_entry,
                    state=EntryState.CRASHED.value,
                )
                # Le Kernel ne patiente pas sur wait() : il demande l'arrêt et
                # traitera la sortie du processus au prochain passage de boucle.
                process.kill()
                self._masterbus_startup_kill_requested = True
            return

        # Un broker vivant mais bloqué ne serait pas détecté par poll().
        self._ensure_ihm_service()
        self._ensure_module_controller()
        self._ensure_master_service()
        now = time.monotonic()
        if now - self._masterbus_healthcheck_at >= 2.0:
            self._masterbus_healthcheck_at = now
            try:
                response = TransportIpc.request(
                    self.masterbus_endpoint,
                    {"topic": "bus.ping", "source": "kernel", "data": {}},
                    timeout=0.1,
                )
                if response.get("ok") and response.get("ready"):
                    self._masterbus_healthcheck_failures = 0
                    return
            except Exception:
                pass
            self._masterbus_healthcheck_failures += 1
            if self._masterbus_healthcheck_failures >= 3:
                error = TimeoutError("Le broker MasterBus ne répond plus à ses contrôles périodiques.")
                self.system.errors.report(
                    error,
                    code=ErrorCodes.KERNEL_BUS_BROKER_UNRESPONSIVE,
                    component="masterkernel.masterbus",
                    operation="healthcheck",
                    entry=self._masterbus_entry,
                    state=EntryState.CRASHED.value,
                    context={"failed_checks": self._masterbus_healthcheck_failures},
                )
                process.kill()
                self._masterbus_startup_kill_requested = True

    def _launch_app_core(self) -> None:
        """Lance le point d'entrée métier via le gestionnaire de sous-processus."""
        if self.app_core_entrypoint is None:
            return
        try:
            process, entry = self.system.process_manager.run_script(
                self._app_core_process_key,
                self.app_core_entrypoint,
                entry_name=self.app_core_name,
                cwd=self.paths.app_root,
                parent_entry_id=self.kernel_entry.id,
                restart_count=max(0, len(self._app_restart_times)),
                env={
                    "MASTERLIB_BUS_ENDPOINT_FILE": str(self.masterbus_endpoint),
                    "MASTERLIB_NODE_ID": str(self.system.uuid_noeud),
                    "MASTERLIB_COMPONENT_ID": f"{self.system.app_name}.app_core",
                    "MASTERLIB_BUS_CREDENTIAL": self.system.bus_authority.issue(
                        f"{self.system.app_name}.app_core", "app"
                    ),
                    "MASTERLIB_KERNEL_PID": str(os.getpid()),
                },
                kill_descendants=True,
                model_role="app_core",
            )
            self._app_core_process = process
            self._app_core_entry = entry
            self._app_core_started_at = time.monotonic()
            self._app_restart_deadline = None
            self.logger.info(
                "Application métier démarrée : %s (PID %s).",
                self.app_core_name, process.pid,
            )
        except Exception:
            self._app_core_entry = self.system.process_manager.entry_registry.get(
                self._app_core_process_key
            )
            self.logger.exception("Échec du lancement de l'application métier %s.", self.app_core_name)
            self._schedule_app_core_restart(self._app_core_entry)

    def _schedule_app_core_restart(self, entry) -> None:
        """Planifie une relance bornée avec délai progressif après un échec."""
        now = time.monotonic()
        self._app_restart_times = [
            started for started in self._app_restart_times
            if now - started <= self._app_restart_window
        ]
        self._app_restart_times.append(now)
        restart_count = len(self._app_restart_times)

        if restart_count > self._app_restart_limit:
            error = RuntimeError(
                f"La limite de {self._app_restart_limit} relances de l'application métier "
                f"en {self._app_restart_window:.0f} secondes est atteinte."
            )
            self.system.errors.report(
                error,
                code=ErrorCodes.KERNEL_SUPERVISION_RESTART_LIMIT_REACHED,
                component="masterkernel.app_core",
                operation="restart_limit",
                entry=entry,
                state=EntryState.ERROR.value,
                context={
                    "app_name": self.app_core_name,
                    "restart_count": restart_count,
                    "restart_limit": self._app_restart_limit,
                    "window_seconds": self._app_restart_window,
                },
            )
            self._app_supervisor_exhausted = True
            self._app_restart_deadline = None
            return

        if entry is not None:
            entry.restart_count = restart_count
            entry.set_state(EntryState.RESTARTING)
        delay = self._app_restart_delays[min(restart_count - 1, len(self._app_restart_delays) - 1)]
        self._app_restart_deadline = now + delay
        self.logger.warning(
            "Relance %s/%s de %s planifiée dans %.0f s.",
            restart_count, self._app_restart_limit, self.app_core_name, delay,
        )

    def _supervise_app_core(self) -> None:
        """Détecte la fin du processus métier et applique la politique de relance."""
        if (self.app_core_entrypoint is None or self._app_supervisor_exhausted
                or not self._masterbus_ready or self._masterbus_process is None
                or self._masterbus_process.poll() is not None):
            return

        process = self._app_core_process
        if process is None:
            if not self.master_service.is_running:
                return
            if self._app_restart_deadline is None or time.monotonic() >= self._app_restart_deadline:
                self._launch_app_core()
            return

        return_code = process.poll()
        if return_code is None:
            started_at = getattr(self, "_app_core_started_at", None)
            if started_at is not None and time.monotonic() - started_at >= self._app_restart_window:
                self._app_restart_times.clear()
            return

        # ManagerSubprocess observe la sortie et enregistre l'incident lors du
        # rafraîchissement runtime. Le Kernel applique uniquement la relance.
        entry = self.system.process_manager.entry_registry.get(self._app_core_process_key)

        self._app_core_process = None
        self._app_core_entry = entry
        self._schedule_app_core_restart(entry)

    def _observe_rich_monitors(self, stop_event: threading.Event) -> None:
        """Projette les clients Rich du broker dans le registre sans les piloter."""
        client = MasterBusClient(
            self.masterbus_endpoint, "masterkernel.observers", timeout=0.5,
            credential=self.system.bus_authority.issue("masterkernel.observers", "observer"),
        )
        entries = {}
        connected = False
        unavailable = False
        try:
            while not stop_event.is_set():
                try:
                    if not connected:
                        client.connect()
                        connected = True
                    monitors = client.rich_monitors()
                    observed = {
                        (item["pid"], item["created_at"]): item
                        for item in monitors
                    }
                    for key in entries.keys() - observed.keys():
                        self.system.registre.supprimer(entries.pop(key).id)
                    for key, monitor in observed.items():
                        entry = entries.get(key)
                        if entry is None:
                            entry = RegistreEntry(
                                "ihm.rich", type_objet="observer", pid=monitor["pid"],
                                meta={
                                    "component_id": monitor["component_id"],
                                    "process_created_at": monitor["created_at"],
                                    "managed_by": "masterboot",
                                },
                            )
                            entry.source = "masterbus"
                            entry.ppid = monitor["ppid"]
                            entry.restart_policy = "NEVER"
                            entry.set_state(EntryState.RUNNING)
                            entry.started_at = datetime.fromtimestamp(monitor["created_at"], timezone.utc)
                            self.system.registre.ajouter(entry)
                            entries[key] = entry
                        else:
                            if entry.ppid != monitor["ppid"]:
                                entry.ppid = monitor["ppid"]
                                entry.touch()
                            if entry.state != EntryState.RUNNING.value:
                                entry.set_state(EntryState.RUNNING)
                                entry.started_at = datetime.fromtimestamp(monitor["created_at"], timezone.utc)
                                entry.touch()
                    if not self._rich_observation_available:
                        self._rich_observation_available = True
                        self.kernel_entry.touch()
                    if unavailable:
                        self.logger.info("Observation des moniteurs Rich rétablie.")
                    unavailable = False
                except Exception as exc:
                    connected = False
                    if not unavailable:
                        self.logger.warning("Observation des moniteurs Rich indisponible : %s", exc)
                    unavailable = True
                    if self._rich_observation_available:
                        self._rich_observation_available = False
                        self.kernel_entry.touch()
                    for entry in entries.values():
                        entry.set_state(EntryState.UNKNOWN)
                stop_event.wait(1.0)
        finally:
            for entry in entries.values():
                self.system.registre.supprimer(entry.id)
            try:
                client.close()
            except Exception:
                self.logger.debug("Fermeture du client d'observation impossible.", exc_info=True)

    def run(self) -> int:
        self.running = True
        self.started_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        self.kernel_entry.set_state(EntryState.RUNNING)
        self.kernel_entry.meta.update({"running": True, "stopping": False})

        self.logger.info("Noyau actif : registre, KernelBus et transport IPC prêts.")
        self.system.thread_manager.run(
            "watch_config",
            self.system.config_manager.controle_maj_configuration,
            self,
            self._shutdown_event,
            owner_name="kernel",
            parent_entry_id=self.kernel_entry.id,
        )

        # Le bus démarre avant l'application métier afin que celle-ci puisse s'y inscrire.
        self._launch_masterbus()
        self.system.thread_manager.run(
            "kernel.observers", self._observe_rich_monitors, self._shutdown_event,
            owner_name="kernel", parent_entry_id=self.kernel_entry.id,
        )

        try:
            while not self._shutdown_event.wait(0.25):
                # Le Kernel rafraîchit l'état runtime; les interfaces ne font que lire.
                self.system.process_manager.refresh_status()
                self._supervise_masterbus()
                if self._masterbus_ready and self.ihm_service.is_running:
                    self.web_ihm.tick()
                self._supervise_app_core()
        except KeyboardInterrupt:
            self.stop(reason="keyboard_interrupt")
        finally:
            # L'événement de demande est déclenché au début de stop().
            # Le thread principal attend la fin réelle du nettoyage.
            if self._shutdown_event.is_set():
                self._shutdown_complete_event.wait()
            self.running = False
            if not self._shutdown_event.is_set():
                error = RuntimeError("La boucle principale du noyau s'est terminée sans arrêt demandé.")
                envelope = self.system.errors.report(
                    error,
                    code=ErrorCodes.KERNEL_MAIN_UNEXPECTED_EXIT,
                    component="masterkernel.kernel",
                    operation="run",
                    entry=self.kernel_entry,
                    state=EntryState.CRASHED.value,
                )
                error_id, error_code = envelope.error_id, envelope.code
            else:
                error_id = error_code = None
            if self._shutdown_event.is_set():
                # Le thread qui a demandé l'arrêt peut être encore dans sa
                # fonction de retour. L'attendre ici évite un snapshot prématuré.
                self.system.thread_manager.join_all(exclude_names={"kernel.main"})
            self.system.thread_manager.finish_current(
                "kernel.main",
                error=None if self._shutdown_event.is_set() else "boucle principale terminée sans arrêt demandé",
                error_code=error_code,
                error_id=error_id,
            )
            if self._shutdown_event.is_set():
                live_threads = self.system.thread_manager.alive_names(exclude_names={"kernel.main"})
                live_processes = self.system.process_manager.alive_names()
                self.kernel_entry.meta.update({"running": False, "stopping": False})
                if live_threads or live_processes or self._shutdown_error:
                    error = RuntimeError(
                        f"Arrêt incomplet : threads={live_threads}, processus={live_processes}, "
                        f"erreur={self._shutdown_error!r}"
                    )
                    self.system.errors.report(
                        error, code=ErrorCodes.KERNEL_SHUTDOWN_PROCESS_STOP_FAILED,
                        component="masterkernel.kernel", operation="finalize_shutdown",
                        entry=self.kernel_entry, state=EntryState.ERROR.value,
                    )
                else:
                    self.kernel_entry.set_state(EntryState.STOPPED)
                self._save_final_registry()
        return 1 if self.kernel_entry.state in (EntryState.ERROR.value, EntryState.CRASHED.value) else 0

    def stop(self, reason: str = "requested") -> None:
        with self._stop_lock:
            if self.stopping:
                return
            self.stopping = True
        try:
            self._stop_components(reason)
        except Exception as exc:
            self._shutdown_error = exc
            raise
        finally:
            # Réveille run() même si une étape du nettoyage lève une exception.
            self._shutdown_complete_event.set()

    def _stop_components(self, reason: str) -> None:
        self.logger.info("Arrêt demandé : %s", reason)
        self.running = False
        self._shutdown_event.set()
        self.web_ihm.stop()
        # Garder le routeur et le broker disponibles pour annoncer/consulter
        # les résultats des jobs annulés avant de fermer leurs consommateurs.
        self.module_controller.drain_jobs()
        self.logger.info("Arrêt Kernel : avant MasterService.stop().")
        self.master_service.stop()
        self.logger.info("Arrêt Kernel : après MasterService.stop().")
        self.logger.info("Arrêt Kernel : avant ServiceIhm.stop().")
        self.ihm_service.stop()
        self.logger.info("Arrêt Kernel : après ServiceIhm.stop().")
        self.logger.info("Arrêt Kernel : avant ModuleController.stop().")
        self.module_controller.stop()
        self.logger.info("Arrêt Kernel : après ModuleController.stop().")
        self.logger.info("Arrêt Kernel : avant request_stop_owner().")
        self.system.thread_manager.request_stop_owner("kernel")
        self.logger.info("Arrêt Kernel : après request_stop_owner().")
        self.system.en_cours_clavier = False
        self.kernel_entry.set_desired(DesiredState.STOPPED)
        self.kernel_entry.set_state(EntryState.STOPPING)
        self.kernel_entry.meta.update({"running": False, "stopping": True})

        self.logger.info("Arrêt Kernel : entrée dans process_manager.stop_all().")
        try:
            self.system.process_manager.stop_all()
            self.logger.info("Arrêt Kernel : process_manager.stop_all() terminé.")
        except Exception as exc:
            self.system.errors.report(
                exc, code=ErrorCodes.KERNEL_SHUTDOWN_PROCESS_STOP_FAILED,
                component="masterkernel.kernel", operation="stop_processes",
                entry=self.kernel_entry, state=EntryState.ERROR.value,
            )

        # Le gestionnaire arrête normalement MasterBus avec les autres enfants.
        # Ce filet de sécurité couvre une référence perdue par le gestionnaire.
        self._stop_masterbus_fallback()
        self.bus.stop()
        self.system.bus_authority.remove_local_access(self.masterbus_endpoint)
        self.transport_entry.set_desired(DesiredState.STOPPED)
        self.transport_entry.set_state(EntryState.STOPPED)
        self.ihm_entry.set_desired(DesiredState.STOPPED)
        self.ihm_entry.set_state(EntryState.STOPPED)
        try:
            self.system.thread_manager.join_all(exclude_names={"kernel.main"})
        except Exception as exc:
            self.system.errors.report(
                exc, code=ErrorCodes.KERNEL_SHUTDOWN_THREAD_JOIN_FAILED,
                component="masterkernel.kernel", operation="join_threads",
                entry=self.kernel_entry, state=EntryState.ERROR.value,
            )

        # kernel.main finalise le registre après le retour du thread d'arrêt.
        self.logger.info("Arrêt des composants terminé.")

    def _save_final_registry(self) -> None:
        """Sauvegarde après la fin logique de kernel.main, y compris les états d'échec."""
        try:
            self.system.registre.sauvegarder_json(str(self.paths.registry_file))
        except Exception as exc:
            self.system.errors.report(
                exc,
                code=ErrorCodes.KERNEL_SHUTDOWN_REGISTRY_SAVE_FAILED,
                component="masterkernel.kernel",
                operation="save_registry",
                entry=self.kernel_entry,
                state=EntryState.ERROR.value,
                context={"registry_path": str(self.paths.registry_file)},
            )
        else:
            self.logger.info("État final du noyau sauvegardé.")

    def _stop_masterbus_fallback(self) -> None:
        """Confirme l'arrêt du broker avant que le processus Kernel ne sorte."""
        process = self._masterbus_process
        if process is None:
            return
        if process.poll() is not None:
            self._retire_masterbus_thread(
                failed=bool(self._masterbus_entry and self._masterbus_entry.state == EntryState.CRASHED.value)
            )
            self._masterbus_process = None
            self._masterbus_ready = False
            return

        self.logger.warning(
            "MasterBus est encore actif après l'arrêt des subprocess gérés; "
            "arrêt de secours (PID %s).",
            process.pid,
        )
        try:
            process.terminate()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=2)

            if process.poll() is None:
                raise TimeoutError(
                    "Le broker MasterBus est toujours actif après l'arrêt de secours."
                )

            if self._masterbus_entry is not None:
                self._masterbus_entry.en_cours = False
                self._masterbus_entry.en_ligne = False
                self._masterbus_entry.set_desired(DesiredState.STOPPED)
                self._masterbus_entry.set_state(EntryState.STOPPED)
            self._retire_masterbus_thread()
            self._masterbus_process = None
            self._masterbus_ready = False
            self.logger.info("Broker MasterBus arrêté avant la fermeture du Kernel.")
        except Exception as exc:
            self.system.errors.report(
                exc,
                code=ErrorCodes.KERNEL_SHUTDOWN_PROCESS_STOP_FAILED,
                component="masterkernel.masterbus",
                operation="stop_broker_fallback",
                entry=self._masterbus_entry,
                state=EntryState.ERROR.value,
                context={"pid": process.pid},
            )
