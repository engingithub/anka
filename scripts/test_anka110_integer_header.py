#!/usr/bin/env python3
"""Integer header witness integrity and fail-closed selector checks; no guest tests."""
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
source_audit = module('ac_source_audit', ROOT/'scripts/audit-anka110-integer-header-sources.py')
g = module('ac_generator', ROOT / 'scripts/generate-anka110-integer-header.py')
gate = module('fm_gate', ROOT / 'scripts/check-anka109-gates.py')


class IntegerHeader(unittest.TestCase):
    def test_generated_positive_hostile_pairs(self):
        self.assertEqual(gate.INTEGER_HEADER_PAIRS, tuple(g.PREFIX + x for x in g.FAMILIES))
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
        subprocess.run([sys.executable,str(ROOT/'scripts/generate-anka110-integer-header.py'),'--check'],check=True)
        self.assertEqual(before,{p:(p.read_bytes(),p.stat().st_mtime_ns) for p in ps})

    def test_predecessor_sources_exact(self):
        record=json.loads((ROOT/'docs/INTEGER_HEADER_PREDECESSORS.json').read_text())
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
        raw = b'/* uint32_t */\n#include <stdint.h>\nconst char *s = "uintptr_t"; // INT32_MAX\nuint_least32_t n; UINT32_C(1);\n'
        self.assertEqual(source_audit.hits(raw),[
            {'line':2,'tokens':['stdint.h']},
            {'line':4,'tokens':['UINT32_C','uint_least32_t']}])
        evidence=json.loads((ROOT/'docs/INTEGER_HEADER_SOURCE_INVENTORY.json').read_text())
        self.assertEqual(evidence['lock_sha256'],source_audit.sha(source_audit.LOCK.read_bytes()))
        lock=json.loads(source_audit.LOCK.read_text())
        for name,report in evidence['archives'].items():
            self.assertEqual(report['sha256'],lock['archives'][name]['sha256'])
            self.assertEqual(report['files_scanned'],len(source_audit.MEMBERS[name]))
            self.assertEqual({r['file'] for r in report['matches']},source_audit.MEMBERS[name])
        nano={r['file']:r for r in evidence['archives']['nano']['matches']}
        self.assertIn({'line':32,'tokens':['stdint.h']},nano['lib/regex_internal.h']['hits'])
        self.assertTrue(any(r['line']==2614 and 'uintptr_t' in r['tokens'] for r in nano['lib/regcomp.c']['hits']))
        self.assertTrue(any(r['line']==3742 and 'uintptr_t' in r['tokens'] for r in nano['lib/regcomp.c']['hits']))
        audit=json.loads((ROOT/'docs/POST_TC151_DEPENDENCY_AUDIT.json').read_text())
        regex=next(r for r in audit['packages']['gnu-regex']['rows'] if r['file']=='lib/regex.c')
        self.assertEqual(regex['preprocessing']['site']['line'],32)
        self.assertEqual(nano['lib/regex_internal.h']['sha256'],regex['member_sha256']['lib/regex_internal.h'])

    def test_alias_oracle_and_wire_boundaries(self):
        # Independent Python checks for semantic expectations, not a C implementation.
        cases=list(g.sample_names())
        names={label:k for label,n,k in cases}
        self.assertIsNone(names['Exact32 signed'])
        self.assertIsNone(names['Exact32 unsigned'])
        self.assertIsNone(names['pointer integer False'])
        self.assertIsNone(names['pointer integer True'])
        for label,n,k in cases:
            if k is None: continue
            w,uns,p,lo,hi=g.info(k)
            self.assertEqual(hi-lo+1,1<<w)
            self.assertEqual(w//8,{'TDSChar':1,'TDUChar':1,'TDShort':2,'TDUShort':2}.get(k,8))
            if w<64:self.assertEqual(p,'TDInt')
        import random
        rng=random.Random(152)
        for n in [0,1,255,256,65535,65536,2**31-1,2**31,2**32-1]+[rng.randrange(2**32) for _ in range(1000)]:
            for order in ('little','big'):
                octets=n.to_bytes(4,order)
                self.assertEqual(len(octets),4)
                self.assertEqual(int.from_bytes(octets,order),n)
        with self.assertRaises(OverflowError):
            (2**32).to_bytes(4,'little')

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
            stack.enter_context(patch.object(sys,'argv',['gate']+(['--only-integer-header'] if args is None else args)))
            stack.enter_context(patch.dict(gate.os.environ,{'KLEIS_ROOT':''}))
            stack.enter_context(patch.object(gate.subprocess,'run',side_effect=execute))
            stack.enter_context(contextlib.redirect_stdout(io.StringIO()))
            stack.enter_context(contextlib.redirect_stderr(io.StringIO()))
            if stub is not None:
                stack.enter_context(patch.object(Path,'read_text',return_value=stub))
            return gate.main(),calls

    def test_selector_exclusive_exact_and_default(self):
        expected = [p+s+'.kleis' for p in gate.INTEGER_HEADER_PAIRS for s in ('','_false_witnesses')]
        rc,calls = self.run_gate()
        self.assertEqual(rc,0)
        self.assertEqual([p for p,_ in calls],expected)
        rc,calls = self.run_gate(args=[],stub='example "stub" { assert(true) }')
        self.assertEqual(rc,0)
        for p in expected:
            self.assertEqual([n for n,_ in calls].count(p),1)
        for other in ('--only-ordinary-files','--only-file-snapshots','--only-guest-files','--only-directories','--only-artifact-storage','--only-compiler-storage-binding','--only-nano-adapters','--only-signal-adapter','--only-session-authority','--only-file-metadata','--only-array-count'):
            with self.assertRaises(SystemExit):
                self.run_gate(args=['--only-integer-header',other])

    def test_incomplete_or_uncertain_evidence_fails_closed(self):
        for stem in gate.INTEGER_HEADER_PAIRS:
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
        rc,calls = self.run_gate(args=['--only-integer-header','--timeout','321'])
        self.assertEqual(rc,0)
        self.assertTrue(all(timeout==321 for _,timeout in calls))
        for invalid in ('0','-1','bad'):
            with self.assertRaises(SystemExit):
                self.run_gate(args=['--only-integer-header','--timeout',invalid])
        result = subprocess.run(['bash',str(ROOT/'scripts/check-anka110-integer-header.sh'),'--guest-only'],capture_output=True,text=True)
        self.assertEqual(result.returncode,2)
        self.assertIn('Usage:',result.stderr)


if __name__ == '__main__':
    unittest.main(verbosity=2)
