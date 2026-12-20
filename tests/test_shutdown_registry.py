"""D01 : état final du noyau et de ses processus supervisés."""

import http.client
import json
import logging
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
from urllib.parse import urlsplit

import psutil
import threading
import unittest
from types import SimpleNamespace
from unittest.mock import Mock

from masterkernel.kernel.masterkernel import Kernel
from masterkernel.system.system_registre import DesiredState, EntryState, ServiceEntry, SubprocessEntry, ThreadEntry
from masterkernel.system.system_subprocess import ManagerSubprocess
from masterkernel.system.system_thread import ManagerThread
from mastermodule.controller import ModuleController
from masterservice.masterservice import MasterService


class ShutdownRegistryTests(unittest.TestCase):
    def test_finish_current_sets_desired_and_actual_state(self):
        manager = ManagerThread(SimpleNamespace(registre=Mock()))
        entry = ThreadEntry("kernel.main")
        entry.set_state(EntryState.STOPPING)
        manager.entries["kernel.main"] = entry
        manager.threads["kernel.main"] = threading.current_thread()
        manager.finish_current("kernel.main")
        self.assertEqual(entry.state, EntryState.STOPPED.value)
        self.assertEqual(entry.desired_state, DesiredState.STOPPED.value)

    def test_confirmed_broker_exit_retires_remote_thread(self):
        kernel = Kernel.__new__(Kernel)
        kernel._masterbus_process = Mock()
        kernel._masterbus_process.poll.return_value = 0
        kernel._masterbus_entry = SubprocessEntry("masterbus")
        kernel._masterbus_thread_entry = ThreadEntry("masterbus.transport.ipc")
        kernel._masterbus_thread_entry.set_state(EntryState.RUNNING)
        kernel._masterbus_ready = True
        kernel._stop_masterbus_fallback()
        self.assertIsNone(kernel._masterbus_process)
        self.assertFalse(kernel._masterbus_ready)
        self.assertEqual(kernel._masterbus_thread_entry.state, EntryState.STOPPED.value)
        self.assertEqual(kernel._masterbus_thread_entry.desired_state, DesiredState.STOPPED.value)

    def test_unexpected_broker_exit_remains_crashed(self):
        kernel = Kernel.__new__(Kernel)
        kernel._masterbus_thread_entry = ThreadEntry("masterbus.transport.ipc")
        kernel._retire_masterbus_thread(failed=True)
        kernel._retire_masterbus_thread()
        self.assertEqual(kernel._masterbus_thread_entry.state, EntryState.CRASHED.value)
        self.assertEqual(kernel._masterbus_thread_entry.desired_state, DesiredState.STOPPED.value)

    def test_failed_stop_keeps_live_process_observable(self):
        system = SimpleNamespace(logger=logging.getLogger(__name__), errors=Mock())
        manager = ManagerSubprocess(system)
        process = Mock(pid=123)
        process.poll.return_value = None
        process.terminate.side_effect = PermissionError("test")
        entry = SubprocessEntry("worker", pid=123)
        entry.en_cours = entry.en_ligne = True
        manager.process_registry["worker"] = process
        manager.entry_registry["worker"] = entry
        manager.stop("worker")
        self.assertEqual(manager.alive_names(), ["worker"])
        self.assertIs(manager.process_registry["worker"], process)
        self.assertTrue(entry.en_cours)
        system.errors.report.assert_called_once()

    def test_already_failed_process_is_not_rewritten_as_stopped(self):
        system = SimpleNamespace(logger=logging.getLogger(__name__), errors=Mock())
        manager = ManagerSubprocess(system)
        process = Mock(pid=123)
        process.poll.return_value = 9
        entry = SubprocessEntry("worker", pid=123)
        entry.set_state(EntryState.CRASHED, error="échec")
        manager.process_registry["worker"] = process
        manager.entry_registry["worker"] = entry
        manager.stop("worker")
        self.assertEqual(entry.state, EntryState.CRASHED.value)
        self.assertEqual(entry.last_error, "échec")


