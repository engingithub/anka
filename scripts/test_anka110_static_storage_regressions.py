#!/usr/bin/env python3
"""Test the focused continuation without compiling or running Rust."""
import contextlib
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest

import anka_static_storage_regressions as focused

# Exercise the system shell on macOS even when Homebrew Bash precedes it in
# PATH. An explicit alternative allows the same tests to check another version.
TEST_BASH = os.environ.get('ANKA_TEST_BASH', '/bin/bash')


def passed(name):
    return ('running 1 test\ntest %s ... [DEBUG guest] phase=compile\nok\n'
            'test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; '
            '2498 filtered out; finished in 0.01s\n' % name)


class ContinuationChecks(unittest.TestCase):
    def test_exact_named_pass_required(self):
        name = focused.TESTS[0]
        text = passed(name)
        self.assertTrue(focused.exact_pass(text, name))
        for wrong in ('', text.replace(name, 'wrong::test'),
                      text.replace('1 passed', '0 passed'),
                      text.replace('0 ignored', '1 ignored'),
                      text.replace('0 failed', '1 failed'),
                      text.replace('running 1 test', 'running 0 tests'),
                      text.replace('result: ok', 'result: FAILED')):
            self.assertFalse(focused.exact_pass(wrong, name), wrong)

    def run_focused(self, mode):
        calls = []
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            # Simulate an old successful log. A no-output command must not
            # inherit acceptance from it.
            logs = root / 'target/static-storage-acceptance/regression-fixes'
            logs.mkdir(parents=True)
            for i, name in enumerate(focused.TESTS, 1):
                (logs / ('%02d-%s.log' % (i, name.rsplit('::', 1)[1]))).write_text(passed(name))

            def runner(command, cwd):
                self.assertEqual(cwd, str(root))
                self.assertEqual(command[command.index('--') + 1:command.index('--') + 5],
                                 ['cargo', 'test', '--release', '--lib'])
                self.assertIn('--exact', command)
                self.assertNotIn('--ignored', command)
                name = command[command.index('--lib') + 1]
                log = Path(command[command.index('--log') + 1])
                self.assertFalse(log.exists(), 'previous log must be discarded')
                calls.append(name)
                if mode == 'missing' and len(calls) == 1:
                    return SimpleNamespace(returncode=0)
                log.write_text(passed(name))
                return SimpleNamespace(returncode=101 if mode == 'failure' and len(calls) == 1 else 0)

            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                status = focused.run_cases(root, runner)
        self.assertEqual(calls, list(focused.TESTS))
        return status

    def test_success_runs_all_eight_exact_checks(self):
        self.assertEqual(self.run_focused('pass'), 0)

    def test_failure_is_collected_without_skipping_remaining_cases(self):
        self.assertEqual(self.run_focused('failure'), 1)

    def test_missing_output_cannot_reuse_a_prior_success(self):
        self.assertEqual(self.run_focused('missing'), 1)

    def shell_calls(self, selector, focused_status=0):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'scripts').mkdir()
            shutil.copyfile(focused.ROOT / 'scripts/check-anka110-static-storage-runtime.sh',
                            root / 'scripts/run.sh')
            (root / 'bin').mkdir()
            fake = root / 'bin/python3'
            fake.write_text('#!' + sys.executable + '\n' + '''import json, os, sys
with open(os.environ['TC140_CALLS'], 'a') as out:
    out.write(json.dumps(sys.argv[1:]) + '\\n')
if sys.argv[1] == 'scripts/anka_static_storage_regressions.py':
    sys.exit(int(os.environ['TC140_FOCUSED_STATUS']))
''')
            fake.chmod(0o755)
            log = root / 'calls.jsonl'
            env = dict(os.environ, PATH=str(root / 'bin') + os.pathsep + os.environ['PATH'],
                       TC140_CALLS=str(log), TC140_FOCUSED_STATUS=str(focused_status))
            result = subprocess.run([TEST_BASH, str(root / 'scripts/run.sh'), selector],
                                    env=env, capture_output=True, text=True)
            return result, [json.loads(line) for line in log.read_text().splitlines()]

    def test_focused_selector_skips_native_bootstrap_abi2_and_full_suite(self):
        result, calls = self.shell_calls('--regression-fixes-only')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual([call[0] for call in calls], [
            'scripts/test_anka110_static_storage_regressions.py',
            'scripts/test_anka110_execution_debug.py',
            'scripts/run-anka-debug.py',
            'scripts/anka_static_storage_regressions.py'])
        self.assertIn('--no-run', calls[2])

    def test_resume_adds_full_suite_only_after_focused_pass(self):
        result, calls = self.shell_calls('--resume-regressions')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(calls[-2], ['scripts/anka_static_storage_regressions.py'])
        self.assertEqual(calls[-1][calls[-1].index('--') + 1:],
                         ['cargo', 'test', '--release', '--lib', '--',
                          '--nocapture', '--test-threads=1'])
        self.assertFalse(any('--ignored' in call for call in calls))
        result, calls = self.shell_calls('--resume-regressions', focused_status=1)
        self.assertEqual(result.returncode, 1)
        self.assertEqual(calls[-1], ['scripts/anka_static_storage_regressions.py'])

    def test_complete_acceptance_runs_focused_checks_before_slow_guests(self):
        result, calls = self.shell_calls('--rust')
        self.assertEqual(result.returncode, 0, result.stderr)
        first = calls.index(['scripts/anka_static_storage_regressions.py'])
        for test in ('tc140_static_storage_stage3_guest', 'tc140_static_storage_real_service'):
            self.assertGreater(next(i for i, call in enumerate(calls) if test in call), first)

    def test_short_native_selector_still_runs_its_nonempty_check_set(self):
        result, calls = self.shell_calls('--entry-only')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual([call[0] for call in calls[:4]], [
            'scripts/test_anka110_static_storage_regressions.py',
            'scripts/test_anka110_linker_memory.py',
            'scripts/test_anka110_static_storage.py',
            'scripts/test_anka110_main_entry.py'])
        self.assertFalse(any('scripts/preflight-anka110-static-storage.py' in call for call in calls))
        self.assertTrue(any('tc140_entry_' in call for call in calls))


if __name__ == '__main__':
    unittest.main(verbosity=2)
