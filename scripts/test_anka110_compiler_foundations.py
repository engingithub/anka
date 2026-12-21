#!/usr/bin/env python3
"""CF119 gate wiring/fail-closed checks. Mocked output is not Kleis evidence.

Run the real --only-compiler-foundations gate separately to verify the theories.
These tests create no installation state and invoke no compiler or live service.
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

RUNNER = Path(__file__).with_name('check-anka109-gates.py')
spec = importlib.util.spec_from_file_location('compiler_gate', RUNNER)
gate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gate)


class GateChecks(unittest.TestCase):
    def run_gate(self, response=None, arguments=None, stub_source=None):
        calls = []

        def execute(argv, **kwargs):
            path = Path(argv[-1])
            calls.append(path.name)
            count = len(re.findall(r'^example\s+"([^"]+)"', path.read_text(), re.M))
            hostile = path.stem.endswith('_false_witnesses')
            if response:
                return response(argv, count, hostile)
            if hostile:
                return subprocess.CompletedProcess(argv, 1,
                    'Assertion disproved by Z3.\n' * count +
                    f'0/{count} examples passed ({count} failed)', '')
            return subprocess.CompletedProcess(argv, 0, f'✅ {count} examples passed', '')

        args = arguments if arguments is not None else ['--only-compiler-foundations']
        with contextlib.ExitStack() as stack:
            stack.enter_context(patch.object(sys, 'argv', [str(RUNNER)] + args))
            stack.enter_context(patch.dict(gate.os.environ, {'KLEIS_ROOT': ''}))
            stack.enter_context(patch.object(gate.subprocess, 'run', side_effect=execute))
            stack.enter_context(contextlib.redirect_stdout(io.StringIO()))
            stack.enter_context(contextlib.redirect_stderr(io.StringIO()))
            if stub_source is not None:
                stack.enter_context(patch.object(Path, 'read_text', return_value=stub_source))
            result = gate.main()
        return result, calls

    def test_calls_selector_is_exact_exclusive_and_registered_once(self):
        result, calls = self.run_gate(arguments=['--only-calls'])
        expected = [n + suffix + '.kleis' for n in gate.CALL_PAIRS
                    for suffix in ('', '_false_witnesses')]
        self.assertEqual(result, 0)
        self.assertEqual(calls, expected)
        result, calls = self.run_gate(arguments=[], stub_source='example "stub" { assert(true) }')
        self.assertEqual(result, 0)
        for name in expected: self.assertEqual(calls.count(name), 1)
        with self.assertRaises(SystemExit):
            self.run_gate(arguments=['--only-calls', '--only-unions-locale'])

    def test_each_calls_pair_requires_complete_explicit_evidence(self):
        for stem in gate.CALL_PAIRS:
            for bad in ('positive', 'missing', 'unknown', 'import', 'parse', 'timeout'):
                with self.subTest(stem=stem, bad=bad):
                    def reply(argv, count, hostile):
                        target = Path(argv[-1]).name.startswith(stem + '.') or Path(argv[-1]).stem == stem + '_false_witnesses'
                        if target and bad == 'timeout': raise subprocess.TimeoutExpired(argv, 1)
                        if target and bad in ('import', 'parse'):
                            return subprocess.CompletedProcess(argv, 0, f'✅ {count} examples passed', bad + ' error')
                        if not hostile:
                            n = count - 1 if target and bad == 'positive' else count
                            return subprocess.CompletedProcess(argv, 0, f'✅ {n} examples passed', '')
                        n = count - 1 if target and bad == 'missing' else count
                        out = 'Assertion unknown' if target and bad == 'unknown' else 'Assertion disproved by Z3.\n' * n
                        return subprocess.CompletedProcess(argv, 1, out + f'\n0/{count} examples passed ({count} failed)', '')
                    self.assertEqual(self.run_gate(reply, arguments=['--only-calls'])[0], 1)

    def test_calls_empty_duplicate_and_invalid_timeout_are_refused(self):
        for source in ('', 'example "same" {}\nexample "same" {}'):
            result, calls = self.run_gate(arguments=['--only-calls'], stub_source=source)
            self.assertEqual(result, 1)
            self.assertEqual(calls, [])
        for timeout in ('0', '-1', 'bad'):
            with self.assertRaises(SystemExit):
                self.run_gate(arguments=['--only-calls', '--timeout', timeout])

    def test_compact_selector_is_exact_exclusive_and_registered_once(self):
        result, calls = self.run_gate(arguments=['--only-compact-emission'])
        expected = [n + suffix + '.kleis' for n in gate.COMPACT_EMISSION_PAIRS
                    for suffix in ('', '_false_witnesses')]
        self.assertEqual(result, 0)
        self.assertEqual(calls, expected)
        result, calls = self.run_gate(arguments=[], stub_source='example "stub" { assert(true) }')
        self.assertEqual(result, 0)
        for name in expected: self.assertEqual(calls.count(name), 1)
        with self.assertRaises(SystemExit):
            self.run_gate(arguments=['--only-compact-emission', '--only-unions-locale'])

    def test_each_compact_pair_requires_complete_explicit_evidence(self):
        for stem in gate.COMPACT_EMISSION_PAIRS:
            for bad in ('positive', 'missing', 'unknown', 'import', 'parse', 'timeout'):
                with self.subTest(stem=stem, bad=bad):
                    def reply(argv, count, hostile):
                        target = Path(argv[-1]).name.startswith(stem + '.') or Path(argv[-1]).stem == stem + '_false_witnesses'
                        if target and bad == 'timeout': raise subprocess.TimeoutExpired(argv, 1)
                        if target and bad in ('import', 'parse'):
                            return subprocess.CompletedProcess(argv, 0, f'✅ {count} examples passed', bad + ' error')
                        if not hostile:
                            n = count - 1 if target and bad == 'positive' else count
                            return subprocess.CompletedProcess(argv, 0, f'✅ {n} examples passed', '')
                        n = count - 1 if target and bad == 'missing' else count
                        out = 'Assertion unknown' if target and bad == 'unknown' else 'Assertion disproved by Z3.\n' * n
                        return subprocess.CompletedProcess(argv, 1, out + f'\n0/{count} examples passed ({count} failed)', '')
                    self.assertEqual(self.run_gate(reply, arguments=['--only-compact-emission'])[0], 1)

    def test_compact_empty_duplicate_and_invalid_timeout_are_refused(self):
        for source in ('', 'example "same" {}\nexample "same" {}'):
            result, calls = self.run_gate(arguments=['--only-compact-emission'], stub_source=source)
            self.assertEqual(result, 1)
            self.assertEqual(calls, [])
        for timeout in ('0', '-1', 'bad'):
            with self.assertRaises(SystemExit):
                self.run_gate(arguments=['--only-compact-emission', '--timeout', timeout])

    def test_selects_exactly_three_positive_hostile_pairs(self):
        result, calls = self.run_gate()
        expected = [name + suffix + '.kleis'
                    for name in gate.COMPILER_FOUNDATION_PAIRS
                    for suffix in ('', '_false_witnesses')]
        self.assertEqual(result, 0)
        self.assertEqual(calls, expected)

    def test_default_sweep_includes_new_pairs_once(self):
        result, calls = self.run_gate(arguments=[], stub_source='example "stub" { assert(true) }')
        self.assertEqual(result, 0)
        for stem in gate.COMPILER_FOUNDATION_PAIRS:
            self.assertEqual(calls.count(stem + '.kleis'), 1)
            self.assertEqual(calls.count(stem + '_false_witnesses.kleis'), 1)

    def test_comment_selector_and_default_sweep_include_exact_pair(self):
        result, calls = self.run_gate(arguments=['--only-compiler-comments'])
        expected = [name + suffix + '.kleis' for name in gate.COMPILER_COMMENT_PAIRS
                    for suffix in ('', '_false_witnesses')]
        self.assertEqual(result, 0)
        self.assertEqual(calls, expected)
        result, calls = self.run_gate(arguments=[], stub_source='example "stub" { assert(true) }')
        self.assertEqual(result, 0)
        for name in expected:
            self.assertEqual(calls.count(name), 1)
        with self.assertRaises(SystemExit):
            self.run_gate(arguments=['--only-compiler-comments', '--only-compiler-foundations'])

    def test_comment_selector_rejects_incomplete_or_unknown_proof(self):
        for bad in ('unknown', 'missing', 'import'):
            def reply(argv, count, hostile):
                if bad == 'import':
                    return subprocess.CompletedProcess(argv, 0, f'✅ {count} examples passed', 'import error')
                if not hostile:
                    return subprocess.CompletedProcess(argv, 0, f'✅ {count} examples passed', '')
                output = 'Assertion unknown' if bad == 'unknown' else 'Assertion disproved by Z3.\n' * (count-1)
                return subprocess.CompletedProcess(argv, 1, output + f'\n0/{count} examples passed ({count} failed)', '')
            self.assertEqual(self.run_gate(reply, arguments=['--only-compiler-comments'])[0], 1)

    def test_bootstrap_table_selector_is_exact_and_registered_once(self):
        result,calls=self.run_gate(arguments=['--only-bootstrap-tables'])
        expected=[name+suffix+'.kleis' for name in gate.BOOTSTRAP_TABLE_PAIRS
                  for suffix in ('','_false_witnesses')]
        self.assertEqual(result,0);self.assertEqual(calls,expected)
        result,calls=self.run_gate(arguments=[],stub_source='example "stub" { assert(true) }')
        self.assertEqual(result,0)
        for name in expected:self.assertEqual(calls.count(name),1)
        with self.assertRaises(SystemExit):
            self.run_gate(arguments=['--only-bootstrap-tables','--only-compiler-comments'])

    def test_bootstrap_table_unknown_is_not_accepted(self):
        def reply(argv,count,hostile):
            if not hostile:return subprocess.CompletedProcess(argv,0,f'✅ {count} examples passed','')
            return subprocess.CompletedProcess(argv,1,
                f'Assertion unknown\n0/{count} examples passed ({count} failed)','')
        self.assertEqual(self.run_gate(reply,arguments=['--only-bootstrap-tables'])[0],1)

    def test_short_circuit_selector_is_exact_exclusive_and_registered(self):
        result,calls=self.run_gate(arguments=['--only-short-circuit'])
        expected=[name+suffix+'.kleis' for name in gate.SHORT_CIRCUIT_PAIRS
                  for suffix in ('','_false_witnesses')]
        self.assertEqual(result,0);self.assertEqual(calls,expected)
        result,calls=self.run_gate(arguments=[],stub_source='example "stub" { assert(true) }')
        self.assertEqual(result,0)
        for name in expected:self.assertEqual(calls.count(name),1)
        with self.assertRaises(SystemExit):
            self.run_gate(arguments=['--only-short-circuit','--only-bootstrap-tables'])

    def test_short_circuit_unknown_cannot_pass(self):
        def reply(argv,count,hostile):
            if not hostile:return subprocess.CompletedProcess(argv,0,f'✅ {count} examples passed','')
            return subprocess.CompletedProcess(argv,1,f'Assertion unknown\n0/{count} examples passed ({count} failed)','')
        self.assertEqual(self.run_gate(reply,arguments=['--only-short-circuit'])[0],1)

    def test_main_entry_selector_is_exact_exclusive_and_registered(self):
        result,calls=self.run_gate(arguments=['--only-main-entry'])
        expected=[name+suffix+'.kleis' for name in gate.MAIN_ENTRY_PAIRS
                  for suffix in ('','_false_witnesses')]
        self.assertEqual(result,0);self.assertEqual(calls,expected)
        result,calls=self.run_gate(arguments=[],stub_source='example "stub" { assert(true) }')
        self.assertEqual(result,0)
        for name in expected:self.assertEqual(calls.count(name),1)
        with self.assertRaises(SystemExit):
            self.run_gate(arguments=['--only-main-entry','--only-bootstrap-tables'])

    def test_main_entry_unknown_cannot_pass(self):
        def reply(argv,count,hostile):
            if not hostile:return subprocess.CompletedProcess(argv,0,f'✅ {count} examples passed','')
            return subprocess.CompletedProcess(argv,1,f'Assertion unknown\n0/{count} examples passed ({count} failed)','')
        self.assertEqual(self.run_gate(reply,arguments=['--only-main-entry'])[0],1)

    def test_subscript_selector_is_exact_exclusive_and_registered(self):
        result,calls=self.run_gate(arguments=['--only-subscript'])
        expected=[name+suffix+'.kleis' for name in gate.SUBSCRIPT_PAIRS
                  for suffix in ('','_false_witnesses')]
        self.assertEqual(result,0);self.assertEqual(calls,expected)
        result,calls=self.run_gate(arguments=[],stub_source='example "stub" { assert(true) }')
        self.assertEqual(result,0)
        for name in expected:self.assertEqual(calls.count(name),1)
        with self.assertRaises(SystemExit):
            self.run_gate(arguments=['--only-subscript','--only-bootstrap-tables'])

    def test_subscript_unknown_cannot_pass(self):
        def reply(argv,count,hostile):
            if not hostile:return subprocess.CompletedProcess(argv,0,f'✅ {count} examples passed','')
            return subprocess.CompletedProcess(argv,1,f'Assertion unknown\n0/{count} examples passed ({count} failed)','')
        self.assertEqual(self.run_gate(reply,arguments=['--only-subscript'])[0],1)

    def test_unary_minus_selector_is_exact_exclusive_and_registered(self):
        result,calls=self.run_gate(arguments=['--only-unary-minus'])
        expected=[name+suffix+'.kleis' for name in gate.UNARY_MINUS_PAIRS
                  for suffix in ('','_false_witnesses')]
        self.assertEqual(result,0);self.assertEqual(calls,expected)
        result,calls=self.run_gate(arguments=[],stub_source='example "stub" { assert(true) }')
        self.assertEqual(result,0)
        for name in expected:self.assertEqual(calls.count(name),1)
        with self.assertRaises(SystemExit):
            self.run_gate(arguments=['--only-unary-minus','--only-bootstrap-tables'])

    def test_unary_minus_unknown_cannot_pass(self):
        def reply(argv,count,hostile):
            if not hostile:return subprocess.CompletedProcess(argv,0,f'✅ {count} examples passed','')
            return subprocess.CompletedProcess(argv,1,f'Assertion unknown\n0/{count} examples passed ({count} failed)','')
        self.assertEqual(self.run_gate(reply,arguments=['--only-unary-minus'])[0],1)

    def test_comparisons_selector_is_exact_exclusive_and_registered(self):
        result,calls=self.run_gate(arguments=['--only-comparisons'])
        expected=[name+suffix+'.kleis' for name in gate.COMPARISON_PAIRS
                  for suffix in ('','_false_witnesses')]
        self.assertEqual(result,0);self.assertEqual(calls,expected)
        result,calls=self.run_gate(arguments=[],stub_source='example "stub" { assert(true) }')
        self.assertEqual(result,0)
        for name in expected:self.assertEqual(calls.count(name),1)
        with self.assertRaises(SystemExit):
            self.run_gate(arguments=['--only-comparisons','--only-bootstrap-tables'])

    def test_comparisons_unknown_cannot_pass(self):
        def reply(argv,count,hostile):
            if not hostile:return subprocess.CompletedProcess(argv,0,f'✅ {count} examples passed','')
            return subprocess.CompletedProcess(argv,1,f'Assertion unknown\n0/{count} examples passed ({count} failed)','')
        self.assertEqual(self.run_gate(reply,arguments=['--only-comparisons'])[0],1)

    def test_ordinary_files_selector_is_exact_exclusive_and_registered(self):
        result,calls=self.run_gate(arguments=['--only-ordinary-files'])
        expected=[name+suffix+'.kleis' for name in gate.ORDINARY_FILE_PAIRS
                  for suffix in ('','_false_witnesses')]
        self.assertEqual(result,0);self.assertEqual(calls,expected)
        result,calls=self.run_gate(arguments=[],stub_source='example "stub" { assert(true) }')
        self.assertEqual(result,0)
        for name in expected:self.assertEqual(calls.count(name),1)
        with self.assertRaises(SystemExit):
            self.run_gate(arguments=['--only-ordinary-files','--only-bootstrap-tables'])

    def test_ordinary_files_unknown_cannot_pass(self):
        def reply(argv,count,hostile):
            if not hostile:return subprocess.CompletedProcess(argv,0,f'✅ {count} examples passed','')
            return subprocess.CompletedProcess(argv,1,f'Assertion unknown\n0/{count} examples passed ({count} failed)','')
        self.assertEqual(self.run_gate(reply,arguments=['--only-ordinary-files'])[0],1)

    def test_file_snapshots_selector_is_exact_exclusive_and_registered(self):
        result,calls=self.run_gate(arguments=['--only-file-snapshots'])
        expected=[name+suffix+'.kleis' for name in gate.FILE_SNAPSHOT_PAIRS
                  for suffix in ('','_false_witnesses')]
        self.assertEqual(result,0);self.assertEqual(calls,expected)
        result,calls=self.run_gate(arguments=[],stub_source='example "stub" { assert(true) }')
        self.assertEqual(result,0)
        for name in expected:self.assertEqual(calls.count(name),1)
        with self.assertRaises(SystemExit):
            self.run_gate(arguments=['--only-file-snapshots','--only-bootstrap-tables'])

    def test_file_snapshots_unknown_cannot_pass(self):
        def reply(argv,count,hostile):
            if not hostile:return subprocess.CompletedProcess(argv,0,f'✅ {count} examples passed','')
            return subprocess.CompletedProcess(argv,1,f'Assertion unknown\n0/{count} examples passed ({count} failed)','')
        self.assertEqual(self.run_gate(reply,arguments=['--only-file-snapshots'])[0],1)

    def test_guest_files_selector_is_exact_exclusive_and_registered(self):
        result,calls=self.run_gate(arguments=['--only-guest-files'])
        expected=[name+suffix+'.kleis' for name in gate.GUEST_FILE_PAIRS
                  for suffix in ('','_false_witnesses')]
        self.assertEqual(result,0);self.assertEqual(calls,expected)
        result,calls=self.run_gate(arguments=[],stub_source='example "stub" { assert(true) }')
        self.assertEqual(result,0)
        for name in expected:self.assertEqual(calls.count(name),1)
        with self.assertRaises(SystemExit):
            self.run_gate(arguments=['--only-guest-files','--only-bootstrap-tables'])

    def test_guest_files_unknown_cannot_pass(self):
        def reply(argv,count,hostile):
            if not hostile:return subprocess.CompletedProcess(argv,0,f'✅ {count} examples passed','')
            return subprocess.CompletedProcess(argv,1,f'Assertion unknown\n0/{count} examples passed ({count} failed)','')
        self.assertEqual(self.run_gate(reply,arguments=['--only-guest-files'])[0],1)

    def test_file_tools_selector_is_exact_exclusive_and_registered(self):
        result,calls=self.run_gate(arguments=['--only-file-tools'])
        expected=[name+suffix+'.kleis' for name in gate.FILE_TOOL_PAIRS
                  for suffix in ('','_false_witnesses')]
        self.assertEqual(result,0);self.assertEqual(calls,expected)
        result,calls=self.run_gate(arguments=[],stub_source='example "stub" { assert(true) }')
        self.assertEqual(result,0)
        for name in expected:self.assertEqual(calls.count(name),1)
        with self.assertRaises(SystemExit):
            self.run_gate(arguments=['--only-file-tools','--only-bootstrap-tables'])

    def test_file_tools_unknown_cannot_pass(self):
        def reply(argv,count,hostile):
            if not hostile:return subprocess.CompletedProcess(argv,0,f'✅ {count} examples passed','')
            return subprocess.CompletedProcess(argv,1,f'Assertion unknown\n0/{count} examples passed ({count} failed)','')
        self.assertEqual(self.run_gate(reply,arguments=['--only-file-tools'])[0],1)

    def test_division_remainder_selector_is_exact_exclusive_and_registered(self):
        result, calls = self.run_gate(arguments=['--only-division-remainder'])
        expected = ['anka110_division_remainder.kleis',
                    'anka110_division_remainder_false_witnesses.kleis']
        self.assertEqual(result, 0)
        self.assertEqual(calls, expected)
        result, calls = self.run_gate(arguments=[], stub_source='example "stub" { assert(true) }')
        self.assertEqual(result, 0)
        for name in expected:
            self.assertEqual(calls.count(name), 1)
        with self.assertRaises(SystemExit):
            self.run_gate(arguments=['--only-division-remainder', '--only-comparisons'])

    def test_division_remainder_refuses_incomplete_or_uncertain_evidence(self):
        for bad in ('unknown', 'missing', 'import', 'timeout'):
            with self.subTest(bad=bad):
                def reply(argv, count, hostile):
                    if bad == 'timeout':
                        raise subprocess.TimeoutExpired(argv, 1)
                    if bad == 'import':
                        return subprocess.CompletedProcess(argv, 0,
                            f'✅ {count} examples passed', 'import error')
                    if not hostile:
                        return subprocess.CompletedProcess(argv, 0,
                            f'✅ {count} examples passed', '')
                    output = ('Assertion unknown' if bad == 'unknown' else
                              'Assertion disproved by Z3.\n' * (count - 1))
                    return subprocess.CompletedProcess(argv, 1,
                        output + f'\n0/{count} examples passed ({count} failed)', '')
                self.assertEqual(self.run_gate(reply,
                    arguments=['--only-division-remainder'])[0], 1)

    def test_cpu_division_selector_is_exact_exclusive_and_registered(self):
        result, calls = self.run_gate(arguments=['--only-cpu-division'])
        expected = ['anka110_cpu_division.kleis',
                    'anka110_cpu_division_false_witnesses.kleis']
        self.assertEqual(result, 0)
        self.assertEqual(calls, expected)
        result, calls = self.run_gate(arguments=[], stub_source='example "stub" { assert(true) }')
        self.assertEqual(result, 0)
        for name in expected:
            self.assertEqual(calls.count(name), 1)
        with self.assertRaises(SystemExit):
            self.run_gate(arguments=['--only-cpu-division', '--only-comparisons'])

    def test_cpu_division_refuses_incomplete_or_uncertain_evidence(self):
        for bad in ('unknown', 'missing', 'import', 'timeout'):
            with self.subTest(bad=bad):
                def reply(argv, count, hostile):
                    if bad == 'timeout':
                        raise subprocess.TimeoutExpired(argv, 1)
                    if bad == 'import':
                        return subprocess.CompletedProcess(argv, 0,
                            f'✅ {count} examples passed', 'import error')
                    if not hostile:
                        return subprocess.CompletedProcess(argv, 0,
                            f'✅ {count} examples passed', '')
                    output = ('Assertion unknown' if bad == 'unknown' else
                              'Assertion disproved by Z3.\n' * (count - 1))
                    return subprocess.CompletedProcess(argv, 1,
                        output + f'\n0/{count} examples passed ({count} failed)', '')
                self.assertEqual(self.run_gate(reply,
                    arguments=['--only-cpu-division'])[0], 1)

    def test_string_foundations_selector_is_exact_exclusive_and_registered(self):
        result, calls = self.run_gate(arguments=['--only-string-foundations'])
        expected = [stem + suffix + '.kleis' for stem in
                    ('anka110_strings_representation', 'anka110_strings_lifetime')
                    for suffix in ('', '_false_witnesses')]
        self.assertEqual(result, 0)
        self.assertEqual(calls, expected)
        result, calls = self.run_gate(arguments=[], stub_source='example "stub" { assert(true) }')
        self.assertEqual(result, 0)
        for name in expected:
            self.assertEqual(calls.count(name), 1)
        with self.assertRaises(SystemExit):
            self.run_gate(arguments=['--only-string-foundations', '--only-cpu-division'])

    def test_string_foundations_refuse_incomplete_or_uncertain_evidence(self):
        for stem in ('anka110_strings_representation', 'anka110_strings_lifetime'):
            for bad in ('unknown', 'missing', 'import', 'timeout', 'positive'):
                with self.subTest(stem=stem, bad=bad):
                    def reply(argv, count, hostile):
                        target = Path(argv[-1]).stem.removesuffix('_false_witnesses') == stem
                        if target and bad == 'timeout':
                            raise subprocess.TimeoutExpired(argv, 1)
                        if target and bad == 'import':
                            return subprocess.CompletedProcess(argv, 0,
                                f'✅ {count} examples passed', 'import error')
                        if not hostile:
                            actual = count - 1 if target and bad == 'positive' else count
                            return subprocess.CompletedProcess(argv, 0,
                                f'✅ {actual} examples passed', '')
                        disproofs = count - 1 if target and bad == 'missing' else count
                        output = ('Assertion unknown' if target and bad == 'unknown' else
                                  'Assertion disproved by Z3.\n' * disproofs)
                        return subprocess.CompletedProcess(argv, 1,
                            output + f'\n0/{count} examples passed ({count} failed)', '')
                    self.assertEqual(self.run_gate(reply,
                        arguments=['--only-string-foundations'])[0], 1)

    def test_string_semantics_and_combined_selectors_are_exact(self):
        stems = ('anka110_strings_literals', 'anka110_strings_lowering',
                 'anka110_strings_scanning', 'anka110_strings_search',
                 'anka110_strings_memory', 'anka110_strings_copy',
                 'anka110_strings_tokenize', 'anka110_strings_duplicate',
                 'anka110_strings_returns', 'anka110_strings_calls')
        for selector, expected_stems in (
                ('--only-string-semantics', stems),
                ('--only-strings', ('anka110_strings_representation',
                                   'anka110_strings_lifetime') + stems)):
            with self.subTest(selector=selector):
                result, calls = self.run_gate(arguments=[selector])
                expected = [stem + suffix + '.kleis' for stem in expected_stems
                            for suffix in ('', '_false_witnesses')]
                self.assertEqual(result, 0)
                self.assertEqual(calls, expected)
                for other in ('--only-string-foundations', '--only-cpu-division'):
                    with self.assertRaises(SystemExit):
                        self.run_gate(arguments=[selector, other])
        with self.assertRaises(SystemExit):
            self.run_gate(arguments=['--only-strings', '--only-string-semantics'])

    def test_string_semantics_default_registration_is_once(self):
        result, calls = self.run_gate(arguments=[], stub_source='example "stub" { assert(true) }')
        self.assertEqual(result, 0)
        for stem in gate.STRING_FOUNDATION_PAIRS + gate.STRING_SEMANTICS_PAIRS:
            for suffix in ('', '_false_witnesses'):
                self.assertEqual(calls.count(stem + suffix + '.kleis'), 1)

    def test_each_string_semantic_pair_fails_closed(self):
        for stem in gate.STRING_SEMANTICS_PAIRS:
            for bad in ('unknown', 'missing', 'import', 'parse', 'timeout', 'positive', 'generic'):
                with self.subTest(stem=stem, bad=bad):
                    def reply(argv, count, hostile):
                        target = Path(argv[-1]).stem.removesuffix('_false_witnesses') == stem
                        if target and bad == 'timeout':
                            raise subprocess.TimeoutExpired(argv, 1)
                        if target and bad in ('import', 'parse'):
                            return subprocess.CompletedProcess(argv, 0,
                                f'✅ {count} examples passed', bad + ' error')
                        if not hostile:
                            actual = count - 1 if target and bad == 'positive' else count
                            return subprocess.CompletedProcess(argv, 0,
                                f'✅ {actual} examples passed', '')
                        disproofs = count - 1 if target and bad == 'missing' else count
                        output = ('Assertion unknown' if target and bad == 'unknown' else
                                  'Assertion failed' if target and bad == 'generic' else
                                  'Assertion disproved by Z3.\n' * disproofs)
                        return subprocess.CompletedProcess(argv, 1,
                            output + f'\n0/{count} examples passed ({count} failed)', '')
                    self.assertEqual(self.run_gate(reply,
                        arguments=['--only-string-semantics'])[0], 1)

    def test_structures_selector_is_exact_exclusive_and_registered_once(self):
        stems = ('anka110_structures_layout', 'anka110_structures_initialization',
                 'anka110_structures_copy', 'anka110_structures_lifetime',
                 'anka110_structures_modules', 'anka110_structures_resources',
                 'anka110_structures_transport', 'anka110_structures_bootstrap',
                 'anka110_structures_accounting')
        expected = [stem + suffix + '.kleis' for stem in stems
                    for suffix in ('', '_false_witnesses')]
        result, calls = self.run_gate(arguments=['--only-structures'])
        self.assertEqual(result, 0)
        self.assertEqual(calls, expected)
        result, calls = self.run_gate(arguments=[], stub_source='example "stub" { assert(true) }')
        self.assertEqual(result, 0)
        for name in expected:
            self.assertEqual(calls.count(name), 1)
        with self.assertRaises(SystemExit):
            self.run_gate(arguments=['--only-structures', '--only-strings'])

    def test_structures_integration_selector_is_exact_and_exclusive(self):
        expected = [stem + suffix + '.kleis' for stem in gate.STRUCTURE_INTEGRATION_PAIRS
                    for suffix in ('', '_false_witnesses')]
        result, calls = self.run_gate(arguments=['--only-structures-integration'])
        self.assertEqual(result, 0)
        self.assertEqual(calls, expected)
        with self.assertRaises(SystemExit):
            self.run_gate(arguments=['--only-structures-integration', '--only-structures'])

    def test_preprocessing_selector_is_exact_exclusive_and_registered_once(self):
        stems = tuple('anka110_preprocessing_' + name for name in (
            'continuations', 'conditionals', 'expressions', 'macros',
            'operators', 'headers', 'resources'))
        self.assertEqual(gate.PREPROCESSING_PAIRS, stems)
        expected = [stem + suffix + '.kleis' for stem in stems
                    for suffix in ('', '_false_witnesses')]
        result, calls = self.run_gate(arguments=['--only-preprocessing'])
        self.assertEqual(result, 0)
        self.assertEqual(calls, expected)
        result, calls = self.run_gate(arguments=[], stub_source='example "stub" { assert(true) }')
        self.assertEqual(result, 0)
        for name in expected:
            self.assertEqual(calls.count(name), 1)
        with self.assertRaises(SystemExit):
            self.run_gate(arguments=['--only-preprocessing', '--only-compiler-comments'])

    def test_each_preprocessing_pair_fails_closed(self):
        for stem in gate.PREPROCESSING_PAIRS:
            for bad in ('unknown', 'missing', 'import', 'parse', 'timeout',
                        'positive', 'generic', 'solver_missing'):
                with self.subTest(stem=stem, bad=bad):
                    def reply(argv, count, hostile):
                        target = Path(argv[-1]).stem.removesuffix('_false_witnesses') == stem
                        if target and bad == 'timeout':
                            raise subprocess.TimeoutExpired(argv, 1)
                        if target and bad == 'solver_missing':
                            raise FileNotFoundError('missing solver')
                        if target and bad in ('import', 'parse'):
                            return subprocess.CompletedProcess(argv, 0,
                                f'✅ {count} examples passed', bad + ' error')
                        if not hostile:
                            actual = count - 1 if target and bad == 'positive' else count
                            return subprocess.CompletedProcess(argv, 0,
                                f'✅ {actual} examples passed', '')
                        disproofs = count - 1 if target and bad == 'missing' else count
                        output = ('Assertion unknown' if target and bad == 'unknown' else
                                  'Assertion failed' if target and bad == 'generic' else
                                  'Assertion disproved by Z3.\n' * disproofs)
                        return subprocess.CompletedProcess(argv, 1,
                            output + f'\n0/{count} examples passed ({count} failed)', '')
                    self.assertEqual(self.run_gate(reply, arguments=['--only-preprocessing'])[0], 1)

    def test_preprocessing_witness_pairs_are_nonempty_unique_and_matched(self):
        for stem in gate.PREPROCESSING_PAIRS:
            names = []
            for suffix in ('', '_false_witnesses'):
                source = (RUNNER.parent.parent / 'theories' / (stem + suffix + '.kleis')).read_text()
                found = re.findall(r'^example\s+"([^"]+)"', source, re.M)
                self.assertTrue(found)
                self.assertEqual(len(found), len(set(found)))
                names.append(found)
            self.assertEqual(*names)

    def test_preprocessing_reject_empty_duplicate_witnesses_and_invalid_timeout(self):
        for source in ('// empty', 'example "same" { assert(true) }\nexample "same" { assert(true) }'):
            result, calls = self.run_gate(arguments=['--only-preprocessing'], stub_source=source)
            self.assertEqual(result, 1)
            self.assertEqual(calls, [])
        for timeout in ('0', '-1', 'not-a-number'):
            with self.assertRaises(SystemExit):
                self.run_gate(arguments=['--only-preprocessing', '--timeout', timeout])

    def test_types_selector_is_exact_exclusive_and_registered_once(self):
        stems = ('anka110_types_model', 'anka110_types_declarations',
                 'anka110_types_literals', 'anka110_types_conversions',
                 'anka110_types_arithmetic', 'anka110_compiler_source_limits',
                 'anka110_compiler_source_transport')
        self.assertEqual(gate.TYPE_INTEGER_PAIRS, stems)
        expected = [stem + suffix + '.kleis' for stem in stems
                    for suffix in ('', '_false_witnesses')]
        result, calls = self.run_gate(arguments=['--only-types'])
        self.assertEqual(result, 0)
        self.assertEqual(calls, expected)
        result, calls = self.run_gate(arguments=[], stub_source='example "stub" { assert(true) }')
        self.assertEqual(result, 0)
        for name in expected:
            self.assertEqual(calls.count(name), 1)
        with self.assertRaises(SystemExit):
            self.run_gate(arguments=['--only-types', '--only-compiler-comments'])

    def test_each_types_pair_fails_closed(self):
        for stem in gate.TYPE_INTEGER_PAIRS:
            for bad in ('unknown', 'missing', 'import', 'parse', 'timeout',
                        'positive', 'generic', 'solver_missing'):
                with self.subTest(stem=stem, bad=bad):
                    def reply(argv, count, hostile):
                        target = Path(argv[-1]).stem.removesuffix('_false_witnesses') == stem
                        if target and bad == 'timeout':
                            raise subprocess.TimeoutExpired(argv, 1)
                        if target and bad == 'solver_missing':
                            raise FileNotFoundError('missing solver')
                        if target and bad in ('import', 'parse'):
                            return subprocess.CompletedProcess(argv, 0,
                                f'✅ {count} examples passed', bad + ' error')
                        if not hostile:
                            actual = count - 1 if target and bad == 'positive' else count
                            return subprocess.CompletedProcess(argv, 0,
                                f'✅ {actual} examples passed', '')
                        disproofs = count - 1 if target and bad == 'missing' else count
                        output = ('Assertion unknown' if target and bad == 'unknown' else
                                  'Assertion failed' if target and bad == 'generic' else
                                  'Assertion disproved by Z3.\n' * disproofs)
                        return subprocess.CompletedProcess(argv, 1,
                            output + f'\n0/{count} examples passed ({count} failed)', '')
                    self.assertEqual(self.run_gate(reply, arguments=['--only-types'])[0], 1)

    def test_types_witness_pairs_are_nonempty_unique_and_matched(self):
        for stem in gate.TYPE_INTEGER_PAIRS:
            names = []
            for suffix in ('', '_false_witnesses'):
                source = (RUNNER.parent.parent / 'theories' / (stem + suffix + '.kleis')).read_text()
                found = re.findall(r'^example\s+"([^"]+)"', source, re.M)
                self.assertTrue(found)
                self.assertEqual(len(found), len(set(found)))
                names.append(found)
            self.assertEqual(*names)

    def test_types_reject_empty_duplicate_witnesses_and_invalid_timeout(self):
        for source in ('// empty', 'example "same" { assert(true) }\nexample "same" { assert(true) }'):
            result, calls = self.run_gate(arguments=['--only-types'], stub_source=source)
            self.assertEqual(result, 1)
            self.assertEqual(calls, [])
        for timeout in ('0', '-1', 'not-a-number'):
            with self.assertRaises(SystemExit):
                self.run_gate(arguments=['--only-types', '--timeout', timeout])

    def test_control_flow_selector_is_exact_exclusive_and_registered_once(self):
        stems = ('anka110_control_targets', 'anka110_control_loops', 'anka110_control_switch', 'anka110_control_conditional', 'anka110_control_updates', 'anka110_control_pointers', 'anka110_control_resources', 'anka110_control_parsing')
        self.assertEqual(gate.CONTROL_FLOW_PAIRS, stems)
        expected = [stem + suffix + '.kleis' for stem in stems
                    for suffix in ('', '_false_witnesses')]
        result, calls = self.run_gate(arguments=['--only-control-flow'])
        self.assertEqual(result, 0)
        self.assertEqual(calls, expected)
        result, calls = self.run_gate(arguments=[], stub_source='example "stub" { assert(true) }')
        self.assertEqual(result, 0)
        for name in expected:
            self.assertEqual(calls.count(name), 1)
        with self.assertRaises(SystemExit):
            self.run_gate(arguments=['--only-control-flow', '--only-compiler-comments'])

    def test_each_control_flow_pair_fails_closed(self):
        for stem in gate.CONTROL_FLOW_PAIRS:
            for bad in ('unknown', 'missing', 'import', 'parse', 'timeout',
                        'positive', 'generic', 'solver_missing'):
                with self.subTest(stem=stem, bad=bad):
                    def reply(argv, count, hostile):
                        target = Path(argv[-1]).stem.removesuffix('_false_witnesses') == stem
                        if target and bad == 'timeout':
                            raise subprocess.TimeoutExpired(argv, 1)
                        if target and bad == 'solver_missing':
                            raise FileNotFoundError('missing solver')
                        if target and bad in ('import', 'parse'):
                            return subprocess.CompletedProcess(argv, 0,
                                f'✅ {count} examples passed', bad + ' error')
                        if not hostile:
                            actual = count - 1 if target and bad == 'positive' else count
                            return subprocess.CompletedProcess(argv, 0,
                                f'✅ {actual} examples passed', '')
                        disproofs = count - 1 if target and bad == 'missing' else count
                        output = ('Assertion unknown' if target and bad == 'unknown' else
                                  'Assertion failed' if target and bad == 'generic' else
                                  'Assertion disproved by Z3.\n' * disproofs)
                        return subprocess.CompletedProcess(argv, 1,
                            output + f'\n0/{count} examples passed ({count} failed)', '')
                    self.assertEqual(self.run_gate(reply, arguments=['--only-control-flow'])[0], 1)

    def test_control_flow_witness_pairs_are_nonempty_unique_and_matched(self):
        for stem in gate.CONTROL_FLOW_PAIRS:
            names = []
            for suffix in ('', '_false_witnesses'):
                source = (RUNNER.parent.parent / 'theories' / (stem + suffix + '.kleis')).read_text()
                found = re.findall(r'^example\s+"([^"]+)"', source, re.M)
                self.assertTrue(found)
                self.assertEqual(len(found), len(set(found)))
                names.append(found)
            self.assertEqual(*names)

    def test_control_flow_reject_empty_duplicate_witnesses_and_invalid_timeout(self):
        for source in ('// empty', 'example "same" { assert(true) }\nexample "same" { assert(true) }'):
            result, calls = self.run_gate(arguments=['--only-control-flow'], stub_source=source)
            self.assertEqual(result, 1)
            self.assertEqual(calls, [])
        for timeout in ('0', '-1', 'not-a-number'):
            with self.assertRaises(SystemExit):
                self.run_gate(arguments=['--only-control-flow', '--timeout', timeout])

    def test_nano_adapters_selector_is_exact_exclusive_and_registered_once(self):
        stems = ('anka110_nano_paths', 'anka110_nano_directory_streams', 'anka110_nano_file_streams', 'anka110_nano_metadata', 'anka110_nano_declarators', 'anka110_nano_type_identity', 'anka110_nano_adapter_resources', 'anka110_nano_header_bindings')
        self.assertEqual(gate.NANO_ADAPTER_PAIRS, stems)
        expected = [stem + suffix + '.kleis' for stem in stems
                    for suffix in ('', '_false_witnesses')]
        result, calls = self.run_gate(arguments=['--only-nano-adapters'])
        self.assertEqual(result, 0)
        self.assertEqual(calls, expected)
        result, calls = self.run_gate(arguments=[], stub_source='example "stub" { assert(true) }')
        self.assertEqual(result, 0)
        for name in expected:
            self.assertEqual(calls.count(name), 1)
        with self.assertRaises(SystemExit):
            self.run_gate(arguments=['--only-nano-adapters', '--only-compiler-comments'])

    def test_each_nano_adapters_pair_fails_closed(self):
        for stem in gate.NANO_ADAPTER_PAIRS:
            for bad in ('unknown', 'missing', 'import', 'parse', 'timeout',
                        'positive', 'generic', 'solver_missing'):
                with self.subTest(stem=stem, bad=bad):
                    def reply(argv, count, hostile):
                        target = Path(argv[-1]).stem.removesuffix('_false_witnesses') == stem
                        if target and bad == 'timeout':
                            raise subprocess.TimeoutExpired(argv, 1)
                        if target and bad == 'solver_missing':
                            raise FileNotFoundError('missing solver')
                        if target and bad in ('import', 'parse'):
                            return subprocess.CompletedProcess(argv, 0,
                                f'✅ {count} examples passed', bad + ' error')
                        if not hostile:
                            actual = count - 1 if target and bad == 'positive' else count
                            return subprocess.CompletedProcess(argv, 0,
                                f'✅ {actual} examples passed', '')
                        disproofs = count - 1 if target and bad == 'missing' else count
                        output = ('Assertion unknown' if target and bad == 'unknown' else
                                  'Assertion failed' if target and bad == 'generic' else
                                  'Assertion disproved by Z3.\n' * disproofs)
                        return subprocess.CompletedProcess(argv, 1,
                            output + f'\n0/{count} examples passed ({count} failed)', '')
                    self.assertEqual(self.run_gate(reply, arguments=['--only-nano-adapters'])[0], 1)

    def test_nano_adapters_witness_pairs_are_nonempty_unique_and_matched(self):
        for stem in gate.NANO_ADAPTER_PAIRS:
            names = []
            for suffix in ('', '_false_witnesses'):
                source = (RUNNER.parent.parent / 'theories' / (stem + suffix + '.kleis')).read_text()
                found = re.findall(r'^example\s+"([^"]+)"', source, re.M)
                self.assertTrue(found)
                self.assertEqual(len(found), len(set(found)))
                names.append(found)
            self.assertEqual(*names)

    def test_nano_adapters_reject_empty_duplicate_witnesses_and_invalid_timeout(self):
        for source in ('// empty', 'example "same" { assert(true) }\nexample "same" { assert(true) }'):
            result, calls = self.run_gate(arguments=['--only-nano-adapters'], stub_source=source)
            self.assertEqual(result, 1)
            self.assertEqual(calls, [])
        for timeout in ('0', '-1', 'not-a-number'):
            with self.assertRaises(SystemExit):
                self.run_gate(arguments=['--only-nano-adapters', '--timeout', timeout])

    def test_static_storage_selector_is_exact_exclusive_and_registered_once(self):
        stems = ('anka110_static_symbols', 'anka110_static_storage', 'anka110_static_initialization', 'anka110_static_relocations', 'anka110_static_lifetime', 'anka110_static_publication', 'anka110_static_resources', 'anka110_static_transport')
        self.assertEqual(gate.STATIC_STORAGE_PAIRS, stems)
        expected = [stem + suffix + '.kleis' for stem in stems
                    for suffix in ('', '_false_witnesses')]
        result, calls = self.run_gate(arguments=['--only-static-storage'])
        self.assertEqual(result, 0)
        self.assertEqual(calls, expected)
        result, calls = self.run_gate(arguments=[], stub_source='example "stub" { assert(true) }')
        self.assertEqual(result, 0)
        for name in expected:
            self.assertEqual(calls.count(name), 1)
        with self.assertRaises(SystemExit):
            self.run_gate(arguments=['--only-static-storage', '--only-compiler-comments'])

    def test_each_static_storage_pair_fails_closed(self):
        for stem in gate.STATIC_STORAGE_PAIRS:
            for bad in ('unknown', 'missing', 'import', 'parse', 'timeout',
                        'positive', 'generic', 'solver_missing'):
                with self.subTest(stem=stem, bad=bad):
                    def reply(argv, count, hostile):
                        target = Path(argv[-1]).stem.removesuffix('_false_witnesses') == stem
                        if target and bad == 'timeout':
                            raise subprocess.TimeoutExpired(argv, 1)
                        if target and bad == 'solver_missing':
                            raise FileNotFoundError('missing solver')
                        if target and bad in ('import', 'parse'):
                            return subprocess.CompletedProcess(argv, 0,
                                f'✅ {count} examples passed', bad + ' error')
                        if not hostile:
                            actual = count - 1 if target and bad == 'positive' else count
                            return subprocess.CompletedProcess(argv, 0,
                                f'✅ {actual} examples passed', '')
                        disproofs = count - 1 if target and bad == 'missing' else count
                        output = ('Assertion unknown' if target and bad == 'unknown' else
                                  'Assertion failed' if target and bad == 'generic' else
                                  'Assertion disproved by Z3.\n' * disproofs)
                        return subprocess.CompletedProcess(argv, 1,
                            output + f'\n0/{count} examples passed ({count} failed)', '')
                    self.assertEqual(self.run_gate(reply, arguments=['--only-static-storage'])[0], 1)

    def test_static_storage_witness_pairs_are_nonempty_unique_and_matched(self):
        for stem in gate.STATIC_STORAGE_PAIRS:
            names = []
            for suffix in ('', '_false_witnesses'):
                source = (RUNNER.parent.parent / 'theories' / (stem + suffix + '.kleis')).read_text()
                found = re.findall(r'^example\s+"([^"]+)"', source, re.M)
                self.assertTrue(found)
                self.assertEqual(len(found), len(set(found)))
                names.append(found)
            self.assertEqual(*names)

    def test_static_storage_reject_empty_duplicate_witnesses_and_invalid_timeout(self):
        for source in ('// empty', 'example "same" { assert(true) }\nexample "same" { assert(true) }'):
            result, calls = self.run_gate(arguments=['--only-static-storage'], stub_source=source)
            self.assertEqual(result, 1)
            self.assertEqual(calls, [])
        for timeout in ('0', '-1', 'not-a-number'):
            with self.assertRaises(SystemExit):
                self.run_gate(arguments=['--only-static-storage', '--timeout', timeout])

    def test_producer_reuse_selector_is_exact_exclusive_and_registered_once(self):
        stems = ('anka110_producer_reuse',)
        self.assertEqual(gate.PRODUCER_REUSE_PAIRS, stems)
        expected = [stem + suffix + '.kleis' for stem in stems
                    for suffix in ('', '_false_witnesses')]
        result, calls = self.run_gate(arguments=['--only-producer-reuse'])
        self.assertEqual(result, 0)
        self.assertEqual(calls, expected)
        result, calls = self.run_gate(arguments=[], stub_source='example "stub" { assert(true) }')
        self.assertEqual(result, 0)
        for name in expected:
            self.assertEqual(calls.count(name), 1)
        with self.assertRaises(SystemExit):
            self.run_gate(arguments=['--only-producer-reuse', '--only-compiler-comments'])

    def test_each_producer_reuse_pair_fails_closed(self):
        for stem in gate.PRODUCER_REUSE_PAIRS:
            for bad in ('unknown', 'missing', 'import', 'parse', 'timeout',
                        'positive', 'generic', 'solver_missing'):
                with self.subTest(stem=stem, bad=bad):
                    def reply(argv, count, hostile):
                        target = Path(argv[-1]).stem.removesuffix('_false_witnesses') == stem
                        if target and bad == 'timeout':
                            raise subprocess.TimeoutExpired(argv, 1)
                        if target and bad == 'solver_missing':
                            raise FileNotFoundError('missing solver')
                        if target and bad in ('import', 'parse'):
                            return subprocess.CompletedProcess(argv, 0,
                                f'✅ {count} examples passed', bad + ' error')
                        if not hostile:
                            actual = count - 1 if target and bad == 'positive' else count
                            return subprocess.CompletedProcess(argv, 0,
                                f'✅ {actual} examples passed', '')
                        disproofs = count - 1 if target and bad == 'missing' else count
                        output = ('Assertion unknown' if target and bad == 'unknown' else
                                  'Assertion failed' if target and bad == 'generic' else
                                  'Assertion disproved by Z3.\n' * disproofs)
                        return subprocess.CompletedProcess(argv, 1,
                            output + f'\n0/{count} examples passed ({count} failed)', '')
                    self.assertEqual(self.run_gate(reply, arguments=['--only-producer-reuse'])[0], 1)

    def test_producer_reuse_witness_pairs_are_nonempty_unique_and_matched(self):
        for stem in gate.PRODUCER_REUSE_PAIRS:
            names = []
            for suffix in ('', '_false_witnesses'):
                source = (RUNNER.parent.parent / 'theories' / (stem + suffix + '.kleis')).read_text()
                found = re.findall(r'^example\s+"([^"]+)"', source, re.M)
                self.assertTrue(found)
                self.assertEqual(len(found), len(set(found)))
                names.append(found)
            self.assertEqual(*names)

    def test_producer_reuse_reject_empty_duplicate_witnesses_and_invalid_timeout(self):
        for source in ('// empty', 'example "same" { assert(true) }\nexample "same" { assert(true) }'):
            result, calls = self.run_gate(arguments=['--only-producer-reuse'], stub_source=source)
            self.assertEqual(result, 1)
            self.assertEqual(calls, [])
        for timeout in ('0', '-1', 'not-a-number'):
            with self.assertRaises(SystemExit):
                self.run_gate(arguments=['--only-producer-reuse', '--timeout', timeout])

    def test_target_headers_selector_is_exact_exclusive_and_registered_once(self):
        stems = ('anka110_target_types', 'anka110_target_errno', 'anka110_target_configuration', 'anka110_line_syntax', 'anka110_line_locations', 'anka110_target_header_resources', 'anka110_target_header_publication')
        self.assertEqual(gate.TARGET_HEADER_PAIRS, stems)
        expected = [stem + suffix + '.kleis' for stem in stems
                    for suffix in ('', '_false_witnesses')]
        result, calls = self.run_gate(arguments=['--only-target-headers'])
        self.assertEqual(result, 0)
        self.assertEqual(calls, expected)
        result, calls = self.run_gate(arguments=[], stub_source='example "stub" { assert(true) }')
        self.assertEqual(result, 0)
        for name in expected:
            self.assertEqual(calls.count(name), 1)
        with self.assertRaises(SystemExit):
            self.run_gate(arguments=['--only-target-headers', '--only-compiler-comments'])

    def test_each_target_headers_pair_fails_closed(self):
        for stem in gate.TARGET_HEADER_PAIRS:
            for bad in ('unknown', 'missing', 'import', 'parse', 'timeout',
                        'positive', 'generic', 'solver_missing'):
                with self.subTest(stem=stem, bad=bad):
                    def reply(argv, count, hostile):
                        target = Path(argv[-1]).stem.removesuffix('_false_witnesses') == stem
                        if target and bad == 'timeout':
                            raise subprocess.TimeoutExpired(argv, 1)
                        if target and bad == 'solver_missing':
                            raise FileNotFoundError('missing solver')
                        if target and bad in ('import', 'parse'):
                            return subprocess.CompletedProcess(argv, 0,
                                f'✅ {count} examples passed', bad + ' error')
                        if not hostile:
                            actual = count - 1 if target and bad == 'positive' else count
                            return subprocess.CompletedProcess(argv, 0,
                                f'✅ {actual} examples passed', '')
                        disproofs = count - 1 if target and bad == 'missing' else count
                        output = ('Assertion unknown' if target and bad == 'unknown' else
                                  'Assertion failed' if target and bad == 'generic' else
                                  'Assertion disproved by Z3.\n' * disproofs)
                        return subprocess.CompletedProcess(argv, 1,
                            output + f'\n0/{count} examples passed ({count} failed)', '')
                    self.assertEqual(self.run_gate(reply, arguments=['--only-target-headers'])[0], 1)

    def test_target_headers_witness_pairs_are_nonempty_unique_and_matched(self):
        for stem in gate.TARGET_HEADER_PAIRS:
            names = []
            for suffix in ('', '_false_witnesses'):
                source = (RUNNER.parent.parent / 'theories' / (stem + suffix + '.kleis')).read_text()
                found = re.findall(r'^example\s+"([^"]+)"', source, re.M)
                self.assertTrue(found)
                self.assertEqual(len(found), len(set(found)))
                names.append(found)
            self.assertEqual(*names)

    def test_target_headers_reject_empty_duplicate_witnesses_and_invalid_timeout(self):
        for source in ('// empty', 'example "same" { assert(true) }\nexample "same" { assert(true) }'):
            result, calls = self.run_gate(arguments=['--only-target-headers'], stub_source=source)
            self.assertEqual(result, 1)
            self.assertEqual(calls, [])
        for timeout in ('0', '-1', 'not-a-number'):
            with self.assertRaises(SystemExit):
                self.run_gate(arguments=['--only-target-headers', '--timeout', timeout])

    def test_checked_addressing_selector_is_exact_exclusive_and_registered_once(self):
        stems = ('anka110_checked_addressing', 'anka110_checked_mapping')
        self.assertEqual(gate.CHECKED_ADDRESSING_PAIRS, stems)
        expected = [stem + suffix + '.kleis' for stem in stems
                    for suffix in ('', '_false_witnesses')]
        result, calls = self.run_gate(arguments=['--only-checked-addressing'])
        self.assertEqual(result, 0)
        self.assertEqual(calls, expected)
        result, calls = self.run_gate(arguments=[], stub_source='example "stub" { assert(true) }')
        self.assertEqual(result, 0)
        for name in expected:
            self.assertEqual(calls.count(name), 1)
        with self.assertRaises(SystemExit):
            self.run_gate(arguments=['--only-checked-addressing', '--only-compiler-comments'])

    def test_each_checked_addressing_pair_fails_closed(self):
        for stem in gate.CHECKED_ADDRESSING_PAIRS:
            for bad in ('unknown', 'missing', 'import', 'parse', 'timeout',
                        'positive', 'generic', 'solver_missing'):
                with self.subTest(stem=stem, bad=bad):
                    def reply(argv, count, hostile):
                        target = Path(argv[-1]).stem.removesuffix('_false_witnesses') == stem
                        if target and bad == 'timeout':
                            raise subprocess.TimeoutExpired(argv, 1)
                        if target and bad == 'solver_missing':
                            raise FileNotFoundError('missing solver')
                        if target and bad in ('import', 'parse'):
                            return subprocess.CompletedProcess(argv, 0,
                                f'✅ {count} examples passed', bad + ' error')
                        if not hostile:
                            actual = count - 1 if target and bad == 'positive' else count
                            return subprocess.CompletedProcess(argv, 0,
                                f'✅ {actual} examples passed', '')
                        disproofs = count - 1 if target and bad == 'missing' else count
                        output = ('Assertion unknown' if target and bad == 'unknown' else
                                  'Assertion failed' if target and bad == 'generic' else
                                  'Assertion disproved by Z3.\n' * disproofs)
                        return subprocess.CompletedProcess(argv, 1,
                            output + f'\n0/{count} examples passed ({count} failed)', '')
                    self.assertEqual(self.run_gate(reply, arguments=['--only-checked-addressing'])[0], 1)

    def test_checked_addressing_witness_pairs_are_nonempty_unique_and_matched(self):
        for stem in gate.CHECKED_ADDRESSING_PAIRS:
            names = []
            for suffix in ('', '_false_witnesses'):
                source = (RUNNER.parent.parent / 'theories' / (stem + suffix + '.kleis')).read_text()
                found = re.findall(r'^example\s+"([^"]+)"', source, re.M)
                self.assertTrue(found)
                self.assertEqual(len(found), len(set(found)))
                names.append(found)
            self.assertEqual(*names)

    def test_checked_addressing_reject_empty_duplicate_witnesses_and_invalid_timeout(self):
        for source in ('// empty', 'example "same" { assert(true) }\nexample "same" { assert(true) }'):
            result, calls = self.run_gate(arguments=['--only-checked-addressing'], stub_source=source)
            self.assertEqual(result, 1)
            self.assertEqual(calls, [])
        for timeout in ('0', '-1', 'not-a-number'):
            with self.assertRaises(SystemExit):
                self.run_gate(arguments=['--only-checked-addressing', '--timeout', timeout])

    def test_unions_locale_selector_is_exact_exclusive_and_registered_once(self):
        stems = ('anka110_union_layout', 'anka110_union_access', 'anka110_union_copy', 'anka110_character_classes', 'anka110_locale_selection', 'anka110_multibyte_state', 'anka110_wide_character', 'anka110_union_locale_resources', 'anka110_unicode_tables', 'anka110_locale_handles')
        self.assertEqual(gate.UNIONS_LOCALE_PAIRS, stems)
        expected = [stem + suffix + '.kleis' for stem in stems
                    for suffix in ('', '_false_witnesses')]
        result, calls = self.run_gate(arguments=['--only-unions-locale'])
        self.assertEqual(result, 0)
        self.assertEqual(calls, expected)
        result, calls = self.run_gate(arguments=[], stub_source='example "stub" { assert(true) }')
        self.assertEqual(result, 0)
        for name in expected:
            self.assertEqual(calls.count(name), 1)
        with self.assertRaises(SystemExit):
            self.run_gate(arguments=['--only-unions-locale', '--only-compiler-comments'])

    def test_each_unions_locale_pair_fails_closed(self):
        for stem in gate.UNIONS_LOCALE_PAIRS:
            for bad in ('unknown', 'missing', 'import', 'parse', 'timeout',
                        'positive', 'generic', 'solver_missing'):
                with self.subTest(stem=stem, bad=bad):
                    def reply(argv, count, hostile):
                        target = Path(argv[-1]).stem.removesuffix('_false_witnesses') == stem
                        if target and bad == 'timeout':
                            raise subprocess.TimeoutExpired(argv, 1)
                        if target and bad == 'solver_missing':
                            raise FileNotFoundError('missing solver')
                        if target and bad in ('import', 'parse'):
                            return subprocess.CompletedProcess(argv, 0,
                                f'✅ {count} examples passed', bad + ' error')
                        if not hostile:
                            actual = count - 1 if target and bad == 'positive' else count
                            return subprocess.CompletedProcess(argv, 0,
                                f'✅ {actual} examples passed', '')
                        disproofs = count - 1 if target and bad == 'missing' else count
                        output = ('Assertion unknown' if target and bad == 'unknown' else
                                  'Assertion failed' if target and bad == 'generic' else
                                  'Assertion disproved by Z3.\n' * disproofs)
                        return subprocess.CompletedProcess(argv, 1,
                            output + f'\n0/{count} examples passed ({count} failed)', '')
                    self.assertEqual(self.run_gate(reply, arguments=['--only-unions-locale'])[0], 1)

    def test_unions_locale_witness_pairs_are_nonempty_unique_and_matched(self):
        for stem in gate.UNIONS_LOCALE_PAIRS:
            names = []
            for suffix in ('', '_false_witnesses'):
                source = (RUNNER.parent.parent / 'theories' / (stem + suffix + '.kleis')).read_text()
                found = re.findall(r'^example\s+"([^"]+)"', source, re.M)
                self.assertTrue(found)
                self.assertEqual(len(found), len(set(found)))
                names.append(found)
            self.assertEqual(*names)

    def test_unions_locale_reject_empty_duplicate_witnesses_and_invalid_timeout(self):
        for source in ('// empty', 'example "same" { assert(true) }\nexample "same" { assert(true) }'):
            result, calls = self.run_gate(arguments=['--only-unions-locale'], stub_source=source)
            self.assertEqual(result, 1)
            self.assertEqual(calls, [])
        for timeout in ('0', '-1', 'not-a-number'):
            with self.assertRaises(SystemExit):
                self.run_gate(arguments=['--only-unions-locale', '--timeout', timeout])

    def test_each_structure_pair_fails_closed(self):
        for stem in gate.STRUCTURE_PAIRS:
            for bad in ('unknown', 'missing', 'import', 'parse', 'timeout',
                        'positive', 'generic', 'solver_missing'):
                with self.subTest(stem=stem, bad=bad):
                    def reply(argv, count, hostile):
                        target = Path(argv[-1]).stem.removesuffix('_false_witnesses') == stem
                        if target and bad == 'timeout':
                            raise subprocess.TimeoutExpired(argv, 1)
                        if target and bad == 'solver_missing':
                            raise FileNotFoundError('missing solver')
                        if target and bad in ('import', 'parse'):
                            return subprocess.CompletedProcess(argv, 0,
                                f'✅ {count} examples passed', bad + ' error')
                        if not hostile:
                            actual = count - 1 if target and bad == 'positive' else count
                            return subprocess.CompletedProcess(argv, 0,
                                f'✅ {actual} examples passed', '')
                        disproofs = count - 1 if target and bad == 'missing' else count
                        output = ('Assertion unknown' if target and bad == 'unknown' else
                                  'Assertion failed' if target and bad == 'generic' else
                                  'Assertion disproved by Z3.\n' * disproofs)
                        return subprocess.CompletedProcess(argv, 1,
                            output + f'\n0/{count} examples passed ({count} failed)', '')
                    self.assertEqual(self.run_gate(reply, arguments=['--only-structures'])[0], 1)

    def test_structure_witness_pairs_are_nonempty_unique_and_matched(self):
        for stem in gate.STRUCTURE_PAIRS:
            names = []
            for suffix in ('', '_false_witnesses'):
                source = (RUNNER.parent.parent / 'theories' / (stem + suffix + '.kleis')).read_text()
                found = re.findall(r'^example\s+"([^"]+)"', source, re.M)
                self.assertTrue(found)
                self.assertEqual(len(found), len(set(found)))
                names.append(found)
            self.assertEqual(*names)

    def test_structures_reject_empty_duplicate_witnesses_and_invalid_timeout(self):
        for source in ('// empty', 'example "same" { assert(true) }\nexample "same" { assert(true) }'):
            result, calls = self.run_gate(arguments=['--only-structures'], stub_source=source)
            self.assertEqual(result, 1)
            self.assertEqual(calls, [])
        for timeout in ('0', '-1', 'not-a-number'):
            with self.assertRaises(SystemExit):
                self.run_gate(arguments=['--only-structures', '--timeout', timeout])

    def test_directories_selector_is_exact_exclusive_and_registered(self):
        result,calls=self.run_gate(arguments=['--only-directories'])
        expected=[name+suffix+'.kleis' for name in gate.DIRECTORY_PAIRS
                  for suffix in ('','_false_witnesses')]
        self.assertEqual(result,0);self.assertEqual(calls,expected)
        result,calls=self.run_gate(arguments=[],stub_source='example "stub" { assert(true) }')
        self.assertEqual(result,0)
        for name in expected:self.assertEqual(calls.count(name),1)
        with self.assertRaises(SystemExit):
            self.run_gate(arguments=['--only-directories','--only-bootstrap-tables'])

    def test_directories_unknown_cannot_pass(self):
        def reply(argv,count,hostile):
            if not hostile:return subprocess.CompletedProcess(argv,0,f'✅ {count} examples passed','')
            return subprocess.CompletedProcess(argv,1,f'Assertion unknown\n0/{count} examples passed ({count} failed)','')
        self.assertEqual(self.run_gate(reply,arguments=['--only-directories'])[0],1)

    def test_storage_profiles_selector_is_exact_exclusive_and_registered(self):
        result,calls=self.run_gate(arguments=['--only-storage-profiles'])
        expected=[name+suffix+'.kleis' for name in gate.STORAGE_PROFILE_PAIRS
                  for suffix in ('','_false_witnesses')]
        self.assertEqual(result,0);self.assertEqual(calls,expected)
        result,calls=self.run_gate(arguments=[],stub_source='example "stub" { assert(true) }')
        self.assertEqual(result,0)
        for name in expected:self.assertEqual(calls.count(name),1)
        with self.assertRaises(SystemExit):
            self.run_gate(arguments=['--only-storage-profiles','--only-bootstrap-tables'])

    def test_storage_profiles_unknown_cannot_pass(self):
        def reply(argv,count,hostile):
            if not hostile:return subprocess.CompletedProcess(argv,0,f'✅ {count} examples passed','')
            return subprocess.CompletedProcess(argv,1,f'Assertion unknown\n0/{count} examples passed ({count} failed)','')
        self.assertEqual(self.run_gate(reply,arguments=['--only-storage-profiles'])[0],1)

    def test_compiler_trace_selector_is_exact_exclusive_and_registered(self):
        result,calls=self.run_gate(arguments=['--only-compiler-trace'])
        expected=[name+suffix+'.kleis' for name in gate.COMPILER_TRACE_PAIRS
                  for suffix in ('','_false_witnesses')]
        self.assertEqual(result,0);self.assertEqual(calls,expected)
        result,calls=self.run_gate(arguments=[],stub_source='example "stub" { assert(true) }')
        self.assertEqual(result,0)
        for name in expected:self.assertEqual(calls.count(name),1)
        with self.assertRaises(SystemExit):
            self.run_gate(arguments=['--only-compiler-trace','--only-bootstrap-tables'])

    def test_compiler_trace_unknown_cannot_pass(self):
        def reply(argv,count,hostile):
            if not hostile:return subprocess.CompletedProcess(argv,0,f'✅ {count} examples passed','')
            return subprocess.CompletedProcess(argv,1,f'Assertion unknown\n0/{count} examples passed ({count} failed)','')
        self.assertEqual(self.run_gate(reply,arguments=['--only-compiler-trace'])[0],1)

    def test_unknown_is_not_a_hostile_disproof(self):
        def reply(argv, count, hostile):
            return subprocess.CompletedProcess(argv, 1,
                f'Assertion unknown\n0/{count} examples passed ({count} failed)', '')
        self.assertEqual(self.run_gate(reply)[0], 1)

    def test_generic_failure_is_not_a_hostile_disproof(self):
        self.assertEqual(self.run_gate(lambda argv, count, hostile:
            subprocess.CompletedProcess(argv, 1, '', 'solver crashed'))[0], 1)

    def test_missing_disproof_is_rejected(self):
        def reply(argv, count, hostile):
            if not hostile:
                return subprocess.CompletedProcess(argv, 0, f'✅ {count} examples passed', '')
            return subprocess.CompletedProcess(argv, 1,
                'Assertion disproved by Z3.\n' * (count - 1) +
                f'0/{count} examples passed ({count} failed)', '')
        self.assertEqual(self.run_gate(reply)[0], 1)

    def test_import_error_cannot_hide_behind_success_summary(self):
        def reply(argv, count, hostile):
            return subprocess.CompletedProcess(argv, 0,
                f'✅ {count} examples passed', 'import error')
        self.assertEqual(self.run_gate(reply)[0], 1)

    def test_positive_exit_zero_requires_all_examples(self):
        self.assertEqual(self.run_gate(lambda argv, count, hostile:
            subprocess.CompletedProcess(argv, 0, f'✅ {count - 1} examples passed', ''))[0], 1)

    def test_timeout_fails_closed(self):
        def timeout(argv, count, hostile):
            raise subprocess.TimeoutExpired(argv, 1)
        self.assertEqual(self.run_gate(timeout)[0], 1)

    def test_missing_solver_fails_closed(self):
        def missing(argv, count, hostile):
            raise FileNotFoundError('missing solver')
        self.assertEqual(self.run_gate(missing)[0], 1)

    def test_duplicate_or_empty_witness_set_rejected_before_solver(self):
        for source in ('', 'example "dup" {}\nexample "dup" {}'):
            with self.subTest(source=source):
                result, calls = self.run_gate(stub_source=source)
                self.assertEqual(result, 1)
                self.assertEqual(calls, [])

    def test_selector_is_exclusive(self):
        with self.assertRaises(SystemExit) as error:
            self.run_gate(arguments=['--only-compiler-foundations', '--only-hosted-boot'])
        self.assertEqual(error.exception.code, 2)


if __name__ == '__main__':
    unittest.main(verbosity=2)
