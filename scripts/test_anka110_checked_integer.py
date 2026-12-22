#!/usr/bin/env python3
"""Exact-oracle, witness integrity and gate selection tests; not guest tests."""
import contextlib
import importlib.util
import io
from pathlib import Path
import random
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


g = module('ck_generator', ROOT / 'scripts/generate-anka110-checked-integer.py')
gate = module('ck_gate', ROOT / 'scripts/check-anka109-gates.py')


def bounded(op, dk, a, b):
    """Transcription of core magnitude tests, with unsigned word operations.

    Compared to exact() which uses unbounded mathematical Python integers.
    This check is not execution of the Kleis source or a proof of lowering.
    """
    low, high = g.limits(dk)
    an, bn = a < 0, b < 0
    am, bm = abs(a), abs(b)

    def limit(negative):
        return -low if negative else high

    if op == 'multiply':
        overflow = am != 0 and bm != 0 and am > limit(an != bn) // bm
        raw = ((a & g.U) * (b & g.U)) & g.U
    else:
        if op == 'subtract':
            bn = not bn and bm != 0
            raw = ((a & g.U) - (b & g.U)) & g.U
        else:
            raw = ((a & g.U) + (b & g.U)) & g.U
        if an == bn:
            cap = limit(an)
            overflow = am > cap or bm > ((cap-am) & g.U)
        elif am >= bm:
            overflow = am-bm > limit(an)
        else:
            overflow = bm-am > limit(bn)
    return g.canonical(dk, raw), overflow


class CheckedInteger(unittest.TestCase):
    def test_exhaustive_byte_signedness(self):
        count = 0
        for op in g.OPS:
            for dk in ('TDSChar','TDUChar'):
                for ak in ('TDSChar','TDUChar'):
                    for bk in ('TDSChar','TDUChar'):
                        al, ah = g.limits(ak)
                        bl, bh = g.limits(bk)
                        for a in range(al, ah+1):
                            for b in range(bl, bh+1):
                                expected = g.exact(op, dk, a, b)
                                actual = bounded(op, dk, a, b)
                                if actual != expected:
                                    self.fail((op, dk, ak, bk, a, b, expected, actual))
                                count += 1
        self.assertEqual(count, 1572864)

    def test_wide_exact_oracle_boundaries_and_random(self):
        rng = random.Random(146)
        count = 0
        for op in g.OPS:
            for dk in g.KINDS:
                for ak in g.KINDS:
                    for bk in g.KINDS:
                        al, ah = g.limits(ak)
                        bl, bh = g.limits(bk)
                        aa = sorted({al, al+1, 0, 1, ah-1, ah})
                        bb = sorted({bl, bl+1, 0, 1, bh-1, bh})
                        pairs = [(a,b) for a in aa for b in bb]
                        pairs += [(rng.randint(al,ah),rng.randint(bl,bh)) for _ in range(10)]
                        for a,b in pairs:
                            self.assertEqual(bounded(op,dk,a,b),g.exact(op,dk,a,b),
                                             (op,dk,ak,bk,a,b))
                            count += 1
        self.assertEqual(count, 105000)

    def test_generated_positive_hostile_pairs(self):
        self.assertEqual(gate.CHECKED_INTEGER_PAIRS, tuple(g.PREFIX + x for x in g.FAMILIES))
        for family, rows in g.all_rows().items():
            self.assertTrue(rows)
            for hostile in (False, True):
                p = ROOT / 'theories' / (g.PREFIX+family+('_false_witnesses' if hostile else '')+'.kleis')
                self.assertEqual(p.read_text(), g.render(family, rows, hostile))
        # Generated check must be deterministic and read-only.
        ps = list((ROOT / 'theories').glob(g.PREFIX+'*.kleis'))
        before = {p:(p.read_bytes(),p.stat().st_mtime_ns) for p in ps}
        subprocess.run([sys.executable,str(ROOT/'scripts/generate-anka110-checked-integer.py'),'--check'],check=True)
        self.assertEqual(before,{p:(p.read_bytes(),p.stat().st_mtime_ns) for p in ps})

    def test_no_axioms_or_assumptions(self):
        for p in (ROOT/'theories').glob(g.PREFIX+'*_core.kleis'):
            source = '\n'.join(line.split('//',1)[0] for line in p.read_text().splitlines())
            self.assertIsNone(re.search(r'\b(?:axiom|assume)\b',source))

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
            stack.enter_context(patch.object(sys,'argv',['gate']+(['--only-checked-integer'] if args is None else args)))
            stack.enter_context(patch.dict(gate.os.environ,{'KLEIS_ROOT':''}))
            stack.enter_context(patch.object(gate.subprocess,'run',side_effect=execute))
            stack.enter_context(contextlib.redirect_stdout(io.StringIO()))
            stack.enter_context(contextlib.redirect_stderr(io.StringIO()))
            if stub is not None:
                stack.enter_context(patch.object(Path,'read_text',return_value=stub))
            return gate.main(),calls

    def test_selector_exclusive_exact_and_default(self):
        expected = [p+s+'.kleis' for p in gate.CHECKED_INTEGER_PAIRS for s in ('','_false_witnesses')]
        rc,calls = self.run_gate()
        self.assertEqual(rc,0)
        self.assertEqual([p for p,_ in calls],expected)
        rc,calls = self.run_gate(args=[],stub='example "stub" { assert(true) }')
        self.assertEqual(rc,0)
        for p in expected:
            self.assertEqual([n for n,_ in calls].count(p),1)
        for other in ('--only-stdio','--only-calls','--only-types','--only-cpu-division'):
            with self.assertRaises(SystemExit):
                self.run_gate(args=['--only-checked-integer',other])

    def test_incomplete_or_uncertain_evidence_fails_closed(self):
        for stem in gate.CHECKED_INTEGER_PAIRS:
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
        rc,calls = self.run_gate(args=['--only-checked-integer','--timeout','321'])
        self.assertEqual(rc,0)
        self.assertTrue(all(timeout==321 for _,timeout in calls))
        for invalid in ('0','-1','bad'):
            with self.assertRaises(SystemExit):
                self.run_gate(args=['--only-checked-integer','--timeout',invalid])
        result = subprocess.run(['bash',str(ROOT/'scripts/check-anka110-checked-integer.sh'),'--guest-only'],capture_output=True,text=True)
        self.assertEqual(result.returncode,2)
        self.assertIn('Usage:',result.stderr)


if __name__ == '__main__':
    unittest.main(verbosity=2)
