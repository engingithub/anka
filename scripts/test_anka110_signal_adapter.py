#!/usr/bin/env python3
"""Signal adapter witness integrity and fail-closed selector checks; no guest tests."""
import contextlib
import importlib.util
import io
import json
import tempfile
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


g = module('sa_generator', ROOT / 'scripts/generate-anka110-signal-adapter.py')
gate = module('sa_gate', ROOT / 'scripts/check-anka109-gates.py')


audit = module('sa_audit', ROOT / 'scripts/audit-anka110-signal-sources.py')

class SignalAdapter(unittest.TestCase):
    def test_source_inventory_scope_and_lexical_controls(self):
        d=json.loads(audit.INVENTORY.read_text())
        self.assertEqual(d['lock_sha256'],audit.sha(audit.LOCK.read_bytes()))
        lock=json.loads(audit.LOCK.read_text())
        for package,digest in d['recipes'].items():
            self.assertEqual(digest,audit.sha((ROOT/lock['packages'][package]['build_recipe']).read_bytes()))
        self.assertEqual(set(d['archives']),set(lock['archives']))
        self.assertEqual(len(d['files']),212)
        self.assertEqual({name for name,row in d['files'].items() if row['hits']},{
            'nano:src/nano.c','nano:src/files.c','nano:src/definitions.h',
            'nano:src/prototypes.h','nano:src/global.c','gettext:gettext-runtime/intl/gnulib-lib/stdio-write.c'})
        hit=audit.hits(b'/* sigaction(SIGINT) */\nchar *x="SIGTERM";\n#include <signal.h>\nsigaction(SIGINT, &a, 0);\nvoid f(int signal) {}\n')
        self.assertEqual(hit,[{'line':3,'tokens':['signal.h']},{'line':4,'tokens':['SIGINT','sigaction']}])
    def test_archive_pin_refused_before_scan(self):
        with tempfile.TemporaryDirectory() as temp:
            bad=Path(temp)/'bad.tar';bad.write_bytes(b'wrong archive')
            with self.assertRaisesRegex(ValueError,'archive pin mismatch'):
                audit.scan({key:bad for key in ('nano','gettext','libiconv')})

    def test_generated_positive_hostile_pairs(self):
        self.assertEqual(gate.SIGNAL_ADAPTER_PAIRS, tuple(g.PREFIX + x for x in g.FAMILIES))
        for family, rows in g.all_rows().items():
            self.assertTrue(rows)
            for hostile in (False, True):
                p = ROOT / 'theories' / (g.PREFIX+family+('_false_witnesses' if hostile else '')+'.kleis')
                self.assertEqual(p.read_text(), g.render(family, rows, hostile))
        # Generated check must be deterministic and read-only.
        ps = list((ROOT / 'theories').glob(g.PREFIX+'*.kleis'))
        before = {p:(p.read_bytes(),p.stat().st_mtime_ns) for p in ps}
        subprocess.run([sys.executable,str(ROOT/'scripts/generate-anka110-signal-adapter.py'),'--check'],check=True)
        self.assertEqual(before,{p:(p.read_bytes(),p.stat().st_mtime_ns) for p in ps})

    def test_no_axioms_or_assumptions(self):
        for p in (ROOT/'theories').glob(g.PREFIX+'*.kleis'):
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
            stack.enter_context(patch.object(sys,'argv',['gate']+(['--only-signal-adapter'] if args is None else args)))
            stack.enter_context(patch.dict(gate.os.environ,{'KLEIS_ROOT':''}))
            stack.enter_context(patch.object(gate.subprocess,'run',side_effect=execute))
            stack.enter_context(contextlib.redirect_stdout(io.StringIO()))
            stack.enter_context(contextlib.redirect_stderr(io.StringIO()))
            if stub is not None:
                stack.enter_context(patch.object(Path,'read_text',return_value=stub))
            return gate.main(),calls

    def test_selector_exclusive_exact_and_default(self):
        expected = [p+s+'.kleis' for p in gate.SIGNAL_ADAPTER_PAIRS for s in ('','_false_witnesses')]
        rc,calls = self.run_gate()
        self.assertEqual(rc,0)
        self.assertEqual([p for p,_ in calls],expected)
        rc,calls = self.run_gate(args=[],stub='example "stub" { assert(true) }')
        self.assertEqual(rc,0)
        for p in expected:
            self.assertEqual([n for n,_ in calls].count(p),1)
        for other in ('--only-native-events','--only-checked-integer','--only-stdio','--only-calls','--only-types','--only-cpu-division'):
            with self.assertRaises(SystemExit):
                self.run_gate(args=['--only-signal-adapter',other])

    def test_incomplete_or_uncertain_evidence_fails_closed(self):
        for stem in gate.SIGNAL_ADAPTER_PAIRS:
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
        rc,calls = self.run_gate(args=['--only-signal-adapter','--timeout','321'])
        self.assertEqual(rc,0)
        self.assertTrue(all(timeout==321 for _,timeout in calls))
        for invalid in ('0','-1','bad'):
            with self.assertRaises(SystemExit):
                self.run_gate(args=['--only-signal-adapter','--timeout',invalid])
        result = subprocess.run(['bash',str(ROOT/'scripts/check-anka110-signal-adapter.sh'),'--guest-only'],capture_output=True,text=True)
        self.assertEqual(result.returncode,2)
        self.assertIn('Usage:',result.stderr)


if __name__ == '__main__':
    unittest.main(verbosity=2)
