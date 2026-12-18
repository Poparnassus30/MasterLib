"""Saturation réelle d'une boîte IPC et redémarrage réel de ServiceIhm."""

from pathlib import Path
import tempfile
import threading
import time
import unittest

from masterbus import MasterBusClient
from masterbus.broker import MasterBusBroker
from masterbus.security import BusAuthority
from masterservice.errors.codes import ErrorCodes
from masterservice.errors.exceptions import MasterLibError
from masterihm.service_ihm import ServiceIhm
from masterkernel.system.system import System
from masterkernel.system.system_registre import EntryState, RegistreEntry


class IhmPublishRetryTests(unittest.TestCase):
    def test_full_mailbox_retries_and_service_restart_changes_stream(self):
        with tempfile.TemporaryDirectory(prefix="master-retry-") as directory:
            root = Path(directory)
            (root / "config").mkdir()
            (root / "config/config.ini").write_text(
                f"[system]\napp_path = {root}\nvenv_path =\n[node]\n[metier]\n",
                encoding="utf-8",
            )
            system = System(base_path=str(root), app_name="sync-retry")
            endpoint = root / "bus.json"
            system.bus_authority = BusAuthority(system.uuid_noeud)
            broker = MasterBusBroker(str(endpoint), system.uuid_noeud,
                                    authority=system.bus_authority, mailbox_limit=1)
            thread = threading.Thread(target=broker.serve_forever, daemon=True)
            thread.start()
            service = ServiceIhm(
                system,
                kernel_status_provider=lambda: {
                    "state": system.registre.get_by_name("kernel")[0].state,
                    "pid": system.registre.get_by_name("kernel")[0].pid,
                },
                transport_provider=lambda: {"name": broker.transport.name},
                bus_endpoint=endpoint,
            )
            def client(name, profile):
                return MasterBusClient(endpoint, name, timeout=3,
                                       credential=system.bus_authority.issue(name, profile))
            sender = client("test.retry.sender", "ihm")
            reader = client("test.retry.reader", "rich")
            requester = client("test.retry.requester", "rich")
            inspector = client("test.retry.inspector", "diagnostic")

            def stop_service():
                service.stop()
                for worker in (service._thread, service._notify_thread, service._metrics_thread):
                    if worker:
                        worker.join(timeout=5)
                        self.assertFalse(worker.is_alive())

            def request_snapshot():
                deadline = time.monotonic() + 6
                while True:
                    try:
                        return requester.request(ServiceIhm.COMPONENT_ID, ServiceIhm.TOPIC, timeout=4)
                    except MasterLibError as exc:
                        if exc.code != ErrorCodes.KERNEL_BUS_MAILBOX_FULL or time.monotonic() >= deadline:
                            raise
                        time.sleep(0.1)

            try:
                deadline = time.monotonic() + 5
                while not endpoint.exists() and time.monotonic() < deadline:
                    time.sleep(0.02)
                self.assertTrue(endpoint.exists())
                service.start(system.thread_manager)
                sender.connect()
                requester.connect()
                inspector.connect()
                before = request_snapshot()
                self.assertTrue(before["ok"])
                reader.connect((ServiceIhm.TOPIC_CHANGED,))
                # La requête occupe vraiment l'unique place de la boîte du lecteur.
                sender.publish(ServiceIhm.TOPIC_CHANGED, {"test_hold": True})
                marker = RegistreEntry("test.retry.marker")
                marker.set_state(EntryState.RUNNING)
                system.registre.ajouter(marker)

                deadline = time.monotonic() + 10
                rejected = False
                while time.monotonic() < deadline and not rejected:
                    trace = inspector.read_trace(limit=500)
                    rejected = any(
                        e["recipient"] == "test.retry.reader"
                        and e["topic"] == ServiceIhm.TOPIC_CHANGED
                        and e["state"] == "rejected" for e in trace["events"]
                    )
                    if not rejected:
                        time.sleep(0.1)
                self.assertTrue(rejected, "La saturation réelle n'a pas été observée.")
                held = reader.receive(timeout=2)
                self.assertTrue(held.payload.get("test_hold"))
                reader.ignore(held)

                deadline = time.monotonic() + 10
                delivered = None
                while time.monotonic() < deadline:
                    message = reader.receive(timeout=1)
                    if message and message.topic == ServiceIhm.TOPIC_CHANGED:
                        if marker.id in message.payload["snapshot"]["registry"]["entries"]:
                            delivered = message
                            break
                self.assertIsNotNone(delivered, "La dernière révision n'a pas été rediffusée.")
                with reader.processing(delivered):
                    pass
                self.assertGreater(delivered.payload["revision"], before["revision"])
                reader.close()
                stop_service()
                service.start(system.thread_manager)
                after = request_snapshot()
                self.assertNotEqual(before["stream_id"], after["stream_id"])
                self.assertGreaterEqual(after["revision"], 1)
            finally:
                try:
                    if service.has_live_workers:
                        stop_service()
                finally:
                    try:
                        reader.close()
                        sender.close()
                        requester.close()
                        inspector.close()
                    finally:
                        broker.stop()
                        thread.join(timeout=8)
                        self.assertFalse(thread.is_alive())


if __name__ == "__main__":
    unittest.main()
