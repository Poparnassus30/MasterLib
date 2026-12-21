"""Supervision du serveur web indépendant du processus du noyau."""

from __future__ import annotations

from collections import deque
from pathlib import Path
import os
import threading
import time

from masterihm.web.endpoint import endpoint_path, read_endpoint


class WebIhmSupervisor:
    """Démarre le serveur après MasterBus et limite les relances en cas de panne."""

    PROCESS_NAME = "masterihm.web"

    def __init__(self, system, bus_endpoint: Path, parent_entry_id: str, data_dir: Path,
                 app_root: Path, app_name: str):
        self.system = system
        self.bus_endpoint = bus_endpoint
        self.parent_entry_id = parent_entry_id
        self.data_dir = data_dir
        self.app_root = app_root
        self.app_name = app_name
        self.process = None
        self.started_at = 0.0
        self.retry_at = 0.0
        self.failures = deque()
        self.restart_count = 0
        self.ready = False
        self._lock = threading.Lock()
        self._stopped = False

    def _retry(self, reason: str) -> None:
        now = time.monotonic()
        while self.failures and now - self.failures[0] >= 60:
            self.failures.popleft()
        self.failures.append(now)
        delay = 60.0 if len(self.failures) >= 3 else float(2 ** (len(self.failures) - 1))
        self.retry_at = now + delay
        self.system.logger.warning("IHM web indisponible (%s), nouvelle tentative dans %.0f s.", reason, delay)

    def tick(self) -> None:
        """Appelé par la boucle du noyau après disponibilité de MasterBus."""
        with self._lock:
            if not self._stopped:
                self._tick_locked()

    def _tick_locked(self) -> None:
        now = time.monotonic()
        if self.process is not None:
            if self.process.poll() is not None:
                self.process = None
                self.ready = False
                self._retry("processus terminé")
                return
            if self.ready:
                return
            try:
                self.ready = read_endpoint(endpoint_path(self.bus_endpoint))["pid"] == self.process.pid
            except (OSError, ValueError):
                self.ready = False
            if self.ready or now - self.started_at < 10:
                return
            self.system.process_manager.stop(self.PROCESS_NAME)
            # Une référence vivante reste surveillée et sera arrêtée à nouveau.
            if self.process.poll() is None:
                self.started_at = now
                return
            self.process = None
            self._retry("délai de démarrage dépassé")
            return
        if now < self.retry_at:
            return
        try:
            self.process, _entry = self.system.process_manager.run_script(
                self.PROCESS_NAME, Path(__file__).with_name("runtime.py"),
                entry_name=self.PROCESS_NAME, parent_entry_id=self.parent_entry_id,
                restart_count=self.restart_count,
                env={
                    "MASTERLIB_BUS_CREDENTIAL": self.system.bus_authority.issue(
                        f"{self.system.app_name}.{self.PROCESS_NAME}", "web"
                    ),
                    "MASTERLIB_WEB_UML_CREDENTIAL": self.system.bus_authority.issue(
                        f"{self.system.app_name}.{self.PROCESS_NAME}.uml", "web_uml"
                    ),
                    "MASTERLIB_WEB_TRACE_CONTROL_CREDENTIAL": self.system.bus_authority.issue(
                        f"{self.system.app_name}.{self.PROCESS_NAME}.trace.control", "web_trace_control"
                    ),
                    "MASTERLIB_WEB_TRACE_CREDENTIAL": self.system.bus_authority.issue(
                        f"{self.system.app_name}.{self.PROCESS_NAME}.trace", "web_trace"
                    ),
                    "MASTERLIB_WEB_PARENT_PID": str(os.getpid()),
                    "MASTERLIB_WEB_DATA_DIR": str(self.data_dir),
                    "MASTERLIB_WEB_APP_ROOT": str(self.app_root),
                    "MASTERLIB_WEB_APP_NAME": str(self.app_name),
                },
                expected_exit_codes=(0,),
            )
            self.restart_count += 1
            self.started_at = now
        except Exception as exc:
            self._retry(type(exc).__name__)

    def stop(self) -> None:
        with self._lock:
            self._stopped = True
            if self.process is not None:
                self.system.process_manager.stop(self.PROCESS_NAME)
                self.process = None
            self.ready = False
