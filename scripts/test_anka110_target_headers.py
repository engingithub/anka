#!/usr/bin/env python3
"""TH141 manifest/fixture integrity. These tests are not solver evidence."""
import importlib.util
import json
from pathlib import Path
import re
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('target_header_cases',
    ROOT / 'scripts/generate-anka110-target-header-cases.py')
generator = importlib.util.module_from_spec(spec)
spec.loader.exec_module(generator)


class TargetHeadersChecks(unittest.TestCase):
    def test_all_groups_have_exact_positive_and_negated_assertions(self):
        data = json.loads(generator.MANIFEST.read_text())
        self.assertEqual(len(data['groups']), 7)
        names = set()
        for group in data['groups']:
            for case in group['cases']:
                self.assertNotIn(case['id'], names)
                names.add(case['id'])
                self.assertTrue(case['purpose'])
                self.assertTrue(case['assertion'])
            for hostile in (False, True):
                suffix = '_false_witnesses' if hostile else ''
                path = ROOT / 'theories' / (group['stem'] + suffix + '.kleis')
                self.assertEqual(path.read_text(), generator.render(group, hostile))

    def test_generator_check_is_read_only_and_reproducible(self):
        result = subprocess.run([sys.executable, str(ROOT /
            'scripts/generate-anka110-target-header-cases.py'), '--check'],
            capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_new_contracts_have_no_axioms_or_assume_statements(self):
        paths = list((ROOT / 'theories').glob('anka110_target_*_core.kleis'))
        paths += list((ROOT / 'theories').glob('anka110_line_*_core.kleis'))
        for path in paths:
            code = re.sub(r'//[^\n]*', '', path.read_text())
            self.assertIsNone(re.search(r'\b(?:axiom|assume)\b', code), path.name)

    def test_future_source_cases_are_not_mislabeled_as_runtime_passes(self):
        data = json.loads((ROOT / 'docs/TARGET_HEADERS_SOURCE_CASES.json').read_text())
        self.assertEqual(data['status'], 'implementation obligations; not executed')
        ids = [c['id'] for c in data['cases']]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertTrue(all(c['expected'] and c['source'] for c in data['cases']))
        kinds = {c['area'] for c in data['cases']}
        self.assertEqual(kinds, {'types', 'errno', 'configuration', 'line', 'authority', 'resources'})

    def test_shell_entry_point_never_builds_or_runs_rust(self):
        source = (ROOT / 'scripts/check-anka110-target-headers.sh').read_text()
        self.assertNotIn('cargo ', source)
        self.assertIn('--only-target-headers', source)
        self.assertIn('KLEIS_TIMEOUT_SECS', source)
        # Bash 3 nounset-safe: the only expanded array has a nonempty initializer.
        self.assertNotIn('args=()', source)


if __name__ == '__main__':
    unittest.main(verbosity=2)
