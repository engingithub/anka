#!/usr/bin/env python3
"""Native baseline transport regressions; no guest/Rust build."""
import importlib.util
import os
from pathlib import Path
import subprocess
import sys
import unittest
import test_anka110_compiler_comments as comments

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('baseline', ROOT/'scripts/baseline-anka110-nano.py')
baseline = importlib.util.module_from_spec(spec)
spec.loader.exec_module(baseline)

class BaselineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        comments.NativeChecks.setUpClass()
        cls.addClassCleanup(comments.NativeChecks.doClassCleanups)
        cls.pre = comments.NativeChecks()

    def test_complete_source_larger_than_old_source_and_output_buffers(self):
        source = b'int main(){return 0;}\n' + b' ' * 180000
        self.assertEqual(self.pre.preprocess(source, capacity=200000), (0, source))

    def test_more_than_eight_bundle_members_and_nested_diagnostic(self):
        members = [('h'+str(i), ('#include "h'+str(i+1)+'"\n').encode()) for i in range(12)]
        members.append(('h12', b'\n#ifdef HAVE_CONFIG_H\n#endif\n'))
        status, _ = self.pre.preprocess(b'#include "h0"\n', members)
        self.assertEqual(status, 6)
        self.assertEqual(self.pre.lib.failure_member(), 13)
        self.assertEqual(self.pre.lib.failure_offset(), 1)
        self.assertEqual(self.pre.preprocess(b'int x;'), (0, b'int x;'))
        self.assertEqual(self.pre.lib.failure_member(), -1)

    def test_explicit_small_output_exhaustion_still_reported(self):
        self.assertEqual(self.pre.preprocess(b'int x;', capacity=5)[0], 7)
        self.assertEqual(self.pre.preprocess(b'int x;', capacity=6), (0,b'int x;'))

    def test_declared_source_ceiling_refuses_before_native_copy(self):
        with self.assertRaisesRegex(ValueError, 'ANKA_NATIVE_PP_SOURCE_LIMIT: requested='):
            self.pre.preprocess(b' ' * (self.pre.limits['SOURCE']+1))
        with self.assertRaisesRegex(ValueError, 'ANKA_NATIVE_PP_OUTPUT_LIMIT: requested='):
            self.pre.preprocess(b'', capacity=self.pre.limits['OUTPUT']+1)

    def test_environment_override_reaches_native_transport(self):
        code = '''import test_anka110_compiler_comments as c
c.NativeChecks.setUpClass()
try:
 p=c.NativeChecks()
 assert p.limits=={'MEMBERS':16,'SOURCE':200000,'OUTPUT':300000}
 data=b' '*200000
 assert p.preprocess(data,capacity=300000)==(0,data)
 try:p.preprocess(data+b' ')
 except ValueError as e:assert 'requested=200001 available=200000' in str(e)
 else:raise AssertionError('source ceiling ignored')
finally:c.NativeChecks.doClassCleanups()
'''
        env = dict(os.environ, ANKA_NATIVE_PP_SOURCE_LIMIT='200000',
                   ANKA_NATIVE_PP_MEMBERS_LIMIT='16',
                   ANKA_NATIVE_PP_OUTPUT_LIMIT='300000')
        run = subprocess.run([sys.executable,'-c',code], cwd=ROOT/'scripts', env=env, capture_output=True, text=True, timeout=30)
        self.assertEqual(run.returncode, 0, run.stderr)

    def test_invalid_environment_limit_is_rejected(self):
        env = dict(os.environ, ANKA_NATIVE_PP_SOURCE_LIMIT='0')
        run = subprocess.run([sys.executable, '-c',
            'import test_anka110_compiler_comments as c; c.NativeChecks.setUpClass()'],
            cwd=ROOT/'scripts', env=env, capture_output=True, text=True, timeout=30)
        self.assertNotEqual(run.returncode, 0)
        self.assertIn('ANKA_NATIVE_PP_SOURCE_LIMIT must be', run.stderr)

    def test_source_manifest_selects_c_units_only(self):
        self.assertEqual(baseline.units('nano_SOURCES = \\\n a.h \\\n a.c \\\n b.c\n'), ['a.c','b.c'])

if __name__=='__main__':
    unittest.main(verbosity=2)
