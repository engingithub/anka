#!/usr/bin/env python3
"""NE147 runner tests using synthetic console evidence; never invokes Cargo."""
import contextlib
import io
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
import anka_native_events_runtime as gate

class Runner(unittest.TestCase):
    def test_modes_and_preflight(self):
        self.assertEqual(gate.selection('--native'),[])
        self.assertEqual([x[0] for x in gate.selection('--focused')],['build','focused'])
        self.assertEqual([x[0] for x in gate.selection('--full-regression')],['build','focused','regression'])
        self.assertEqual(gate.selection('--storage-preflight-only'),[
            ('storage-preflight',['cargo','test','--release','--lib',gate.STORAGE_TEST,
                                  '--','--exact','--nocapture','--test-threads=1'])])
        with self.assertRaises(ValueError):gate.selection('--rust')
        selected,names=gate.preflight(gate.ROOT,gate.ROOT/'config/native-events.conf')
        self.assertGreaterEqual(selected['records'],2)
        self.assertEqual(len(names),14)
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(gate.run('--native',runner=lambda *a,**k:self.fail('native selection executed a command')),0)
    def test_selected_overrides_and_invalid_configuration(self):
        source=(gate.ROOT/'config/native-events.conf').read_text()
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'profile.conf'
            p.write_text(source.replace('records=4096','records=8192'))
            self.assertEqual(gate.policy(p)['records'],8192)
            for invalid in (source+'\nrecords=9\n',source.replace('owner_records=512','owner_records=8192'),
                            source.replace('records=4096','records=18446744073709551616'),
                            source+'\nunknown=1\n',source.replace('records=4096\n','',1)):
                p.write_text(invalid)
                with self.assertRaises(ValueError):gate.policy(p)
    def test_compiler_storage_selection(self):
        env={}
        path,profile,sha=gate.selected_storage(gate.ROOT,env)
        self.assertEqual(path,gate.ROOT/gate.STORAGE_DEFAULT)
        self.assertEqual(sha,gate.sha(path))
        self.assertEqual(env[gate.STORAGE_ENV],str(path))
        self.assertEqual(profile['custodian_owner_bytes'],536870912)
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);override=root/'override.conf'
            source=path.read_text()
            custom=source.replace('custodian_owner_bytes=536870912','custodian_owner_bytes=805306368')
            override.write_text(custom)
            env={gate.STORAGE_ENV:'override.conf'}
            selected,profile,sha=gate.selected_storage(root,env)
            self.assertEqual(selected,override)
            self.assertEqual(env[gate.STORAGE_ENV],str(override))
            self.assertEqual(profile['custodian_owner_bytes'],805306368)
            self.assertEqual(sha,gate.sha(override))
            for value in ('','missing.conf'):
                with self.assertRaises((ValueError,OSError)):
                    gate.selected_storage(root,{gate.STORAGE_ENV:value})
            for invalid in (source+'version=1\n',source.replace('version=1','version=2'),
                            source.replace('retained_bytes=402653184','retained_bytes=805306368'),
                            source.replace('global_bytes=1073741824','global_bytes=1'),
                            '#' * 4097):
                override.write_text(invalid)
                with self.assertRaises(ValueError):
                    gate.selected_storage(root,{gate.STORAGE_ENV:str(override)})
    def test_storage_pass_fails_closed(self):
        line=f'test {gate.STORAGE_TEST} ... debug\nok\n'
        summary='test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 2605 filtered out;'
        self.assertTrue(gate.storage_pass(line+summary))
        for bad in (summary,line+summary.replace('1 passed','0 passed'),
                    line+line+summary,line.replace(gate.STORAGE_TEST,'some_other_test')+summary,
                    line+summary.replace('0 failed','1 failed'),line+summary+'\n'+summary):
            self.assertFalse(gate.storage_pass(bad))
    def test_storage_only_runner_keeps_previous_logs_and_explicit_profile(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            for name in gate.FILES+('src/anka64/os/application_run.rs',):
                p=root/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes((gate.ROOT/name).read_bytes())
            custom=root/'custom.conf'
            custom.write_text((root/gate.STORAGE_DEFAULT).read_text().replace(
                'custodian_owner_bytes=536870912','custodian_owner_bytes=805306368'))
            directory=root/'target/native-event-acceptance';directory.mkdir(parents=True)
            prior=directory/'regression.log';prior.write_text('prior failed regression evidence')
            prior_report=directory/'result-full-regression.json';prior_report.write_text('prior failed report')
            seen=[]
            def stub(argv,**kwargs):
                seen.append(argv)
                self.assertEqual(kwargs['env'][gate.STORAGE_ENV],str(custom))
                self.assertEqual(kwargs['env']['CARGO_TARGET_DIR'],'custom-target')
                Path(argv[argv.index('--log')+1]).write_text(
                    f'test {gate.STORAGE_TEST} ... ok\ntest result: ok. 1 passed; 0 failed; 0 ignored;\n')
                return subprocess.CompletedProcess(argv,0)
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(gate.run('--storage-preflight-only',root,
                    {gate.STORAGE_ENV:'custom.conf','CARGO_TARGET_DIR':'custom-target'},runner=stub),0)
            self.assertEqual(len(seen),1)
            self.assertEqual(seen[0][seen[0].index('--log')+3:],gate.selection('--storage-preflight-only')[0][1])
            self.assertEqual(prior.read_text(),'prior failed regression evidence')
            self.assertEqual(prior_report.read_text(),'prior failed report')
            report=json.loads((directory/'result-storage-preflight-only.json').read_text())
            self.assertTrue(report['selected_checks_passed'])
            self.assertEqual(report['compiler_storage_policy_sha256'],gate.sha(custom))
            self.assertEqual(report['compiler_storage_policy_path'],str(custom))
            self.assertEqual(report['checks'][0]['phase'],'storage-preflight')
            self.assertEqual(report['compiler_storage_policy']['custodian_owner_bytes'],805306368)
    def test_focus_evidence_fails_closed(self):
        names=gate.tests(gate.ROOT)
        lines=[f'test {gate.MODULE}{name} ... debug\nok' for name in names]
        summary=f'test result: ok. {len(names)} passed; 0 failed; 0 ignored; 0 measured; 10 filtered out; finished in 0.02s'
        valid='\n'.join(lines+[summary])
        self.assertTrue(gate.focused_pass(valid,names))
        for bad in ('test result: ok. 0 passed; 0 failed; 0 ignored;',
                    '\n'.join(lines[1:]+[summary]),valid+'\n'+lines[0],
                    valid.replace('0 failed','1 failed'),valid.replace('0 ignored','1 ignored')):
            self.assertFalse(gate.focused_pass(bad,names))
    def test_runner_commands_with_stubbed_watchdog(self):
        # Run in a tiny disposable repository preserving only required
        # source geometry; capture actual argv/log/evidence without Rust.
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            for name in gate.FILES+('src/anka64/os/application_run.rs',):
                p=root/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes((gate.ROOT/name).read_bytes())
            names=gate.tests(root)
            expected='\n'.join(f'test {gate.MODULE}{n} ... ok' for n in names)+f'\ntest result: ok. {len(names)} passed; 0 failed; 0 ignored;\n'
            seen=[]
            def stub(argv,**kwargs):
                seen.append(argv)
                self.assertEqual(kwargs['env'][gate.STORAGE_ENV],str(root/gate.STORAGE_DEFAULT))
                log=Path(argv[argv.index('--log')+1])
                log.write_text('build success\n' if '--no-run' in argv else expected)
                return subprocess.CompletedProcess(argv,0)
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(gate.run('--focused',root,{},runner=stub),0)
            self.assertEqual(len(seen),2);self.assertIn('--no-run',seen[0]);self.assertIn(gate.MODULE,seen[1])
            def no_tests(argv,**kwargs):
                result=stub(argv,**kwargs)
                if '--no-run' not in argv:Path(argv[argv.index('--log')+1]).write_text('test result: ok. 0 passed; 0 failed; 0 ignored;\n')
                return result
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(gate.run('--focused',root,{},runner=no_tests),1)

if __name__=='__main__':unittest.main(verbosity=2)
