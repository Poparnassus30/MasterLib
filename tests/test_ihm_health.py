"""D02 : santé et reprise des workers de ServiceIhm."""

import logging
import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

from masterihm.service_ihm import ServiceIhm
from masterkernel.kernel.masterkernel import Kernel


class IhmHealthTests(unittest.TestCase):
    def setUp(self):
        self.system = SimpleNamespace(
            logger=logging.getLogger(__name__),
            registre=Mock(), errors=Mock(),
        )
        self.service = ServiceIhm(self.system, Mock(), Mock(), "unused")

    @staticmethod
    def worker(alive):
        return Mock(is_alive=Mock(return_value=alive))

    def test_all_workers_required(self):
        self.service._thread = self.worker(True)
        self.service._notify_thread = self.worker(True)
        self.service._metrics_thread = self.worker(False)
        self.assertFalse(self.service.is_running)
        self.assertTrue(self.service.has_live_workers)
        self.assertEqual(self.service.worker_health, {"bus": True, "notify": True, "metrics": False})
        self.service._metrics_thread = self.worker(True)
        self.assertTrue(self.service.is_running)
        self.service.stop()
        self.assertFalse(self.service.is_running)

    def test_restart_refuses_to_duplicate_live_workers(self):
        self.service._thread = self.worker(True)
        with patch("masterihm.service_ihm.MasterBusClient") as client:
            with self.assertRaises(RuntimeError):
                self.service.start(Mock())
            client.assert_not_called()

    def test_stop_is_idempotent(self):
        self.service.stop()
        self.service.stop()
        self.system.registre.remove_change_listener.assert_called_once()
        self.system.errors.remove_change_listener.assert_called_once()

    def test_kernel_stops_partial_generation_before_restart(self):
        self.service._thread = self.worker(True)
        self.service._notify_thread = self.worker(False)
        self.service._metrics_thread = self.worker(True)
        kernel = Kernel.__new__(Kernel)
        kernel.stopping = False
        kernel.system = self.system
        kernel.ihm_service = self.service
        kernel.ihm_entry = Mock()
        kernel._ihm_start_retry_at = 0
        with patch.object(self.service, "start") as start:
            kernel._ensure_ihm_service()
            self.assertTrue(self.service.stop_requested)
            kernel._ensure_ihm_service()
            start.assert_not_called()
        self.system.errors.report.assert_called_once()

    def test_bus_reader_reconnects_after_receive_failure(self):
        client = Mock()
        calls = 0
        def receive_again(*, timeout):
            nonlocal calls
            calls += 1
            if calls == 1:
                raise OSError("broker arrêté")
            self.service._stop_event.set()
            return None
        client.receive.side_effect = receive_again
        self.service._serve(client)
        client.connect.assert_called_once_with()
        client.close.assert_called_once_with()
        self.system.errors.report.assert_called_once()


if __name__ == "__main__":
    unittest.main()
