#!/usr/bin/env python3
"""Gate routing and fail-closed output checks; no Rust, Podman or solver required.

The actual SU115 theories must also be run with check-anka109-gates.py.
These tests exercise runner behavior, not the truth of formal assertions.
"""
import contextlib
import importlib.util
import io
from pathlib import Path
import re
import subprocess
import sys
import unittest
from unittest.mock import patch

spec = importlib.util.spec_from_file_location('anka_gates', Path(__file__).with_name('check-anka109-gates.py'))
gates = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gates)


class Checks(unittest.TestCase):
    def invoke(self, selection=('--only-provider-checkpoint',), fault=None):
        calls = []
        def child(argv, **kwargs):
            path = Path(argv[2]); calls.append(path.name)
            names = re.findall(r'^example\s+"([^"]+)"', path.read_text(), re.MULTILINE)
            count = len(names)
            hostile = path.stem.endswith('_false_witnesses')
            if fault == 'timeout':
                raise subprocess.TimeoutExpired(argv, kwargs['timeout'])
            if hostile:
                output = ('Assertion disproved by Z3.\n' * count +
                          f'0/{count} examples passed ({count} failed)')
                code = 1
                if fault == 'missing_disproof': output = output.replace('Assertion disproved by Z3.\n', '', 1)
                if fault == 'hostile_success_exit': code = 0
            else:
                output = f'✅ {count} examples passed'
                code = 0
                if fault == 'zero_examples': output = '✅ 0 examples passed'
            if fault == 'unknown': output += '\nAssertion unknown'
            if fault == 'parse_error': output += '\nparse error'
            if fault == 'import_error': output += '\nimport error'
            if fault == 'positive_exit' and not hostile: code = 1
            if fault == 'wrong_count' and not hostile: output = f'✅ {count + 1} examples passed'
            if fault == 'extra_disproof' and hostile: output += '\nAssertion disproved by Z3.'
            return subprocess.CompletedProcess(argv, code, output, '')
        with patch.object(sys, 'argv', ['gate', *selection]), patch.dict('os.environ', {}, clear=True), \
             patch.object(gates.subprocess, 'run', side_effect=child), \
             contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            result = gates.main()
        return result, calls

    def test_selector_runs_only_the_two_enrollment_files(self):
        result, calls = self.invoke()
        self.assertEqual(result, 0)
        self.assertEqual(calls, ['anka110_provider_checkpoint.kleis', 'anka110_provider_checkpoint_false_witnesses.kleis'])

    def test_default_sweep_contains_enrollment_pair_once(self):
        result, calls = self.invoke(selection=())
        self.assertEqual(result, 0)
        for name in ('anka110_provider_checkpoint.kleis', 'anka110_provider_checkpoint_false_witnesses.kleis'):
            self.assertEqual(calls.count(name), 1)
        self.assertIn('anka110_local_grants.kleis', calls)

    def test_unknown_fails_even_with_success_summary(self):
        self.assertEqual(self.invoke(fault='unknown')[0], 1)

    def test_parse_error_fails_even_with_success_summary(self):
        self.assertEqual(self.invoke(fault='parse_error')[0], 1)

    def test_missing_disproof_fails(self):
        self.assertEqual(self.invoke(fault='missing_disproof')[0], 1)

    def test_hostile_success_exit_cannot_pass(self):
        self.assertEqual(self.invoke(fault='hostile_success_exit')[0], 1)

    def test_zero_examples_cannot_pass(self):
        self.assertEqual(self.invoke(fault='zero_examples')[0], 1)

    def test_timeout_fails(self):
        self.assertEqual(self.invoke(fault='timeout')[0], 1)

    def test_import_error_fails(self):
        self.assertEqual(self.invoke(fault='import_error')[0], 1)

    def test_positive_nonzero_exit_fails(self):
        self.assertEqual(self.invoke(fault='positive_exit')[0], 1)

    def test_wrong_positive_count_fails(self):
        self.assertEqual(self.invoke(fault='wrong_count')[0], 1)

    def test_extra_disproof_fails(self):
        self.assertEqual(self.invoke(fault='extra_disproof')[0], 1)

    def test_duplicate_witness_names_fail_before_execution(self):
        with patch.object(Path, 'read_text', return_value='example "duplicate" {}\nexample "duplicate" {}\n'):
            result, calls = self.invoke()
        self.assertEqual(result, 1)
        self.assertEqual(calls, [])

    def test_positive_hostile_pairs_are_exact_negations(self):
        root = Path(__file__).resolve().parents[1] / 'theories'
        positive = (root / 'anka110_provider_checkpoint.kleis').read_text()
        hostile = (root / 'anka110_provider_checkpoint_false_witnesses.kleis').read_text()
        good = re.findall(r'^example "([^"\n]+)" \{ assert\((.*)\) \}$', positive, re.MULTILINE)
        bad = re.findall(r'^example "forbidden: ([^"\n]+)" \{ assert\(¬\((.*)\)\) \}$', hostile, re.MULTILINE)
        self.assertTrue(good)
        self.assertEqual(good, bad)
        self.assertNotRegex(positive, r'(?m)^\s*axiom\b')

    def test_both_theory_files_receive_default_long_timeout(self):
        observed = []
        def record(*args, **kwargs):
            observed.append(kwargs.get('timeout'))
            raise subprocess.TimeoutExpired(args[0], kwargs['timeout'])
        with patch.object(sys, 'argv', ['gate', '--only-provider-checkpoint']), \
             patch.object(gates.subprocess, 'run', side_effect=record), \
             contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(gates.main(), 1)
        self.assertEqual(observed, [1800, 1800])

    def test_both_theory_files_receive_explicit_timeout(self):
        observed = []
        def record(*args, **kwargs):
            observed.append(kwargs.get('timeout'))
            raise subprocess.TimeoutExpired(args[0], kwargs['timeout'])
        with patch.object(sys, 'argv', ['gate', '--only-provider-checkpoint', '--timeout', '23']), \
             patch.object(gates.subprocess, 'run', side_effect=record), \
             contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(gates.main(), 1)
        self.assertEqual(observed, [23, 23])


if __name__ == '__main__':
    unittest.main(verbosity=2)
