#!/usr/bin/env python3
"""Cheap pin, binding, policy and real compiler-transport regression checks."""
import io
import json
import os
from pathlib import Path
import tarfile
import tempfile
import unittest
from unittest.mock import patch

from anka_regex_audit import (ROOT, Compilers, acquire, diagnostic_config,
                             includes, limits, make_bundle, read_archive, sha, selected_port_sources)


class AuditChecks(unittest.TestCase):
    def test_unicode_port_requires_exact_sources_generator_and_revision(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);unit='userspace/lib/unicode/alpha.c'
            (root/unit).parent.mkdir(parents=True);(root/unit).write_bytes(b'int alpha;')
            (root/'generator.py').write_bytes(b'# pinned generator\n')
            manifest={'archive_sha256':'a'*64,'anka_port_revision':1,
                      'sources':[{'source':'lib/alpha.h','sha256':sha(b'upstream')}],
                      'generated':[{'path':unit,'sha256':sha((root/unit).read_bytes())}]}
            (root/'manifest.json').write_text(json.dumps(manifest))
            recipe={'package':'gnu-unicode','source_mode':'pinned-anka-unicode-port',
                    'source_manifest':'manifest.json','anka_port_revision':1,
                    'generator':'generator.py','generator_sha256':sha((root/'generator.py').read_bytes()),
                    'translation_units':[{'file':unit,'sha256':sha((root/unit).read_bytes())}]}
            files={'lib/alpha.h':b'upstream'};pin={'sha256':'a'*64}
            self.assertEqual(selected_port_sources(files,recipe,pin,root)[unit],b'int alpha;')
            for changed in [dict(recipe,anka_port_revision=2),dict(recipe,package='unrelated'),
                            dict(recipe,generator_sha256='0'*64),
                            dict(recipe,translation_units=[{'file':'../escape','sha256':'0'*64}])]:
                with self.assertRaises(ValueError):selected_port_sources(files,changed,pin,root)
            with self.assertRaisesRegex(ValueError,'upstream'):
                selected_port_sources({'lib/alpha.h':b'changed'},recipe,pin,root)
            (root/unit).write_bytes(b'changed')
            with self.assertRaisesRegex(ValueError,'source changed'):selected_port_sources(files,recipe,pin,root)

    def test_archive_identity_and_resource_refusals_precede_use(self):
        with tempfile.TemporaryDirectory() as directory:
            p=Path(directory)/'source.tar'
            with tarfile.open(p,'w') as t:
                entry=tarfile.TarInfo('source/lib/a.c');entry.size=4;t.addfile(entry,io.BytesIO(b'int '))
            pin=dict(root='source',sha256=sha(p.read_bytes()))
            self.assertEqual(read_archive(p,pin,limits()),{'lib/a.c':b'int '})
            with self.assertRaisesRegex(ValueError,'SHA-256'):
                read_archive(p,dict(pin,sha256='0'*64),limits())
            for field in ('archive_bytes','expanded_bytes'):
                with self.assertRaisesRegex(ValueError,field):read_archive(p,pin,dict(limits(),**{field:1}))

    def test_unsafe_tar_member_is_never_extracted(self):
        with tempfile.TemporaryDirectory() as directory:
            p=Path(directory)/'source.tar'
            with tarfile.open(p,'w') as t:
                entry=tarfile.TarInfo('source/../escape');entry.size=1;t.addfile(entry,io.BytesIO(b'x'))
            with self.assertRaisesRegex(ValueError,'unsafe'):
                read_archive(p,dict(root='source',sha256=sha(p.read_bytes())),limits())
            self.assertFalse((Path(directory)/'escape').exists())

    def test_literal_binding_is_requester_delimiter_specific_and_never_host_fallback(self):
        files={'lib/a.c':b'#include "yes.h"\n#include <assert.h>\n',
               'lib/yes.h':b'int f();\n','unrelated/assert.h':b'int errno;\n'}
        members,bindings,missing=make_bundle(files,'lib/a.c',{'include_directories':['lib']})
        self.assertEqual(bindings,[('lib/a.c',34,'yes.h','lib/yes.h')])
        self.assertEqual(missing[0]['spelling'],'assert.h')
        self.assertNotIn('unrelated/assert.h',members)

    def test_comments_and_uninstantiated_templates_do_not_supply_headers(self):
        source=b'/*\n#include <fake.h>\n*/\n#include <uchar.h>\n'
        self.assertEqual(list(includes(source)),[(60,'uchar.h',4)])
        members,bindings,missing=make_bundle({'lib/a.c':source,'lib/uchar.in.h':b'@TYPE@\n'},
                                           'lib/a.c',{'include_directories':['lib']})
        self.assertEqual(bindings,[])
        self.assertEqual(missing[0]['templates'],['lib/uchar.in.h'])
        self.assertNotIn('lib/uchar.in.h',members)

    def test_configuration_preserves_nls_without_inventing_host_types(self):
        data=diagnostic_config()
        self.assertIn(b'#define ENABLE_NLS 1',data)
        self.assertIn(b'#define _REGEX_LARGE_OFFSETS 1',data)
        self.assertNotIn(b'#define _GL_WCHAR_T_IS_UCS4',data)
        self.assertNotIn(b'#define GNULIB_REGEX_SINGLE_THREAD',data)
        self.assertNotIn(b'typedef',data)

    def test_invalid_and_nondefault_diagnostic_policies(self):
        with patch.dict(os.environ,{'ANKA_REGEX_AUDIT_COMPILER_SOURCE_BYTES':'2097152'}):
            self.assertEqual(limits()['compiler_source_bytes'],2097152)
        for value in ('0','-1','nan','1.5','bad'):
            with self.subTest(value=value),patch.dict(os.environ,{'ANKA_REGEX_AUDIT_WORKER_TIMEOUT_SECONDS':value}):
                with self.assertRaises(ValueError):limits()

    def test_no_network_without_fetch_and_no_bad_download_publication(self):
        pin=dict(archive='x.tar',url='https://example.invalid/x.tar',sha256='0'*64)
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaisesRegex(ValueError,'missing pinned'):
                acquire(pin,directory,limits(),False)
            with patch('anka_regex_audit.urlopen',return_value=io.BytesIO(b'wrong')):
                with self.assertRaisesRegex(ValueError,'SHA-256'):acquire(pin,directory,limits(),True)
            self.assertFalse((Path(directory)/'x.tar').exists())

    def test_recipe_and_existing_nano_pin_match(self):
        lock=json.loads((ROOT/'third_party/dependencies.lock.json').read_text())
        self.assertEqual(lock['archives']['nano']['sha256'],json.loads((ROOT/'config/nano-baseline.json').read_text())['source_sha256'])
        for name,p in lock['packages'].items():
            data=(ROOT/p['build_recipe']).read_bytes()
            self.assertEqual(sha(data),p['build_recipe_sha256'])
            recipe=json.loads(data)
            self.assertEqual(len({r['file'] for r in recipe['translation_units']}),len(recipe['translation_units']))
            self.assertFalse(recipe['configuration_complete'])
            self.assertEqual(p['anka_port_revision'],0 if name=='gnu-regex' else 1)
            self.assertEqual(p['patches'],['typed table lookup transformation in scripts/generate-anka110-unicode.py'] if name=='gnu-unicode' else [])


class NativeTransportChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.compilers=Compilers(limits());cls.addClassCleanup(cls.compilers.close)

    def test_controls_and_known_gaps_reach_both_real_compilers(self):
        for source,control in [('int f(int a,int b,int c,int d){return a;}int main(){return f(42,0,0,0);}\n',True),
                                ('int f(int a,int b,int c,int d,int e){return a;}int main(){return 0;}\n',False),
                                ('struct S{unsigned flag:1;};int main(){return 0;}\n',False)]:
            result=self.compilers.compile(source)
            self.assertEqual(result['stage3']['status'],result['abi2']['status'])
            if control:self.assertEqual(result['stage3']['status'],0)
            for row in result.values():
                self.assertEqual(row['emitted'],row['status']==0)
                self.assertGreater(row['cursor'],0)

    def test_source_beyond_old_20k_fixture_and_selected_refusal(self):
        source=b' '*70000+b'int main(){return 42;}\n'
        self.assertEqual([v['status'] for v in self.compilers.compile(source).values()],[0,0])
        before=self.compilers.selected['compiler_source_bytes']
        try:
            self.compilers.selected['compiler_source_bytes']=65536
            result=self.compilers.compile(source)
            self.assertTrue(all(v['category']=='resource' and v['status'] is None for v in result.values()))
        finally:self.compilers.selected['compiler_source_bytes']=before

    def test_native_geometry_refuses_before_writing_outside_transport(self):
        before=self.compilers.selected['native_memory_bytes']
        try:
            self.compilers.selected['native_memory_bytes']=4096
            with self.assertRaisesRegex(ValueError,'native_memory_bytes'):
                self.compilers.compile('int main(){return 0;}\n')
        finally:self.compilers.selected['native_memory_bytes']=before

    def test_missing_header_is_reported_by_real_pp136_before_compilation(self):
        from anka_preprocessing_native import Engine
        engine=Engine()
        try:
            result=engine.run(b'#include <errno.h>\nint main(){return 0;}\n',bindings=[])
            self.assertEqual(result.status,2)
            self.assertEqual(result.output,b'')
        finally:engine.close()


if __name__=='__main__':unittest.main(verbosity=2)
