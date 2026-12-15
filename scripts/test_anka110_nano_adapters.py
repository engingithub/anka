#!/usr/bin/env python3
"""TC139 native compiler/preprocessor/linker preflight. Rust runs on the laptop."""
import json
import ast
import re
from pathlib import Path
import struct
import unittest
from anka_preprocessing_native import Engine
import test_anka110_strings_compiler as strings
from test_anka110_strings_compiler import sections, manifest

ROOT=Path(__file__).resolve().parents[1]
class Adapters(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        strings.StringCompilerChecks.setUpClass();cls.addClassCleanup(strings.StringCompilerChecks.doClassCleanups)
        cls.c=strings.StringCompilerChecks('test_decoding_exact_payload_and_one_terminator')
        cls.pp=Engine();cls.addClassCleanup(cls.pp.close)
    def compile(self,source,profile):
        status,module=self.c.compile(source,profile)
        self.assertEqual(status,0,(profile,source));return module
    def accepted(self,source):
        for profile in ('stage3','abi2'):
            with self.subTest(profile=profile,source=source):
                module=self.compile(source,profile)
                self.assertEqual(self.c.entry.link([module],3)[0],0)
                code,meta=sections(module);manifest(code,meta)
    def test_all_thirteen_baseline_sources(self):
        for row in json.loads((ROOT/'docs/NANO_ADAPTER_DECLARATION_BASELINE.json').read_text())['probes']:
            with self.subTest(case=row['id']):
                source=row['source'].encode();self.assertTrue(source.endswith(b'\n'))
                result=self.pp.run(source);self.assertEqual(result.status,0)
                self.accepted(result.output.decode())
    def test_dimensions_initialization_qualification_and_nondecay(self):
        for source in [
            'int main(){int a[][3]={{1,2,3},{4,5,42}};int (*p)[3]=a;return p[1][2];}',
            'typedef int Row[3];int main(){Row a[2]={{1,2,3},{4,5,42}};const Row *p=a;return p[1][2];}',
            'int main(){int a[]={1,2,3};return sizeof(a);}',
            'int main(){int a[]={[3]=42};return sizeof(a);}',
            'int main(){char a[]="anka";char b[2][3]={"ab","cd"};return sizeof(a)+sizeof(b);}',
            'int main(){int x=42;int *a[2][3]={{0,0,0},{0,0,&x}};return *a[1][2];}',
            'int main(){return sizeof(int (*)[3])+sizeof(int[2][3]);}',
        ]:self.accepted(source)
        for source in [
            'int main(){int a[2][0];return 0;}',
            'int main(){int a[2][];return 0;}',
            'int main(){int n=2;int a[n];return 0;}',
            'int main(){int a[2][3];int b[2][3];a=b;return 0;}',
            'typedef int Row[3];int main(){const Row a={1,2,3};a[0]=4;return 0;}',
            'int main(){int a[2][3];int (*p)[2]=a;return 0;}',
            'int main(){int a[4095][4095];return 0;}',
        ]:
            for p in ('stage3','abi2'):
                with self.subTest(rejected=source,profile=p):self.assertNotEqual(self.c.compile(source,p)[0],0)
    def test_public_graph_compatibility_is_independent_of_local_ids(self):
        provider='typedef struct {int a[2][3];char *p;} R;int f(R *r){return r->a[1][2];}'
        caller='struct Unrelated{int x;};typedef int Noise[7];typedef struct {int a[2][3];char *p;} R;int f(R *r);int main(){R r={};return f(&r);}'
        for a,b in [('stage3','abi2'),('abi2','stage3')]:
            left=self.compile(provider,a);right=self.compile(caller,b)
            self.assertEqual(self.c.entry.link([left,right],3)[0],0)
            for changed in [caller.replace('a[2][3]','a[3][2]'),caller.replace('char *p','int *p'),caller.replace('int a[2][3]','int b[2][3]')]:
                self.assertNotEqual(self.c.entry.link([left,self.compile(changed,b)],3)[0],0)
    def test_named_opaque_bridge_cannot_hide_conflicting_definitions(self):
        for p in ('stage3','abi2'):
            sources=['struct N{int x;};int f(struct N *p){return p->x;}',
                'struct N;int f(struct N *p);int g(struct N *p){return f(p);}',
                'struct N{char x;};int g(struct N *p);int main(){struct N n={1};return g(&n);}']
            modules=[self.compile(s,p) for s in sources]
            self.assertNotEqual(self.c.entry.link(modules,3)[0],0)
    def preprocess(self,source,root):
        names=['anka/file.h','anka/directory.h','anka/path.h','dirent.h','stdlib.h']
        members=[('/include/'+n,(ROOT/'userspace/include'/n).read_bytes()) for n in names]
        members.append(('/lib/dirent.c',(ROOT/'userspace/lib/dirent.c').read_bytes()))
        bindings=[(r,60,n,'/include/'+n) for r in [root,'/lib/dirent.c'] for n in names]
        bindings.append((root,34,'../lib/dirent.c','/lib/dirent.c'))
        result=self.pp.run(source,root=root,members=members,bindings=bindings)
        self.assertEqual(result.status,0,result);return result.output.decode()
    def test_actual_adapter_library_and_guest_source(self):
        source=(ROOT/'userspace/bin/nano_adapter_probe.c').read_bytes()
        self.accepted(self.preprocess(source,'/bin/nano_adapter_probe.c'))
        lib=self.preprocess(b'#include "../lib/dirent.c"\n','/bin/library.c')
        caller=self.preprocess(b'#include <dirent.h>\nint main(){DIR *d=opendir("/");if(d==0)return 1;return closedir(d);}\n','/bin/caller.c')
        for p in ('stage3','abi2'):
            self.assertEqual(self.c.entry.link([self.compile(lib,p),self.compile(caller,p)],3)[0],0)
    def test_every_laptop_source_and_cross_module_probe(self):
        text=(ROOT/'src/anka64/userspace_rebuild/nano_adapters_tests.rs').read_text()
        cases=text.split('const CASES:',1)[1].split('const BORROW_CASES:',1)[0]
        for literal in re.findall(r',\s*(b"(?:[^"\\]|\\.)*")\s*,ProcessResult',cases):
            self.accepted(ast.literal_eval(literal).decode())
        prefix=ast.literal_eval(re.search(r'let mut s=(b"(?:[^"\\]|\\.)*")\.to_vec',text)[1])
        tails=text.split('const BORROW_CASES:',1)[1].split('pub(crate) fn borrow_source',1)[0]
        for literal in re.findall(r',\s*(b"(?:[^"\\]|\\.)*")\s*\)',tails):
            self.accepted(self.preprocess(prefix+ast.literal_eval(literal)+b'}\n','/bin/nano_adapter_probe.c'))
        source=[ast.literal_eval(re.search(r'const '+n+r':&\[u8\]=(b"(?:[^"\\]|\\.)*");',text)[1]).decode() for n in ('PROVIDER','CALLER')]
        for p in ('stage3','abi2'):
            modules=[self.compile(s,p) for s in source]
            self.assertEqual(self.c.entry.link(modules,3)[0],0)
            self.assertEqual(self.c.entry.link(modules[::-1],3)[0],0)
    def test_link_graph_work_is_selected_and_exhaustion_publishes_nothing(self):
        source='struct R{int a[2][3];};int f(struct R *p){return p->a[1][2];}'
        caller='struct R{int a[2][3];};int f(struct R *p);int main(){struct R r={};return f(&r);}'
        modules=[self.compile(source,'stage3'),self.compile(caller,'abi2')]
        for work in (1,10000000):
            result=self.c.entry.link(modules,3,type_work=work)
            if work==1:self.assertNotEqual(result[0],0);self.assertEqual(result[3],b'')
            else:self.assertEqual(result[0],0)

if __name__=='__main__':unittest.main(verbosity=2)
