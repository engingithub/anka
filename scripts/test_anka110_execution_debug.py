#!/usr/bin/env python3
"""Exercise the host watchdog with short fake test processes, without Rust."""
from pathlib import Path
import errno
import importlib.util
import os
import signal
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

RUNNER = Path(__file__).with_name("run-anka-debug.py")
SPEC = importlib.util.spec_from_file_location("anka_debug_runner", RUNNER)
WATCHDOG = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(WATCHDOG)

# Model the observed exit-time EPERM on any probe and on final escalation.
# The initial TERM is real: this exercises the complete runner/exit-code path.
DARWIN_EXIT = """
import errno,os,runpy,signal,sys
script = sys.argv.pop(1)
real_killpg = os.killpg
term_sent = False
def exiting_group(pgid, sig):
    global term_sent
    if sig == 0 or (sig == signal.SIGKILL and term_sent):
        raise PermissionError(errno.EPERM, 'simulated Darwin group exit')
    result = real_killpg(pgid, sig)
    if sig == signal.SIGTERM:
        term_sent = True
    return result
os.killpg = exiting_group
sys.argv[0] = script
runpy.run_path(script, run_name='__main__')
"""


class WatchdogTests(unittest.TestCase):
    def run_child(self, source, *options, darwin_exit=False):
        with tempfile.TemporaryDirectory() as directory:
            log = Path(directory) / "run.log"
            env = {k: v for k, v in os.environ.items() if not k.startswith("ANKA_DEBUG_")}
            env.pop("ANKA_EXECUTION_DEBUG", None)
            prefix = [sys.executable, "-c", DARWIN_EXIT] if darwin_exit else [sys.executable]
            result = subprocess.run(prefix + [str(RUNNER), "--log", str(log),
                "--silence-secs", "0.3", "--startup-secs", "3", "--kill-grace-secs", "0.1",
                *options, "--", sys.executable, "-u", "-c", source],
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=8, env=env)
            return result, log.read_bytes() if log.exists() else b""

    def test_output_and_failure_status_are_preserved(self):
        result, log = self.run_child("import sys; print('running 1 test'); "
            "print('phase=compile pc=0x1234',file=sys.stderr); sys.exit(7)")
        self.assertEqual(result.returncode, 7)
        self.assertIn(b"phase=compile pc=0x1234", log)
        self.assertEqual(result.stdout, log)

    def test_silent_guest_is_stopped_and_last_state_is_kept(self):
        result, log = self.run_child("import time; print('running 1 test'); "
            "print('phase=application pc=0x4568'); time.sleep(30)")
        self.assertEqual(result.returncode, 124, result.stdout)
        self.assertIn(b"phase=application pc=0x4568", log)
        self.assertIn(b"no test output", log)

    def test_silence_timer_does_not_include_rust_build(self):
        result, log = self.run_child("import time; time.sleep(0.6); "
            "print('running 1 test'); print('ok')")
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertNotIn(b"TIMEOUT", log)

    def test_startup_has_its_own_configurable_deadline(self):
        result, log = self.run_child("import time; time.sleep(30)", "--startup-secs", "0.3")
        self.assertEqual(result.returncode, 124, result.stdout)
        self.assertIn(b"test harness did not start", log)

    def test_periodic_output_prevents_silence_timeout(self):
        result, log = self.run_child("import time; print('running 1 test'); "
            "[(print('heartbeat'), time.sleep(0.1)) for _ in range(7)]")
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertEqual(log.count(b"heartbeat\n"), 7)

    def test_invalid_deadline_is_rejected(self):
        result, _ = self.run_child("print('not run')", "--silence-secs", "-1")
        self.assertEqual(result.returncode, 2)

    def test_descendant_holding_output_pipe_cannot_keep_runner_alive(self):
        result, log = self.run_child("import subprocess,sys; print('running 1 test'); "
            "subprocess.Popen([sys.executable,'-c','import time; time.sleep(30)'])")
        self.assertEqual(result.returncode, 124, result.stdout)
        self.assertIn(b"TIMEOUT", log)

    def test_child_ignoring_termination_is_killed_after_grace_period(self):
        result, log = self.run_child("import signal,time; signal.signal(signal.SIGTERM,signal.SIG_IGN); "
            "print('running 1 test'); time.sleep(30)")
        self.assertEqual(result.returncode, 124, result.stdout)
        self.assertIn(b"exit=124", log)

    def test_darwin_exit_permission_error_preserves_timeout_and_log(self):
        result, log = self.run_child("import time; print('running 1 test'); "
            "print('phase=compile pc=0x1234'); time.sleep(30)", darwin_exit=True)
        self.assertEqual(result.returncode, 124, result.stdout)
        self.assertIn(b"phase=compile pc=0x1234", log)
        self.assertIn(b"simulated Darwin group exit", log)
        self.assertNotIn(b"Traceback", result.stdout)
        self.assertIn(b"exit=124", log)


