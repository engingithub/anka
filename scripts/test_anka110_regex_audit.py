#!/usr/bin/env python3
"""Cheap pin, binding, policy and real compiler-transport regression checks."""
import io
import importlib.util
import json
import os
from pathlib import Path
import tarfile
import tempfile
import unittest
from unittest.mock import patch

from anka_regex_audit import (ROOT, Compilers, acquire, diagnostic_config,
                             includes, limits, make_bundle, read_archive, sha, selected_port_sources)

spec=importlib.util.spec_from_file_location('regex_audit_cli',ROOT/'scripts/audit-anka110-regex.py')
audit_cli=importlib.util.module_from_spec(spec);spec.loader.exec_module(audit_cli)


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
            usage={}
            self.assertEqual(read_archive(p,pin,limits(),usage=usage),{'lib/a.c':b'int '})
            self.assertEqual(usage,dict(archive_bytes=p.stat().st_size,expanded_regular_bytes=4,
                                       archive_members=1,regular_files=1))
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
        source=b'/*\n#include <fake.h>\n*/\n#include <fixture-uninstantiated.h>\n'
        self.assertEqual(list(includes(source)),[(60,'fixture-uninstantiated.h',4)])
        members,bindings,missing=make_bundle({'lib/a.c':source,'lib/fixture-uninstantiated.in.h':b'@TYPE@\n'},
                                           'lib/a.c',{'include_directories':['lib']})
        self.assertEqual(bindings,[])
        self.assertEqual(missing[0]['templates'],['lib/fixture-uninstantiated.in.h'])
        self.assertNotIn('lib/fixture-uninstantiated.in.h',members)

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
        with patch.dict(os.environ,{'ANKA_REGEX_AUDIT_ABI_TABLE_ENTRIES':'4097'}):
            with self.assertRaisesRegex(ValueError,'request-format'):limits()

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
                                ('int f(int a,int b,int c,int d,int e){return a;}int main(){return f(42,0,0,0,0);}\n',True),
                                ('int f(int a){return a;}int main(){int (*p)(int)=f;return p(42);}\n',True),
                                ('int f(char *fmt,...);int main(){return 0;}\n',True),
                                ('struct S{unsigned flag:1;};int main(){return 0;}\n',True),
                                ('struct S{unsigned flag:1;};int main(){struct S s={1};return s.flag;}\n',True),
                                ('struct S{unsigned flag:65;};int main(){return 0;}\n',False)]:
            result=self.compilers.compile(source)
            self.assertEqual(result['stage3']['status'],result['abi2']['status'])
            if control:self.assertEqual(result['stage3']['status'],0)
            else:self.assertNotEqual(result['stage3']['status'],0)
            for row in result.values():
                self.assertEqual(row['emitted'],row['status']==0)
                self.assertGreater(row['cursor'],0)
                self.assertEqual(row['artifact_bytes']>0,row['emitted'])
                if row['emitted']:self.assertEqual(len(row['artifact_sha256']),64)
            if control:self.assertEqual(result['stage3']['artifact_sha256'],result['abi2']['artifact_sha256'])

    def test_output_capacity_request_is_not_a_language_failure(self):
        source=(ROOT/'src/anka64/os/compiler_retry/fixtures/producer_tables.c').read_bytes()
        before=self.compilers.selected['compiler_output_bytes']
        try:
            self.compilers.selected['compiler_output_bytes']=65536
            refused=self.compilers.compile(source)['abi2']
            self.assertEqual(refused['category'],'resource')
            self.assertEqual(refused['capacity_request_role'],3)
            self.assertGreater(refused['requested_capacity'],65536)
            self.assertEqual(refused['artifact_bytes'],0)
            self.compilers.selected['compiler_output_bytes']=1048576
            admitted=self.compilers.compile(source)
            self.compilers.selected['compiler_output_bytes']=2097152
            larger=self.compilers.compile(source)
            for profile in ('stage3','abi2'):
                self.assertEqual(admitted[profile]['status'],0)
                self.assertEqual(larger[profile]['status'],0)
                self.assertEqual(admitted[profile]['artifact_sha256'],larger[profile]['artifact_sha256'])
                self.assertEqual(larger[profile]['resources']['output_capacity_bytes'],2097152)
        finally:self.compilers.selected['compiler_output_bytes']=before

    def test_nondefault_native_backing_is_honored_and_geometry_refuses_early(self):
        selected=dict(limits(),native_memory_bytes=8388608)
        compiler=Compilers(selected)
        try:
            result=compiler.compile('int main(){return 42;}\n')
            self.assertTrue(all(row['status']==0 for row in result.values()))
            self.assertEqual(result['stage3']['resources']['stage3_memory_bytes'],8388608)
        finally:compiler.close()
        with self.assertRaisesRegex(ValueError,'native_memory_bytes'):
            Compilers(dict(selected,native_memory_bytes=4096))

    def test_call_policy_reaches_both_actual_compilers(self):
        from anka_compiler_policy import selected as compiler_policy
        names=('call_arguments','call_packet_bytes','call_signature_bytes','call_validation_steps')
        policy=compiler_policy()
        source=b'int f(int a,int b,int c,int d,int e){return a;}int main(){return f(42,0,0,0,0);}\n'
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'compiler.conf'
            path.write_text('\n'.join(k+'='+str(4 if k=='call_arguments' else v) for k,v in policy.items())+'\n')
            try:
                self.compilers.abi.lib.set_calls(4,*(policy[k] for k in names[1:]))
                with patch.dict(os.environ,{'ANKA_COMPILER_RUN_CONFIG':str(path)}):
                    result=self.compilers.compile(source)
                self.assertEqual([result[p]['status'] for p in ('stage3','abi2')],[36,36])
                self.assertTrue(all(r['category']=='resource' for r in result.values()))
            finally:self.compilers.abi.lib.set_calls(*(policy[k] for k in names))
        self.assertTrue(all(r['status']==0 for r in self.compilers.compile(source).values()))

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

    def test_macro_diagnostic_uses_physical_token_origin(self):
        from anka_preprocessing_native import Engine
        engine=Engine()
        raw=b'#line 99 "generated.y"\n#define NUMBER 12345\nint main(){return NUMBER;}\n'
        try:
            result=engine.run(raw,root='physical.c',bindings=[])
            self.assertEqual(result.status,0)
            cursor=result.output.index(b'12345')+3
            compilers={'stage3':dict(cursor=cursor),'abi2':dict(cursor=len(result.output))}
            audit_cli.compiler_sites(compilers,result,{'physical.c':raw})
            origin=compilers['stage3']['origin']
            self.assertEqual(origin['member'],'physical.c')
            self.assertEqual(origin['physical_offset'],raw.rindex(b'NUMBER'))
            self.assertEqual(origin['physical_line'],3)
            self.assertEqual(origin['presumed_name'],'generated.y')
            self.assertTrue(compilers['abi2']['at_end_of_input'])
            self.assertIsNone(compilers['abi2']['origin'])
        finally:engine.close()


if __name__=='__main__':unittest.main(verbosity=2)
