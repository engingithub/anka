#!/usr/bin/env python3
"""Actual native PP136, Stage-3, ABI-2 and ankald header/link diagnostics."""
import ctypes
import json
import re
import shutil
import tempfile
import unittest
from pathlib import Path
from anka_preprocessing_native import Engine,policy
from anka_regex_audit import Compilers,limits
from anka_nls_header import ROOT,API,PROVIDER_SHA256,verify
from anka_nano_target import load_profile,header,bundle
from anka_target_headers import generate
HEADERS=[(n,(ROOT/'userspace/include'/n).read_bytes()) for n in ('libintl.h','locale.h','anka/locale_types.h')]
CONSUMER=(ROOT/'scripts/nls-interface-consumer.c').read_bytes()
PROVIDER=(ROOT/'scripts/nls-interface-provider.c').read_bytes()

class NLSCompiler(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pp=Engine();cls.addClassCleanup(cls.pp.close)
        cls.cc=Compilers(limits());cls.addClassCleanup(cls.cc.close)
    def pp_run(self,source,*,deny=None,**kw):
        source=source.encode() if isinstance(source,str) else source
        if not source.endswith(b'\n'):source+=b'\n'
        edges=[]
        for requester,data in [('/main.c',source)]+HEADERS:
            for h in re.findall(rb'^\s*#\s*include\s*<([^>]+)>',data,re.M):
                edge=(requester,60,h.decode(),h.decode())
                if edge not in edges and h.decode()!=deny:edges.append(edge)
        return self.pp.run(source,HEADERS,bindings=edges,**kw)
    def images(self,source,reject=False):
        pp=self.pp_run(source)
        self.assertEqual(pp.status,0,(source,pp.status,pp.offset))
        rows=self.cc.compile(pp.output)
        if reject:
            for route,row in rows.items():
                self.assertNotEqual(row['status'],0,(route,source,row))
                self.assertFalse(row['emitted'],(route,source,row))
            return
        self.assertEqual([r['status'] for r in rows.values()],[0,0],(source,rows))
        n=rows['stage3']['artifact_bytes'];buf=ctypes.create_string_buffer(n)
        self.cc.stage.lib.tc_copy(buf,n)
        status,image=self.cc.abi.compile(pp.output,self.cc.selected['compiler_output_bytes'])
        self.assertEqual(status,0)
        self.assertEqual(buf.raw,image,source)
        return image
    def test_header_guards_routes_and_target_locale(self):
        verify()
        r=self.pp_run(CONSUMER)
        self.assertEqual(r.status,0)
        for name,_ in API:
            # exactly one declaration, plus a call, all on protected prefixed routes
            self.assertEqual(len(re.findall(rb'char\s*\*\s*libintl_'+name.encode()+rb'\s*\(',r.output)),1)
            self.assertNotRegex(r.output,rb'\b'+name.encode()+rb'\s*\(')
            self.assertIn(b'libintl_'+name.encode()+b'(',r.output)
        self.images(CONSUMER)
        self.images(PROVIDER)
    def test_real_separate_modules_and_missing_provider(self):
        from test_anka110_main_entry import EntryChecks,symbols
        app=self.images(CONSUMER);impl=self.images(PROVIDER)
        self.assertTrue({'libintl_'+name for name,_ in API}<=symbols(app).keys())
        self.assertTrue({'libintl_'+name for name,_ in API}<=symbols(impl).keys())
        EntryChecks.setUpClass()
        try:
            linker=EntryChecks('test_output_capacity_and_unresolved_import_fail_before_output')
            missing=linker.link([app]);self.assertEqual(missing[0],4);self.assertEqual(missing[3],b'')
            linked=linker.link([app,impl]);self.assertEqual(linked[0],0,linked[:3]);self.assertTrue(linked[3])
        finally:EntryChecks.doClassCleanups()
    def test_wrong_declarations_and_calls_fail_both_paths(self):
        for src in (
            'char *libintl_ngettext(const char *s,const char *p,unsigned int n);int main(){return 0;}',
            'char *libintl_dcgettext(const char *d,const char *m,long c);int main(){return 0;}',
            'int main(){gettext("a","b");return 0;}',
            'int main(){return (unsigned long)gettext("a");}',
        ):
            with self.subTest(src=src):self.images('#include <libintl.h>\n'+src,reject=True)
    def test_authorized_edges_and_selected_work_limit(self):
        for denied in ('libintl.h','locale.h','anka/locale_types.h'):
            result=self.pp_run(CONSUMER,deny=denied)
            self.assertEqual(result.status,2);self.assertEqual(result.output,b'')
        source='#include <libintl.h>\nint main(){return 42;}\n'
        r=self.pp_run(source);self.assertEqual(r.status,0)
        selected=policy()
        denied=self.pp_run(source,selected={'work_steps':min(selected['work_steps'],r.work-1)})
        self.assertNotEqual(denied.status,0);self.assertEqual(denied.output,b'')
    def test_truthful_generation_and_changed_provider_refusal(self):
        facts,receipt=generate()
        self.assertIn(b'#define HAVE_LIBINTL_H 1',facts)
        for name in (b'HAVE_GETTEXT',b'HAVE_DCGETTEXT',b'LIBINTL_VERSION',b'__USE_GNU_GETTEXT'):
            self.assertNotIn(b'#define '+name,facts)
        for name in ('libintl.h','locale.h','anka/locale_types.h'):
            self.assertIn('userspace/include/'+name,receipt['providers'])
        self.assertIn('NLS catalogs',receipt['profile']['unresolved_runtime'])
        current=load_profile(ROOT/'config/nano-target.json')
        result=header(current)
        self.assertIn(b'#define ENABLE_NLS 1',result);self.assertIn(b'#define ENABLE_UTF8 1',result)
        self.assertNotIn(b'#undef HAVE_LIBINTL_H',result)
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            for name in ('libintl.h',*PROVIDER_SHA256):
                p=root/'userspace/include'/name;p.parent.mkdir(parents=True,exist_ok=True)
                shutil.copyfile(ROOT/'userspace/include'/name,p)
            verify(root)
            p=root/'userspace/include/libintl.h';data=p.read_bytes()
            p.write_bytes(data.replace(b'unsigned long n',b'unsigned int n'))
            with self.assertRaises(ValueError):verify(root)
            p.write_bytes(data)
            p=root/'userspace/include/locale.h';p.write_bytes(p.read_bytes().replace(b'LC_MESSAGES 5',b'LC_MESSAGES 6'))
            with self.assertRaises(ValueError):verify(root)
    def test_impact_runner_modes(self):
        import anka_nls_runtime as runner
        native=runner.selection('--native')
        self.assertTrue(native)
        self.assertTrue(all(cmd[0]!='cargo' for _,cmd,_ in native))
        guest=runner.selection('--guest-only')
        self.assertEqual([label for label,_,_ in guest],['build','focused','guest'])
        self.assertEqual(guest[-1][2],runner.GUEST)
        self.assertIn('--ignored',guest[-1][1])
        self.assertNotIn('regression',[label for label,_,_ in guest])
        self.assertEqual(runner.selection('--full-regression')[-1][2],'FULL')
        with self.assertRaises(ValueError):runner.selection('--all')
    def test_nano_bundle_binds_header_and_transitive_locale(self):
        profile=load_profile(ROOT/'config/nano-target.json')
        with tempfile.TemporaryDirectory() as d:
            source=Path(d)/'root.c'
            source.write_bytes(b'#include <config.h>\n#if ENABLE_NLS && HAVE_LIBINTL_H\n#include <libintl.h>\n#endif\n')
            members,edges,predefines=bundle(source,profile)
            for edge in (('root.c',60,'libintl.h','@anka/libintl.h'),('@anka/libintl.h',60,'locale.h','@anka/locale.h'),('@anka/locale.h',60,'anka/locale_types.h','@anka/anka/locale_types.h')):
                self.assertIn(edge,edges)
            r=self.pp.run(source.read_bytes(),members.items(),root=source.name,bindings=edges,predefines=predefines)
            self.assertEqual(r.status,0);self.assertIn(b'libintl_gettext',r.output)
if __name__=='__main__':unittest.main(verbosity=2)
