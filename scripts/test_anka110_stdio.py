#!/usr/bin/env python3
"""TC145 witness integrity and fail-closed gate checks (Python 3.9 compatible).

Mocked solver replies test the gate, not the mathematics. The real Kleis gate
is a separate mandatory step in check-anka110-stdio.sh.
"""
import contextlib
import copy
import importlib.util
import io
import json
from pathlib import Path
import re
import subprocess
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


generator = module('stdio_generator', ROOT / 'scripts/generate-anka110-stdio.py')
gate = module('stdio_gate', ROOT / 'scripts/check-anka109-gates.py')


class StdioChecks(unittest.TestCase):
    def setUp(self):
        self.doc = json.loads((ROOT / 'docs/STDIO_FORMATTING_CASES.json').read_text())

    def run_gate(self, arguments=None, response=None, stub=None):
        calls = []

        def execute(argv, **kwargs):
            path = Path(argv[-1])
            calls.append((path.name, kwargs))
            count = len(re.findall(r'^example\s+"([^"]+)"', path.read_text(), re.M))
            hostile = path.stem.endswith('_false_witnesses')
            if response is not None:
                bad = response(argv, count, hostile)
                if bad is not None:
                    return bad
            if hostile:
                return subprocess.CompletedProcess(argv, 1,
                    'Assertion disproved by Z3.\n' * count +
                    '0/{} examples passed ({} failed)'.format(count, count), '')
            return subprocess.CompletedProcess(argv, 0, '✅ {} examples passed'.format(count), '')

        with contextlib.ExitStack() as stack:
            stack.enter_context(patch.object(sys, 'argv', ['gate'] + (['--only-stdio'] if arguments is None else arguments)))
            stack.enter_context(patch.dict(gate.os.environ, {'KLEIS_ROOT': ''}))
            stack.enter_context(patch.object(gate.subprocess, 'run', side_effect=execute))
            stack.enter_context(contextlib.redirect_stdout(io.StringIO()))
            stack.enter_context(contextlib.redirect_stderr(io.StringIO()))
            if stub is not None:
                stack.enter_context(patch.object(Path, 'read_text', return_value=stub))
            result = gate.main()
        return result, calls

    def test_generated_pairs_are_exact_unique_and_nonempty(self):
        families = generator.validate(self.doc)
        self.assertEqual(gate.STDIO_FORMATTING_PAIRS, tuple('anka110_' + f for f in generator.FAMILIES))
        for f, rows in families.items():
            for hostile in (False, True):
                path = ROOT / 'theories' / ('anka110_' + f + ('_false_witnesses' if hostile else '') + '.kleis')
                self.assertEqual(path.read_text(), generator.render(f, rows, hostile))

    def test_malformed_case_manifests_are_rejected(self):
        first, second = generator.FAMILIES[:2]
        changes = []
        d = copy.deepcopy(self.doc); del d['families'][first]; changes.append(d)
        d = copy.deepcopy(self.doc); d['families']['unknown'] = []; changes.append(d)
        d = copy.deepcopy(self.doc); d['families'][first] = []; changes.append(d)
        d = copy.deepcopy(self.doc); d['families'][first][0]['assert'] = ' '; changes.append(d)
        d = copy.deepcopy(self.doc); d['families'][second][0]['name'] = d['families'][first][0]['name']; changes.append(d)
        d = copy.deepcopy(self.doc); d['families'][first][0]['name'] = 'unescaped"name'; changes.append(d)
        d = copy.deepcopy(self.doc); d['schema_version'] = 2; changes.append(d)
        for d in changes:
            with self.assertRaises(ValueError):
                generator.validate(d)

    def test_selector_is_exact_exclusive_and_default_registration_once(self):
        result, calls = self.run_gate()
        expected = [s + suffix + '.kleis' for s in gate.STDIO_FORMATTING_PAIRS for suffix in ('', '_false_witnesses')]
        self.assertEqual(result, 0)
        self.assertEqual([n for n, _ in calls], expected)
        result, calls = self.run_gate(arguments=[], stub='example "stub" { assert(true) }')
        self.assertEqual(result, 0)
        for name in expected:
            self.assertEqual([n for n, _ in calls].count(name), 1)
        for other in ('--only-calls', '--only-nano-adapters', '--only-unions-locale'):
            with self.assertRaises(SystemExit):
                self.run_gate(arguments=['--only-stdio', other])

    def test_each_pair_requires_complete_explicit_evidence(self):
        for stem in gate.STDIO_FORMATTING_PAIRS:
            for bad in ('positive', 'missing', 'unknown', 'import', 'parse', 'generic', 'zero-hostile', 'timeout'):
                with self.subTest(stem=stem, bad=bad):
                    def response(argv, count, hostile):
                        name = Path(argv[-1]).stem
                        if name not in (stem, stem + '_false_witnesses'):
                            return None
                        if bad == 'timeout':
                            raise subprocess.TimeoutExpired(argv, 1)
                        if bad in ('import', 'parse'):
                            return subprocess.CompletedProcess(argv, 0, '✅ {} examples passed'.format(count), bad + ' error')
                        if not hostile and bad == 'positive':
                            return subprocess.CompletedProcess(argv, 0, '✅ {} examples passed'.format(count - 1), '')
                        if hostile:
                            if bad == 'unknown':
                                out = 'Assertion unknown\n'
                            elif bad == 'generic':
                                out = 'runtime exception\n'
                            else:
                                out = 'Assertion disproved by Z3.\n' * (count - 1 if bad == 'missing' else count)
                            out += '0/{} examples passed ({} failed)'.format(count, count)
                            return subprocess.CompletedProcess(argv, 0 if bad == 'zero-hostile' else 1, out, '')
                        return None
                    self.assertEqual(self.run_gate(response=response)[0], 1)

    def test_missing_binary_never_becomes_a_pass(self):
        def response(argv, count, hostile):
            raise FileNotFoundError('selected Kleis is missing')
        self.assertEqual(self.run_gate(response=response)[0], 1)

    def test_empty_and_duplicate_witnesses_refuse_before_solver(self):
        for source in ('', 'example "same" {}\nexample "same" {}'):
            result, calls = self.run_gate(stub=source)
            self.assertEqual(result, 1)
            self.assertEqual(calls, [])

    def test_timeout_is_configurable_and_invalid_values_refuse(self):
        result, calls = self.run_gate(arguments=['--only-stdio', '--timeout', '321'])
        self.assertEqual(result, 0)
        self.assertTrue(all(options['timeout'] == 321 for _, options in calls))
        for value in ('0', '-1', 'bad'):
            with self.assertRaises(SystemExit):
                self.run_gate(arguments=['--only-stdio', '--timeout', value])

    def test_check_is_read_only_and_stale_output_refused(self):
        paths = [ROOT / 'theories' / (s + suffix + '.kleis') for s in gate.STDIO_FORMATTING_PAIRS for suffix in ('', '_false_witnesses')]
        before = {p: (p.read_bytes(), p.stat().st_mtime_ns) for p in paths}
        subprocess.run([sys.executable, str(ROOT / 'scripts/generate-anka110-stdio.py'), '--check'], check=True)
        self.assertEqual(before, {p: (p.read_bytes(), p.stat().st_mtime_ns) for p in paths})
        real_read = Path.read_text
        with patch.object(sys, 'argv', ['generate', '--check']), patch.object(Path, 'read_text', lambda p, *a, **k: 'stale' if p == paths[0] else real_read(p, *a, **k)):
            with self.assertRaises(SystemExit):
                generator.main()

    def test_invalid_runner_selector_stops_before_tools(self):
        result = subprocess.run(['bash', str(ROOT / 'scripts/check-anka110-stdio.sh'), '--full-regression'], capture_output=True, text=True)
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, '')
        self.assertIn('Usage:', result.stderr)

    def test_contracts_have_no_axioms_or_assumed_success(self):
        paths = [ROOT / 'theories' / (s + '_core.kleis') for s in gate.STDIO_FORMATTING_PAIRS]
        paths.append(ROOT / 'theories/anka110_stdio_core.kleis')
        for path in paths:
            source = '\n'.join(line.split('//', 1)[0] for line in path.read_text().splitlines())
            self.assertIsNone(re.search(r'\b(?:axiom|assume)\b', source), str(path))


if __name__ == '__main__':
    unittest.main(verbosity=2)
