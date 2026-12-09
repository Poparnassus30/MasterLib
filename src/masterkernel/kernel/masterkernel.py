#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MasterKernel : registre local, KernelBus et supervision minimale."""

from __future__ import annotations

import logging
import os
import threading
from datetime import datetime, timezone

from masterkernel.kernel.kernel_bus import KernelBus
from masterkernel.system.system_registre import DesiredState, EntryState, RegistreEntry
from masterservice.transport.ipc.transport_ipc import TransportIpc
from masterservice.service.ihm import ServiceIhm
from masterservice.errors.codes import ErrorCodes
from masterservice.errors.exceptions import MasterLibError


class Kernel:
    """Démarre les composants essentiels d'une instance MasterLib."""

    def __init__(self, ctx) -> None:
        self.ctx = ctx
        self.system = getattr(ctx, "system", None)
        self.paths = getattr(ctx, "paths", None)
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
        self.running = False
        self.stopping = False
        self.started_at: str | None = None
        self.status_update_config = "RAS"
        self._shutdown_event = threading.Event()
        self._stop_lock = threading.Lock()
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
            meta={"service": "ServiceIhm", "transport": "kernelbus"},
        )

        self.ihm_service = ServiceIhm(
            self.system,
            kernel_status_provider=lambda: self._handle_status({}),
            transport_provider=self._handle_transport_status,
            runtime_refresh=self.system.process_manager.refresh_status,
        )
        self.ihm_service.register(self.bus)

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
        self.ihm_entry.set_state(EntryState.RUNNING)
        self.logger.info("Transport IPC prêt : %s", self.paths.master_endpoint)

    def _handle_status(self, _message: dict) -> dict:
        return {
            "app": self.system.app_name,
            "pid": self.kernel_entry.pid,
            "state": self.kernel_entry.state,
            "running": self.running,
            "stopping": self.stopping,
            "started_at": self.started_at,
            "config_status": self.status_update_config,
        }

    def _handle_registry_snapshot(self, _message: dict) -> dict:
        self.system.process_manager.refresh_status()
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

        try:
            self._shutdown_event.wait()
        except KeyboardInterrupt:
            self.stop(reason="keyboard_interrupt")
        finally:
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
            self.system.thread_manager.finish_current(
                "kernel.main",
                error=None if self._shutdown_event.is_set() else "boucle principale terminée sans arrêt demandé",
                error_code=error_code,
                error_id=error_id,
            )
        return 0

    def stop(self, reason: str = "requested") -> None:
        with self._stop_lock:
            if self.stopping:
                return
            self.stopping = True

        self.logger.info("Arrêt demandé : %s", reason)
        self.running = False
        self._shutdown_event.set()
        self.system.thread_manager.request_stop_owner("kernel")
        self.system.en_cours_clavier = False
        self.kernel_entry.set_desired(DesiredState.STOPPED)
        self.kernel_entry.set_state(EntryState.STOPPING)
        self.kernel_entry.meta.update({"running": False, "stopping": True})

        try:
            self.system.process_manager.stop_all()
        except Exception as exc:
            self.system.errors.report(
                exc, code=ErrorCodes.KERNEL_SHUTDOWN_PROCESS_STOP_FAILED,
                component="masterkernel.kernel", operation="stop_processes",
                entry=self.kernel_entry, state=EntryState.ERROR.value,
            )

        self.bus.stop()
        self.transport_entry.set_desired(DesiredState.STOPPED)
        self.transport_entry.set_state(EntryState.STOPPED)
        self.ihm_entry.set_desired(DesiredState.STOPPED)
        self.ihm_entry.set_state(EntryState.STOPPED)
        try:
            self.system.thread_manager.join_all()
        except Exception as exc:
            self.system.errors.report(
                exc, code=ErrorCodes.KERNEL_SHUTDOWN_THREAD_JOIN_FAILED,
                component="masterkernel.kernel", operation="join_threads",
                entry=self.kernel_entry, state=EntryState.ERROR.value,
            )

        self.kernel_entry.set_state(EntryState.STOPPED)
        self.kernel_entry.meta.update({"running": False, "stopping": False})
        try:
            self.system.registre.sauvegarder_json(str(self.paths.registry_file))
        except Exception as exc:
            self.system.errors.report(
                exc, code=ErrorCodes.KERNEL_SHUTDOWN_REGISTRY_SAVE_FAILED,
                component="masterkernel.kernel", operation="save_registry",
                entry=self.kernel_entry, state=EntryState.ERROR.value,
                context={"registry_path": str(self.paths.registry_file)},
            )
        self.logger.info("Arrêt propre terminé.")
