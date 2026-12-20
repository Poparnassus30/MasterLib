"""D18 : annulation et consultation d'un résultat après perte d'événement."""

import logging
from pathlib import Path
import tempfile
import threading
import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

from masterkernel.system.system_registre import EntryState, JobEntry, ModuleEntry
from mastermodule.client import MasterModuleClient
from mastermodule.controller import ModuleController
from masterservice.masterservice import MasterService
from masterservice.errors import ErrorCodes, MasterLibError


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
        controller._cancel_event = threading.Event()
        controller._cancel_event.set()
        controller._module_locks = {"pyreverse": threading.Lock()}
        controller.module_entries = {"pyreverse": ModuleEntry("Pyreverse", "pyreverse")}
        controller._ready_lock = threading.Lock()
        controller._ready_events = {}
        controller._slots = threading.BoundedSemaphore(1)
        controller._slots.acquire()
        controller._run_job("job-abc", "pyreverse", "pyreverse.analyze", {},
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

    def test_client_queries_after_transport_failure(self):
        bus = Mock()
        bus.receive.side_effect = MasterLibError(ErrorCodes.KERNEL_IPC_CONNECTION_FAILED, "test", component="test")
        bus.request.return_value = {"found": True, "job_id": "job-abc", "state": "COMPLETED"}
        client = MasterModuleClient(bus)
        self.assertEqual(client.wait_job("job-abc", timeout=1)["state"], "COMPLETED")
        bus.request.side_effect = OSError("broker arrêté")
        with self.assertRaisesRegex(TimeoutError, "État final.*indisponible"):
            client.wait_job("job-abc", timeout=1)

    def test_drain_closes_admission_wakes_jobs_and_is_bounded(self):
        controller = self.controller
        controller._state_lock = threading.Lock()
        controller._stop_event = threading.Event()
        controller._cancel_event = threading.Event()
        controller._ready_lock = threading.Lock()
        ready = threading.Event()
        controller._ready_events = {"job-abc": ready}
        controller._job_clients_lock = threading.Lock()
        requester = Mock()
        controller._job_clients = {"job-abc": requester}
        controller._slots = threading.BoundedSemaphore(controller.MAX_CONCURRENT_JOBS)
        controller._slots.acquire()
        self.assertFalse(controller.drain_jobs(timeout=0))
        self.assertTrue(ready.is_set())
        requester.wake.assert_called_once()
        manifest = Mock()
        manifest.command.return_value.validate_arguments.return_value = {}
        controller.modules = {"pyreverse": (manifest, None)}
        message = SimpleNamespace(payload={"module_id": "pyreverse",
                                           "command": "pyreverse.analyze", "arguments": {}})
        controller._accept_job(controller.client, message)
        self.assertFalse(controller.client.reply.call_args.args[1]["accepted"])
        self.assertIn("Arrêt", controller.client.reply.call_args.args[1]["error"])
        controller._slots.release()
        self.assertTrue(controller.drain_jobs(timeout=0))
        requester.wake.assert_called_once()
        for _ in range(controller.MAX_CONCURRENT_JOBS):
            self.assertTrue(controller._slots.acquire(blocking=False))
        self.assertFalse(controller._slots.acquire(blocking=False))

    def test_received_completion_wins_even_if_shutdown_and_close_fail(self):
        controller = self.controller
        controller._cancel_event = threading.Event()
        controller._module_locks = {"pyreverse": threading.Lock()}
        controller.module_entries = {"pyreverse": ModuleEntry("Pyreverse", "pyreverse")}
        controller._ready_lock = threading.Lock()
        controller._ready_events = {}
        controller._job_clients_lock = threading.Lock()
        controller._job_clients = {}
        controller._slots = threading.BoundedSemaphore(1)
        controller._slots.acquire()
        controller.bus_endpoint = Path("unused")
        self.system.app_name = "test"
        self.system.uuid_noeud = "node"
        self.system.bus_authority = Mock()
        process = Mock()
        process.poll.return_value = 0
        # Simuler uniquement les frontières IPC/processus : le contrôleur,
        # les transitions du registre et la publication finale restent réels.
        def launched(*args, **kwargs):
            controller._ready_events["job-abc"].set()
            process.poll.side_effect = [None, 0]
            return process, SimpleNamespace(meta={})
        self.system.process_manager.run_script.side_effect = launched
        result = {"artifacts": [{"name": "classes.svg"}]}
        requester = Mock()
        def response(*args, **kwargs):
            controller._cancel_event.set()
            return {"ok": True, "result": result}
        requester.request.side_effect = response
        requester.close.side_effect = OSError("fermeture IPC")
        with tempfile.TemporaryDirectory() as directory:
            controller.paths = SimpleNamespace(data_dir=Path(directory),
                logs_dir=Path(directory), app_root=Path(directory))
            controller.modules = {"pyreverse": (None, Path(directory))}
            with patch("mastermodule.controller.MasterBusClient", return_value=requester), self.assertLogs(__name__, "ERROR"):
                controller._run_job("job-abc", "pyreverse", "pyreverse.analyze", {},
                                    self.job.meta["request_context"], self.job)
        self.assertEqual(self.job.status, "completed")
        self.assertEqual(self.job.result, result)
        controller.client.publish.assert_called_once()
        self.assertEqual(controller.client.publish.call_args.args[1]["state"], "COMPLETED")
        self.assertEqual(controller._job_status({"job_id": "job-abc"})["result"], result)
        self.assertTrue(controller._slots.acquire(blocking=False))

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
