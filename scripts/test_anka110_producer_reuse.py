#!/usr/bin/env python3
"""Exercise measurement/continuation failures without building or running Rust."""
import importlib.util
import contextlib
import io
import json
from pathlib import Path
import re
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('reuse', Path(__file__).with_name('measure-anka110-producer-reuse.py'))
reuse = importlib.util.module_from_spec(spec)
spec.loader.exec_module(reuse)


def passed(name):
    return ('running 1 test\ntest %s ... ok\n'
            'test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 2500 filtered out; finished in 12.34s\n') % name


def measured(count=25):
    lines = [passed(reuse.GUEST), '[producer-build] begin source_bytes=157396',
             '[producer-build] complete seconds=2.000000 image_bytes=123 code_size=80 lit_start=80 entry=0',
             '[TC140 reuse] lineage seconds=1.000000', '[TC140 reuse] workload cases=%d' % count,
             '[TC140 reuse] isolation passed realms=2']
    for index in range(1, count + 1):
        lines += ['[TC140 reuse] admission index=%d seconds=0.001000 reserved_bytes=100' % index,
                  '[TC140 reuse] case index=%d seconds=0.100000' % index]
    lines += ['[TC140 reuse] complete cases=%d realms=%d seconds=12.340000' % (count, count)]
    return '\n'.join(lines) + '\n'


