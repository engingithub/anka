#!/usr/bin/env python3
"""Laptop-only TC158 integrity and gate failure controls. No application builds."""
import contextlib
import hashlib
import importlib.util
import io
import json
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

g=load('bk_generator','generate-anka110-bool.py')
gate=load('bk_runner','check-anka109-gates.py')
def read(name): return json.loads((ROOT/name).read_text())
def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()

class BoolKeywords(unittest.TestCase):
    def test_exact_pairs(self):
        self.assertEqual(tuple(g.PREFIX+f for f in g.FAMILIES),gate.BOOL_PAIRS)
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
        self.assertEqual(len(seen),539)

    def test_no_new_assumptions(self):
        for f in T.glob(g.PREFIX+'*.kleis'):
            code='\n'.join(line.partition('//')[0] for line in f.read_text().splitlines())
            self.assertNotRegex(code,r'\b(axiom|assume|operation)\b',f.name)
            if f.name.endswith('_core.kleis'):
                self.assertNotIn('example "',code)
                self.assertIn('define bk_',code)

    def test_exact_import_closure(self):
        pins=read('docs/BOOL_KEYWORDS_PREDECESSORS.json')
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
        for name,digest in pins['records'].items():
            self.assertEqual(sha(ROOT/name),digest,name)

    def test_pinned_sites(self):
        packet=read('docs/BOOL_KEYWORDS_SITES.json')
        old=read('docs/POST_TC156_DEPENDENCY_AUDIT.json')
        self.assertEqual(packet['source_archive'],old['archives']['nano'])
        self.assertEqual(packet['source_archive'],read('third_party/dependencies.lock.json')['archives']['nano'])
        previous={r['file']:r for r in old['packages']['gnu-regex']['rows']}
        sites=packet['sites']
        self.assertEqual(len(sites),6)
        self.assertEqual({s['unit'] for s in sites},
            {r['file'] for r in previous.values() if isinstance(r['compiler'],dict)
             and (r['compiler']['stage3'].get('origin') or {}).get('member')=='lib/malloc/dynarray.h'
             and r['compiler']['stage3']['origin']['physical_line']==109})
        for s in sites:
            r=previous[s['unit']]
            self.assertEqual(s['unit_sha256'],r['sha256'])
            self.assertEqual(s['effective_sha256'],r['preprocessed_sha256'])
            self.assertEqual(s['member_sha256'],r['member_sha256'][s['physical_member']])
            self.assertEqual((s['physical_line'],s['declaration']),(117,'static inline bool'))
            self.assertEqual(s['abi2_cursor'],s['stage3_cursor'])
            self.assertGreater(s['stage3_cursor'],r['compiler']['stage3']['cursor'])
            self.assertEqual((s['stage3_status'],s['abi2_status']),(10,10))

    def test_word_bytes_independent_of_generator(self):
        source=(T/(g.PREFIX+'tokens_core.kleis')).read_text()
        table=re.findall(r'bk_four\(s,((?:pp_u\(\d+\),?){4})\)(?: ∧ pp_byte\(s,pp_u\(4\)\)=pp_u\((\d+)\))? then (BK\w+)',source)
        keys={}
        for prefix,tail,tag in table:
            codes=re.findall(r'pp_u\((\d+)\)',prefix)+([tail] if tail else [])
            keys[bytes(map(int,codes)).decode('ascii')]=tag
        self.assertEqual(keys,{'bool':'BKBool','_Bool':'BKLegacy','true':'BKTrue','false':'BKFalse'})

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
        expected=[s+suffix+'.kleis' for s in gate.BOOL_PAIRS for suffix in ('','_false_witnesses')]
        code,calls=self.simulate(['--only-bool','--timeout','123'])
        self.assertEqual((code,calls),(0,[(name,123) for name in expected]))
        code,calls=self.simulate([],stub='example "stub" { assert(true) }')
        self.assertEqual(code,0)
        for name in expected: self.assertEqual(sum(n==name for n,_ in calls),1)
        for args in [['--timeout','0'],['--timeout','-1'],['--only-inline-functions'],['--only-types'],
                     ['--only-preprocessing'],['--only-bit-fields'],['--only-calls']]:
            with self.assertRaises(SystemExit): self.simulate(['--only-bool']+args)

    def test_uncertain_or_missing_evidence_refused(self):
        for failure in ('timeout','executable','short','wrong-exit','missing','Assertion unknown',
                        'Assertion failed','parse error','import error'):
            with self.subTest(failure=failure):
                self.assertNotEqual(self.simulate(['--only-bool'],failure)[0],0)
        for stub in ('','example "dup" {}\nexample "dup" {}'):
            self.assertEqual(self.simulate(['--only-bool'],stub=stub),(1,[]))

if __name__=='__main__':
    unittest.main(verbosity=2)
