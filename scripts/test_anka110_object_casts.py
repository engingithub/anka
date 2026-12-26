#!/usr/bin/env python3
"""Laptop-only TC160 integrity and gate failure controls. No application builds."""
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

g=load('oc_generator','generate-anka110-object-casts.py')
gate=load('oc_runner','check-anka109-gates.py')
def read(name): return json.loads((ROOT/name).read_text())

def blob(path):
    data=path.read_bytes()
    return hashlib.sha1(('blob %d\0'%len(data)).encode()+data).hexdigest()

pins=read("docs/OBJECT_CASTS_PREDECESSORS.json")

class ObjectCasts(unittest.TestCase):
    def test_import_graph(self):
        seen=set()
        def visit(name):
            if name in seen:
                return
            seen.add(name)
            source=(ROOT/name).read_text()
            for child in re.findall(r'^import "([^"]+)"',source,re.M):
                self.assertEqual(Path(child).name,child)
                visit("theories/"+child)
        for stem in gate.OBJECT_CAST_PAIRS:
            name="theories/"+stem+"_core.kleis"
            self.assertIn(name,pins["cores"])
            self.assertNotRegex((ROOT/name).read_text(),r"(?m)^\s*(?:axiom|example|admit)\b")
            visit(name)
        expected={**pins["theories"],**pins["cores"]}
        self.assertEqual(seen,set(expected))
        for name,oid in expected.items():
            self.assertEqual(blob(ROOT/name),oid,name)
        print("Pinned predecessor cores:",len(pins["theories"]))

    def test_generated_duals(self):
        self.assertEqual(tuple("anka110_object_casts_"+f for f in g.FAMILIES),gate.OBJECT_CAST_PAIRS)
        total=0
        for family,stem in zip(g.FAMILIES,gate.OBJECT_CAST_PAIRS):
            def examples(suffix):
                text=(T/(stem+suffix+".kleis")).read_text()
                self.assertEqual(re.findall(r'^import "(.*)"',text,re.M),[stem+"_core.kleis"])
                return re.findall(r'^example "([^"]+)" \{\n    assert\((.+)\)\n\}$',text,re.M)
            good=examples("")
            self.assertGreater(len(good),0)
            self.assertEqual(len(good),pins["witness_pairs"][family])
            self.assertEqual(len({label for label,_ in good}),len(good))
            self.assertEqual(examples("_false_witnesses"),[(n,"¬("+e+")") for n,e in good])
            total+=len(good)
        print("TC160 witness pairs:",total)

    def test_audit(self):
        e=read("docs/OBJECT_CASTS_EVIDENCE.json")
        self.assertTrue(e["native_diagnostics_only"])
        self.assertEqual(e["repo"]["head"],pins["anka"])
        self.assertEqual(e["regex"]["file"],"lib/regex.c")
        for path in ("stage3","abi2"):
            d=e["diagnostics"][path]
            self.assertEqual((d["status"],d["cursor"],d["emitted"]),(9,83621,False))
            self.assertEqual((d["origin"]["member"],d["origin"]["physical_line"]),("lib/gettext.h",477))
        site=e["isolation_transcript"]["without_first_cast"]
        self.assertEqual((site["line"],site["cursor"],site["errors"]),(522,84583,[9,9]))

    def test_cranelift_sources(self):
        repo=os.environ.get("TC160_CRANELIFT_REPO")
        if not repo:
            print("Using recorded Cranelift source pins. No local tree requested.")
            return
        paths=pins["cranelift_blobs"]
        tree=subprocess.check_output(["git","-C",repo,"ls-tree",pins["cranelift"],"--",*paths],text=True)
        actual={}
        for line in tree.splitlines():
            fields,name=line.split("\t",1)
            _,kind,oid=fields.split()
            self.assertEqual(kind,"blob")
            actual[name]=oid
        self.assertEqual(actual,paths)
        print("Compared pinned Cranelift blobs:",len(paths))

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
        expected=[s+suffix+'.kleis' for s in gate.OBJECT_CAST_PAIRS for suffix in ('','_false_witnesses')]
        code,calls=self.simulate(['--only-object-casts','--timeout','123'])
        self.assertEqual((code,calls),(0,[(name,123) for name in expected]))
        code,calls=self.simulate([],stub='example "stub" { assert(true) }')
        self.assertEqual(code,0)
        for name in expected: self.assertEqual(sum(n==name for n,_ in calls),1)
        for args in [['--timeout','0'],['--timeout','-1'],['--only-const-strings'],['--only-bool'],['--only-strings'],['--only-byte-access'],['--only-inline-functions'],['--only-types'],
                     ['--only-preprocessing'],['--only-bit-fields'],['--only-calls']]:
            with self.assertRaises(SystemExit): self.simulate(['--only-object-casts']+args)

    def test_uncertain_or_missing_evidence_refused(self):
        for failure in ('timeout','executable','short','wrong-exit','missing','Assertion unknown',
                        'Assertion failed','parse error','import error'):
            with self.subTest(failure=failure):
                self.assertNotEqual(self.simulate(['--only-object-casts'],failure)[0],0)
        for stub in ('','example "dup" {}\nexample "dup" {}'):
            self.assertEqual(self.simulate(['--only-object-casts'],stub=stub),(1,[]))

if __name__=='__main__':
    unittest.main(verbosity=2)
