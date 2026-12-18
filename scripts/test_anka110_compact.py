#!/usr/bin/env python3
"""TC143 case/gate integrity checks; these are not runtime compiler evidence."""
import copy
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('compact_generator', ROOT / 'scripts/generate-anka110-compact.py')
generator = importlib.util.module_from_spec(spec)
spec.loader.exec_module(generator)


class CompactChecks(unittest.TestCase):
    def setUp(self):
        self.document = json.loads((ROOT / 'docs/COMPACT_EMISSION_CASES.json').read_text())

    def test_generation_matches_all_positive_and_hostile_files(self):
        families = generator.validate(self.document)
        for family in generator.FAMILIES:
            for hostile in (False, True):
                path = ROOT / 'theories' / ('anka110_' + family +
                       ('_false_witnesses' if hostile else '') + '.kleis')
                self.assertEqual(path.read_text(), generator.render(family, families[family], hostile))

    def test_unknown_missing_empty_and_duplicate_cases_are_refused(self):
        first, second = generator.FAMILIES[:2]
        variants = []
        d = copy.deepcopy(self.document); d['families']['unknown'] = []; variants.append(d)
        d = copy.deepcopy(self.document); del d['families'][first]; variants.append(d)
        d = copy.deepcopy(self.document); d['families'][first] = []; variants.append(d)
        d = copy.deepcopy(self.document); d['families'][second][0]['name'] = d['families'][first][0]['name']; variants.append(d)
        d = copy.deepcopy(self.document); d['families'][first][0]['assert'] = ' '; variants.append(d)
        for d in variants:
            with self.assertRaises(ValueError): generator.validate(d)

    def test_invalid_runner_selector_stops_before_tools(self):
        result = subprocess.run(['bash', str(ROOT / 'scripts/check-anka110-compact.sh'), '--full-regression'],
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        self.assertEqual(result.returncode, 2)
        self.assertIn('Usage:', result.stderr)
        self.assertEqual(result.stdout, '')

    def test_check_is_read_only(self):
        paths = list((ROOT / 'theories').glob('anka110_compact*.kleis'))
        before = {p: (p.read_bytes(), p.stat().st_mtime_ns) for p in paths}
        subprocess.run([sys.executable, str(ROOT / 'scripts/generate-anka110-compact.py'), '--check'], check=True)
        self.assertEqual(before, {p: (p.read_bytes(), p.stat().st_mtime_ns) for p in paths})


if __name__ == '__main__':
    unittest.main(verbosity=2)
