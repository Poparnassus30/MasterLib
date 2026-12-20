"""D02 : perte contrôlée d'un vrai worker, relance par le vrai MasterKernel."""

import http.client
import json
import logging
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from types import SimpleNamespace
from unittest.mock import Mock

import psutil

from masterihm.web.endpoint import read_endpoint
from masterkernel.system.system_registre import DesiredState, EntryState, ThreadEntry
from masterkernel.system.system_thread import ManagerThread
from masterservice.errors import MasterLibError
from masterservice.transport.ipc.transport_ipc import TransportIpc


# Seule injection : une exception ponctuelle à la sortie du wait() du worker
# métriques. Les véritables Kernel, ManagerThread, ServiceIhm, MasterBus et HTTP
# sont utilisés, sans mécanisme de panne ajouté au code de production.
FAULT_RUNTIME = """
from pathlib import Path
import sys
import threading
from masterkernel import runtime

original = runtime.Kernel
armed = Path("fail-metrics")
fired = Path("fault-fired")

class FaultEvent(threading.Event):
    def wait(self, timeout=None):
        stopped = super().wait(timeout)
        if (not stopped and threading.current_thread().name == "service.ihm.metrics"
                and armed.exists() and not fired.exists()):
            fired.write_text(str(threading.get_native_id()))
            raise RuntimeError("D02 test: controlled metrics worker failure")
        return stopped

class FaultKernel(original):
    def __init__(self, ctx):
        super().__init__(ctx)
        self.ihm_service._stop_event = FaultEvent()

runtime.Kernel = FaultKernel
raise SystemExit(runtime.main(["--project-root", ".", "--app-name", "d02test",
                               "--paths-mode", "local"]))
"""


class ThreadGenerationTests(unittest.TestCase):
    def test_dead_generation_is_retired_without_erasing_its_failure(self):
        for state in (EntryState.CRASHED, EntryState.ERROR):
            with self.subTest(state=state):
                manager = ManagerThread(SimpleNamespace(
                    registre=Mock(), logger=logging.getLogger(__name__), errors=Mock()))
                old = threading.Thread(target=lambda: None, name="worker")
                old.start()
                old.join(timeout=2)
                self.assertFalse(old.is_alive())
                entry = ThreadEntry("worker")
                entry.set_state(state, error="incident historique")
                manager.threads["worker"] = old
                manager.entries["worker"] = entry
                successor = manager.run("worker", lambda: None, parent_entry_id="parent")
                successor.join(timeout=2)
                self.assertFalse(successor.is_alive())
                self.assertIsNot(old, successor)
                self.assertIsNot(entry, manager.entries["worker"])
                self.assertEqual(entry.desired_state, DesiredState.STOPPED.value)
                self.assertEqual(entry.state, state.value)
                self.assertEqual(entry.last_error, "incident historique")

