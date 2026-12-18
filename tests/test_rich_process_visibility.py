"""Intégration locale avec un vrai Kernel, MasterBus et des moniteurs Rich."""
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import threading
import time
import unittest

from masterbus import MasterBusClient


class RichProcessVisibilityTests(unittest.TestCase):
    def test_monitors_are_visible_and_removed(self):
        with tempfile.TemporaryDirectory(prefix="master-rich-") as directory:
            root = Path(directory)
            project = root / "visibility"
            (project / "config").mkdir(parents=True)
            (project / "config/config.ini").write_text(
                f"[system]\napp_path = {project}\nvenv_path =\n[node]\n[metier]\n",
                encoding="utf-8",
            )
            runtime = root / "runtime"
            runtime.mkdir(mode=0o700)
            env = os.environ.copy()
            env.update(
                XDG_RUNTIME_DIR=str(runtime), MASTERSTRUCT_WORKSPACE="local",
                PYTHONPATH=str(Path(__file__).resolve().parents[1] / "src"),
                COLUMNS="220", LINES="60",
            )
            env.pop("MASTER_CONFIRM", None)
            command = [sys.executable, "-m", "masterboot.cli"]
            monitors = []
            client = None
            started = False

            def run(*args):
                result = subprocess.run(
                    [*command, *args], cwd=project, env=env, capture_output=True,
                    text=True, timeout=60, check=False,
                )
                self.assertEqual(result.returncode, 0, result.stdout + "\n" + result.stderr)
                return result.stdout

            def wait_for(expected):
                deadline = time.monotonic() + 20
                last = None
                while time.monotonic() < deadline:
                    reply = client.request("masterihm.service", "ihm.snapshot", timeout=4)
                    snapshot = reply["snapshot"]
                    last = snapshot["process_summary"]
                    actual = {
                        entry["pid"] for entry in snapshot["registry"]["entries"].values()
                        if entry.get("type") == "observer" and entry.get("state") == "RUNNING"
                    }
                    if actual == set(expected) and last["rich_monitor_count"] == len(expected):
                        return snapshot
                    time.sleep(0.2)
                self.fail(f"PID attendus {expected}, dernier résumé {last}")

            try:
                started = True
                run("start")
                endpoint = runtime / "visibility/sockets/visibility.bus.endpoint.json"
                client = MasterBusClient(endpoint, f"masterboot.diagnostic.{os.getpid()}",
                                         credential_profile="diagnostic", timeout=3)
                client.connect()
                wait_for([])
                for _ in range(3):
                    process = subprocess.Popen(
                        [*command, "monitor"], cwd=project, env=env,
                        stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL,
                    )
                    monitors.append(process)
                    # Récolte aussi les sorties brutales afin d'éviter les zombies.
                    threading.Thread(target=process.wait, daemon=True).start()
                snapshot = wait_for([process.pid for process in monitors])
                self.assertEqual(snapshot["schema_version"], 6)
                self.assertGreaterEqual(snapshot["process_summary"]["active_pid_count"], 5)
                self.assertIn("Moniteurs Rich", run("monitor", "--once"))
                monitors[0].send_signal(signal.SIGINT)
                monitors[0].wait(timeout=8)
                wait_for([process.pid for process in monitors[1:]])
                monitors[1].kill()
                monitors[1].wait(timeout=8)
                wait_for([monitors[2].pid])
            finally:
                try:
                    if client is not None:
                        client.close()
                finally:
                    try:
                        if started:
                            run("stop")
                    finally:
                        for process in monitors:
                            if process.poll() is None:
                                process.terminate()
                                process.wait(timeout=8)


if __name__ == "__main__":
    unittest.main()