class ReuseChecks(unittest.TestCase):
    def test_complete_measurement_requires_all_cases_and_one_build(self):
        result = reuse.parse_measurement(measured(), 25)
        self.assertEqual(result['producer_builds'], 1)
        self.assertEqual(result['workload_realms'], 25)
        self.assertEqual(result['isolation_realms'], 2)
        self.assertEqual(len(result['case_seconds']), 25)

    def test_empty_wrong_failed_or_repeated_test_cannot_pass(self):
        text = measured()
        for wrong in ('', text.replace(reuse.GUEST, 'wrong::test'),
                      text.replace('1 passed', '0 passed'), text.replace('0 ignored', '1 ignored'),
                      text.replace('0 failed', '1 failed'), text + passed(reuse.GUEST)):
            with self.subTest(wrong=wrong[:80]), self.assertRaises(ValueError):
                reuse.parse_measurement(wrong, 25)

    def test_repeated_build_missing_case_and_different_charges_are_refused(self):
        text = measured()
        changes = [text + '[producer-build] begin source_bytes=157396\n',
                   text.replace('[TC140 reuse] case index=25 seconds=0.100000\n', ''),
                   text.replace('case index=25', 'case index=24'),
                   text.replace('reserved_bytes=100', 'reserved_bytes=101', 1),
                   text.replace('isolation passed realms=2', 'isolation passed realms=1'),
                   text.replace('complete cases=25 realms=25', 'complete cases=25 realms=1'),
                   text.replace('seconds=12.340000', 'seconds=0.000000'),
                   text.replace('finished in 12.34s', 'finished in 0.00s')]
        for wrong in changes:
            with self.subTest(wrong=wrong[-120:]), self.assertRaises(ValueError):
                reuse.parse_measurement(wrong, 25)
        with self.assertRaises(ValueError):
            reuse.parse_measurement(text, 26)

    def fixture(self, root):
        for name in ('Cargo.toml', 'Cargo.lock', 'src/lib.rs', *reuse.POLICIES.values()):
            path = root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text('fixture\n')
        (root / 'docs').mkdir()
        (root / 'docs/STATIC_STORAGE_SOURCE_CASES.json').write_text(json.dumps({'cases': [{}] * 21}))

    def fake_run(self, mode='success'):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.fixture(root)
            calls = []
            def command(args, **kwargs):
                calls.append(args)
                log = Path(args[args.index('--log') + 1])
                name = None if '--no-run' in args else args[args.index('--lib') + 1]
                if name is None:
                    text = 'build finished\n'
                elif name == reuse.GUEST:
                    text = measured()
                else:
                    text = passed(name)
                fail = mode == 'build-failure' and name is None or mode == 'focused-failure' and name == reuse.FOCUSED[0]
                if mode == 'guest-failure' and name == reuse.GUEST:
                    fail = True
                if not (mode == 'missing-log' and name == reuse.GUEST):
                    log.write_text(text)
                if mode == 'changed-source' and name == reuse.GUEST:
                    (root / 'src/lib.rs').write_text('changed\n')
                if mode == 'changed-policy' and name == reuse.GUEST:
                    (root / 'config/compiler-run.conf').write_text('changed\n')
                return subprocess.CompletedProcess(args, 101 if fail else 0)
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                result = reuse.run(root, root / 'results', command, {})
            report = json.loads((root / 'results/result.json').read_text())
            return result, calls, report

    def test_success_builds_once_and_runs_exact_focused_tests_before_guest(self):
        result, calls, report = self.fake_run()
        self.assertEqual(result, 0)
        self.assertEqual(report['status'], 'passed')
        self.assertEqual(len(calls), 1 + len(reuse.FOCUSED) + 1)
        self.assertIn('--no-run', calls[0])
        self.assertIn(reuse.GUEST, calls[-1])
        self.assertIn('--ignored', calls[-1])
        for call in calls[1:]:
            self.assertIn('--exact', call)
            self.assertIn('--test-threads=1', call)

    def test_build_failure_stops_before_guests(self):
        result, calls, report = self.fake_run('build-failure')
        self.assertEqual(result, 1)
        self.assertEqual(len(calls), 1)
        self.assertIsNone(report['measurement'])

    def test_focused_failure_collects_remaining_checks_but_skips_guest(self):
        result, calls, report = self.fake_run('focused-failure')
        self.assertEqual(result, 1)
        self.assertEqual(len(calls), 1 + len(reuse.FOCUSED))
        self.assertNotIn('historical_comparison', report)

    def test_missing_or_failed_guest_and_changed_inputs_never_report_speedup(self):
        for mode in ('guest-failure', 'missing-log', 'changed-source', 'changed-policy'):
            with self.subTest(mode=mode):
                result, calls, report = self.fake_run(mode)
                self.assertEqual(result, 1)
                self.assertEqual(report['status'], 'failed')
                self.assertNotIn('historical_comparison', report)

    def test_existing_output_cannot_reuse_prior_success(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.fixture(root)
            with self.assertRaises(FileExistsError):
                reuse.run(root, root, original_env={})

    def test_policy_overrides_are_kept_and_empty_selection_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.fixture(root)
            override = root / 'selected.conf'
            override.write_text('custom selected values\n')
            env, selected = reuse.selected_environment(root, {
                'ANKA_COMPILER_RUN_CONFIG': str(override),
                'ANKA_PP_OUTPUT_BYTES': '8388608', 'ANKA_SERVICE_REGISTRY_SLOTS': '80000',
                'ANKA_DEBUG_TIMEOUT_SECS': '1800'})
            self.assertEqual(env['ANKA_DEBUG_TIMEOUT_SECS'], '1800')
            self.assertEqual(selected['ANKA_PP_OUTPUT_BYTES'], '8388608')
            self.assertEqual(selected['ANKA_COMPILER_RUN_CONFIG']['text'], override.read_text())
            with self.assertRaises(ValueError):
                reuse.selected_environment(root, {'ANKA_COMPILER_RUN_CONFIG': ''})

    def test_manifest_and_guest_controls_have_not_been_trimmed(self):
        manifest = json.loads((ROOT / 'docs/STATIC_STORAGE_SOURCE_CASES.json').read_text())
        generated = (ROOT / 'src/anka64/userspace_rebuild/static_storage_cases.rs').read_text()
        self.assertEqual(re.findall(r'Case\{label:"([^"]+)"', generated),
                         [case['id'] for case in manifest['cases']])
        source = (ROOT / 'src/anka64/userspace_rebuild/static_storage_tests.rs').read_text()
        for constant in ('ACCESS_CONTROLS', 'FAULT_CASES'):
            body = re.search(r'const ' + constant + r'.*?=\s*&\[(.*?)\n\];', source, re.S).group(1)
            self.assertEqual(len(re.findall(r'\(\s*"', body)), 2)


if __name__ == '__main__':
    unittest.main(verbosity=2)