class CleanupTests(unittest.TestCase):
    def child(self, status):
        child = mock.Mock(pid=45678)
        child.poll.return_value = status
        child.wait.return_value = status
        return child

    def test_no_signal_zero_probe_and_escalation_after_leader_exit(self):
        child = self.child(0)
        with mock.patch.object(WATCHDOG.os, "killpg") as killpg:
            WATCHDOG.stop_process_group(child, signal.SIGTERM, 0, 0.25, mock.Mock())
        self.assertEqual(killpg.call_args_list, [mock.call(child.pid, signal.SIGTERM),
                                               mock.call(child.pid, signal.SIGKILL)])
        child.wait.assert_called_once_with(timeout=0.25)

    def test_permission_error_after_child_exit_does_not_raise(self):
        child = self.child(-signal.SIGTERM)
        note = mock.Mock()
        with mock.patch.object(WATCHDOG.os, "killpg", side_effect=PermissionError(errno.EPERM, "exit")):
            WATCHDOG.stop_process_group(child, signal.SIGTERM, 0, 0.25, note)
        child.send_signal.assert_not_called()
        child.wait.assert_called_once_with(timeout=0.25)
        self.assertIn("unconfirmed", str(note.call_args_list))

    def test_group_permission_error_still_signals_live_direct_child(self):
        child = self.child(None)
        child.wait.return_value = -signal.SIGKILL
        with mock.patch.object(WATCHDOG.os, "killpg", side_effect=PermissionError(errno.EPERM, "denied")):
            WATCHDOG.stop_process_group(child, signal.SIGTERM, 0, 0.25, mock.Mock())
        self.assertEqual(child.send_signal.call_args_list, [mock.call(signal.SIGTERM),
                                                           mock.call(signal.SIGKILL)])
        child.wait.assert_called_once_with(timeout=0.25)

    def test_denied_signals_and_reap_timeout_do_not_start_another_wait(self):
        child = self.child(None)
        child.send_signal.side_effect = PermissionError(errno.EPERM, "denied")
        child.wait.side_effect = subprocess.TimeoutExpired("fake child", 0.25)
        note = mock.Mock()
        with mock.patch.object(WATCHDOG.os, "killpg", side_effect=PermissionError(errno.EPERM, "denied")):
            WATCHDOG.stop_process_group(child, signal.SIGTERM, 0, 0.25, note)
        child.wait.assert_called_once_with(timeout=0.25)
        self.assertIn("returning without another wait", str(note.call_args_list))

    def test_absent_group_is_benign(self):
        child = self.child(0)
        with mock.patch.object(WATCHDOG.os, "killpg", side_effect=ProcessLookupError(errno.ESRCH, "gone")):
            WATCHDOG.stop_process_group(child, signal.SIGTERM, 0, 0.25, mock.Mock())
        child.send_signal.assert_not_called()
        child.wait.assert_called_once_with(timeout=0.25)


if __name__ == "__main__":
    unittest.main(verbosity=2)
