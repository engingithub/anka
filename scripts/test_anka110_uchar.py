#!/usr/bin/env python3
"""TC154 witness integrity and fail-closed selector checks; no guest tests."""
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
source_audit = module('ac_source_audit', ROOT/'scripts/audit-anka110-uchar-sources.py')
g = module('ac_generator', ROOT / 'scripts/generate-anka110-uchar.py')
gate = module('fm_gate', ROOT / 'scripts/check-anka109-gates.py')


class UChar(unittest.TestCase):
    def test_generated_positive_hostile_pairs(self):
        self.assertEqual(gate.UCHAR_PAIRS, tuple(g.PREFIX + x for x in g.FAMILIES))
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
        subprocess.run([sys.executable,str(ROOT/'scripts/generate-anka110-uchar.py'),'--check'],check=True)
        self.assertEqual(before,{p:(p.read_bytes(),p.stat().st_mtime_ns) for p in ps})

    def test_predecessor_sources_exact(self):
        record=json.loads((ROOT/'docs/UCHAR_PREDECESSORS.json').read_text())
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
        raw=b'/* mbrtoc8 */\n#include <uchar.h>\nconst char *s = "c16rtomb"; // char8_t\nmbrtoc32(s); HAVE_UCHAR_H;\n'
        self.assertEqual(source_audit.hits(raw),[
            {'line':2,'tokens':['uchar.h']},
            {'line':4,'tokens':['HAVE_UCHAR_H','mbrtoc32']}])
        evidence=json.loads((ROOT/'docs/UCHAR_SOURCE_INVENTORY.json').read_text())
        self.assertEqual(evidence['lock_sha256'],source_audit.sha(source_audit.LOCK.read_bytes()))
        self.assertEqual(evidence['nano_target']['features'],{'ENABLE_NLS':'1','ENABLE_UTF8':'1'})
        lock=json.loads(source_audit.LOCK.read_text())
        self.assertEqual(set(evidence['archives']),set(source_audit.NAMES))
        for name,report in evidence['archives'].items():
            self.assertEqual(report['sha256'],lock['archives'][name]['sha256'])
            self.assertGreater(report['files_scanned'],0)
            for token in ('mbrtoc8','mbrtoc16','c8rtomb','c16rtomb'):
                self.assertEqual(report['token_file_counts'].get(token,{}).get('source',0),0)
        nano={r['file']:r for r in evidence['archives']['nano']['matches']}
        self.assertIn({'line':127,'tokens':['uchar.h']},nano['lib/regex_internal.h']['hits'])
        for api in ('mbrtoc32','c32rtomb'):
            self.assertGreater(evidence['archives']['nano']['token_file_counts'][api]['source'],0)

    def test_source_observations_pinned(self):
        record=json.loads((ROOT/'docs/UCHAR_PREDECESSORS.json').read_text())
        observed=record['source_observations_sha256']
        # The full snapshot is historical, not a freeze of runtime/config updates.
        # These immutable audit/lock inputs must remain exact across runtime work.
        for path in ('third_party/dependencies.lock.json','docs/NLS_DEPENDENCY_AUDIT.json','docs/UCHAR_SOURCE_INVENTORY.json'):
            self.assertEqual(hashlib.sha256((ROOT/path).read_bytes()).hexdigest(),observed[path])

    def test_codec_oracle_utf8_prefix_boundaries(self):
        # Independent byte-range decoder; rejects an impossible prefix at the
        # first impossible byte, including ED A0 (some incremental decoders defer).
        def reference(raw):
            if not raw:return 'UCMore',g.MAX-1,None,0
            c=raw[0]
            if c<128:return ('UCZero',0,0,1) if c==0 else ('UCComplete',1,c,1)
            if 194<=c<=223:n,scalar,lo,hi=2,c&31,128,191
            elif 224<=c<=239:n,scalar,lo,hi=3,c&15,160 if c==224 else 128,159 if c==237 else 191
            elif 240<=c<=244:n,scalar,lo,hi=4,c&7,144 if c==240 else 128,143 if c==244 else 191
            else:return 'UCBad',g.MAX,None,1
            for i in range(1,n):
                if i>=len(raw):return 'UCMore',g.MAX-1,None,i
                d=raw[i]
                if not lo<=d<=hi:return 'UCBad',g.MAX,None,i+1
                scalar=(scalar<<6)|(d&63)
                lo,hi=128,191
            return 'UCComplete',n,scalar,n
        import random
        rng=random.Random(154)
        for first in range(256):
            for second in range(256):
                raw=bytes((first,second))
                self.assertEqual(g.oracle(raw),reference(raw),raw.hex())
        for _ in range(5000):
            raw=bytes(rng.randrange(256) for _ in range(rng.randrange(5)))
            self.assertEqual(g.oracle(raw),reference(raw),raw.hex())
            c=rng.randrange(0x110000)
            if not 0xd800<=c<=0xdfff:
                status,n,packed=g.enc_oracle(c)
                self.assertEqual(reference(packed.to_bytes(n,'little'))[2],c)
                self.assertEqual(status,'UCComplete')
        for c in (0xd800,0xdfff,0x110000,2**32,2**32+65,2**63,g.MAX):
            self.assertEqual(g.enc_oracle(c),('UCBad',0,0))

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
            stack.enter_context(patch.object(sys,'argv',['gate']+(['--only-uchar'] if args is None else args)))
            stack.enter_context(patch.dict(gate.os.environ,{'KLEIS_ROOT':''}))
            stack.enter_context(patch.object(gate.subprocess,'run',side_effect=execute))
            stack.enter_context(contextlib.redirect_stdout(io.StringIO()))
            stack.enter_context(contextlib.redirect_stderr(io.StringIO()))
            if stub is not None:
                stack.enter_context(patch.object(Path,'read_text',return_value=stub))
            return gate.main(),calls

    def test_selector_exclusive_exact_and_default(self):
        expected = [p+s+'.kleis' for p in gate.UCHAR_PAIRS for s in ('','_false_witnesses')]
        rc,calls = self.run_gate()
        self.assertEqual(rc,0)
        self.assertEqual([p for p,_ in calls],expected)
        rc,calls = self.run_gate(args=[],stub='example "stub" { assert(true) }')
        self.assertEqual(rc,0)
        for p in expected:
            self.assertEqual([n for n,_ in calls].count(p),1)
        for other in ('--only-ordinary-files','--only-file-snapshots','--only-guest-files','--only-directories','--only-artifact-storage','--only-compiler-storage-binding','--only-nano-adapters','--only-signal-adapter','--only-session-authority','--only-file-metadata','--only-array-count','--only-integer-header','--only-nls','--only-byte-access'):
            with self.assertRaises(SystemExit):
                self.run_gate(args=['--only-uchar',other])

    def test_incomplete_or_uncertain_evidence_fails_closed(self):
        for stem in gate.UCHAR_PAIRS:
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
        rc,calls = self.run_gate(args=['--only-uchar','--timeout','321'])
        self.assertEqual(rc,0)
        self.assertTrue(all(timeout==321 for _,timeout in calls))
        for invalid in ('0','-1','bad'):
            with self.assertRaises(SystemExit):
                self.run_gate(args=['--only-uchar','--timeout',invalid])
        result = subprocess.run(['bash',str(ROOT/'scripts/check-anka110-uchar.sh'),'--guest-only'],capture_output=True,text=True)
        self.assertEqual(result.returncode,2)
        self.assertIn('Usage:',result.stderr)


if __name__ == '__main__':
    unittest.main(verbosity=2)
