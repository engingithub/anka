#!/usr/bin/env python3
"""Real binary subprocess acceptance. Never builds Rust; uses fresh temp stores."""
import argparse
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
BINARY = None

class RuntimeChecks(unittest.TestCase):
    def command(self, *args, expected=0):
        cp = subprocess.run([str(BINARY), 'file-snapshots-demo', *map(str, args)],
                            capture_output=True, text=True, timeout=120)
        self.assertEqual(cp.returncode, expected, cp.stdout + cp.stderr)
        return cp

    def run_store(self, mode, directory, profile, expected=0):
        return self.command(mode, '--directory', directory, '--profile', profile,
                            '--lab-authority', expected=expected)

    def result(self, cp):
        return json.loads(cp.stdout.splitlines()[-1])

    def test_snapshot_lifecycle_and_fresh_process(self):
        with tempfile.TemporaryDirectory(prefix='anka fs129 ') as tmp:
            directory = Path(tmp) / 'store'
            profile = ROOT / 'config/ordinary-file-snapshots.conf'
            first = self.result(self.run_store('exercise', directory, profile))
            second = self.result(self.run_store('read', directory, profile))
            for r in (first, second):
                self.assertEqual(r['status'], 'passed')
                self.assertEqual((r['revision'], r['bytes'], r['versions']), (3, 6, 1))
                self.assertTrue(r['lab_authority'])
                self.assertFalse(r['guest_c'])
            self.assertEqual(first['owner_charged'], second['owner_charged'])
            self.assertLess(second['work_remaining'], first['work_remaining'])
            self.assertEqual([p.name for p in directory.glob('snapshot-*.bytes')],
                             ['snapshot-0000000000000003.bytes'])
            before = (directory / 'snapshots.record').read_bytes()
            self.run_store('exercise', directory, profile, expected=1)
            self.assertEqual((directory / 'snapshots.record').read_bytes(), before)

    def test_nondefault_capacities_and_exact_profile_reopen(self):
        with tempfile.TemporaryDirectory(prefix='anka fs129 ') as tmp:
            profile = Path(tmp) / 'small.conf'
            text = (ROOT / 'config/ordinary-file-snapshots.conf').read_text()
            text = text.replace('handles=8', 'handles=3').replace('operations=4', 'operations=2').replace('versions=16', 'versions=2')
            profile.write_text(text)
            directory = Path(tmp) / 'store'
            result = self.result(self.run_store('exercise', directory, profile))
            self.assertEqual((result['handles_capacity'], result['operations_capacity'], result['versions_capacity']), (3, 2, 2))
            self.run_store('read', directory, profile)
            before = (directory / 'snapshots.record').read_bytes()
            profile.write_text(text.replace('handles=3', 'handles=4'))
            self.run_store('read', directory, profile, expected=1)
            self.assertEqual((directory / 'snapshots.record').read_bytes(), before)

    def test_missing_authority_and_invalid_profile_do_not_provision(self):
        with tempfile.TemporaryDirectory(prefix='anka fs129 ') as tmp:
            directory = Path(tmp) / 'store'
            profile = Path(tmp) / 'bad.conf'
            profile.write_text('profile=anka-file-snapshots-v1\nhandles=0\n')
            self.command('exercise', '--directory', directory, '--profile', profile, expected=2)
            self.run_store('exercise', directory, profile, expected=1)
            self.assertFalse(directory.exists())

    def test_corrupt_head_is_not_disclosed(self):
        with tempfile.TemporaryDirectory(prefix='anka fs129 ') as tmp:
            directory = Path(tmp) / 'store'
            profile = ROOT / 'config/ordinary-file-snapshots.conf'
            self.run_store('exercise', directory, profile)
            (directory / 'snapshot-0000000000000003.bytes').write_bytes(b'BROKEN')
            cp = self.run_store('read', directory, profile, expected=1)
            self.assertNotIn('"status":"passed"', cp.stdout)

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--binary', type=Path, required=True)
    args = parser.parse_args()
    BINARY = args.binary.expanduser().resolve()
    if not BINARY.is_file():
        parser.error('--binary must be an existing laptop-built anka executable')
    unittest.main(argv=[__file__], verbosity=2)
