#!/usr/bin/env python3
"""Check laptop selection and failure propagation without invoking Rust."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / 'scripts/check-anka110-checked-addressing-runtime.sh'


class Runner(unittest.TestCase):
    def run_stub(self, args=(), fail='', override=None):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'scripts').mkdir()
            (root / 'bin').mkdir()
            (root / 'scripts/run.sh').write_bytes(SCRIPT.read_bytes())
            shim = root / 'bin/python3'
            shim.write_text('''#!/bin/sh
printf '%s|%s|%s\n' "$*" "$ANKA_COMPILER_STORAGE_CONFIG" "$CARGO_TARGET_DIR" >> "$CA_CALLS"
if [ -n "$CA_FAIL" ]; then
    case "$*" in *"$CA_FAIL"*) exit 101;; esac
fi
exit 0
''')
            shim.chmod(0o755)
            env = dict(os.environ, PATH=str(root / 'bin') + os.pathsep + os.environ['PATH'],
                       CA_CALLS=str(root / 'calls'), CA_FAIL=fail)
            for key in ('ANKA_COMPILER_STORAGE_CONFIG', 'CARGO_TARGET_DIR'):
                env.pop(key, None)
                if override is not None:
                    env[key] = override
            result = subprocess.run(['bash', str(root / 'scripts/run.sh'), *args],
                                    env=env, capture_output=True, text=True)
            path = root / 'calls'
            return result, path.read_text().splitlines() if path.exists() else [], str(root)

    def test_default_and_focused_compile_all_tests_before_core_and_mapping_checks(self):
        for args in ((), ('--focused',)):
            result, calls, _ = self.run_stub(args)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(len(calls), 3)
            self.assertIn('--no-run', calls[0])
            self.assertIn('anka64::core::', calls[1])
            self.assertIn('anka64::os::tests::p84b', calls[2])
            self.assertFalse(any('--ignored' in c or 'regressions.log' in c for c in calls))

    def test_full_regression_is_an_explicit_separate_selection(self):
        result, calls, _ = self.run_stub(('--full-regression',))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(len(calls), 2)
        self.assertIn('--no-run', calls[0])
        self.assertIn('regressions.log -- cargo test --release --lib -- --nocapture --test-threads=1', calls[1])
        self.assertNotIn('--ignored', calls[1])

    def test_failure_stops_before_later_work(self):
        for marker, count in (('build.log', 1), ('core.log', 2)):
            result, calls, _ = self.run_stub(fail=marker)
            self.assertEqual(result.returncode, 101)
            self.assertEqual(len(calls), count)
            self.assertNotIn('checks completed', result.stdout)

    def test_explicit_policies_and_build_directory_are_preserved(self):
        for value in (None, '/operator/chosen-policy', ''):
            result, calls, root = self.run_stub(override=value)
            self.assertEqual(result.returncode, 0, result.stderr)
            for call in calls:
                _, storage, target = call.split('|')
                self.assertEqual(storage, root + '/config/compiler-storage-large.conf' if value is None else value)
                self.assertEqual(target, root + '/target/target-headers-build' if value is None else value)

    def test_invalid_selection_does_no_work(self):
        for args in (('--accidental-all',), ('--focused', 'extra')):
            result, calls, _ = self.run_stub(args)
            self.assertEqual(result.returncode, 2)
            self.assertEqual(calls, [])


if __name__ == '__main__':
    unittest.main(verbosity=2)
