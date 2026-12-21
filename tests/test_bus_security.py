"""Contrôles D04 sur un véritable broker IPC local."""
import os
from pathlib import Path
import tempfile
import threading
import time
import unittest

from masterbus import MasterBusClient
from masterbus.broker import MasterBusBroker
from masterbus.security import BusAuthority, access_file, load_local_credential
from masterservice.errors.codes import ErrorCodes
from masterservice.errors.exceptions import MasterLibError


class BusSecurityTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="masterbus-security-")
        self.addCleanup(self.temp.cleanup)
        self.endpoint = Path(self.temp.name) / "bus.json"
        self.authority = BusAuthority("security-node")
        self.authority.write_local_access(self.endpoint)
        self.broker = MasterBusBroker(str(self.endpoint), "security-node", authority=self.authority)
        self.thread = threading.Thread(target=self.broker.serve_forever, daemon=True)
        self.thread.start()
        self.addCleanup(self.stop)
        deadline = time.monotonic() + 5
        while not self.endpoint.exists() and time.monotonic() < deadline:
            time.sleep(0.02)
        self.assertTrue(self.endpoint.exists())
        self.clients = []
        self.addCleanup(self.close_clients)

    def stop(self):
        self.broker.stop()
        self.thread.join(timeout=8)
        self.assertFalse(self.thread.is_alive())

    def close_clients(self):
        for client in reversed(self.clients):
            client.close()

    def connect(self, name, profile, topics=()):
        client = MasterBusClient(self.endpoint, name, credential=self.authority.issue(name, profile))
        client.connect(topics)
        self.clients.append(client)
        return client

    def denied(self, action):
        with self.assertRaises(MasterLibError) as error:
            action()
        self.assertEqual(error.exception.code, ErrorCodes.KERNEL_BUS_PERMISSION_DENIED)

    def test_missing_modified_and_wrong_subject_are_rejected(self):
        token = self.authority.issue("owner", "rich")
        for credential in (None, token + "x", token):
            client = MasterBusClient(self.endpoint, "other", credential=credential or "")
            self.denied(client.connect)
        other_authority = BusAuthority("security-node")
        client = MasterBusClient(self.endpoint, "owner",
                                 credential=other_authority.issue("owner", "rich"))
        self.denied(client.connect)

    def test_read_only_and_service_routing_are_enforced(self):
        rich = self.connect("reader", "rich", ("ihm.snapshot.changed",))
        inspector = self.connect("inspector", "diagnostic")
        self.denied(lambda: rich.publish("ihm.snapshot.changed"))
        self.denied(lambda: rich.send("masterkernel.service.manager.bus", "masterservice.module.job.submit"))
        self.denied(rich.read_trace)
        self.denied(rich.rich_monitors)
        self.assertIsInstance(inspector.read_trace()["events"], list)
        self.assertIsInstance(inspector.rich_monitors(), list)
        bad_subscription = MasterBusClient(self.endpoint, "wild",
                                            credential=self.authority.issue("wild", "rich"))
        self.denied(lambda: bad_subscription.connect(("*",)))

    def test_web_profile_is_limited_to_supervision(self):
        web = self.connect("web", "web")
        ihm = self.connect("masterihm.service", "ihm")
        web.send(ihm.component_id, "ihm.snapshot")
        self.assertEqual(ihm.receive(timeout=2).topic, "ihm.snapshot")
        subscriber = self.connect("web-events", "web", ("ihm.snapshot.changed", "ihm.metrics"))
        self.assertIsNotNone(subscriber)
        self.denied(web.read_trace)
        self.denied(web.rich_monitors)
        self.denied(lambda: web.publish("ihm.snapshot.changed"))
        self.denied(lambda: web.send("masterkernel.service.manager.bus",
                                     "masterservice.module.job.submit"))
        other = MasterBusClient(self.endpoint, "web-subscriber",
                                credential=self.authority.issue("web-subscriber", "web"))
        self.denied(lambda: other.connect(("module.job.completed",)))

    def test_web_uml_only_sends_dedicated_action_to_router(self):
        reader = self.connect("reader-web", "web")
        action = self.connect("web-uml", "web_uml")
        router = self.connect("masterkernel.service.manager.bus", "service")
        for client in (reader, self.connect("cli-actor", "cli")):
            self.denied(lambda: client.send(router.component_id, "masterservice.uml.refresh"))
        for topic, dest in (("masterservice.module.job.submit", router.component_id),
                            ("masterservice.module.job.status", router.component_id),
                            ("module.uml.refresh", "masterkernel.modules"),
                            ("masterservice.uml.refresh", "masterkernel.modules"),
                            ("ihm.snapshot", "masterihm.service")):
            self.denied(lambda: action.send(dest, topic))
        self.denied(lambda: action.publish("module.job.completed"))
        self.denied(action.read_trace)
        bad = MasterBusClient(self.endpoint, "web-uml-sub",
                             credential=self.authority.issue("web-uml-sub", "web_uml"))
        self.denied(lambda: bad.connect(("module.job.completed",)))
        action.send(router.component_id, "masterservice.uml.refresh", {})
        msg = router.receive(timeout=2)
        self.assertEqual(msg.topic, "masterservice.uml.refresh")
        self.assertEqual(msg.payload, {})

    def test_web_trace_profile_is_read_only(self):
        trace = self.connect("web-trace", "web_trace")
        self.assertIsInstance(trace.read_trace()["events"], list)
        self.denied(trace.rich_monitors)
        self.denied(lambda: trace.publish("ihm.snapshot.changed"))
        self.denied(lambda: trace.send("masterihm.service", "ihm.snapshot"))
        subscriber = MasterBusClient(self.endpoint, "web-trace-sub",
                                     credential=self.authority.issue("web-trace-sub", "web_trace"))
        self.denied(lambda: subscriber.connect(("ihm.metrics",)))

    def test_trace_control_profiles_are_scoped(self):
        web = self.connect("fixture.masterihm.web.trace.control", "web_trace_control")
        reader = self.connect("reader", "web_trace")
        diagnostic = self.connect("diagnostic", "diagnostic")
        kernel = self.connect("masterkernel.trace.control", "kernel_trace")
        service = self.connect("masterkernel.service.manager.bus", "service")
        for client in (web, reader, diagnostic, service):
            self.denied(lambda: client.set_trace(False))
        self.denied(web.read_trace)
        self.denied(kernel.read_trace)
        self.denied(lambda: web.send(service.component_id,"masterservice.module.job.submit"))
        self.denied(lambda: diagnostic.send(service.component_id,"masterservice.trace.set"))
        web.send(service.component_id, "masterservice.trace.set", {"enabled": False})
        self.assertEqual(service.receive(timeout=2).payload, {"enabled":False})
        self.assertFalse(kernel.set_trace(False)["enabled"])
        self.assertFalse(reader.read_trace()["enabled"])
        self.assertTrue(kernel.set_trace(True)["enabled"])

    def test_reply_must_match_request_and_recipient(self):
        cli = self.connect("cli", "cli")
        service = self.connect("masterkernel.service.manager.bus", "service")
        impostor = self.connect("impostor", "controller")
        cli.send(service.component_id, "masterservice.module.job.submit")
        request = service.receive(timeout=2)
        self.assertIsNotNone(request)
        self.denied(lambda: impostor.reply(request, {"accepted": True}))
        service.reply(request, {"accepted": True})
        response = cli.receive(timeout=2)
        self.assertEqual(response.correlation_id, request.message_id)
        self.denied(lambda: service.reply(request, {"accepted": True}))

    def test_local_tickets_are_scoped_and_session_bound(self):
        pid = os.getpid()
        rich = load_local_credential(self.endpoint, "rich")
        self.assertEqual(self.authority.verify(rich, f"masterihm.rich.{pid}", pid), "rich")
        self.assertIsNone(self.authority.verify(rich, f"masterihm.rich.{pid + 1}", pid))
        self.assertIsNone(BusAuthority("security-node").verify(rich, f"masterihm.rich.{pid}", pid))
        if os.name == "posix":
            access_file(self.endpoint).chmod(0o644)
            with self.assertRaises(PermissionError):
                load_local_credential(self.endpoint, "rich")
            access_file(self.endpoint).chmod(0o600)
        self.authority.remove_local_access(self.endpoint)
        self.assertFalse(access_file(self.endpoint).exists())


if __name__ == "__main__":
    unittest.main()
