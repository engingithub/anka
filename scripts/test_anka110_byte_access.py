#!/usr/bin/env python3
"""ByteAccess witness integrity and fail-closed selector checks; no guest tests."""
import contextlib
import hashlib
import json
import importlib.util
import io
from pathlib import Path
import re
import subprocess
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


sys.path.insert(0,str(ROOT/'scripts'))
g = module('ac_generator', ROOT / 'scripts/generate-anka110-byte-access.py')
gate = module('fm_gate', ROOT / 'scripts/check-anka109-gates.py')


class ByteAccess(unittest.TestCase):
    def test_generated_positive_hostile_pairs(self):
        self.assertEqual(gate.BYTE_ACCESS_PAIRS, tuple(g.PREFIX + x for x in g.FAMILIES))
        for family, rows in g.all_rows().items():
            self.assertTrue(rows)
            self.assertEqual(len(rows), len({n for n,e in rows}))
            for hostile in (False, True):
                p = ROOT / 'theories' / (g.PREFIX+family+('_false_witnesses' if hostile else '')+'.kleis')
                self.assertEqual(p.read_text(), g.render(family, rows, hostile))
                for name,expr in rows:
                    self.assertIn('assert('+ (g.no(expr) if hostile else expr)+')',p.read_text())
        # Generated check must be deterministic and read-only.
        ps = list((ROOT / 'theories').glob(g.PREFIX+'*.kleis'))
        before = {p:(p.read_bytes(),p.stat().st_mtime_ns) for p in ps}
        subprocess.run([sys.executable,str(ROOT/'scripts/generate-anka110-byte-access.py'),'--check'],check=True)
        self.assertEqual(before,{p:(p.read_bytes(),p.stat().st_mtime_ns) for p in ps})

    def test_predecessor_sources_exact(self):
        record=json.loads((ROOT/'docs/BYTE_ACCESS_PREDECESSORS.json').read_text())
        expected=record['predecessors']
        theories=ROOT/'theories'
        todo=list(theories.glob(g.PREFIX+'*core.kleis'))
        visited=set()
        actual={}
        while todo:
            p=todo.pop()
            if p in visited:
                continue
            visited.add(p)
            for target in re.findall(r'^\s*import\s+"([^"]+)"',p.read_text(),re.M):
                if target.startswith('stdlib/'):
                    continue
                child=theories/target
                self.assertTrue(child.is_file(),target)
                todo.append(child)
                if not child.name.startswith(g.PREFIX):
                    actual[str(child.relative_to(ROOT))]=hashlib.sha256(child.read_bytes()).hexdigest()
        self.assertEqual(actual,expected)

    def test_no_axioms_or_assumptions(self):
        for p in (ROOT/'theories').glob(g.PREFIX+'*.kleis'):
            source = '\n'.join(line.split('//',1)[0] for line in p.read_text().splitlines())
            self.assertIsNone(re.search(r'\b(?:axiom|assume)\b',source))

    def test_source_observations_exact(self):
        record=json.loads((ROOT/'docs/BYTE_ACCESS_PREDECESSORS.json').read_text())
        # Resource policy was observed, not frozen by the formal gate.
        self.assertTrue(all(not path.startswith('config/') for path in record['source_observations_sha256']))
        observed=record['source_observations_sha256']
        runtime=ROOT/'docs/BYTE_ACCESS_RUNTIME_SOURCE_PINS.json'
        if runtime.exists():
            refinement=json.loads(runtime.read_text())
            self.assertEqual(refinement['formal_manifest_sha256'],
                hashlib.sha256((ROOT/'docs/BYTE_ACCESS_PREDECESSORS.json').read_bytes()).hexdigest())
            changes=refinement['refinements']
            self.assertEqual(set(changes),{
                'src/anka64/core.rs','src/anka64/core/strings.rs',
                'userspace/system/compiler/ankacc2_abi2.c','userspace/system/compiler/ankacc2_stage3.c'})
            for path,change in changes.items():
                self.assertEqual(change['formal_sha256'],observed[path])
                self.assertNotEqual(change['runtime_sha256'],observed[path])
            observed={**observed,**{path:change['runtime_sha256'] for path,change in changes.items()}}
            extra=refinement['new_runtime_sources_sha256']
            self.assertEqual(set(extra),{'src/anka64/calls.rs','userspace/system/compiler/ankald.c'})
            observed.update(extra)
        for path,digest in observed.items():
            self.assertEqual(hashlib.sha256((ROOT/path).read_bytes()).hexdigest(),digest,path)

    def test_wide_exact_reference_oracles(self):
        import random
        rng=random.Random(155)
        edges=(0,1,2,127,128,255,256,2**63-1,2**63,2**64-1)
        for m in (0,1,2,3,4,5,g.MAX):
            for n in edges:
                expected={2:'BADirectRead',3:'BADirectWrite'}.get(m,'BALegacy')
                if (m==2 and n!=1) or (m==3 and n>255):expected='BALegacy'
                self.assertEqual(g.shape_oracle(m,n),expected)
                self.assertEqual(g.shape_oracle(m,n,False),'BALegacy')
        for _ in range(5000):
            n=rng.getrandbits(64)
            self.assertEqual(n&255,n%256)
            d,q,r,x,y,z,t=(rng.choice(edges) for _ in range(7))
            pending,enabled=(bool(rng.randrange(2)) for _ in range(2))
            result=g.boundary_oracle(d,q,r,x,y,z,t,pending,enabled)
            if result=='BAProceed':
                self.assertLess(x,d)
                self.assertLess(y,q)
                self.assertLess(t,g.MAX)
                self.assertTrue(0<z<=r)
                self.assertFalse(pending and enabled)
            elif result=='BAYield':
                self.assertEqual(y,q)
                self.assertTrue(0<z<r)
                self.assertLess(x,d)
            elif result=='BAEvent':
                self.assertTrue(pending and enabled)
        for n in range(1,65):
            for delta in range(-n,n+1):
                # Move through physical aliases; prove each read is still the
                # original byte using Python's independent snapshot oracle.
                start=n; dest=n+delta
                original=bytes(range(3*n))
                state=bytearray(original)
                indices=range(n-1,-1,-1) if 0<delta<n else range(n)
                for i in indices:
                    self.assertEqual(state[start+i],original[start+i])
                    state[dest+i]=state[start+i]
                self.assertEqual(state[dest:dest+n],original[start:start+n])

    def run_gate(self, args=None, failure=None, stub=None):
        calls = []

        def execute(argv, **kwargs):
            p = Path(argv[-1])
            count = len(re.findall(r'^example\s+"([^"]+)"',p.read_text(),re.M))
            hostile = p.stem.endswith('_false_witnesses')
            calls.append((p.name, kwargs['timeout']))
            if failure:
                rejected = failure(argv,count,hostile)
                if rejected is not None:
                    return rejected
            if hostile:
                return subprocess.CompletedProcess(argv,1,'Assertion disproved by Z3.\n'*count+
                        '0/{} examples passed ({} failed)'.format(count,count),'')
            return subprocess.CompletedProcess(argv,0,'✅ {} examples passed'.format(count),'')

        with contextlib.ExitStack() as stack:
            stack.enter_context(patch.object(sys,'argv',['gate']+(['--only-byte-access'] if args is None else args)))
            stack.enter_context(patch.dict(gate.os.environ,{'KLEIS_ROOT':''}))
            stack.enter_context(patch.object(gate.subprocess,'run',side_effect=execute))
            stack.enter_context(contextlib.redirect_stdout(io.StringIO()))
            stack.enter_context(contextlib.redirect_stderr(io.StringIO()))
            if stub is not None:
                stack.enter_context(patch.object(Path,'read_text',return_value=stub))
            return gate.main(),calls

    def test_selector_exclusive_exact_and_default(self):
        expected = [p+s+'.kleis' for p in gate.BYTE_ACCESS_PAIRS for s in ('','_false_witnesses')]
        rc,calls = self.run_gate()
        self.assertEqual(rc,0)
        self.assertEqual([p for p,_ in calls],expected)
        rc,calls = self.run_gate(args=[],stub='example "stub" { assert(true) }')
        self.assertEqual(rc,0)
        for p in expected:
            self.assertEqual([n for n,_ in calls].count(p),1)
        for other in ('--only-ordinary-files','--only-file-snapshots','--only-guest-files','--only-directories','--only-artifact-storage','--only-compiler-storage-binding','--only-nano-adapters','--only-signal-adapter','--only-session-authority','--only-file-metadata','--only-array-count','--only-integer-header','--only-nls','--only-strings'):
            with self.assertRaises(SystemExit):
                self.run_gate(args=['--only-byte-access',other])

    def test_incomplete_or_uncertain_evidence_fails_closed(self):
        for stem in gate.BYTE_ACCESS_PAIRS:
            for bad in ('incomplete-positive','missing-hostile','unknown','parse','import','generic','zero-hostile','timeout','missing-executable'):
                with self.subTest(stem=stem,bad=bad):
                    def fail(argv,count,hostile):
                        if Path(argv[-1]).stem not in (stem,stem+'_false_witnesses'):
                            return None
                        if bad == 'timeout':
                            raise subprocess.TimeoutExpired(argv,1)
                        if bad == 'missing-executable':
                            raise FileNotFoundError('missing')
                        if bad in ('parse','import'):
                            return subprocess.CompletedProcess(argv,0,'✅ {} examples passed'.format(count),bad+' error')
                        if not hostile and bad == 'incomplete-positive':
                            return subprocess.CompletedProcess(argv,0,'✅ {} examples passed'.format(count-1),'')
                        if hostile and bad != 'incomplete-positive':
                            n = count-1 if bad == 'missing-hostile' else count
                            output = ('Assertion unknown\n' if bad == 'unknown' else
                                      'runtime exception\n' if bad == 'generic' else
                                      'Assertion disproved by Z3.\n'*n)
                            output += '0/{} examples passed ({} failed)'.format(count,count)
                            return subprocess.CompletedProcess(argv,0 if bad == 'zero-hostile' else 1,output,'')
                        return None
                    self.assertEqual(self.run_gate(failure=fail)[0],1)

    def test_empty_or_duplicate_witnesses_fail_before_solver(self):
        for source in ('','example "same" {}\nexample "same" {}'):
            rc,calls = self.run_gate(stub=source)
            self.assertEqual((rc,calls),(1,[]))

    def test_timeout_configurable_and_runner_selection(self):
        rc,calls = self.run_gate(args=['--only-byte-access','--timeout','321'])
        self.assertEqual(rc,0)
        self.assertTrue(all(timeout==321 for _,timeout in calls))
        for invalid in ('0','-1','bad'):
            with self.assertRaises(SystemExit):
                self.run_gate(args=['--only-byte-access','--timeout',invalid])
        result = subprocess.run(['bash',str(ROOT/'scripts/check-anka110-byte-access.sh'),'--guest-only'],capture_output=True,text=True)
        self.assertEqual(result.returncode,2)
        self.assertIn('Usage:',result.stderr)


if __name__ == '__main__':
    unittest.main(verbosity=2)
