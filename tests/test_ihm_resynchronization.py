"""Reprise des snapshots avec un vrai Kernel, un broker et des moniteurs locaux."""

import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import threading
import time
import unittest

import psutil

from masterbus import MasterBusClient
from masterihm.service_ihm import ServiceIhm
from masterihm.synchronization import SnapshotSync
from masterservice.errors.exceptions import MasterLibError


class IhmResynchronizationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="master-sync-")
        self.addCleanup(self.temp.cleanup)
        root = Path(self.temp.name)
        self.project = root / "syncapp"
        (self.project / "config").mkdir(parents=True)
        (self.project / "config/config.ini").write_text(
            f"[system]\napp_path = {self.project}\nvenv_path =\n[node]\n[metier]\n",
            encoding="utf-8",
        )
        runtime = root / "runtime"
        runtime.mkdir(mode=0o700)
        self.endpoint = runtime / "syncapp/sockets/syncapp.bus.endpoint.json"
        self.env = os.environ.copy()
        self.env.update(
            XDG_RUNTIME_DIR=str(runtime), MASTERSTRUCT_WORKSPACE="local",
            PYTHONPATH=str(Path(__file__).resolve().parents[1] / "src"),
            COLUMNS="220", LINES="60",
        )
        self.env.pop("MASTER_CONFIRM", None)
        self.command = [sys.executable, "-m", "masterboot.cli"]
        self.started = False
        self.monitors = []
        self.client = None
        self.addCleanup(self.cleanup_runtime)
        self.start_kernel()
        self.client = MasterBusClient(
            self.endpoint, f"masterboot.diagnostic.{os.getpid()}", timeout=3,
            credential_profile="diagnostic",
        )
        self.client.connect((ServiceIhm.TOPIC_CHANGED, ServiceIhm.TOPIC_METRICS))

    def boot(self, *args):
        result = subprocess.run(
            [*self.command, *args], cwd=self.project, env=self.env,
            capture_output=True, text=True, timeout=60, check=False,
        )
        self.assertEqual(result.returncode, 0, result.stdout + "\n" + result.stderr)

    def start_kernel(self):
        self.started = True
        self.boot("start")

    def cleanup_runtime(self):
        try:
            if self.client:
                self.client.close()
        finally:
            try:
                if self.started:
                    self.boot("stop")
            finally:
                for process in self.monitors:
                    if process.poll() is None:
                        process.terminate()
                        process.wait(timeout=8)

    def snapshot(self):
        return self.client.request(ServiceIhm.COMPONENT_ID, ServiceIhm.TOPIC, timeout=4)

    def monitor(self):
        process = subprocess.Popen(
            [*self.command, "monitor"], cwd=self.project, env=self.env,
            stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        self.monitors.append(process)
        threading.Thread(target=process.wait, daemon=True).start()
        return process

    def wait_event(self, predicate, timeout=15):
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            message = self.client.receive(timeout=min(1.0, max(0.01, deadline - time.monotonic())))
            if message and message.kind == "event" and predicate(message):
                return message
        self.fail("Événement MasterBus attendu non reçu dans le délai.")

    @staticmethod
    def monitor_in_snapshot(snapshot, pid):
        return any(
            entry.get("type") == "observer" and entry.get("pid") == pid
            and entry.get("state") == "RUNNING"
            for entry in snapshot["registry"]["entries"].values()
        )

    def test_lost_last_change_and_revision_gap(self):
        sync = SnapshotSync(ServiceIhm.SNAPSHOT_SCHEMA_VERSION)
        initial = self.snapshot()
        sync.install(initial)
        monitor = self.monitor()
        added = self.wait_event(
            lambda m: m.topic == ServiceIhm.TOPIC_CHANGED
            and self.monitor_in_snapshot(m.payload["snapshot"], monitor.pid)
        )
        # La notification réelle est volontairement omise par ce lecteur.
        metric = self.wait_event(
            lambda m: m.topic == ServiceIhm.TOPIC_METRICS
            and m.payload["state_revision"] >= added.payload["revision"]
        )
        self.assertEqual(sync.apply_metrics(metric.payload), "resync")
        fresh = self.snapshot()
        sync.install(fresh)
        self.assertTrue(self.monitor_in_snapshot(fresh["snapshot"], monitor.pid))
        self.assertEqual(sync.apply_change(added.payload), "ignored")
        self.assertLess(metric.payload["metrics_sequence"], fresh["metrics"]["metrics_sequence"])
        self.assertEqual(sync.apply_metrics(metric.payload), "ignored")

        monitor.send_signal(signal.SIGINT)
        monitor.wait(timeout=8)
        removed = self.wait_event(
            lambda m: m.topic == ServiceIhm.TOPIC_CHANGED
            and m.payload["revision"] > fresh["revision"]
            and not self.monitor_in_snapshot(m.payload["snapshot"], monitor.pid)
        )
        self.assertEqual(sync.apply_change(removed.payload), "applied")
        self.assertEqual(sync.apply_change(removed.payload), "ignored")

        # Un deuxième moniteur produit deux changements réels dont le premier est omis.
        before = self.snapshot()
        sync.install(before)
        second = self.monitor()
        added_again = self.wait_event(
            lambda m: m.topic == ServiceIhm.TOPIC_CHANGED
            and self.monitor_in_snapshot(m.payload["snapshot"], second.pid)
        )
        second.send_signal(signal.SIGINT)
        second.wait(timeout=8)
        removed_again = self.wait_event(
            lambda m: m.topic == ServiceIhm.TOPIC_CHANGED
            and m.payload["revision"] > added_again.payload["revision"]
            and not self.monitor_in_snapshot(m.payload["snapshot"], second.pid)
        )
        self.assertGreater(removed_again.payload["revision"], before["revision"] + 1)
        self.assertEqual(sync.apply_change(removed_again.payload), "resync")
        sync.install(self.snapshot())

    def test_broker_restart_reconnects_without_reusing_the_old_subscription(self):
        monitor = self.monitor()
        self.wait_event(
            lambda m: m.topic == ServiceIhm.TOPIC_CHANGED
            and self.monitor_in_snapshot(m.payload["snapshot"], monitor.pid)
        )
        first = self.snapshot()
        generation = self.client.connection_generation
        broker = next(
            e for e in first["snapshot"]["registry"]["entries"].values()
            if e.get("type") == "subprocess" and e.get("nom") == "masterbus"
        )
        self.assertGreater(broker["pid"], 0)
        self.assertEqual(psutil.Process(broker["pid"]).ppid(), first["snapshot"]["kernel"]["pid"])
        os.kill(broker["pid"], signal.SIGTERM)
        deadline = time.monotonic() + 35
        latest = None
        while time.monotonic() < deadline:
            try:
                self.client.receive(timeout=1)
                if self.client.connection_generation > generation:
                    response = self.snapshot()
                    entries = response["snapshot"]["registry"]["entries"].values()
                    if any(
                        e.get("type") == "subprocess" and e.get("nom") == "masterbus"
                        and e.get("pid") != broker["pid"] and e.get("state") == "RUNNING"
                        for e in entries
                    ):
                        latest = response
                        break
            except MasterLibError:
                time.sleep(0.1)
        self.assertIsNotNone(latest, "Le broker supervisé n'a pas repris.")
        self.assertGreater(self.client.connection_generation, generation)
        # Le vrai Rich doit lui aussi se réinscrire auprès du nouveau broker.
        deadline = time.monotonic() + 20
        while time.monotonic() < deadline:
            if any(m["pid"] == monitor.pid for m in self.client.rich_monitors()):
                break
            self.assertIsNone(monitor.poll(), "Le moniteur Rich s'est arrêté.")
            time.sleep(0.2)
        else:
            self.fail("Le moniteur Rich n'a pas repris son inscription.")
        self.wait_event(lambda m: m.topic == ServiceIhm.TOPIC_METRICS, timeout=15)

    def test_restart_reconnects_and_changes_stream(self):
        sync = SnapshotSync(ServiceIhm.SNAPSHOT_SCHEMA_VERSION)
        first = self.snapshot()
        sync.install(first)
        generation = self.client.connection_generation
        self.boot("stop")
        self.started = False
        self.start_kernel()
        deadline = time.monotonic() + 20
        while self.client.connection_generation == generation and time.monotonic() < deadline:
            try:
                self.client.receive(timeout=1)
            except MasterLibError:
                time.sleep(0.1)
        self.assertGreater(self.client.connection_generation, generation)
        metric = self.wait_event(lambda m: m.topic == ServiceIhm.TOPIC_METRICS)
        self.assertEqual(sync.apply_metrics(metric.payload), "resync")
        second = self.snapshot()
        self.assertNotEqual(first["stream_id"], second["stream_id"])
        self.assertEqual(sync.install(second)["stream_id"], second["stream_id"])


if __name__ == "__main__":
    unittest.main()
