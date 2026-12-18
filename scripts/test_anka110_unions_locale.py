#!/usr/bin/env python3
"""TC142 fixture, source-pin and runner tests. No Rust invocation."""
import importlib.util
import json
import os
from pathlib import Path
import string
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('tc142_generate', ROOT / 'scripts/generate-anka110-unions-locale.py')
generate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(generate)


class ContractChecks(unittest.TestCase):
    def test_generated_files_match_reviewable_cases(self):
        subprocess.run(['python3', str(ROOT / 'scripts/generate-anka110-unions-locale.py'), '--check'], check=True)

    def test_empty_duplicate_cases_refused(self):
        for cases in ([], [{'name': 'x', 'assert': 'true'}] * 2,
                      [{'name': '', 'assert': 'true'}]):
            with self.assertRaises(ValueError):
                generate.render('any', cases)

    def test_byte_class_masks_cover_all_256_inputs(self):
        cases = json.loads((ROOT / 'docs/UNIONS_LOCALE_CASES.json').read_text())['families']['character_classes']
        groups = {
            'CXAlnum': string.ascii_letters + string.digits, 'CXAlpha': string.ascii_letters,
            'CXBlank': '\t ', 'CXControl': ''.join(map(chr, range(32))) + chr(127),
            'CXDigit': string.digits, 'CXGraph': string.ascii_letters + string.digits + string.punctuation,
            'CXLower': string.ascii_lowercase, 'CXPrint': string.ascii_letters + string.digits + string.punctuation + ' ',
            'CXPunct': string.punctuation, 'CXSpace': ' \t\n\r\v\f', 'CXUpper': string.ascii_uppercase,
            'CXXdigit': string.hexdigits,
        }
        by_name = {case['name']: case['assert'] for case in cases}
        for name, chars in groups.items():
            for block in range(4):
                mask = sum(1 << bit for bit in range(64) if chr(block * 64 + bit) in chars)
                self.assertIn('bvlshr(cf_u(%d),i)' % mask,
                              by_name[name + ' complete byte block ' + str(block)])

    def test_source_pins_match_dependency_lock(self):
        manifest = json.loads((ROOT / 'docs/UNIONS_LOCALE_SOURCE_INVENTORY.json').read_text())
        lock = json.loads((ROOT / 'third_party/dependencies.lock.json').read_text())
        for name, record in manifest['archives'].items():
            for key, value in record.items():
                self.assertEqual(value, lock['archives'][name][key])
        self.assertEqual(len(manifest['files']), 36)
        for record in manifest['files'].values():
            self.assertRegex(record['sha256'], r'^[0-9a-f]{64}$')
            self.assertGreater(record['bytes'], 0)
            if record['unicode_versions']:
                self.assertEqual(record['unicode_versions'], ['17.0.0'])

    def test_real_table_exceeds_old_array_boundary(self):
        manifest = json.loads((ROOT / 'docs/UNIONS_LOCALE_SOURCE_INVENTORY.json').read_text())
        arrays = manifest['files']['nano/lib/unicase/tolower.h']['table_arrays']
        leaf = next(row for row in arrays if row['field'] == 'level3')
        self.assertEqual(leaf['elements'], 4736)
        self.assertEqual(leaf['target_storage_bytes'], 37888)

    def test_contract_does_not_enable_unimplemented_headers(self):
        contract = json.loads((ROOT / 'config/unions-locale-contract.json').read_text())
        self.assertEqual(contract['status'], 'formal-only; not consumed by the current runtime')
        self.assertFalse(contract['unicode']['host_fallback'])
        self.assertFalse(contract['target_abi']['mbstate_t']['live_pointers'])
        self.assertEqual(contract['target_abi']['mbstate_t']['size_bytes'], 64)
        self.assertEqual(contract['unicode']['bitmap_payload_bits'], 32)

    def run_script(self, args=(), fail='', settings=None):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'scripts').mkdir()
            (root / 'bin').mkdir()
            script = root / 'scripts/run.sh'
            script.write_bytes((ROOT / 'scripts/check-anka110-unions-locale.sh').read_bytes())
            shim = root / 'bin/python3'
            shim.write_text('''#!/bin/sh
printf '%s\n' "$*" >> "$TC142_CALLS"
if [ -n "$TC142_FAIL" ]; then
    case "$*" in *"$TC142_FAIL"*) exit 91;; esac
fi
exit 0
''')
            shim.chmod(0o755)
            env = dict(os.environ, PATH=str(root / 'bin') + os.pathsep + os.environ['PATH'],
                       TC142_CALLS=str(root / 'calls'), TC142_FAIL=fail,
                       KLEIS_BIN='/operator/kleis', KLEIS_ROOT='/operator/root', KLEIS_TIMEOUT_SECS='217')
            env.update(settings or {})
            result = subprocess.run(['bash', str(script), *args], env=env, capture_output=True, text=True)
            calls = (root / 'calls').read_text().splitlines() if (root / 'calls').exists() else []
            return result, calls

    def test_runner_selected_solver_deadline_reaches_gate(self):
        result, calls = self.run_script()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(len(calls), 4)
        self.assertIn('--check', calls[0])
        self.assertIn('--only-unions-locale', calls[-1])
        self.assertIn('--kleis /operator/kleis', calls[-1])
        self.assertIn('--timeout 217', calls[-1])
        self.assertIn('--kleis-root /operator/root', calls[-1])
        self.assertFalse(any('cargo' in call for call in calls))

    def test_runner_failure_does_not_reach_solver(self):
        result, calls = self.run_script(fail='generate-anka110')
        self.assertEqual(result.returncode, 91)
        self.assertEqual(len(calls), 1)
        self.assertNotIn('formal checks passed', result.stdout)

    def test_runner_invalid_selector_does_no_work(self):
        result, calls = self.run_script(args=('--all-rust',))
        self.assertEqual(result.returncode, 2)
        self.assertEqual(calls, [])


if __name__ == '__main__':
    unittest.main(verbosity=2)
