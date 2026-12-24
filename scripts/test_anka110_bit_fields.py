#!/usr/bin/env python3
"""TC156 witness integrity and fail-closed selector checks; no guest tests."""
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
import tempfile
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


sys.path.insert(0,str(ROOT/'scripts'))
source_audit = module('ac_source_audit', ROOT/'scripts/audit-anka110-bit-field-sources.py')
g = module('ac_generator', ROOT / 'scripts/generate-anka110-bit-fields.py')
gate = module('fm_gate', ROOT / 'scripts/check-anka109-gates.py')


class BitFields(unittest.TestCase):
    def test_generated_positive_hostile_pairs(self):
        self.assertEqual(gate.BIT_FIELD_PAIRS, tuple(g.PREFIX + x for x in g.FAMILIES))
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
        subprocess.run([sys.executable,str(ROOT/'scripts/generate-anka110-bit-fields.py'),'--check'],check=True)
        self.assertEqual(before,{p:(p.read_bytes(),p.stat().st_mtime_ns) for p in ps})

    def test_predecessor_sources_exact(self):
        record=json.loads((ROOT/'docs/BIT_FIELDS_PREDECESSORS.json').read_text())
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

    def test_source_inventory_lexical_controls(self):
        raw=b'/* unsigned nope : 2; */\nstruct X { unsigned a : 1; signed int b:8; unsigned : 0; };\nconst char *s = "int nope : 3;";\nmaybe_two: foo();\ninternal_error: ret = -1;\n'
        self.assertEqual(source_audit.hits(raw),[
            {'line':2,'name':'a','type':'unsigned','width':'1'},
            {'line':2,'name':'b','type':'signed int','width':'8'},
            {'line':2,'name':'','type':'unsigned','width':'0'}])
        evidence=json.loads((ROOT/'docs/BIT_FIELDS_SOURCE_INVENTORY.json').read_text())
        self.assertEqual(evidence['lock_sha256'],source_audit.sha(source_audit.LOCK.read_bytes()))
        lock=json.loads(source_audit.LOCK.read_text())
        self.assertEqual(set(evidence['archives']),set(source_audit.NAMES))
        for name,report in evidence['archives'].items():
            self.assertEqual(report['sha256'],lock['archives'][name]['sha256'])
            self.assertGreater(report['files_scanned'],0)
            self.assertEqual(report['candidates'],sum(len(row['hits']) for row in report['matches']))
        nano={r['file']:r for r in evidence['archives']['nano']['matches']}
        self.assertIn({'line':446,'name':'__REPB_PREFIX(can_be_null)','type':'unsigned','width':'1'},nano['lib/regex.h']['hits'])
        self.assertIn({'line':367,'name':'constraint','type':'unsigned int','width':'10'},nano['lib/regex_internal.h']['hits'])
        iconv={r['file']:r for r in evidence['archives']['libiconv']['matches']}
        self.assertIn({'line':260,'name':'comb1','type':'int','width':'4'},iconv['lib/vietcomb.h']['hits'])

    def test_source_observations_pinned(self):
        record=json.loads((ROOT/'docs/BIT_FIELDS_PREDECESSORS.json').read_text())
        for path,expected in record['immutable_evidence_sha256'].items():
            self.assertEqual(hashlib.sha256((ROOT/path).read_bytes()).hexdigest(),expected,path)

    def test_exhaustive_byte_mask_oracle(self):
        # Independent list-of-bits oracle, signed and unsigned interpretations.
        for w in range(1,9):
            for shift in range(9-w):
                for old in range(256):
                    bits=[(old >> i)&1 for i in range(8)]
                    for x in (0,1,7,63,127,128,255,-1,-128):
                        expected=bits[:]
                        for i in range(w):
                            expected[shift+i]=(x>>i)&1
                        m=g.mask(w)<<shift
                        self.assertEqual((old&~m)|(g.narrow('TDUChar',w,x)<<shift),sum(t<<i for i,t in enumerate(expected)))
                        self.assertEqual(g.extend('TDSChar',w,x), (sum(expected[shift+i]<<i for i in range(w-1))-expected[shift+w-1]*(1<<(w-1)))&g.MAX)
        for w in (1,31,32,63,64):
            for x in (0,1,-1,1<<63,g.MAX):
                self.assertEqual(g.narrow('TDUInt',w,x),x%(1<<w))
        self.assertEqual(g.narrow('TDBool',1,256),1)

    def test_layout_reference_boundaries(self):
        # Independent occupancy of each allocation unit; no host C sizeof.
        import random
        rng=random.Random(156)
        for _ in range(200):
            seq=[(k,rng.randrange(g.KINDS[k][0]+1)) for k in rng.choices(tuple(g.KINDS),k=20)]
            end,align,places=g.layout_oracle(seq)
            previous=None;units=[];extent=0
            for (k,w),place in zip(seq,places):
                _,size,rank=g.KINDS[k]
                if not w:
                    self.assertIsNone(place)
                    while extent%size:extent+=1
                    previous=None;continue
                if previous is None or previous[0]!=(size,rank) or previous[2]+w>size*8:
                    while extent%size:extent+=1
                    previous=((size,rank),extent,0);extent+=size
                key,offset,used=previous
                self.assertEqual(place,(offset,used))
                previous=(key,offset,used+w)
            self.assertEqual(end,extent)
            self.assertEqual(align,max(g.KINDS[k][1] for k,w in seq))

    def test_archive_pin_refused_before_scan(self):
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp)/'fake.tar.xz'
            pin=json.loads(source_audit.LOCK.read_text())['archives']['nano']
            path.write_bytes(b'not a pinned archive')
            with self.assertRaisesRegex(ValueError,'length pin mismatch'):
                source_audit.scan({'nano':path},source_audit.limits())
            with path.open('wb') as f: f.truncate(pin['bytes'])
            with self.assertRaisesRegex(ValueError,'SHA-256 mismatch'):
                source_audit.scan({'nano':path},source_audit.limits())
            with self.assertRaisesRegex(ValueError,'archive_bytes policy refuses'):
                source_audit.scan({'nano':path},dict(source_audit.limits(),archive_bytes=1))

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
            stack.enter_context(patch.object(sys,'argv',['gate']+(['--only-bit-fields'] if args is None else args)))
            stack.enter_context(patch.dict(gate.os.environ,{'KLEIS_ROOT':''}))
            stack.enter_context(patch.object(gate.subprocess,'run',side_effect=execute))
            stack.enter_context(contextlib.redirect_stdout(io.StringIO()))
            stack.enter_context(contextlib.redirect_stderr(io.StringIO()))
            if stub is not None:
                stack.enter_context(patch.object(Path,'read_text',return_value=stub))
            return gate.main(),calls

    def test_selector_exclusive_exact_and_default(self):
        expected = [p+s+'.kleis' for p in gate.BIT_FIELD_PAIRS for s in ('','_false_witnesses')]
        rc,calls = self.run_gate()
        self.assertEqual(rc,0)
        self.assertEqual([p for p,_ in calls],expected)
        rc,calls = self.run_gate(args=[],stub='example "stub" { assert(true) }')
        self.assertEqual(rc,0)
        for p in expected:
            self.assertEqual([n for n,_ in calls].count(p),1)
        for other in ('--only-ordinary-files','--only-file-snapshots','--only-guest-files','--only-directories','--only-artifact-storage','--only-compiler-storage-binding','--only-nano-adapters','--only-signal-adapter','--only-session-authority','--only-file-metadata','--only-array-count','--only-integer-header','--only-nls','--only-byte-access','--only-uchar','--only-types','--only-structures','--only-unions-locale'):
            with self.assertRaises(SystemExit):
                self.run_gate(args=['--only-bit-fields',other])

    def test_incomplete_or_uncertain_evidence_fails_closed(self):
        for stem in gate.BIT_FIELD_PAIRS:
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
        rc,calls = self.run_gate(args=['--only-bit-fields','--timeout','321'])
        self.assertEqual(rc,0)
        self.assertTrue(all(timeout==321 for _,timeout in calls))
        for invalid in ('0','-1','bad'):
            with self.assertRaises(SystemExit):
                self.run_gate(args=['--only-bit-fields','--timeout',invalid])
        result = subprocess.run(['bash',str(ROOT/'scripts/check-anka110-bit-fields.sh'),'--guest-only'],capture_output=True,text=True)
        self.assertEqual(result.returncode,2)
        self.assertIn('Usage:',result.stderr)


if __name__ == '__main__':
    unittest.main(verbosity=2)
