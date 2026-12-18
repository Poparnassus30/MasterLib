"""D18 : annulation et consultation d'un résultat après perte d'événement."""

import logging
import threading
import unittest
from types import SimpleNamespace
from unittest.mock import Mock

from masterkernel.system.system_registre import EntryState, JobEntry, ModuleEntry
from mastermodule.client import MasterModuleClient
from mastermodule.controller import ModuleController
from masterservice.masterservice import MasterService


class JobTerminalTests(unittest.TestCase):
    def setUp(self):
        self.controller = ModuleController.__new__(ModuleController)
        self.job = JobEntry("pyreverse:abc", "pyreverse.analyze")
        self.job.meta = {
            "job_id": "job-abc", "module_id": "pyreverse",
            "request_context": {"origin": "system.ai"},
        }
        self.system = SimpleNamespace(
            logger=logging.getLogger(__name__),
            registre=Mock(), errors=Mock(), process_manager=Mock(),
        )
        self.system.registre.get_by_type.return_value = [self.job]
        self.controller.system = self.system
        self.controller.client = Mock()

    def test_cancel_before_start_publishes_and_releases_slot(self):
        controller = self.controller
        controller._stop_event = threading.Event()
        controller._stop_event.set()
        controller._module_locks = {"pyreverse": threading.Lock()}
        controller.module_entries = {"pyreverse": ModuleEntry("Pyreverse", "pyreverse")}
        controller._ready_lock = threading.Lock()
        controller._ready_events = {}
        controller._slots = threading.BoundedSemaphore(1)
        controller._slots.acquire()
        controller._run_job("job-abc", "pyreverse", "pyreverse.analyze", None, {},
                            self.job.meta["request_context"], self.job)
        self.assertEqual(self.job.status, "cancelled")
        self.assertEqual(self.job.state, EntryState.STOPPED.value)
        self.assertTrue(controller._slots.acquire(blocking=False))
        controller.client.publish.assert_called_once()
        topic, payload = controller.client.publish.call_args.args
        self.assertEqual(topic, controller.FAILED_TOPIC)
        self.assertEqual(payload["state"], "CANCELLED")
        self.assertEqual(controller._job_status({"job_id": "job-abc"})["state"], "CANCELLED")
        self.system.process_manager.run_script.assert_not_called()

    def test_lookup_distinguishes_running_unknown_and_complete(self):
        self.assertEqual(self.controller._job_status({"job_id": "missing"}), {"found": False})
        self.assertEqual(self.controller._job_status({"job_id": "job-abc"})["state"], "RUNNING")
        self.job.result = {"artifacts": [{"name": "classes.svg"}]}
        self.job.status = "completed"
        self.job.meta["output_directory"] = "/reports/job-abc"
        self.job.set_state(EntryState.STOPPED)
        result = self.controller._job_status({"job_id": "job-abc"})
        self.assertEqual(result["state"], "COMPLETED")
        self.assertEqual(result["result"], self.job.result)
        self.assertEqual(result["output_directory"], "/reports/job-abc")

    def test_client_recovers_terminal_result_without_event(self):
        bus = Mock()
        bus.receive.return_value = None
        bus.request.return_value = {"found": True, "job_id": "job-abc", "state": "CANCELLED"}
        client = MasterModuleClient(bus)
        result = client.wait_job("job-abc", timeout=1)
        self.assertEqual(result["state"], "CANCELLED")
        self.assertNotIn("found", result)
        bus.request.assert_called_once_with(
            "masterkernel.service.manager.bus", "masterservice.module.job.status",
            {"job_id": "job-abc"}, timeout=5.0,
        )

    def test_client_does_not_invent_a_result_for_running_job(self):
        bus = Mock()
        bus.receive.return_value = None
        bus.request.return_value = {"found": True, "state": "RUNNING"}
        client = MasterModuleClient(bus)
        with self.assertRaises(TimeoutError):
            client.wait_job("job-abc", timeout=1)

    def test_service_forwards_status_without_modifying_payload(self):
        service = MasterService.__new__(MasterService)
        service.forwarder = Mock()
        service.forwarder.request.return_value = {"found": True, "state": "CANCELLED"}
        client = Mock()
        message = SimpleNamespace(topic=service.STATUS_TOPIC, payload={"job_id": "job-abc"})
        service._forward_request(client, message)
        service.forwarder.request.assert_called_once_with(
            service.MODULE_CONTROLLER_ID, service.MODULE_STATUS_TOPIC,
            {"job_id": "job-abc"}, timeout=10.0, parent=message,
        )
        client.reply.assert_called_once_with(message, {"found": True, "state": "CANCELLED"})


if __name__ == "__main__":
    unittest.main()
