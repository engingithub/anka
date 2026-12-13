#!/usr/bin/env python3
"""Pinned nano diagnostic transport regressions; no Rust or guest build."""
import importlib.util
import os
import subprocess
import sys
import unittest
from anka_preprocessing_native import Engine,ROOT,policy

spec=importlib.util.spec_from_file_location('baseline',ROOT/'scripts/baseline-anka110-nano.py')
baseline=importlib.util.module_from_spec(spec);spec.loader.exec_module(baseline)

class BaselineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.engine=Engine();cls.addClassCleanup(cls.engine.close)

    def test_complete_source_larger_than_old_source_and_output_buffers(self):
        source=b'int main(){return 0;}\n'+b' '*180000+b'\n'
        r=self.engine.run(source,capacity=200000)
        self.assertEqual((r.status,r.output),(0,source))

    def test_more_than_eight_bundle_members_and_nested_diagnostic(self):
        members=[('h'+str(i),('#include "h'+str(i+1)+'"\n').encode()) for i in range(12)]
        members.append(('h12',b'\n#ifdef HAVE_CONFIG_H\n#include <config.h>\n#endif\n'))
        r=self.engine.run(b'#include "h0"\n',members,predefines=b'#define HAVE_CONFIG_H 1\n')
        self.assertEqual((r.status,r.member),(2,'h12'))
        self.assertEqual(members[-1][1][:r.offset].count(b'\n')+1,3)
        self.assertEqual(r.output,b'')
        r=self.engine.run(b'int x;\n');self.assertEqual(r.status,0);self.assertIsNone(r.member)

    def test_explicit_small_output_exhaustion_still_reported(self):
        self.assertEqual(self.engine.run(b'int x;\n',capacity=6).status,7)
        r=self.engine.run(b'int x;\n',capacity=7)
        self.assertEqual((r.status,r.output),(0,b'int x;\n'))

    def test_declared_source_ceiling_refuses_before_native_copy(self):
        with self.assertRaisesRegex(ValueError,'source bundle exceeds'):
            self.engine.run(b' '*101,selected={'source_bytes':100})
        with self.assertRaisesRegex(ValueError,'output capacity exceeds'):
            self.engine.run(b'',capacity=policy()['output_bytes']+1)

    def test_environment_override_reaches_native_transport(self):
        code='''from anka_preprocessing_native import Engine,policy
p=policy();assert p['source_bytes']==200000 and p['member_count']==16 and p['output_bytes']==300000
engine=Engine();data=b' '*199999+b'\\n'
r=engine.run(data,capacity=300000);assert (r.status,r.output)==(0,data)
try:engine.run(data+b' ')
except ValueError as e:assert 'source bundle exceeds' in str(e)
else:raise AssertionError('source ceiling ignored')
engine.close()
'''
        env=dict(os.environ,ANKA_PP_SOURCE_BYTES='200000',ANKA_PP_MEMBER_COUNT='16',ANKA_PP_OUTPUT_BYTES='300000')
        run=subprocess.run([sys.executable,'-c',code],cwd=ROOT/'scripts',env=env,capture_output=True,text=True,timeout=30)
        self.assertEqual(run.returncode,0,run.stderr)

    def test_invalid_environment_limit_is_rejected(self):
        env=dict(os.environ,ANKA_PP_SOURCE_BYTES='0')
        run=subprocess.run([sys.executable,'-c','from anka_preprocessing_native import policy; policy()'],
                           cwd=ROOT/'scripts',env=env,capture_output=True,text=True,timeout=30)
        self.assertNotEqual(run.returncode,0);self.assertIn('source_bytes must be',run.stderr)

    def test_source_manifest_selects_c_units_only(self):
        self.assertEqual(baseline.units('nano_SOURCES = \\\n a.h \\\n a.c \\\n b.c\n'),['a.c','b.c'])

if __name__=='__main__':unittest.main(verbosity=2)
