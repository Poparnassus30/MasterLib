"""Essais IPC réels de la trace MasterBus, sans substitution de composants."""

import json
from pathlib import Path
import tempfile
import threading
import time
import unittest

from masterbus import MasterBusClient
from masterbus.broker import MasterBusBroker
from masterservice.errors.exceptions import MasterLibError


class TraceIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="masterbus-trace-")
        self.addCleanup(self.temp.cleanup)
        self.endpoint = Path(self.temp.name) / "bus.json"
        self.broker = MasterBusBroker(str(self.endpoint), "test-node", mailbox_limit=1, trace_capacity=64)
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

    def client(self, name, topics=()):
        client = MasterBusClient(self.endpoint, name, timeout=3)
        client.connect(topics)
        self.clients.append(client)
        return client

    def test_request_forward_reply_and_explicit_processing(self):
        origin = self.client("origin")
        middle = self.client("middle")
        target = self.client("target")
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
                    result = middle.request("target", "work", message.payload, parent=message)
                    middle.reply(message, result)
            except BaseException as exc:
                errors.append(exc)

        workers = [threading.Thread(target=serve_target), threading.Thread(target=serve_middle)]
        for worker in workers:
            worker.start()
        try:
            self.assertTrue(origin.request("middle", "work", {"secret": "never-record-this"})["ok"])
        finally:
            for worker in workers:
                worker.join(timeout=6)
        self.assertFalse(errors, errors)
        self.assertFalse(any(worker.is_alive() for worker in workers))
        page = origin.read_trace(limit=500)
        events = page["events"]
        self.assertNotIn("never-record-this", json.dumps(events))
        incoming = [e for e in events if e["recipient"] == "middle" and e["kind"] == "request"]
        forwarded = [e for e in events if e["recipient"] == "target" and e["kind"] == "request"]
        self.assertEqual([e["state"] for e in incoming], ["queued", "dequeued", "processing", "handled"])
        self.assertEqual([e["state"] for e in forwarded], ["queued", "dequeued", "processing", "handled"])
        self.assertEqual(incoming[0]["trace_id"], forwarded[0]["trace_id"])
        self.assertEqual(forwarded[0]["causation_id"], incoming[0]["message_id"])
        responses = [e for e in events if e["kind"] == "response" and e["state"] == "queued"]
        self.assertEqual(len(responses), 2)
        self.assertTrue(all(e["trace_id"] == incoming[0]["trace_id"] for e in responses))
        self.assertTrue(all(e["correlation_id"] for e in responses))
        self.assertEqual(origin.read_trace(after=page["next_cursor"], session_id=page["session_id"])["events"], [])

    def test_full_queue_failure_and_discard(self):
        sender = self.client("sender")
        receiver = self.client("receiver")
        first = sender.send("receiver", "work")
        with self.assertRaises(MasterLibError):
            sender.send("receiver", "work")
        receiver.close()
        events = sender.read_trace(limit=500)["events"]
        self.assertEqual([e["state"] for e in events if e["message_id"] == first], ["queued", "discarded"])
        self.assertEqual([e["state"] for e in events].count("rejected"), 1)
        self.clients.remove(receiver)

    def test_failure_ignored_and_event_fanout(self):
        sender = self.client("sender")
        receiver = self.client("receiver", ("notice",))
        other = self.client("other", ("notice",))
        self.assertEqual(sender.publish("notice", {"value": 1}), 2)
        message = receiver.receive(timeout=2)
        with self.assertRaises(ValueError):
            with receiver.processing(message):
                raise ValueError("handler failed")
        second = other.receive(timeout=2)
        other.ignore(second)
        events = sender.read_trace(limit=500)["events"]
        self.assertEqual([e["state"] for e in events if e["recipient"] == "receiver"],
                         ["queued", "dequeued", "processing", "failed"])
        self.assertEqual([e["state"] for e in events if e["recipient"] == "other"],
                         ["queued", "dequeued", "ignored"])
        self.assertEqual(sender.publish("nobody"), 0)
        self.assertEqual(sender.read_trace()["events"][-1]["state"], "no_subscribers")

    def test_cursor_gap_and_session_change(self):
        sender = self.client("sender")
        receiver = self.client("receiver")
        for _ in range(40):
            sender.send("receiver", "work")
            receiver.receive(timeout=2)
        page = sender.read_trace(after=0, limit=3)
        self.assertTrue(page["gap"])
        self.assertTrue(page["has_more"])
        next_page = sender.read_trace(after=page["next_cursor"], session_id=page["session_id"], limit=3)
        self.assertFalse(next_page["gap"])
        self.assertGreater(next_page["events"][0]["sequence"], page["next_cursor"])
        self.assertTrue(sender.read_trace(after=1, session_id="ancienne-session")["gap"])


if __name__ == "__main__":
    unittest.main()
