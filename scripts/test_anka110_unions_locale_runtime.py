#!/usr/bin/env python3
"""Acceptance orchestration tests; subprocesses are inert, never invoke Rust."""
from __future__ import annotations
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from anka_unions_locale_runtime import selection,selected_environment,guest_environment,run,MODES,POLICIES,FOCUSED,SEED_CHECK,PROGRESS_CHECK,ORDER_CHECK,REGRESSION_CHECKS
from anka_unicode_identity import ROOT,render,TABLE_BYTES
class Runner(unittest.TestCase):
    def policy_files(self,root,seconds=1200):
        (root/'config').mkdir();(root/'scripts').mkdir()
        for key,name in POLICIES.items():
            value=json.dumps({'version':1,'guest_phase_timeout_secs':seconds}) if key=='ANKA_TC142_ACCEPTANCE_CONFIG' else 'version=1\n'
            (root/'config'/name).write_text(value)
    def test_modes_build_before_exact_guests_and_do_not_select_unrequested_work(self):
        for mode in MODES:
            rows=selection(mode);commands=[c for _,c,_ in rows]
            builds=[i for i,c in enumerate(commands) if '--no-run' in c]
            guests=[i for i,c in enumerate(commands) if '--ignored' in c]
            self.assertEqual(bool(builds),mode!='--native')
            self.assertEqual(bool(guests),mode in ('--rust','--guest-only','--stage3-only','--abi2-only'))
            if guests:
                self.assertLess(builds[0],guests[0]);self.assertIn('--exact',commands[guests[0]])
                self.assertTrue(any(FOCUSED[0] in c for c in commands[:guests[0]]))
                for prerequisite in (PROGRESS_CHECK,ORDER_CHECK)+REGRESSION_CHECKS:
                    self.assertTrue(any(prerequisite in c for c in commands[:guests[0]]))
            seed=[i for i,c in enumerate(commands) if SEED_CHECK in c]
            self.assertEqual(len(seed),0 if mode in ('--native','--full-regression','--regression-fixes-only') else 1)
            if seed:
                self.assertLess(builds[0],seed[0])
                self.assertIn('--exact',commands[seed[0]])
                self.assertLess(seed[0],next(i for i,c in enumerate(commands) if FOCUSED[0] in c))
            self.assertEqual(any(n=='regressions' for n,_,_ in rows),mode=='--full-regression')
            if mode in ('--rust','--focused-only'):
                admission=next(i for i,c in enumerate(commands) if any('tc142_native_fixture_modules_pass_protected_admission' in a for a in c))
                execution=next(i for i,c in enumerate(commands) if any('tc142_native_emitted_unions_locales_execute_in_fresh_protected_instances' in a for a in c))
                self.assertLess(admission,execution)
        with self.assertRaises(ValueError):selection('--all')
    def test_regression_continuation_is_exact_and_avoids_guest_bootstrap(self):
        rows=selection('--regression-fixes-only')
        self.assertEqual([test for _,_,test in rows if test],list(REGRESSION_CHECKS))
        self.assertEqual(len(REGRESSION_CHECKS),len(set(REGRESSION_CHECKS)))
        self.assertIn('--no-run',rows[0][1])
        for _,command,test in rows[1:]:
            self.assertIn('--exact',command);self.assertNotIn('--ignored',command)
            self.assertNotIn(SEED_CHECK,command);self.assertNotIn(FOCUSED[0],command)
        full=selection('--full-regression')
        self.assertEqual([test for _,_,test in full if test],list(REGRESSION_CHECKS)+['FULL'])
    def test_failed_focused_regression_stops_before_the_long_suite(self):
        for empty_filter in (False,True):
            with self.subTest(empty_filter=empty_filter),tempfile.TemporaryDirectory() as d:
                root=Path(d);self.policy_files(root);calls=[]
                def inert(command,**kwargs):
                    calls.append(command);log=Path(command[command.index('--log')+1])
                    if '--no-run' in command:
                        log.write_text('build complete\n');return subprocess.CompletedProcess(command,0)
                    self.assertIn(REGRESSION_CHECKS[0],command)
                    log.write_text('running 0 tests\ntest result: ok. 0 passed; 0 failed;\n' if empty_filter else 'global staging preflight failed\n')
                    return subprocess.CompletedProcess(command,0 if empty_filter else 101)
                self.assertNotEqual(run('--full-regression',root,inert,{}),0)
                self.assertEqual(len(calls),2)
                result=json.loads((root/'target/unions-locale-acceptance/result-full-regression.json').read_text())
                self.assertFalse(result['accepted']);self.assertEqual(len(result['checks']),2)
    def test_operator_values_are_never_replaced_or_clamped(self):
        for key in POLICIES:
            for value in ('','/operator/policy.conf'):
                self.assertEqual(selected_environment(ROOT,{key:value})[key],value)
    def test_guest_deadline_policy_and_operator_overrides_are_independent(self):
        policy={'version':1,'guest_phase_timeout_secs':1789}
        original={'KEEP':'value'}
        self.assertEqual(guest_environment(original,policy)['ANKA_DEBUG_TIMEOUT_SECS'],'1789')
        self.assertEqual(original,{'KEEP':'value'})
        for value in ('1','9000','0'):
            self.assertEqual(guest_environment({'ANKA_DEBUG_TIMEOUT_SECS':value},policy)['ANKA_DEBUG_TIMEOUT_SECS'],value)
    def test_invalid_deadline_configuration_is_rejected(self):
        for seconds in (0,-1,True,1.5,'1200',1<<64):
            with self.subTest(seconds=seconds),self.assertRaises(ValueError):
                guest_environment({}, {'version':1,'guest_phase_timeout_secs':seconds})
        for policy in ({},[],{'version':True,'guest_phase_timeout_secs':1200},
                       {'version':1,'guest_phase_timeout_secs':1200,'typo':1}):
            with self.assertRaises(ValueError):guest_environment({},policy)
        for value in ('','-1','1.5',' 1200','18446744073709551616'):
            with self.subTest(value=value),self.assertRaises(ValueError):
                guest_environment({'ANKA_DEBUG_TIMEOUT_SECS':value},{'version':1,'guest_phase_timeout_secs':1200})
    def test_guest_policy_reaches_only_guest_and_is_recorded(self):
        for override in (None,'47'):
            with self.subTest(override=override),tempfile.TemporaryDirectory() as d:
                root=Path(d);self.policy_files(root,1789);calls=[]
                def inert(command,**kwargs):
                    calls.append((command,dict(kwargs['env'])))
                    log=Path(command[command.index('--log')+1])
                    if '--no-run' in command:log.write_text('build complete\n')
                    else:
                        name=command[command.index('--lib')+1]
                        log.write_text('running 1 test\ntest '+name+' ... ok\n'
                                       'test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 2531 filtered out; finished in 0.01s\n')
                    return subprocess.CompletedProcess(command,0)
                environment={} if override is None else {'ANKA_DEBUG_TIMEOUT_SECS':override}
                self.assertEqual(run('--abi2-only',root,inert,environment),0)
                self.assertTrue(any('--ignored' in command for command,_ in calls))
                for command,env in calls:
                    expected=override if override is not None else '1789' if '--ignored' in command else None
                    self.assertEqual(env.get('ANKA_DEBUG_TIMEOUT_SECS'),expected)
                    self.assertFalse(any('tc142_stage3_' in arg or 'tc142_guest_compilers_' in arg for arg in command))
                report=json.loads((root/'target/unions-locale-acceptance/result-abi2-only.json').read_text())
                self.assertTrue(report['accepted'])
                self.assertEqual(report['guest_phase_timeout_secs'],int(override or '1789'))
                self.assertEqual(report['guest_phase_timeout_source'],'environment' if override else 'ANKA_TC142_ACCEPTANCE_CONFIG')
    def test_invalid_policy_stops_before_build(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);self.policy_files(root,0);calls=[]
            with self.assertRaises(ValueError):run('--abi2-only',root,lambda *a,**k:calls.append(a),{})
            self.assertEqual(calls,[])
    def test_failed_build_or_missing_named_pass_stops_before_guest(self):
        for failure in ('build','seed-bootstrap','empty-filter','absent-log'):
            with self.subTest(failure=failure),tempfile.TemporaryDirectory() as d:
                root=Path(d);self.policy_files(root)
                calls=[]
                def inert(command,**kwargs):
                    calls.append(command);log=Path(command[command.index('--log')+1])
                    if '--no-run' in command:
                        log.write_text('build failure\n' if failure=='build' else 'build complete\n')
                        return subprocess.CompletedProcess(command,101 if failure=='build' else 0)
                    if failure=='seed-bootstrap':
                        self.assertIn(SEED_CHECK,command)
                        log.write_text('CC_A bootstrap failed\n')
                        return subprocess.CompletedProcess(command,101)
                    if failure!='absent-log':log.write_text('running 0 tests\ntest result: ok. 0 passed; 0 failed;\n')
                    return subprocess.CompletedProcess(command,0)
                result=run('--guest-only',root,inert,{})
                self.assertNotEqual(result,0)
                self.assertFalse(any('--ignored' in c for c in calls))
                self.assertFalse(any(FOCUSED[0] in c for c in calls))
                report=json.loads((root/'target/unions-locale-acceptance/result-guest-only.json').read_text())
                self.assertFalse(report['accepted'])
    def test_unicode_identity_and_generated_recipe_are_current(self):
        profile,rust=render()
        self.assertEqual((ROOT/'userspace/lib/unicode/profile.json').read_text(),profile)
        self.assertEqual((ROOT/'src/anka64/os/locales/identity.rs').read_text(),rust)
        from test_anka110_strings_compiler import sections
        from test_anka110_static_storage import static_manifest
        for target in ('stage3','abi2'):
            total=0
            for source in (ROOT/'userspace/lib/unicode').glob('*.c'):
                path=ROOT/'src/anka64/userspace_rebuild/unions_locale_fixtures'/(target+'-lib-'+source.stem+'.aom')
                sec=sections(path.read_bytes());objects,_=static_manifest(sec[1])
                total+=sum(o['length'] for o in objects)
            self.assertEqual(total,TABLE_BYTES,target)
if __name__=='__main__':unittest.main(verbosity=2)
