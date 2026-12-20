"""Contrat d'admission D05e : le navigateur ne fixe jamais le traitement."""

import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

from masterihm.web.authorization import LocalWebAuthorization
from masterkernel.system.system_registre import EntryState, JobEntry
from mastermodule.controller import ModuleController
from masterservice.masterservice import MasterService


ACTOR = "test.masterihm.web.uml"
FORWARDER = "masterkernel.service.manager.forwarder"


class UmlRefreshTests(unittest.TestCase):
    def test_local_session_checks_explicit_permissions(self):
        auth = LocalWebAuthorization("private")
        self.assertTrue(auth.permits("Bearer private", "supervision.read"))
        self.assertTrue(auth.permits("Bearer private", "uml.refresh"))
        self.assertFalse(auth.permits("Bearer private", "kernel.stop"))
        self.assertFalse(auth.permits("Bearer wrong", "uml.refresh"))

    def test_router_forwards_only_authenticated_empty_action(self):
        router = MasterService.__new__(MasterService)
        router.system = SimpleNamespace(app_name="test")
        router.forwarder = Mock()
        router.forwarder.request.return_value = {"accepted": True, "job_id": "id"}
        http_client = Mock()
        for source, payload in ((ACTOR, {"source_path": "/tmp"}), ("fake", {})):
            msg = SimpleNamespace(topic=router.UML_REFRESH_TOPIC, payload=payload, source_component_id=source)
            router._forward_request(http_client, msg)
            self.assertFalse(http_client.reply.call_args.args[1]["accepted"])
        router.forwarder.request.assert_not_called()
        msg = SimpleNamespace(topic=router.UML_REFRESH_TOPIC, payload={}, source_component_id=ACTOR)
        router._forward_request(http_client, msg)
        router.forwarder.request.assert_called_once_with(
            router.MODULE_CONTROLLER_ID, router.MODULE_UML_REFRESH_TOPIC,
            {"actor_id": ACTOR}, timeout=10.0, parent=msg,
        )

    def test_controller_rejects_spoofing_and_fixes_scope(self):
        controller = ModuleController.__new__(ModuleController)
        controller.system = SimpleNamespace(app_name="test", registre=Mock())
        controller.paths = SimpleNamespace(app_root=Path("/active/app"))
        controller._accept_job = Mock()
        controller.system.registre.get_by_type.return_value = []
        client = Mock()
        for source, payload in ((FORWARDER, {"actor_id": ACTOR, "source_path": "/tmp"}),
                                ("fake", {"actor_id": ACTOR}),
                                (FORWARDER, {"actor_id": "fake"})):
            msg = SimpleNamespace(source_component_id=source, payload=payload)
            controller._accept_uml_refresh(client, msg)
            self.assertFalse(client.reply.call_args.args[1]["accepted"])
        controller._accept_job.assert_not_called()
        msg = SimpleNamespace(source_component_id=FORWARDER, payload={"actor_id": ACTOR})
        controller._accept_uml_refresh(client, msg)
        controller._accept_job.assert_called_once_with(client, msg, action_payload={
            "module_id": "pyreverse", "command": "pyreverse.analyze",
            "arguments": {"source_path": "/active/app", "mode": "full"},
            "request_context": {"origin": "user.manual", "actor_id": ACTOR},
        })
        controller._accept_job.reset_mock()
        entry = JobEntry("pyreverse", "pyreverse.analyze")
        entry.meta.update(action="uml.refresh", job_id="original")
        entry.status = "running"
        entry.set_state(EntryState.RUNNING)
        controller.system.registre.get_by_type.return_value = [entry]
        controller._accept_uml_refresh(client, msg)
        self.assertEqual(client.reply.call_args.args[1], {
            "accepted": True, "reused": True, "job_id": "original", "state": "RUNNING",
        })
        controller._accept_job.assert_not_called()
        entry.status = "completed"
        entry.set_state(EntryState.STOPPED)
        controller._accept_uml_refresh(client, msg)
        controller._accept_job.assert_called_once()


if __name__ == "__main__":
    unittest.main()