class ServiceShutdownOrderingTests(unittest.TestCase):
    def make_service(self, cls, *, running=True):
        service = cls.__new__(cls)
        service.entry = ServiceEntry(cls.__name__)
        service.entry.set_state(EntryState.RUNNING)
        service._stop_event = threading.Event()
        service._cancel_event = threading.Event()
        service._ready_lock = threading.Lock()
        service._ready_events = {}
        service._state_lock = threading.Lock()
        service._thread = Mock()
        service._thread.is_alive.return_value = running
        service.client = Mock()
        service.forwarder = Mock()
        service._job_clients = {}
        service._job_clients_lock = threading.Lock()
        return service

    def test_worker_finishes_during_wake(self):
        for cls in (ModuleController, MasterService):
            with self.subTest(service=cls.__name__):
                service = self.make_service(cls)
                # Reproduit l'entrelacement réel : le consommateur finit
                # pendant l'appel IPC wake(), avant le retour de stop().
                service.client.wake.side_effect = service._serve
                service.stop()
                self.assertEqual(service.entry.state, EntryState.STOPPED.value)
                self.assertEqual(service.entry.desired_state, DesiredState.STOPPED.value)
                service.stop()
                self.assertEqual(service.entry.state, EntryState.STOPPED.value)

    def test_never_started_and_already_failed_services(self):
        for cls in (ModuleController, MasterService):
            for state in (EntryState.STARTING, EntryState.CRASHED, EntryState.ERROR):
                with self.subTest(service=cls.__name__, state=state):
                    service = self.make_service(cls, running=False)
                    service.entry.set_state(state, error="incident" if state != EntryState.STARTING else None)
                    service.client = None
                    service.stop()
                    self.assertEqual(service.entry.desired_state, DesiredState.STOPPED.value)
                    self.assertEqual(service.entry.state, (
                        EntryState.STOPPED.value if state == EntryState.STARTING else state.value
                    ))
                    if state != EntryState.STARTING:
                        self.assertEqual(service.entry.last_error, "incident")


