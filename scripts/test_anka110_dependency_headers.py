#!/usr/bin/env python3
"""Pinned-template generation, cumulative budgets and actual PP136/AnkaCC input."""
import copy
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import anka_dependency_headers as dependency
from anka_target_headers import ROOT,canonical,render,sha
from anka_regex_audit import limits,make_bundle,read_archive


class DependencyHeaders(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.lock=json.loads((ROOT/'third_party/dependencies.lock.json').read_text())
        cls.archive_dir=Path(os.environ.get('ANKA_DEPENDENCY_ARCHIVES',ROOT/'third_party/distfiles'))
        cls.archives={k:cls.archive_dir/v['archive'] for k,v in cls.lock['archives'].items()
                      if k in ('gettext','libiconv')}
        for p in cls.archives.values():
            if not p.is_file():raise RuntimeError('Missing pinned archive '+str(p)+'; populate third_party/distfiles or set ANKA_DEPENDENCY_ARCHIVES')
        cls.outputs,cls.receipt=dependency.generate_dependency_headers(cls.archives)

    def test_exact_upstream_templates_licenses_versions_and_explicit_gap(self):
        self.assertEqual(set(self.outputs),{'anka-target.h','gnu-gettext/gettext-runtime/intl/libgnuintl.h',
                                           'gnu-libiconv/libcharset/include/localcharset.h'})
        self.assertFalse(self.receipt['selected_headers_complete'])
        rows={r['name']:r for r in self.receipt['headers']}
        self.assertEqual(rows['iconv.h']['unresolved'],['USE_MBSTATE_T'])
        self.assertEqual(rows['iconv.h']['status'],'blocked')
        for h in dependency.profile()['headers']:
            if h['name']=='iconv.h':continue
            original=read_archive(self.archives[h['archive']],self.lock['archives'][h['archive']],
                                  limits(),only={h['template']})[h['template']]
            expected=original
            for name,value in dependency.DECISIONS[h['name']].items():
                expected=expected.replace(('@'+name+'@').encode(),value.encode())
            result=self.outputs[h['package']+'/'+h['output']]
            self.assertEqual(result,expected)
            self.assertIn(b'GNU Lesser General Public License',result)
        self.assertIn(b'#define LIBINTL_VERSION 0x010000',self.outputs['gnu-gettext/gettext-runtime/intl/libgnuintl.h'])
        self.assertFalse(self.receipt['configuration_complete'])

    def test_determinism_and_stale_recipe_output_policy_rejection(self):
        self.assertEqual((self.outputs,self.receipt),dependency.generate_dependency_headers(self.archives))
        bad=dict(self.outputs);bad['anka-target.h']+=b'\n'
        with self.assertRaises(ValueError):dependency.verify_dependency_headers(bad,self.receipt,self.archives)
        for field in ('manifest_sha256','generator_sha256','identity_sha256'):
            bad=copy.deepcopy(self.receipt);bad[field]='0'*64
            with self.assertRaises(ValueError):dependency.verify_dependency_headers(self.outputs,bad,self.archives)
        with self.assertRaises(ValueError):
            dependency.verify_dependency_headers(self.outputs,self.receipt,self.archives,selected={'schema_entries':8192})

    def test_cumulative_policy_exact_one_short_and_larger_without_reset(self):
        for key,exact in [('generated_bytes',sum(map(len,self.outputs.values()))),
            ('schema_entries',self.receipt['schema_entries']),('workspace_bytes',self.receipt['workspace_peak']),
            ('work_steps',self.receipt['work'])]:
            with self.subTest(key=key):
                self.assertEqual(dependency.generate_dependency_headers(self.archives,selected={key:exact})[0],self.outputs)
                with self.assertRaisesRegex(ValueError,key):
                    dependency.generate_dependency_headers(self.archives,selected={key:exact-1})
                self.assertEqual(dependency.generate_dependency_headers(self.archives,selected={key:exact*2})[0],self.outputs)

    def test_environment_selection_reaches_all_renderers_and_receipt(self):
        with patch.dict(os.environ,{'ANKA_TH_GENERATED_BYTES':'100000','ANKA_TH_SCHEMA_ENTRIES':'100'}):
            outputs,r=dependency.generate_dependency_headers(self.archives)
            self.assertEqual(outputs,self.outputs)
            self.assertEqual(r['policy']['generated_bytes'],100000)
            self.assertEqual(r['target_generation']['policy'],r['policy'])
        with patch.dict(os.environ,{'ANKA_TH_GENERATED_BYTES':'1000'}):
            with self.assertRaisesRegex(ValueError,'generated_bytes'):dependency.generate_dependency_headers(self.archives)

    def test_template_pin_and_unknown_abi_cannot_be_overridden(self):
        bad=copy.deepcopy(dependency.profile());bad['headers'][0]['template_sha256']='0'*64
        with patch.object(dependency,'profile',return_value=bad):
            with self.assertRaisesRegex(ValueError,'template identity'):dependency.generate_dependency_headers(self.archives)
        bad=copy.deepcopy(dependency.profile())
        for s in bad['headers'][0]['slots']:
            if s['name']=='USE_MBSTATE_T':s.update(state='present',value='0',provider='host')
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'profile.json';p.write_bytes(canonical(bad))
            with patch.object(dependency,'MANIFEST',p):
                with self.assertRaisesRegex(ValueError,'wide-character'):dependency.generate_dependency_headers(self.archives)
            wrong=Path(d)/'wrong.tar';wrong.write_bytes(b'not the pinned source')
            with self.assertRaisesRegex(ValueError,'SHA-256'):
                dependency.generate_dependency_headers(dict(self.archives,gettext=wrong))

    def test_absent_runtime_fact_never_claims_present_without_guest_evidence(self):
        slot=dict(name='HAVE_NEWLOCALE',kind='runtime',state='absent',style='token',
                  provider='reviewed target inventory',value='0',evidence_kind='reviewed-absence')
        self.assertEqual(render(b'@HAVE_NEWLOCALE@\n',[slot])[0],b'0\n')
        slot.update(state='present',value='1')
        with self.assertRaisesRegex(ValueError,'guest-runtime'):render(b'@HAVE_NEWLOCALE@\n',[slot])

    def test_generated_header_edges_and_metadata_preserve_authority(self):
        from anka_preprocessing_native import Engine
        from test_anka110_types import Types
        e=Engine();self.addCleanup(e.close)
        recipe={'package':'gnu-libiconv','include_directories':['lib','libcharset/include']}
        generated=dependency.package_members(self.outputs,self.receipt,'gnu-libiconv')
        root='lib/probe.c';source=b'#include "localcharset.h"\nint main(){return sizeof(char*)==16;}\n'
        members,edges,missing=make_bundle({root:source},root,recipe,
            generated_headers=generated,generation=self.receipt)
        self.assertEqual(missing,[])
        self.assertIn((root,34,'localcharset.h','libcharset/include/localcharset.h'),edges)
        self.assertFalse(any(v[3]=='@anka/dependency-headers-receipt.json' for v in edges))
        result=e.run(members.pop(root),members.items(),root=root,bindings=edges)
        self.assertEqual(result.status,0)
        Types.setUpClass();self.addCleanup(Types.doClassCleanups)
        Types('test_integer_tokens_and_widths').accepted(result.output.decode(),1)
        result=e.run(source,members.items(),root=root,bindings=[])
        self.assertEqual((result.status,result.output),(2,b''))
        with self.assertRaisesRegex(ValueError,'digest mismatch'):
            make_bundle({root:source},root,recipe,generated_headers={n:v+b'x' for n,v in generated.items()},generation=self.receipt)
        with self.assertRaisesRegex(ValueError,'overwrite'):
            make_bundle({root:source,**generated},root,recipe,generated_headers=generated,generation=self.receipt)

    def test_gettext_reaches_real_locale_gap_without_noop_provider(self):
        from anka_preprocessing_native import Engine
        e=Engine();self.addCleanup(e.close)
        root='gettext-runtime/intl/probe.c';source=b'#include "libgnuintl.h"\nint main(){return 0;}\n'
        members,edges,_=make_bundle({root:source},root,
            {'package':'gnu-gettext','include_directories':['gettext-runtime/intl']},
            generated_headers=dependency.package_members(self.outputs,self.receipt,'gnu-gettext'),generation=self.receipt)
        result=e.run(members.pop(root),members.items(),root=root,bindings=edges)
        self.assertEqual((result.status,result.member),(2,'gettext-runtime/intl/libgnuintl.h'))
        self.assertIn(b'locale.h',members[result.member][result.offset:result.offset+80])

    def test_cli_partial_diagnostic_and_strict_refusal_publish_atomically(self):
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)/'candidate'
            command=[sys.executable,str(ROOT/'scripts/generate-anka110-target-configuration.py'),
                '--dependency-headers','--archives-dir',str(self.archive_dir),'--diagnostic','--output',str(out)]
            r=subprocess.run(command+['--require-complete'],capture_output=True)
            self.assertNotEqual(r.returncode,0);self.assertFalse(out.exists())
            r=subprocess.run(command,capture_output=True);self.assertEqual(r.returncode,0,r.stderr)
            record=json.loads((out/'receipt.json').read_text())
            self.assertEqual(record,self.receipt)
            self.assertFalse((out/'gnu-libiconv/include/iconv.h').exists())
            before=(out/'receipt.json').read_bytes()
            r=subprocess.run(command,capture_output=True);self.assertNotEqual(r.returncode,0)
            self.assertEqual((out/'receipt.json').read_bytes(),before)
        with self.assertRaisesRegex(ValueError,'unresolved'):
            dependency.generate_dependency_headers(self.archives,mode='production',compiler_images={'stage3':b'a','abi2':b'b'})


if __name__=='__main__':unittest.main(verbosity=2)
