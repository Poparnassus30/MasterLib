"""Passive Linux process sampling, independent of the MasterLib runtime."""
from __future__ import annotations

import os
import time

import psutil


class ProcessCollector:
    """Track selected roots and observed descendants by PID and creation time."""

    def __init__(self, pids: list[int]):
        self.roots = {}
        self._known = {}
        self._previous = {}
        self._observer = psutil.Process()
        self._observer_previous = None
        for pid in dict.fromkeys(pids):
            if pid <= 0 or pid == os.getpid():
                raise ValueError("Indiquer un PID cible positif distinct du collecteur.")
            process = psutil.Process(pid)
            if not process.is_running() or process.status() == psutil.STATUS_ZOMBIE:
                raise ValueError(f"PID cible inactif : {pid}")
            key = (pid, process.create_time())
            self.roots[key] = process
            self._known[key] = process
        if not self.roots:
            raise ValueError("Au moins un PID cible est requis.")
        psutil.cpu_percent(interval=None)

    @staticmethod
    def _cpu_seconds(process):
        times = process.cpu_times()
        return times.user + times.system

    @staticmethod
    def _percent(current, previous, now):
        if previous is None or now <= previous[0] or current < previous[1]:
            return None
        return 100 * (current - previous[1]) / (now - previous[0])

    def sample(self) -> dict:
        """RSS sum is not unique memory. First CPU sample is unknown."""
        # Keep already observed descendants even when they become reparented.
        errors = 0
        visited = set()
        # Discover from roots first; do not recursively rescan every descendant.
        for key, process in list(self.roots.items()) + list(self._known.items()):
            if key in visited:
                continue
            visited.add(key)
            try:
                if process.is_running():
                    for child in process.children(recursive=True):
                        if child.pid != os.getpid():
                            child_key = (child.pid, child.create_time())
                            self._known[child_key] = child
                            visited.add(child_key)
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                errors += 1
        processes = []
        next_previous = {}
        next_known = {}
        for key, process in sorted(self._known.items()):
            try:
                if not process.is_running() or process.status() == psutil.STATUS_ZOMBIE:
                    continue
                with process.oneshot():
                    cpu = self._cpu_seconds(process)
                    rss = process.memory_info().rss
                    threads = process.num_threads()
                if not process.is_running():
                    continue
                now = time.monotonic()
                processes.append({
                    "pid": key[0], "created_at_epoch": key[1],
                    "cpu_percent_one_core": self._percent(cpu, self._previous.get(key), now),
                    "rss_bytes": rss, "threads": threads,
                })
                next_previous[key] = (now, cpu)
                next_known[key] = process
            except psutil.AccessDenied:
                errors += 1
                next_known[key] = process
            except psutil.NoSuchProcess:
                errors += 1
        self._known = next_known
        self._previous = next_previous
        now = time.monotonic()
        cpu = self._cpu_seconds(self._observer)
        observer_cpu = self._percent(cpu, self._observer_previous, now)
        self._observer_previous = (now, cpu)
        memory = psutil.virtual_memory()
        return {
            "host": {"cpu_percent": psutil.cpu_percent(interval=None),
                     "memory_total_bytes": memory.total,
                     "memory_available_bytes": memory.available},
            "observer": {"cpu_percent_one_core": observer_cpu,
                         "rss_bytes": self._observer.memory_info().rss},
            "roots_present": sum(key in next_previous for key in self.roots),
            "roots_expected": len(self.roots),
            "processes": processes,
            "read_errors": errors,
        }
