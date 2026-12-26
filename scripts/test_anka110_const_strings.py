#!/usr/bin/env python3
"""Laptop-only TC159 integrity and gate failure controls. No application builds."""
import contextlib
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
T=ROOT/'theories'
def load(name,file):
    spec=importlib.util.spec_from_file_location(name,ROOT/'scripts'/file)
    mod=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

g=load('csi_generator','generate-anka110-const-strings.py')
gate=load('csi_runner','check-anka109-gates.py')
def read(name): return json.loads((ROOT/name).read_text())
def sha(path):
    data=path.read_bytes()
    return hashlib.sha1(('blob %d\0'%len(data)).encode()+data).hexdigest()

class ConstStrings(unittest.TestCase):
    def test_exact_pairs(self):
        self.assertEqual(tuple(g.PREFIX+f for f in g.FAMILIES),gate.CONST_STRING_PAIRS)
        seen=set()
        for family,rows in g.cases().items():
            self.assertTrue(rows)
            for name,claim in rows:
                self.assertNotIn(name,seen)
                seen.add(name)
                self.assertTrue(claim.strip())
            for hostile in (True,False):
                file=T/(g.PREFIX+family+('_false_witnesses' if hostile else '')+'.kleis')
                text=file.read_text()
                self.assertEqual(text,g.render(family,rows,hostile))
                expected=[(name,('¬('+claim+')') if hostile else claim) for name,claim in rows]
                self.assertEqual(re.findall(r'^example "([^"]+)" \{\n    assert\((.*)\)\n\}',text,re.M),expected)
        self.assertEqual(len(seen),1439)

    def test_no_new_assumptions(self):
        for f in T.glob(g.PREFIX+'*.kleis'):
            code='\n'.join(line.partition('//')[0] for line in f.read_text().splitlines())
            self.assertNotRegex(code,r'\b(axiom|assume|operation)\b',f.name)
            if f.name.endswith('_core.kleis'):
                self.assertNotIn('example "',code)
                self.assertIn('define csi_',code)

    def test_exact_import_closure(self):
        pins=read('docs/CONST_STRINGS_PREDECESSORS.json')
        todo=list(T.glob(g.PREFIX+'*_core.kleis'))
        visited=set()
        dependencies={}
        while todo:
            f=todo.pop()
            if f in visited: continue
            visited.add(f)
            if not f.name.startswith(g.PREFIX):
                dependencies[str(f.relative_to(ROOT))]=sha(f)
            for dep in re.findall(r'^\s*import\s+"([^"]+)"',f.read_text(),re.M):
                if not dep.startswith('stdlib/'): todo.append(T/dep)
        self.assertEqual(pins['theories'],dependencies)

    def test_inventory_coverage(self):
        api=g.api()
        self.assertEqual(len(api),28)
        self.assertEqual(len({r['tag'] for r in api}),28)
        for header in ['string.h','strings.h']:
            text=(ROOT/'userspace/include'/header).read_text()
            declared=set(re.findall(r'\b([a-z_][a-z0-9_]*)\s*\([^;{}]*\)\s*;',re.sub(r'/\*.*?\*/','',text,flags=re.S)))
            self.assertEqual(declared,{r['name'] for r in api if r['header']==header})
        for row in api:
            self.assertIn(len(row['params']),range(1,5))
            self.assertNotIn('Absent',row['params'])
        self.assertEqual({r['name'] for r in api if r['result']=='Size'},
                         {'strlen','strnlen','strspn','strcspn'})
        self.assertEqual({r['name'] for r in api if 'State' in r['params']},{'strtok_r'})
        self.assertEqual({r['name'] for r in api if r['params'][0]=='Mem'},
                         {'memcpy','memmove','memset','memset_explicit','memccpy'})
        self.assertEqual({r['name'] for r in api if r['params'][0]=='Char'},
                         {'strcpy','strncpy','strcat','strncat','strtok','strtok_r'})

    def test_audit_scope(self):
        a=read('docs/CONST_STRINGS_EVIDENCE.json')
        pins=read('docs/CONST_STRINGS_PREDECESSORS.json')
        self.assertEqual(a['head'],pins['anka'])
        self.assertEqual(a['source_archive'],read('third_party/dependencies.lock.json')['archives']['nano'])
        self.assertEqual(a['stage3'],a['abi2'])
        self.assertEqual((a['stage3']['status'],a['stage3']['cursor']),(9,85771))
        self.assertEqual(a['stage3']['origin']['physical_line'],467)
        self.assertEqual(a['stage3']['origin']['member'],'lib/gettext.h')
        self.assertIn('strlen (msgctxt)',a['stage3']['site']['text'])
        self.assertEqual(a['header_sha256'],a['baseline_sha256']['userspace/include/string.h'])
        self.assertEqual(len(pins['cranelift']),40)
        self.assertIn('compiler/rs02/driver.rs',pins['consumer_blobs'])

    def test_r3_inventory(self):
        cases=g.cases()
        self.assertEqual({k:len(v) for k,v in cases.items()},dict(
            interfaces=307,qualifiers=150,calls=51,access=110,scanning=102,
            effects=109,cranelift=114,resources=131,pointers=159,records=206))
        p=dict(cases['pointers'])
        for n,i in ((0,0),(2,2),(2,1<<60),(2,2**64-1)):
            suffix=f'-{n}-{i}'
            self.assertTrue(p['TC159-pointers-CSIThinResult'+suffix].endswith('=SRFault'))
            self.assertTrue(p['TC159-pointers-CSICheckedGet'+suffix].endswith('=SRNull'))
        for i in (0,1):
            self.assertIn('=SRPointer(',p[f'TC159-pointers-CSIThinResult-2-{i}'])
        self.assertIn('=SRPointer(',p['TC159-pointers-last-byte'])
        self.assertTrue(p['TC159-pointers-copy-miss'].endswith('=SRNull'))
        self.assertTrue(p['TC159-pointers-one-past-access-1'].startswith('¬('))

    def test_consumer_manifest(self):
        pins=read('docs/CONST_STRINGS_PREDECESSORS.json')
        self.assertEqual(pins['cranelift'],'793c5565b2f73c141ed438fd3022fd38d90a042c')
        blobs=pins['consumer_blobs']
        self.assertEqual(len(blobs),14)
        encoded=json.dumps(blobs,sort_keys=True,separators=(',',':')).encode()
        self.assertEqual(hashlib.sha256(encoded).hexdigest(),'99a71f2d2706ef4a89913e1713236bf07c0dd1a21076b6f9c57c2c8f8c2302c7')
        # Optional read-only comparison against the pinned Git tree. Never
        # fetch, check out, build or execute code from the consumer repository.
        root=os.environ.get('TC159_CRANELIFT_REPO')
        if root:
            listing=subprocess.check_output(['git','-C',root,'ls-tree','-r',pins['cranelift'],
                                             '--',*sorted(blobs)],text=True,
                                            env=dict(os.environ,GIT_NO_LAZY_FETCH='1'))
            actual={}
            for line in listing.splitlines():
                info,name=line.split('\t',1)
                mode,kind,oid=info.split()
                self.assertEqual(kind,'blob')
                actual[name]=oid
            self.assertEqual(actual,blobs)
            print('Compared 14 Cranelift blobs with the pinned Git tree.')
        else:
            print('Using pinned Cranelift manifest. Local Git tree comparison disabled.')

    def simulate(self,args,failure=None,stub=None):
        calls=[]
        def run(argv,**kw):
            path=Path(argv[-1])
            n=len(re.findall(r'^example "',path.read_text(),re.M))
            hostile=path.stem.endswith('_false_witnesses')
            calls.append((path.name,kw['timeout']))
            if failure=='timeout': raise subprocess.TimeoutExpired(argv,1)
            if failure=='executable': raise FileNotFoundError(argv[0])
            if hostile:
                count=n-int(failure=='short')
                text='Assertion disproved by Z3.\n'*count+f'0/{n} examples passed ({n} failed)'
                if failure in ('Assertion unknown','Assertion failed','import error','parse error'):
                    text+='\n'+failure
                return subprocess.CompletedProcess(argv,0 if failure=='wrong-exit' else 1,text,'')
            return subprocess.CompletedProcess(argv,0,'missing' if failure=='missing' else f'✅ {n} examples passed','')
        with contextlib.ExitStack() as stack:
            stack.enter_context(patch.object(sys,'argv',['gate']+args))
            stack.enter_context(patch.dict(gate.os.environ,{'KLEIS_ROOT':''}))
            stack.enter_context(patch.object(gate.subprocess,'run',side_effect=run))
            stack.enter_context(contextlib.redirect_stdout(io.StringIO()))
            stack.enter_context(contextlib.redirect_stderr(io.StringIO()))
            if stub is not None: stack.enter_context(patch.object(Path,'read_text',return_value=stub))
            return gate.main(),calls

    def test_selector_and_deadline(self):
        expected=[s+suffix+'.kleis' for s in gate.CONST_STRING_PAIRS for suffix in ('','_false_witnesses')]
        code,calls=self.simulate(['--only-const-strings','--timeout','123'])
        self.assertEqual((code,calls),(0,[(name,123) for name in expected]))
        code,calls=self.simulate([],stub='example "stub" { assert(true) }')
        self.assertEqual(code,0)
        for name in expected: self.assertEqual(sum(n==name for n,_ in calls),1)
        for args in [['--timeout','0'],['--timeout','-1'],['--only-bool'],['--only-strings'],['--only-byte-access'],['--only-inline-functions'],['--only-types'],
                     ['--only-preprocessing'],['--only-bit-fields'],['--only-calls']]:
            with self.assertRaises(SystemExit): self.simulate(['--only-const-strings']+args)

    def test_uncertain_or_missing_evidence_refused(self):
        for failure in ('timeout','executable','short','wrong-exit','missing','Assertion unknown',
                        'Assertion failed','parse error','import error'):
            with self.subTest(failure=failure):
                self.assertNotEqual(self.simulate(['--only-const-strings'],failure)[0],0)
        for stub in ('','example "dup" {}\nexample "dup" {}'):
            self.assertEqual(self.simulate(['--only-const-strings'],stub=stub),(1,[]))

if __name__=='__main__':
    unittest.main(verbosity=2)
