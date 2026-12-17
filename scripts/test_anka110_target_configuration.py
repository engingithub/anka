#!/usr/bin/env python3
import copy
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from anka_target_headers import ROOT,canonical,generate,policy,render,reviewed_profile,verify

class Generation(unittest.TestCase):
    def test_determinism_and_all_identity_dimensions(self):
        b,r=generate();self.assertEqual((b,r),generate());self.assertTrue(verify(b,r))
        for key in ('template_sha256','generator_sha256','identity_sha256','output_sha256'):
            bad=copy.deepcopy(r);bad[key]='0'*64
            with self.assertRaises(ValueError):verify(b,bad)
        bad=copy.deepcopy(r);bad['profile']['anka_port_revision']+=1
        with self.assertRaises(ValueError):verify(b,bad)
        bad=copy.deepcopy(r);bad['dependencies']['packages']['gnu-gettext']['upstream_version']='host'
        with self.assertRaises(ValueError):verify(b,bad)
        with self.assertRaises(ValueError):verify(b+b' ',r)
        with self.assertRaises(ValueError):verify(b,r,bindings=[('main.c',60,'facts.h','@anka/facts.h')])
        with self.assertRaises(ValueError):verify(b,r,selected={'schema_entries':8192})
        with patch.dict(os.environ,{'ANKA_PP_LOGICAL_NAME_BYTES':'2097152'}):
            with self.assertRaises(ValueError):verify(b,r)
        a,x=generate(compiler_images={'stage3':b'a','abi2':b'b'},mode='production')
        self.assertEqual(a,b);self.assertNotEqual(x['identity_sha256'],r['identity_sha256'])
        with self.assertRaises(ValueError):verify(a,x,compiler_images={'stage3':b'x','abi2':b'b'},mode='production')
    def test_unknown_absent_present_and_macro_styles_are_distinct(self):
        base=dict(name='HAVE_X',kind='header',state='absent',style='presence',provider='reviewed absence')
        b,_=render(b'@HAVE_X@\n',[base]);self.assertEqual(b,b'#undef HAVE_X\n')
        base['style']='numeric';b,_=render(b'@HAVE_X@\n',[base]);self.assertEqual(b,b'#define HAVE_X 0\n')
        base['state']='unknown'
        with self.assertRaisesRegex(ValueError,'unresolved'):render(b'@HAVE_X@\n',[base])
        base.update(state='present',value='1',kind='runtime')
        with self.assertRaisesRegex(ValueError,'guest-runtime'):render(b'@HAVE_X@\n',[base])
    def test_unresolved_real_template_cannot_be_published_as_header(self):
        with self.assertRaisesRegex(ValueError,'unresolved'):render(b'int @WCHAR_T@ x;\n',reviewed_profile()['slots'])
        with self.assertRaises(ValueError):generate(mode='production')
    def test_sorted_schema_no_duplicates_no_injected_directives(self):
        slots=reviewed_profile()['slots'];t=b'@HAVE_ERRNO_H@\n'
        for bad in (slots[::-1],slots+[slots[-1]], [dict(slots[0],value='1\n#define HOST 1')],
                    [dict(slots[0],unexpected=True)], [dict(slots[0],style='bad',state='unknown')]):
            with self.assertRaises(ValueError):render(t,bad)
        for bindings in ([('b',60,'x','y'),('a',60,'x','y')],[('a',60,'x','y')]*2):
            with self.assertRaises(ValueError):generate(bindings=bindings)
    def test_generation_limits_exact_then_one_short_and_larger(self):
        t=(ROOT/'config/templates/anka-target.h.in').read_bytes();slots=reviewed_profile()['slots'];b,r=render(t,slots)
        for key,exact in [('generated_bytes',len(b)),('schema_entries',len(slots)),('workspace_bytes',r['workspace_peak']),('work_steps',r['work'])]:
            with self.subTest(key=key):
                self.assertEqual(render(t,slots,{key:exact})[0],b)
                with self.assertRaises(ValueError):render(t,slots,{key:exact-1})
                self.assertEqual(render(t,slots,{key:exact*2})[0],b)
    def test_nondefault_policy_and_invalid_environment(self):
        with patch.dict(os.environ,{'ANKA_TH_GENERATED_BYTES':'12000'}):self.assertEqual(policy()['generated_bytes'],12000)
        for value in ('0','-1','junk',str(1<<63)):
            with patch.dict(os.environ,{'ANKA_TH_GENERATED_BYTES':value}):
                with self.assertRaises(ValueError):policy()
    def test_target_facts_do_not_advertise_gcc_or_nls_runtime(self):
        from anka_preprocessing_native import Engine
        b,r=generate();e=Engine();self.addCleanup(e.close)
        source=b+b'\n#if _GL_GNUC_PREREQ(4,3)\n#error no\n#endif\nSIZEOF_INT SIZEOF_LONG SIZEOF_VOID_P\n'
        result=e.run(source);self.assertEqual(result.status,0);self.assertEqual(result.output.split(),[b'8',b'8',b'16'])
        self.assertNotIn(b'#define __GNUC__',b);self.assertNotIn(b'#define HAVE_GETTEXT',b)
        self.assertEqual(r['profile']['abi']['size_t'],'unsigned long')
    def test_cli_failure_preserves_previous_candidate_and_success_is_complete(self):
        import subprocess,sys,json
        script=ROOT/'scripts/generate-anka110-target-configuration.py'
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)/'candidate'
            command=[sys.executable,str(script),'--output',str(out)]
            r=subprocess.run(command,capture_output=True);self.assertNotEqual(r.returncode,0);self.assertFalse(out.exists())
            r=subprocess.run(command+['--diagnostic'],capture_output=True);self.assertEqual(r.returncode,0,r.stderr)
            self.assertTrue((out/'anka-target.h').is_file());before=(out/'receipt.json').read_bytes()
            r=subprocess.run(command+['--diagnostic'],capture_output=True);self.assertNotEqual(r.returncode,0)
            self.assertEqual((out/'receipt.json').read_bytes(),before)

if __name__=='__main__':unittest.main(verbosity=2)
