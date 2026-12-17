"""D01 : état final du noyau et de ses processus supervisés."""

import logging
import threading
import unittest
from types import SimpleNamespace
from unittest.mock import Mock

from masterkernel.kernel.masterkernel import Kernel
from masterkernel.system.system_registre import DesiredState, EntryState, SubprocessEntry, ThreadEntry
from masterkernel.system.system_subprocess import ManagerSubprocess
from masterkernel.system.system_thread import ManagerThread


class ShutdownRegistryTests(unittest.TestCase):
    def test_finish_current_sets_desired_and_actual_state(self):
        manager = ManagerThread(SimpleNamespace(registre=Mock()))
        entry = ThreadEntry("kernel.main")
        entry.set_state(EntryState.STOPPING)
        manager.entries["kernel.main"] = entry
        manager.threads["kernel.main"] = threading.current_thread()
        manager.finish_current("kernel.main")
        self.assertEqual(entry.state, EntryState.STOPPED.value)
        self.assertEqual(entry.desired_state, DesiredState.STOPPED.value)

    def test_confirmed_broker_exit_retires_remote_thread(self):
        kernel = Kernel.__new__(Kernel)
        kernel._masterbus_process = Mock()
        kernel._masterbus_process.poll.return_value = 0
        kernel._masterbus_entry = SubprocessEntry("masterbus")
        kernel._masterbus_thread_entry = ThreadEntry("masterbus.transport.ipc")
        kernel._masterbus_thread_entry.set_state(EntryState.RUNNING)
        kernel._masterbus_ready = True
        kernel._stop_masterbus_fallback()
        self.assertIsNone(kernel._masterbus_process)
        self.assertFalse(kernel._masterbus_ready)
        self.assertEqual(kernel._masterbus_thread_entry.state, EntryState.STOPPED.value)
        self.assertEqual(kernel._masterbus_thread_entry.desired_state, DesiredState.STOPPED.value)

    def test_unexpected_broker_exit_remains_crashed(self):
        kernel = Kernel.__new__(Kernel)
        kernel._masterbus_thread_entry = ThreadEntry("masterbus.transport.ipc")
        kernel._retire_masterbus_thread(failed=True)
        kernel._retire_masterbus_thread()
        self.assertEqual(kernel._masterbus_thread_entry.state, EntryState.CRASHED.value)
        self.assertEqual(kernel._masterbus_thread_entry.desired_state, DesiredState.STOPPED.value)

    def test_failed_stop_keeps_live_process_observable(self):
        system = SimpleNamespace(logger=logging.getLogger(__name__), errors=Mock())
        manager = ManagerSubprocess(system)
        process = Mock(pid=123)
        process.poll.return_value = None
        process.terminate.side_effect = PermissionError("test")
        entry = SubprocessEntry("worker", pid=123)
        entry.en_cours = entry.en_ligne = True
        manager.process_registry["worker"] = process
        manager.entry_registry["worker"] = entry
        manager.stop("worker")
        self.assertEqual(manager.alive_names(), ["worker"])
        self.assertIs(manager.process_registry["worker"], process)
        self.assertTrue(entry.en_cours)
        system.errors.report.assert_called_once()

    def test_already_failed_process_is_not_rewritten_as_stopped(self):
        system = SimpleNamespace(logger=logging.getLogger(__name__), errors=Mock())
        manager = ManagerSubprocess(system)
        process = Mock(pid=123)
        process.poll.return_value = 9
        entry = SubprocessEntry("worker", pid=123)
        entry.set_state(EntryState.CRASHED, error="échec")
        manager.process_registry["worker"] = process
        manager.entry_registry["worker"] = entry
        manager.stop("worker")
        self.assertEqual(entry.state, EntryState.CRASHED.value)
        self.assertEqual(entry.last_error, "échec")


if __name__ == "__main__":
    unittest.main()