@unittest.skipUnless(sys.platform.startswith("linux"), "Runtime Linux requis")
class RealIhmWorkerRecoveryTests(unittest.TestCase):
    WORKERS = {"service.ihm.bus", "service.ihm.notify", "service.ihm.metrics"}

    def test_metrics_worker_failure_recovers_generation_and_web(self):
        with tempfile.TemporaryDirectory(prefix="master-d02-") as directory:
            base = Path(directory)
            project = base / "d02test"
            runtime = base / "runtime"
            runtime.mkdir(mode=0o700)
            (project / "config").mkdir(parents=True)
            (project / "config/config.ini").write_text(
                f"[system]\napp_path = {project}\nvenv_path =\n[node]\n[metier]\n"
            )
            env = dict(os.environ, XDG_RUNTIME_DIR=str(runtime),
                       MASTERSTRUCT_WORKSPACE="local",
                       PYTHONPATH=str(Path(__file__).resolve().parents[1] / "src"))
            sockets = runtime / "d02test" / "sockets"
            kernel_endpoint = sockets / "d02test.endpoint.json"
            web_endpoint = sockets / "d02test.bus.endpoint.json.web.json"
            log_path = base / "kernel-output.log"

            def kernel_get(topic, data=None):
                response = TransportIpc.request(
                    kernel_endpoint, {"topic": topic, "source": "d02test", "data": data or {}},
                    timeout=2,
                )
                self.assertTrue(response.get("ok"), topic)
                return response

            def web_get(endpoint):
                conn = http.client.HTTPConnection("127.0.0.1", endpoint["port"], timeout=3)
                try:
                    conn.request("GET", "/api/snapshot", headers={
                        "Authorization": "Bearer " + endpoint["token"],
                    })
                    response = conn.getresponse()
                    if response.status != 200:
                        return None
                    return json.loads(response.read())
                finally:
                    conn.close()

            def worker_entries(entries):
                # Inclure aussi un nom qualifié par le gestionnaire : un
                # doublon de nom ne doit pas échapper au contrôle.
                return {key: item for key, item in entries.items()
                        if item.get("type") == "thread"
                        and item.get("meta", {}).get("requested_name", item["nom"]) in self.WORKERS}

            def actual_workers(entries, kernel):
                tids = {t.id for t in kernel.threads()}
                return {key: item for key, item in worker_entries(entries).items()
                        if item["tid"] in tids
                        and item["state"] in {"STARTING", "RUNNING", "STOPPING"}}

            def one(entries, name):
                return next(item for item in entries.values() if item["nom"] == name)

            with log_path.open("w") as log:
                process = subprocess.Popen([sys.executable, "-c", FAULT_RUNTIME],
                                           cwd=project, env=env, stdout=log,
                                           stderr=subprocess.STDOUT)
                kernel = psutil.Process(process.pid)
                observed = {kernel.pid: kernel}
                try:
                    deadline = time.monotonic() + 20
                    before = None
                    while time.monotonic() < deadline and process.poll() is None:
                        try:
                            endpoint = read_endpoint(web_endpoint)
                            data = web_get(endpoint)
                            status = kernel_get("kernel.status")
                            entries = kernel_get("registry.snapshot")["entries"]
                            old = actual_workers(entries, kernel)
                            if (data and not data["availability"]["stale"]
                                    and status["service_ihm_ready"] and len(old) == 3
                                    and {e["nom"] for e in old.values()} == self.WORKERS
                                    and all(e["state"] == "RUNNING" for e in old.values())):
                                before = data
                                break
                        except (OSError, ValueError, MasterLibError):
                            pass
                        time.sleep(.05)
                    self.assertIsNotNone(before, "Génération initiale non disponible.")
                    old_ids = set(old)
                    old_by_name = {item["nom"]: item for item in old.values()}
                    old_service = one(entries, "service.ihm")
                    broker_pid = one(entries, "masterbus")["pid"]
                    observed.update((p.pid, p) for p in kernel.children(recursive=True))
                    (project / "fail-metrics").touch()
                    started = time.monotonic()
                    deadline = started + 20
                    max_registered_live = 0
                    degraded_seen = False
                    after = None
                    while time.monotonic() < deadline and process.poll() is None:
                        try:
                            status = kernel_get("kernel.status")
                            entries = kernel_get("registry.snapshot")["entries"]
                            live = actual_workers(entries, kernel)
                            tids = {t.id for t in kernel.threads()}
                            native_workers = {e["tid"] for e in worker_entries(entries).values()
                                              if e["tid"] in tids}
                            max_registered_live = max(max_registered_live, len(native_workers))
                            self.assertLessEqual(len(native_workers), 3, "Deux générations actives.")
                            degraded_seen |= not status["service_ihm_ready"]
                            data = web_get(endpoint)
                            if (data and data["stream_id"] != before["stream_id"]
                                    and not data["availability"]["stale"]
                                    and status["service_ihm_ready"] and len(live) == 3
                                    and set(live).isdisjoint(old_ids)
                                    and {e["nom"] for e in live.values()} == self.WORKERS
                                    and all(e["state"] == "RUNNING" for e in live.values())):
                                after = data
                                break
                        except (OSError, ValueError, MasterLibError):
                            pass
                        time.sleep(.05)
                    recovered_seconds = time.monotonic() - started
                    self.assertIsNotNone(after, "Pas de nouvelle génération web fraîche.")
                    self.assertEqual(len(worker_entries(entries)), 6, "Relances surnuméraires.")
                    self.assertTrue(degraded_seen, "La disponibilité réelle n'a pas été signalée.")
                    self.assertEqual(int((project / "fault-fired").read_text()),
                                     old_by_name["service.ihm.metrics"]["tid"])
                    self.assertEqual(read_endpoint(web_endpoint), endpoint)
                    self.assertEqual(one(entries, "masterbus")["pid"], broker_pid)
                    self.assertEqual(one(entries, "service.ihm")["id"], old_service["id"])
                    self.assertEqual(one(entries, "service.ihm")["state"], "RUNNING")
                    for key in old_ids:
                        old_entry = entries[key]
                        name = old_entry["nom"]
                        self.assertEqual(old_entry["state"], (
                            "CRASHED" if name.endswith(".metrics") else "STOPPED"
                        ), name)
                        self.assertEqual(old_entry["desired_state"], "STOPPED", name)
                    for item in live.values():
                        self.assertEqual(item["restart_count"],
                                         old_by_name[item["nom"]]["restart_count"] + 1)
                    self.assertEqual(after["metrics"]["state_stream_id"], after["stream_id"])
                    deadline = time.monotonic() + 5
                    while time.monotonic() < deadline:
                        next_data = web_get(endpoint)
                        if (next_data and not next_data["availability"]["stale"]
                                and next_data["stream_id"] == after["stream_id"]
                                and next_data["metrics"]["metrics_sequence"] >
                                after["metrics"]["metrics_sequence"]):
                            projected = next_data["snapshot"]["registry"]["entries"]
                            service = projected.get(old_service["id"], {})
                            if (service.get("state") == "RUNNING"
                                    and all(projected.get(key, {}).get("desired_state") == "STOPPED"
                                            for key in old_ids)
                                    and all(projected.get(key, {}).get("state") == "RUNNING"
                                            for key in live)):
                                break
                        time.sleep(.1)
                    else:
                        self.fail("Métriques non renouvelées après reprise.")
                    print(f"D02 : nouvelle génération après {recovered_seconds:.2f} s, "
                          f"{max_registered_live} workers actifs maximum, même broker et web", flush=True)
                    observed.update((p.pid, p) for p in kernel.children(recursive=True))
                    kernel_get("kernel.shutdown", {"reason": "d02test"})
                    self.assertEqual(process.wait(timeout=30), 0)
                    self.assertFalse(web_endpoint.exists())
                    self.assertFalse(kernel_endpoint.exists())
                    self.assertFalse([p.pid for p in observed.values() if p.is_running()
                                      and p.status() != psutil.STATUS_ZOMBIE])
                    # E0013 (D01) : un endpoint broker seul peut survivre à
                    # l'arrêt suivant la reprise. Ne pas le confondre avec
                    # un processus actif ; garder le constat explicite.
                    if (sockets / "d02test.bus.endpoint.json").exists():
                        kernel_log = project / "data/logs/masterkernel.log"
                        forced = any("Arrêt subprocess 'masterbus'" in line and "SIGKILL envoyé" in line
                                     for line in kernel_log.read_text().splitlines())
                        print(f"E0013 : endpoint broker résiduel, SIGKILL broker observé={forced}",
                              flush=True)
                finally:
                    if process.poll() is None:
                        try:
                            observed.update((p.pid, p) for p in kernel.children(recursive=True))
                            kernel_get("kernel.shutdown", {"reason": "d02-cleanup"})
                            process.wait(timeout=30)
                        except (OSError, MasterLibError, AssertionError, subprocess.TimeoutExpired):
                            process.kill()
                            process.wait(timeout=5)
                    for child in observed.values():
                        try:
                            if child.is_running() and child.status() != psutil.STATUS_ZOMBIE:
                                child.kill()
                        except psutil.NoSuchProcess:
                            pass


if __name__ == "__main__":
    unittest.main()
