#!/usr/bin/env python3
from __future__ import annotations
import contextlib,io,json,os,subprocess,tempfile,unittest
from pathlib import Path
from anka_stdio_runtime import MODES,POLICIES,FOCUSED,GUEST,P107,REGRESSION_CHECKS,OUTPUT_PREFLIGHT,WORKSPACE_PREFLIGHT,PREFLIGHTS,selection,selected_environment,refresh_build_inputs,run
def native_success(command,kwargs):
    kwargs['stdout'].write('native output preflight passed\n')
    return subprocess.CompletedProcess(command,0)
class Runner(unittest.TestCase):
    def test_overlay_refresh_changes_only_timestamps_and_keeps_old_inputs(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);(root/'src').mkdir()
            files={'src/lib.rs':b'mod calls;\n','src/calls.rs':b'// new overlay\n','old.conf':b'version=1\n'}
            for name,data in files.items():
                (root/name).write_bytes(data);os.utime(root/name,ns=(0,2_000_000_000 if name=='src/calls.rs' else 0))
            self.assertEqual(refresh_build_inputs(root,files,1_000_000_000),['src/calls.rs'])
            self.assertEqual((root/'src/lib.rs').stat().st_mtime_ns,1_000_000_000)
            self.assertEqual((root/'src/calls.rs').stat().st_mtime_ns,1_000_000_000)
            self.assertEqual((root/'old.conf').stat().st_mtime_ns,0)
            self.assertEqual({name:(root/name).read_bytes() for name in files},files)
    def root(self,path):
        root=Path(path);(root/'config').mkdir()
        for key,file in POLICIES.items():
            value=json.dumps({'version':1,'guest_phase_timeout_secs':1234}) if key=='ANKA_TC145_ACCEPTANCE_CONFIG' else 'version=1\n'
            (root/'config'/file).write_text(value)
        return root
    def test_build_and_all_admission_checks_precede_guest_fixed_point(self):
        for mode in MODES:
            rows=selection(mode);commands=[c for _,c,_ in rows]
            builds=[i for i,c in enumerate(commands) if '--no-run' in c]
            self.assertEqual(len(builds),int(mode!='--native'))
            for script in PREFLIGHTS:
                preflight=[i for i,c in enumerate(commands) if 'scripts/'+script in c]
                self.assertEqual(len(preflight),1)
                if builds:self.assertLess(preflight[0],builds[0])
            guests=[i for i,c in enumerate(commands) if '--ignored' in c]
            self.assertEqual(len(guests),int(mode in ('--rust','--guest-only')))
            if builds:
                for test in FOCUSED:
                    index=next(i for i,c in enumerate(commands) if test in c)
                    self.assertLess(builds[0],index);self.assertIn('--exact',commands[index])
                    if guests:self.assertLess(index,guests[0])
            if guests:self.assertIn(GUEST,commands[guests[0]])
            self.assertEqual(any(n=='regressions' for n,_,_ in rows),mode=='--full-regression')
        with self.assertRaises(ValueError):selection('--typo')
    def test_no_clamping_or_replacement_of_explicit_policies(self):
        for key in POLICIES:
            for value in ('','/chosen/file.conf'):
                self.assertEqual(selected_environment(Path('/x'),{key:value})[key],value)
    def test_build_failure_empty_selection_or_absent_log_stops_before_guest(self):
        for failure in ('build','zero','missing','failed'):
            with tempfile.TemporaryDirectory() as d,contextlib.redirect_stdout(io.StringIO()),contextlib.redirect_stderr(io.StringIO()):
                root=self.root(d);calls=[];directory=root/'target/stdio-acceptance';directory.mkdir(parents=True)
                # Old success must not survive a run which creates no log.
                (directory/'focused-01.log').write_text('test '+FOCUSED[0]+' ... ok\ntest result: ok. 1 passed; 0 failed;\n')
                def fake(command,**kwargs):
                    calls.append(command)
                    if 'stdout' in kwargs:return native_success(command,kwargs)
                    log=Path(command[command.index('--log')+1])
                    if '--no-run' in command:
                        log.write_text('build\n');return subprocess.CompletedProcess(command,101 if failure=='build' else 0)
                    if failure!='missing':log.write_text('running 0 tests\ntest result: ok. 0 passed; 0 failed;\n')
                    return subprocess.CompletedProcess(command,101 if failure=='failed' else 0)
                self.assertNotEqual(run('--guest-only',root,fake,{}),0)
                self.assertFalse(any('--ignored' in c for c in calls))
                report=json.loads((directory/'result-guest-only.json').read_text())
                self.assertFalse(report['selected_checks_passed']);self.assertFalse(report['guest_fixed_point_passed'])
    def test_exact_success_and_deadline_are_bound_to_selected_work(self):
        with tempfile.TemporaryDirectory() as d,contextlib.redirect_stdout(io.StringIO()):
            root=self.root(d);calls=[]
            def fake(command,**kwargs):
                calls.append(command)
                if 'stdout' in kwargs:return native_success(command,kwargs)
                log=Path(command[command.index('--log')+1])
                if '--no-run' in command:log.write_text('build complete\n')
                else:
                    name=command[command.index('--lib')+1]
                    log.write_text('running 1 test\ntest '+name+' ... ok\ntest result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 1 filtered out; finished in 0.01s\n')
                self.assertEqual(kwargs['env'].get('ANKA_DEBUG_TIMEOUT_SECS'),'1234' if '--ignored' in command else None)
                return subprocess.CompletedProcess(command,0)
            self.assertEqual(run('--guest-only',root,fake,{}),0)
            report=json.loads((root/'target/stdio-acceptance/result-guest-only.json').read_text())
            self.assertTrue(report['selected_checks_passed']);self.assertTrue(report['guest_fixed_point_passed']);self.assertFalse(report['full_regression_passed'])
            self.assertEqual(len(calls),len(FOCUSED)+len(PREFLIGHTS)+3)
    def test_invalid_deadline_refuses_before_any_command(self):
        with tempfile.TemporaryDirectory() as d:
            root=self.root(d);(root/'config/stdio-acceptance.json').write_text('{"version":1,"guest_phase_timeout_secs":0}')
            calls=[]
            with self.assertRaises(ValueError):run('--guest-only',root,lambda *a,**k:calls.append(a),{})
            self.assertEqual(calls,[])
    def test_regression_continuation_selects_each_boundary_once_before_p107(self):
        rows=selection('--regression-fixes-only')
        for i,script in enumerate(PREFLIGHTS):self.assertIn('scripts/'+script,rows[i][1])
        start=len(PREFLIGHTS)
        self.assertEqual(rows[start][0],'fixtures');self.assertEqual(rows[start+1][0],'build')
        self.assertEqual([test for _,_,test in rows[start+2:-1]],list(FOCUSED))
        self.assertEqual(len(FOCUSED),len(set(FOCUSED)))
        self.assertEqual(rows[-1][2],P107)
        self.assertTrue(set(REGRESSION_CHECKS).issubset(FOCUSED))
        self.assertFalse(any('--ignored' in command or label=='regressions' for label,command,_ in rows))
    def test_independent_failures_are_all_collected_before_expensive_work(self):
        for mode in ('--regression-fixes-only','--full-regression','--guest-only'):
            with tempfile.TemporaryDirectory() as d,contextlib.redirect_stdout(io.StringIO()),contextlib.redirect_stderr(io.StringIO()):
                root=self.root(d);seen=[];failed={FOCUSED[0],FOCUSED[-1]}
                def fake(command,**kwargs):
                    if 'stdout' in kwargs:return native_success(command,kwargs)
                    log=Path(command[command.index('--log')+1])
                    if '--no-run' in command:
                        log.write_text('build complete\n');return subprocess.CompletedProcess(command,0)
                    name=command[command.index('--lib')+1];seen.append(name)
                    ok=name not in failed
                    log.write_text('running 1 test\ntest '+name+' ... '+('ok' if ok else 'FAILED')+'\n'
                        +'test result: '+('ok. 1 passed; 0 failed;' if ok else 'FAILED. 0 passed; 1 failed;')
                        +' 0 ignored; 0 measured; 1 filtered out; finished in 0.01s\n')
                    return subprocess.CompletedProcess(command,0 if ok else 101)
                self.assertNotEqual(run(mode,root,fake,{}),0)
                self.assertEqual(seen,list(FOCUSED))
                report=json.loads((root/'target/stdio-acceptance'/('result-'+mode[2:]+'.json')).read_text())
                self.assertEqual({c['test'] for c in report['checks'] if not c['passed']},failed)
                self.assertFalse(report['selected_checks_passed'])
    def test_regression_continuation_requires_exact_p107_pass(self):
        for passed in (True,False):
            with tempfile.TemporaryDirectory() as d,contextlib.redirect_stdout(io.StringIO()),contextlib.redirect_stderr(io.StringIO()):
                root=self.root(d);seen=[]
                def fake(command,**kwargs):
                    if 'stdout' in kwargs:return native_success(command,kwargs)
                    log=Path(command[command.index('--log')+1])
                    if '--no-run' in command:log.write_text('build complete\n')
                    else:
                        name=command[command.index('--lib')+1];seen.append(name)
                        self.assertEqual(kwargs['env'].get('ANKA_DEBUG_TIMEOUT_SECS'),'1234' if name==P107 else None)
                        text=('running 1 test\ntest '+name+' ... ok\ntest result: ok. 1 passed; 0 failed;'
                              +' 0 ignored; 0 measured; 1 filtered out; finished in 0.01s\n')
                        if name==P107 and not passed:text='test result: ok. 0 passed; 0 failed;\n'
                        log.write_text(text)
                    return subprocess.CompletedProcess(command,0)
                self.assertEqual(run('--regression-fixes-only',root,fake,{}),0 if passed else 1)
                self.assertEqual(seen,list(FOCUSED)+[P107])

    def test_failed_or_empty_output_preflight_stops_before_cargo(self):
        for exit_code,output in ((1,'NeedOutputCapacity\n'),(0,'')):
            with tempfile.TemporaryDirectory() as d,contextlib.redirect_stdout(io.StringIO()),contextlib.redirect_stderr(io.StringIO()):
                root=self.root(d);seen=[]
                selected=root/'chosen-compiler.conf';selected.write_text('chosen policy\n')
                def fake(command,**kwargs):
                    seen.append(command)
                    self.assertEqual(kwargs['env']['ANKA_COMPILER_RUN_CONFIG'],str(selected))
                    self.assertIn('scripts/'+OUTPUT_PREFLIGHT,command)
                    kwargs['stdout'].write(output)
                    return subprocess.CompletedProcess(command,exit_code)
                self.assertNotEqual(run('--regression-fixes-only',root,fake,
                    {'ANKA_COMPILER_RUN_CONFIG':str(selected)}),0)
                self.assertEqual(len(seen),1)
                report=json.loads((root/'target/stdio-acceptance/result-regression-fixes-only.json').read_text())
                self.assertFalse(report['selected_checks_passed'])
                self.assertFalse(report['checks'][0]['passed'])

    def test_failed_workspace_preflight_stops_before_cargo(self):
        for exit_code,output in ((1,'workspace growth failed\n'),(0,'')):
            with tempfile.TemporaryDirectory() as d,contextlib.redirect_stdout(io.StringIO()),contextlib.redirect_stderr(io.StringIO()):
                root=self.root(d);seen=[]
                def fake(command,**kwargs):
                    seen.append(command)
                    if 'scripts/'+OUTPUT_PREFLIGHT in command:return native_success(command,kwargs)
                    self.assertIn('scripts/'+WORKSPACE_PREFLIGHT,command)
                    kwargs['stdout'].write(output)
                    return subprocess.CompletedProcess(command,exit_code)
                self.assertNotEqual(run('--guest-only',root,fake,{}),0)
                self.assertEqual(len(seen),len(PREFLIGHTS))
                report=json.loads((root/'target/stdio-acceptance/result-guest-only.json').read_text())
                self.assertFalse(report['selected_checks_passed'])
                self.assertFalse(report['checks'][-1]['passed'])
if __name__=='__main__':unittest.main(verbosity=2)
