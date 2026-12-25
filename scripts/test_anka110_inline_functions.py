#!/usr/bin/env python3
"""TC157 witness integrity and fail-closed selector checks; no guest tests."""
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
source_audit = module('ac_source_audit', ROOT/'scripts/audit-anka110-inline-sources.py')
g = module('ac_generator', ROOT / 'scripts/generate-anka110-inline-functions.py')
gate = module('fm_gate', ROOT / 'scripts/check-anka109-gates.py')


class InlineFunctions(unittest.TestCase):
    def test_generated_positive_hostile_pairs(self):
        self.assertEqual(gate.INLINE_FUNCTION_PAIRS, tuple(g.PREFIX + x for x in g.FAMILIES))
        for family, rows in g.all_rows().items():
            self.assertTrue(rows)
            self.assertEqual(len(rows), len({n for n,e in rows}))
            self.assertEqual(len(rows), len({e for n,e in rows}))
            for hostile in (False, True):
                p = ROOT / 'theories' / (g.PREFIX+family+('_false_witnesses' if hostile else '')+'.kleis')
                self.assertEqual(p.read_text(), g.render(family, rows, hostile))
                for name,expr in rows:
                    self.assertIn('assert('+ (g.no(expr) if hostile else expr)+')',p.read_text())
        # Generated check must be deterministic and read-only.
        ps = list((ROOT / 'theories').glob(g.PREFIX+'*.kleis'))
        before = {p:(p.read_bytes(),p.stat().st_mtime_ns) for p in ps}
        subprocess.run([sys.executable,str(ROOT/'scripts/generate-anka110-inline-functions.py'),'--check'],check=True)
        self.assertEqual(before,{p:(p.read_bytes(),p.stat().st_mtime_ns) for p in ps})

    def test_predecessor_sources_exact(self):
        record=json.loads((ROOT/'docs/INLINE_FUNCTIONS_PREDECESSORS.json').read_text())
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


    def test_historical_source_observations_pinned(self):
        record=json.loads((ROOT/'docs/INLINE_FUNCTIONS_PREDECESSORS.json').read_text())
        for path,expected in record['immutable_evidence_sha256'].items():
            self.assertEqual(hashlib.sha256((ROOT/path).read_bytes()).hexdigest(),expected,path)
        audit=json.loads((ROOT/'docs/POST_TC156_DEPENDENCY_AUDIT.json').read_text())
        for path,expected in record['historical_source_observations_sha256'].items():
            if path in audit['source_sha256']:
                self.assertEqual(audit['source_sha256'][path],expected,path)
            else:
                # Runtime source observations are history, not a permanent
                # prohibition on a later separately accepted refinement.
                self.assertRegex(expected,r'^[0-9a-f]{64}$')

    def test_source_inventory_active_sites_and_controls(self):
        inv=json.loads((ROOT/'docs/INLINE_FUNCTIONS_SOURCE_INVENTORY.json').read_text())
        audit=json.loads((ROOT/'docs/POST_TC156_DEPENDENCY_AUDIT.json').read_text())
        self.assertEqual(inv['audit_sha256'],source_audit.sha(source_audit.AUDIT.read_bytes()))
        self.assertEqual(inv['lock_sha256'],source_audit.sha(source_audit.LOCK.read_bytes()))
        for k,v in inv['archives'].items():
            self.assertEqual(v['sha256'],audit['archives'][k]['sha256'])
        self.assertEqual([{k:v for k,v in r.items() if k!='member_sha256'} for r in inv['sites']],source_audit.sites(audit))
        self.assertEqual(len(inv['sites']),7)
        regex=[r for r in inv['sites'] if r['package']=='gnu-regex']
        self.assertEqual(len(regex),6)
        self.assertTrue(all(r['member']=='lib/malloc/dynarray.h' and r['line']==109 for r in regex))
        full=next(r for r in regex if r['unit']=='lib/regex.c')
        self.assertEqual(full['cursor'],50323)
        self.assertEqual(full['preprocessed_sha256'],'38190d6db6dfa5307576b2f06c19ba3b0330ea9875ae35b3fcf0214ca7859c12')
        c=json.loads(source_audit.CONTROL.read_text())['controls']
        for name,row in c.items():
            expected=10 if name in ('source_derived_static_inline','static_inline','external_inline','static_inline_reordered') else 0
            self.assertEqual([row['compiler'][p]['status'] for p in ('stage3','abi2')],[expected,expected])
            if expected==0:
                self.assertEqual(row['compiler']['stage3']['artifact_sha256'],row['compiler']['abi2']['artifact_sha256'])

    def test_archive_pin_refused_before_scan(self):
        pin=json.loads(source_audit.LOCK.read_text())['archives']['gettext']
        with tempfile.TemporaryDirectory() as temp:
            raw=Path(temp)/'fake.tar.xz';raw.write_bytes(b'not a pinned archive')
            paths={n:raw for n in ('nano','gettext','libiconv')}
            with self.assertRaisesRegex(ValueError,'length pin mismatch'):
                source_audit.scan(paths,source_audit.limits())
            with raw.open('wb') as f:f.truncate(pin['bytes'])
            with self.assertRaisesRegex(ValueError,'SHA-256 mismatch'):
                source_audit.scan(paths,source_audit.limits())
            with self.assertRaisesRegex(ValueError,'archive_bytes policy refuses'):
                source_audit.scan(paths,dict(source_audit.limits(),archive_bytes=1))

    def test_function_identity_and_link_order_reference_cases(self):
        # Independent C23 hand-derived cases, including external definition
        # deliberately selected from either TU. Compare generated evidence.
        rows=dict(g.all_rows()['linkage'])
        for name,expected in {'inline-external':'IFResolved(ca_u(2),ca_u(7))',
                              'external-inline':'IFResolved(ca_u(1),ca_u(7))',
                              'inline-inline':'IFLinkRejected',
                              'external-external':'IFLinkRejected',
                              'unused-inline-unused-inline':'IFUnused',
                              'decl-decl':'IFUnused',
                              'used-decl-decl':'IFLinkRejected'}.items():
            self.assertTrue(rows['TC157-linkage-'+name].endswith('='+expected))
        d=dict(g.all_rows()['declarations'])
        self.assertTrue(d['TC157-declarations-extern-later'].endswith('=IFExternalBody'))
        self.assertTrue(d['TC157-declarations-block-extern-does-not-convert'].endswith('=IFInlineOnly'))
        self.assertTrue(d['TC157-declarations-internal-inherit-Extern'].endswith('=IFInternalBody'))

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
            stack.enter_context(patch.object(sys,'argv',['gate']+(['--only-inline-functions'] if args is None else args)))
            stack.enter_context(patch.dict(gate.os.environ,{'KLEIS_ROOT':''}))
            stack.enter_context(patch.object(gate.subprocess,'run',side_effect=execute))
            stack.enter_context(contextlib.redirect_stdout(io.StringIO()))
            stack.enter_context(contextlib.redirect_stderr(io.StringIO()))
            if stub is not None:
                stack.enter_context(patch.object(Path,'read_text',return_value=stub))
            return gate.main(),calls

    def test_selector_exclusive_exact_and_default(self):
        expected = [p+s+'.kleis' for p in gate.INLINE_FUNCTION_PAIRS for s in ('','_false_witnesses')]
        rc,calls = self.run_gate()
        self.assertEqual(rc,0)
        self.assertEqual([p for p,_ in calls],expected)
        rc,calls = self.run_gate(args=[],stub='example "stub" { assert(true) }')
        self.assertEqual(rc,0)
        for p in expected:
            self.assertEqual([n for n,_ in calls].count(p),1)
        for other in ('--only-ordinary-files','--only-file-snapshots','--only-guest-files','--only-directories','--only-artifact-storage','--only-compiler-storage-binding','--only-nano-adapters','--only-signal-adapter','--only-session-authority','--only-file-metadata','--only-array-count','--only-integer-header','--only-nls','--only-byte-access','--only-uchar','--only-calls','--only-bit-fields','--only-types','--only-structures','--only-unions-locale'):
            with self.assertRaises(SystemExit):
                self.run_gate(args=['--only-inline-functions',other])

    def test_incomplete_or_uncertain_evidence_fails_closed(self):
        for stem in gate.INLINE_FUNCTION_PAIRS:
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
        rc,calls = self.run_gate(args=['--only-inline-functions','--timeout','321'])
        self.assertEqual(rc,0)
        self.assertTrue(all(timeout==321 for _,timeout in calls))
        for invalid in ('0','-1','bad'):
            with self.assertRaises(SystemExit):
                self.run_gate(args=['--only-inline-functions','--timeout',invalid])
        result = subprocess.run(['bash',str(ROOT/'scripts/check-anka110-inline-functions.sh'),'--guest-only'],capture_output=True,text=True)
        self.assertEqual(result.returncode,2)
        self.assertIn('Usage:',result.stderr)


if __name__ == '__main__':
    unittest.main(verbosity=2)
