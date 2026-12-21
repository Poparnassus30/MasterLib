"""Essais IPC réels de la trace MasterBus avec les droits locaux."""
import json
from pathlib import Path
import tempfile
import threading
import time
import unittest

from masterbus import MasterBusClient
from masterbus.broker import MasterBusBroker
from masterbus.security import BusAuthority
from masterservice.errors.exceptions import MasterLibError


class TraceIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="masterbus-trace-")
        self.addCleanup(self.temp.cleanup)
        self.endpoint = Path(self.temp.name) / "bus.json"
        self.authority = BusAuthority("test-node")
        self.broker = MasterBusBroker(str(self.endpoint), "test-node", authority=self.authority,
                                      mailbox_limit=1, trace_capacity=64)
        self.thread = threading.Thread(target=self.broker.serve_forever, daemon=True)
        self.thread.start()
        self.addCleanup(self.stop_broker)
        deadline = time.monotonic() + 5
        while not self.endpoint.exists() and time.monotonic() < deadline:
            time.sleep(0.02)
        self.assertTrue(self.endpoint.exists())
        self.clients = []
        self.addCleanup(self.close_clients)

    def stop_broker(self):
        self.broker.stop()
        self.thread.join(timeout=8)
        self.assertFalse(self.thread.is_alive())

    def close_clients(self):
        for client in reversed(self.clients):
            client.close()

    def client(self, name, profile, topics=()):
        client = MasterBusClient(self.endpoint, name, timeout=3,
                                 credential=self.authority.issue(name, profile))
        client.connect(topics)
        self.clients.append(client)
        return client

    def test_request_forward_reply_and_explicit_processing(self):
        origin = self.client("origin", "cli")
        middle = self.client("masterkernel.service.manager.bus", "service")
        forwarder = self.client("forwarder", "forwarder")
        target = self.client("masterkernel.modules", "controller")
        inspector = self.client("inspector", "diagnostic")
        errors = []

        def serve_target():
            try:
                message = target.receive(timeout=4)
                self.assertIsNotNone(message)
                with target.processing(message):
                    target.reply(message, {"ok": True, "secret": "never-record-this"})
            except BaseException as exc:
                errors.append(exc)

        def serve_middle():
            try:
                message = middle.receive(timeout=4)
                self.assertIsNotNone(message)
                with middle.processing(message):
                    result = forwarder.request("masterkernel.modules", "module.job.submit",
                                               message.payload, parent=message)
                    middle.reply(message, result)
            except BaseException as exc:
                errors.append(exc)

        workers = [threading.Thread(target=serve_target), threading.Thread(target=serve_middle)]
        for worker in workers:
            worker.start()
        try:
            self.assertTrue(origin.request("masterkernel.service.manager.bus",
                                           "masterservice.module.job.submit",
                                           {"secret": "never-record-this"})["ok"])
        finally:
            for worker in workers:
                worker.join(timeout=6)
        self.assertFalse(errors, errors)
        self.assertFalse(any(worker.is_alive() for worker in workers))
        page = inspector.read_trace(limit=500)
        events = page["events"]
        self.assertNotIn("never-record-this", json.dumps(events))
        incoming = [e for e in events if e["recipient"] == middle.component_id and e["kind"] == "request"]
        forwarded = [e for e in events if e["recipient"] == target.component_id and e["kind"] == "request"]
        self.assertEqual([e["state"] for e in incoming], ["queued", "dequeued", "processing", "handled"])
        self.assertEqual([e["state"] for e in forwarded], ["queued", "dequeued", "processing", "handled"])
        self.assertEqual(incoming[0]["trace_id"], forwarded[0]["trace_id"])
        self.assertEqual(forwarded[0]["causation_id"], incoming[0]["message_id"])
        self.assertEqual(len([e for e in events if e["kind"] == "response" and e["state"] == "queued"]), 2)
        self.assertEqual(inspector.read_trace(after=page["next_cursor"],
                                             session_id=page["session_id"])["events"], [])

    def test_full_queue_failure_and_discard(self):
        sender = self.client("sender", "cli")
        receiver = self.client("masterkernel.service.manager.bus", "service")
        inspector = self.client("inspector", "diagnostic")
        first = sender.send(receiver.component_id, "masterservice.module.job.submit")
        with self.assertRaises(MasterLibError):
            sender.send(receiver.component_id, "masterservice.module.job.submit")
        receiver.close()
        events = inspector.read_trace(limit=500)["events"]
        self.assertEqual([e["state"] for e in events if e["message_id"] == first], ["queued", "discarded"])
        self.assertEqual([e["state"] for e in events].count("rejected"), 1)
        self.clients.remove(receiver)

    def test_failure_ignored_and_event_fanout(self):
        sender = self.client("sender", "ihm")
        receiver = self.client("receiver", "rich", ("ihm.snapshot.changed",))
        other = self.client("other", "rich", ("ihm.snapshot.changed",))
        inspector = self.client("inspector", "diagnostic")
        self.assertEqual(sender.publish("ihm.snapshot.changed", {"value": 1}), 2)
        message = receiver.receive(timeout=2)
        with self.assertRaises(ValueError):
            with receiver.processing(message):
                raise ValueError("handler failed")
        second = other.receive(timeout=2)
        other.ignore(second)
        events = inspector.read_trace(limit=500)["events"]
        self.assertEqual([e["state"] for e in events if e["recipient"] == "receiver"],
                         ["queued", "dequeued", "processing", "failed"])
        self.assertEqual([e["state"] for e in events if e["recipient"] == "other"],
                         ["queued", "dequeued", "ignored"])
        self.assertEqual(sender.publish("ihm.snapshot.changed"), 2)
        receiver.receive(timeout=2)
        other.receive(timeout=2)
        other.close()
        self.clients.remove(other)
        receiver.close()
        self.clients.remove(receiver)
        self.assertEqual(sender.publish("ihm.snapshot.changed"), 0)
        self.assertEqual(inspector.read_trace()["events"][-1]["state"], "no_subscribers")

    def test_toggle_existing_clients_and_inflight_generation(self):
        from unittest.mock import patch
        from masterservice.transport.ipc.transport_ipc import TransportIpc
        sender = self.client("sender", "cli")
        receiver = self.client("masterkernel.service.manager.bus", "service")
        inspector = self.client("inspector", "diagnostic")
        control = self.client("masterkernel.trace.control", "kernel_trace")
        sender.send(receiver.component_id, "masterservice.module.job.submit")
        old = receiver.receive(timeout=2)
        session = inspector.read_trace()["session_id"]
        with receiver.processing(old):
            off = control.set_trace(False)
            self.assertNotEqual(off["session_id"], session)
            sender.send(receiver.component_id, "masterservice.module.job.submit")
            message = receiver.receive(timeout=2)
            with patch.object(TransportIpc, "request", wraps=TransportIpc.request) as ipc:
                with receiver.processing(message):
                    pass
                self.assertEqual(ipc.call_count, 0)
            self.assertEqual(inspector.read_trace()["latest_sequence"], 0)
            self.assertEqual(inspector.read_trace()["events"], [])
            # Une queue pleine reste une queue pleine, même sans observation.
            sender.send(receiver.component_id, "masterservice.module.job.submit")
            with self.assertRaises(MasterLibError):
                sender.send(receiver.component_id, "masterservice.module.job.submit")
            self.assertEqual(inspector.read_trace()["latest_sequence"], 0)
            on = control.set_trace(True)
            self.assertNotEqual(on["session_id"], off["session_id"])
        # L'ancienne fin de traitement ne réapparaît pas dans la nouvelle génération.
        self.assertEqual(inspector.read_trace()["events"], [])
        pending = receiver.receive(timeout=2)
        with receiver.processing(pending):
            pass
        sender.send(receiver.component_id, "masterservice.module.job.submit")
        fresh = receiver.receive(timeout=2)
        with receiver.processing(fresh):
            pass
        page = inspector.read_trace(after=1, session_id=session)
        self.assertTrue(page["gap"])
        self.assertEqual([e["state"] for e in page["events"] if e["message_id"] == fresh.message_id],
                         ["queued","dequeued","processing","handled"])
        self.assertFalse(any(e["message_id"] == old.message_id for e in page["events"]))
        self.assertNotIn("_trace_session", fresh.to_dict())

    def test_cursor_gap_and_session_change(self):
        sender = self.client("sender", "cli")
        receiver = self.client("masterkernel.service.manager.bus", "service")
        inspector = self.client("inspector", "diagnostic")
        for _ in range(40):
            sender.send(receiver.component_id, "masterservice.module.job.submit")
            receiver.receive(timeout=2)
        page = inspector.read_trace(after=0, limit=3)
        self.assertTrue(page["gap"])
        self.assertTrue(page["has_more"])
        next_page = inspector.read_trace(after=page["next_cursor"], session_id=page["session_id"], limit=3)
        self.assertFalse(next_page["gap"])
        self.assertGreater(next_page["events"][0]["sequence"], page["next_cursor"])
        self.assertTrue(inspector.read_trace(after=1, session_id="ancienne-session")["gap"])


if __name__ == "__main__":
    unittest.main()
