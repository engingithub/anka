#!/usr/bin/env python3
"""Runner contracts. All subprocesses are inert; these tests never invoke Rust."""
from __future__ import annotations
import json, subprocess, tempfile, unittest
from pathlib import Path
import anka_compact_runtime as runner

class CompactRunner(unittest.TestCase):
    def setup_files(self,root):
        (root/'config').mkdir();(root/'scripts').mkdir()
        for key,name in runner.POLICIES.items():
            data=json.dumps({'version':1,'guest_phase_timeout_secs':1200}) if key=='ANKA_TC143_ACCEPTANCE_CONFIG' else 'version=1\n'
            (root/'config'/name).write_text(data)
    def test_every_guest_selection_preflights_builds_and_checks_short_cases_first(self):
        for mode in runner.MODES:
            rows=runner.selection(mode);labels=[row[0] for row in rows]
            if mode=='--native-only':
                self.assertFalse(any(c[0]=='cargo' for _,c,_ in rows));continue
            self.assertLess(labels.index('preflight'),labels.index('build'))
            for name in runner.FAST:
                i=next(i for i,(_,_,expected) in enumerate(rows) if expected==name)
                self.assertGreater(i,labels.index('build'))
                self.assertIn('--exact',rows[i][1])
            selected=[name for _,_,name in rows if name and name not in runner.FAST]
            expected={'--focused-only':[],'--fixed-point-only':[runner.SEED,runner.FIXED],
                '--abi2-only':[runner.SEED,runner.P107],'--guest-only':[runner.SEED,runner.GUEST],
                '--full-regression':[runner.SEED,'FULL'],
                '--regression-fixes-only':[runner.P107]}[mode]
            self.assertEqual(selected,expected)
        with self.assertRaises(ValueError):runner.selection('--all')
    def test_operator_policy_and_deadline_values_are_preserved(self):
        env={key:'/operator/'+name for key,name in runner.POLICIES.items()}
        self.assertEqual(runner.selected_environment(Path('/project'),env),env)
        env['ANKA_DEBUG_TIMEOUT_SECS']='47'
        self.assertEqual(runner.guest_environment(env,{'version':1,'guest_phase_timeout_secs':1200})['ANKA_DEBUG_TIMEOUT_SECS'],'47')
    def test_seed_encoding_and_placement_checks_precede_real_bootstrap(self):
        required=(
            'anka64::dev_compiler::seed_source_tests::tc143_active_seed_encoding_preflight',
            'anka64::dev_compiler::seed_source_tests::tc143_seed_patch_guards_execute_at_zero_and_relocated',
            'anka64::dev_compiler::virtual_layout_tests::tc143_seed_layout_relocates_growth_without_moving_fixed_data',
            'anka64::dev_compiler::seed_source_tests::tc143_seed_image_policy_refuses_before_execution',
        )
        for mode in runner.MODES:
            if mode=='--native-only':continue
            rows=runner.selection(mode)
            names=[name for _,_,name in rows]
            build=next(i for i,(_,command,_) in enumerate(rows) if '--no-run' in command)
            for name in required:
                self.assertEqual(names.count(name),1,(mode,name))
                self.assertGreater(names.index(name),build)
                if runner.SEED in names:self.assertLess(names.index(name),names.index(runner.SEED))
    def exercise(self,failure=None,mode='--guest-only'):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);self.setup_files(root);calls=[]
            def inert(command,**kwargs):
                calls.append(command)
                if '--log' not in command:
                    kwargs['stdout'].write('native diagnostics passed\n')
                    bad=failure=='preflight' and any('preflight-anka110-compact.py' in a for a in command)
                    return subprocess.CompletedProcess(command,2 if bad else 0)
                log=Path(command[command.index('--log')+1])
                if '--no-run' in command:
                    log.write_text('build stopped\n' if failure=='build' else 'build complete\n')
                    return subprocess.CompletedProcess(command,101 if failure=='build' else 0)
                name=command[command.index('--lib')+1]
                if failure=='missing-log':return subprocess.CompletedProcess(command,0)
                if failure=='zero-tests':log.write_text('running 0 tests\ntest result: ok. 0 passed; 0 failed;\n')
                else:log.write_text('running 1 test\ntest '+name+' ... ok\ntest result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.01s\n')
                if failure=='regression' and name==runner.REGRESSION_CHECKS[0]:
                    log.write_text('running 1 test\ntest '+name+' ... FAILED\ntest result: FAILED. 0 passed; 1 failed;\n')
                    return subprocess.CompletedProcess(command,101)
                if failure=='source-changed':(root/'config/compiler-run.conf').write_text('changed\n')
                return subprocess.CompletedProcess(command,0)
            status=runner.run(mode,root,inert,{})
            report=json.loads((root/'target/compact-acceptance'/('result-'+mode[2:]+'.json')).read_text())
            return status,calls,report
    def test_no_later_guest_runs_after_preflight_build_or_exact_test_failure(self):
        for failure in ('preflight','build','missing-log','zero-tests'):
            with self.subTest(failure=failure):
                status,calls,report=self.exercise(failure)
                self.assertNotEqual(status,0);self.assertFalse(report['selected_checks_passed'])
                self.assertFalse(any(runner.GUEST in c or runner.SEED in c for c in calls))
    def test_success_is_source_bound_and_never_claims_full_acceptance(self):
        status,calls,report=self.exercise()
        self.assertEqual(status,0);self.assertTrue(report['selected_checks_passed'])
        self.assertFalse(report['full_acceptance']);self.assertTrue(any(runner.GUEST in c for c in calls))
        status,_,report=self.exercise('source-changed',mode='--focused-only')
        self.assertNotEqual(status,0);self.assertFalse(report['selected_checks_passed'])
        self.assertIn('changed',report['error'])
    def test_regression_continuation_checks_every_short_case_before_p107(self):
        status,calls,report=self.exercise(mode='--regression-fixes-only')
        self.assertEqual(status,0)
        names=[row['test'] for row in report['checks'] if row['test']]
        self.assertEqual(names,list(runner.FAST)+[runner.P107])
        self.assertEqual(len(names),len(set(names)))
        self.assertFalse(any(runner.SEED in c or runner.FIXED in c or runner.GUEST in c for c in calls))
        status,calls,report=self.exercise('regression',mode='--regression-fixes-only')
        self.assertEqual(status,1)
        self.assertFalse(report['selected_checks_passed'])
        names=[row['test'] for row in report['checks'] if row['test']]
        for name in runner.REGRESSION_CHECKS:self.assertIn(name,names)
        self.assertFalse(any(runner.P107 in c for c in calls))
if __name__=='__main__':unittest.main(verbosity=2)