@unittest.skipUnless(os.name == "posix", "Runtime Linux requis")
class RealShutdownTests(unittest.TestCase):
    def test_active_job_and_stubborn_app_tree(self):
        """Noyau/bus/web et job réels, application de test réfractaire à SIGTERM."""
        with tempfile.TemporaryDirectory(prefix="master-d01-") as directory:
            base = Path(directory)
            project = base / "d01test"
            runtime = base / "runtime"
            runtime.mkdir(mode=0o700)
            (project / "config").mkdir(parents=True)
            (project / "config/config.ini").write_text(
                f"[system]\napp_path = {project}\nvenv_path =\n[node]\n[metier]\n"
            )
            (project / "src").mkdir()
            # L'application attend et récolte son enfant : isoler le cas SIGKILL
            # sans créer un zombie artificiel par la fixture.
            (project / "src/app.py").write_text(
                "import os, signal, subprocess, sys, time\n"
                "from pathlib import Path\n"
                "signal.signal(signal.SIGTERM, signal.SIG_IGN)\n"
                "child = subprocess.Popen([sys.executable, '-c', "
                "'import os, signal, time; from pathlib import Path; "
                "signal.signal(signal.SIGTERM, signal.SIG_IGN); "
                "Path(\"child.ready\").write_text(str(os.getpid())); time.sleep(120)'])\n"
                "child.wait()\n"
                "time.sleep(120)\n"
            )
            env = dict(os.environ, XDG_RUNTIME_DIR=str(runtime),
                       MASTERSTRUCT_WORKSPACE="local",
                       PYTHONPATH=str(Path(__file__).resolve().parents[1] / "src"))
            command = [sys.executable, "-m", "masterboot.cli"]

            def cli(*args):
                result = subprocess.run(command + list(args), cwd=project, env=env,
                                        capture_output=True, text=True, timeout=70)
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                return result.stdout

            def active(process):
                try:
                    return process.is_running() and process.status() != psutil.STATUS_ZOMBIE
                except psutil.NoSuchProcess:
                    return False

            def snapshot(url):
                conn = http.client.HTTPConnection(url.hostname, url.port, timeout=5)
                try:
                    conn.request("GET", "/api/snapshot", headers={
                        "Authorization": "Bearer " + url.fragment,
                    })
                    response = conn.getresponse()
                    self.assertEqual(response.status, 200)
                    return json.loads(response.read())["snapshot"]["registry"]["entries"]
                finally:
                    conn.close()

            kernel = None
            client = queued = None
            observed = {}
            try:
                cli("start")
                kernel = psutil.Process(int(
                    (project / "data/runtime/masterkernel.pid").read_text().strip()))
                observed[kernel.pid] = kernel
                deadline = time.monotonic() + 15
                while time.monotonic() < deadline:
                    link = subprocess.run(command + ["web"], cwd=project, env=env,
                                          capture_output=True, text=True, timeout=10)
                    if link.returncode == 0:
                        url = urlsplit(link.stdout.strip())
                        break
                    time.sleep(.1)
                else:
                    self.fail("IHM web indisponible.")
                # Un vrai résultat parvenu avant l'arrêt reste COMPLETED,
                # avec ses artefacts physiques et sa copie utilisateur.
                completed_stdout = cli("benchmark", "--pid", str(kernel.pid),
                                       "--phase", "D18-completed", "--duration", "0.5",
                                       "--interval", "0.25")
                completed = json.loads(completed_stdout[completed_stdout.index("{"):])
                self.assertEqual(completed["state"], "COMPLETED")
                report_dir = Path(completed["output_directory"])
                copied_dir = Path(completed["workspace_copy_directory"])
                report_files = {p.name: p.read_bytes() for p in report_dir.glob("*.json")}
                copied_files = {p.name: p.read_bytes() for p in copied_dir.glob("*.json")}
                self.assertTrue(report_files)
                self.assertTrue(copied_files)
                client = subprocess.Popen(
                    command + ["benchmark", "--pid", str(kernel.pid),
                               "--phase", "D01-active", "--duration", "90", "--interval", ".5"],
                    cwd=project, env=env, stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT, text=True,
                )
                deadline = time.monotonic() + 20
                while time.monotonic() < deadline:
                    entries = snapshot(url)
                    jobs = [e for e in entries.values()
                            if e.get("type") == "job" and e.get("module_id") == "benchmark"
                            and e.get("status") == "running"]
                    children = kernel.children(recursive=True)
                    observed.update((p.pid, p) for p in children)
                    ready = project / "child.ready"
                    # Valider la vraie filiation avant de demander l'arrêt.
                    if jobs and ready.is_file():
                        try:
                            child_pid = int(ready.read_text())
                        except ValueError:
                            time.sleep(.1)
                            continue
                        child = next((p for p in children if p.pid == child_pid), None)
                        worker = next((p for p in children
                                       if active(p) and any(
                                           arg.endswith("mastermodule/runtime.py")
                                           for arg in p.cmdline())), None)
                        if child is not None and active(child) and worker is not None:
                            app = child.parent()
                            if app is not None and app.ppid() == kernel.pid:
                                break
                    time.sleep(.1)
                else:
                    self.fail("Le job, le worker et l'enfant réfractaire ne sont pas actifs.")
                job_id = jobs[0]["job_id"]
                queued = subprocess.Popen(
                    command + ["benchmark", "--pid", str(kernel.pid),
                               "--phase", "D18-queued", "--duration", "90", "--interval", ".5"],
                    cwd=project, env=env, stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT, text=True,
                )
                deadline = time.monotonic() + 10
                while time.monotonic() < deadline:
                    entries = snapshot(url)
                    waiting = [e for e in entries.values() if e.get("type") == "job"
                               and e.get("module_id") == "benchmark"
                               and e.get("status") == "accepted"]
                    if waiting:
                        break
                    time.sleep(.1)
                else:
                    self.fail("Le second job n'est pas admis en attente.")
                queued_id = waiting[0]["job_id"]
                started = time.monotonic()
                cli("stop")
                duration = time.monotonic() - started
                self.assertLess(duration, 30, "Le CLI a atteint son délai d'arrêt de secours.")
                for requester, expected_id in ((client, job_id), (queued, queued_id)):
                    stdout, _ = requester.communicate(timeout=10)
                    self.assertEqual(requester.returncode, 1, stdout)
                    self.assertIn("{", stdout, stdout)
                    result = json.loads(stdout[stdout.index("{"):])
                    self.assertEqual(result["job_id"], expected_id)
                    self.assertEqual(result["state"], "CANCELLED")
                    self.assertEqual(result["error"]["type"], "Cancelled")
                    self.assertNotIn("result", result)
                deadline = time.monotonic() + 5
                while any(active(p) for p in observed.values()) and time.monotonic() < deadline:
                    time.sleep(.05)
                self.assertFalse([p.pid for p in observed.values() if active(p)])
                self.assertIn("STOPPED", cli("status"))
                self.assertFalse((project / "data/runtime/masterkernel.pid").exists())
                self.assertFalse(list(runtime.rglob("*.endpoint.json*")))
                # L'enfant de la fixture doit avoir été récolté par son parent.
                self.assertFalse(child.is_running())
                final = json.loads((project / "data/registry/registry.json").read_text())
                scoped = {"kernel", "service", "transport", "subprocess", "thread", "module", "job"}
                for entry in final.values():
                    if entry["type"] in scoped:
                        self.assertEqual(entry["state"], "STOPPED", entry["nom"])
                        self.assertEqual(entry["desired_state"], "STOPPED", entry["nom"])
                self.assertEqual(len([e for e in final.values() if e["type"] == "kernel"]), 1)
                final_job = next(e for e in final.values() if e.get("meta", {}).get("job_id") == job_id
                                 and e["type"] == "job")
                self.assertEqual(final_job["status"], "cancelled")
                jobs_by_id = {e["meta"]["job_id"]: e for e in final.values() if e["type"] == "job"}
                self.assertEqual(jobs_by_id[queued_id]["status"], "cancelled")
                self.assertNotIn("output_directory", jobs_by_id[queued_id]["meta"])
                self.assertFalse(any(e.get("meta", {}).get("job_id") == queued_id
                                     and e["type"] == "subprocess" for e in final.values()))
                self.assertEqual(jobs_by_id[completed["job_id"]]["status"], "completed")
                self.assertEqual(jobs_by_id[completed["job_id"]]["result"], completed["result"])
                self.assertEqual({p.name: p.read_bytes() for p in report_dir.glob("*.json")}, report_files)
                self.assertEqual({p.name: p.read_bytes() for p in copied_dir.glob("*.json")}, copied_files)
                app_entry = next(e for e in final.values()
                                 if e["type"] == "subprocess" and e["pid"] == app.pid)
                self.assertFalse(app_entry["en_cours"])
                log = (project / "data/logs/masterkernel.log").read_text()
                self.assertIn("délai SIGTERM dépassé; SIGKILL envoyé", log)
                self.assertIn("État final du noyau sauvegardé", log)
                self.assertNotIn("délai dépassé, arrêt des subprocess puis du noyau",
                                 (project / "data/logs/masterboot.log").read_text())
                print(f"D01 : {len(observed)} processus observés, arrêt {duration:.2f} s, "
                      f"job {final_job['status']}, aucun processus actif restant", flush=True)
                print("D18 : 2 clients CANCELLED (actif + attente), 1 COMPLETED et artefacts conservés",
                      flush=True)
            finally:
                # Ne jamais signaler un PID seul : psutil mémorise l'identité.
                for requester in (client, queued):
                    if requester is not None and requester.poll() is None:
                        requester.terminate()
                        requester.communicate(timeout=5)
                if kernel is not None and active(kernel):
                    for process in kernel.children(recursive=True):
                        observed[process.pid] = process
                    subprocess.run(command + ["stop"], cwd=project, env=env,
                                   capture_output=True, timeout=70)
                for process in reversed(tuple(observed.values())):
                    if active(process):
                        try:
                            process.kill()
                        except psutil.NoSuchProcess:
                            pass


if __name__ == "__main__":
    unittest.main()
