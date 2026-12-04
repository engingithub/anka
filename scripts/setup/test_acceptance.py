#!/usr/bin/env python3
"""Acceptance supervision and real Python/TLS issuer composition; no Rust build."""
import contextlib
import copy
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
from types import SimpleNamespace
import unittest
from unittest.mock import patch
import acceptance as a
import test_enrollment as fixture
import hosted as w
import issuance as s


def result(status='prepared_not_enrolled',verified=False,reason='production_suppliers_unavailable'):
    return dict(schema=1,status=status,reason=reason,login_verified=verified,**{k:False for k in a.FLAGS})


class ProtocolChecks(unittest.TestCase):
    def test_success_requires_exact_exit_and_all_false_authority(self):
        raw=w.canonical(result());a.reply(3,raw,'prepared_not_enrolled',False)
        for code in (0,1,True):
            with self.assertRaises(a.Stopped):a.reply(code,raw,'prepared_not_enrolled',False)
        for key in a.FLAGS:
            v=result();v[key]=True
            with self.assertRaises(a.Stopped):a.reply(3,w.canonical(v),'prepared_not_enrolled',False)
    def test_reports_reject_unknown_fields_bool_schema_duplicates_and_tail(self):
        for raw in (w.canonical(dict(result(),schema=True)),w.canonical(dict(result(),extra=1)),
                    w.canonical(result())+b' tail',b'{"schema":1,"schema":1}'):
            with self.assertRaises(a.Stopped):a.reply(3,raw,'prepared_not_enrolled',False)
    def test_denial_is_not_a_crash_or_an_unrelated_failure(self):
        raw=w.canonical(result('refused',False,'issuance_closed_or_not_authorized'))
        a.reply(1,raw,'refused',False,'issuance_closed_or_not_authorized')
        with self.assertRaises(a.Stopped):a.reply(1,raw,'refused',False,'issuer_selection_or_binding_rejected')
        with self.assertRaises(a.Stopped):a.reply(-11,raw,'refused',False,'issuance_closed_or_not_authorized')
    def test_collect_limits_output_and_timeout_without_echoing_it(self):
        for script,seconds,reason in (("print('private-do-not-echo'*10000)",5,'child_output_limit'),
                                      ('import time;time.sleep(30)',.05,'child_timeout')):
            with self.assertRaises(a.Stopped) as error:a.collect([sys.executable,'-c',script],seconds=seconds,limit=64)
            self.assertEqual(error.exception.reason,reason);self.assertNotIn('private-do-not-echo',str(error.exception))
    def test_collect_exact_nonzero_exit_and_stderr_redaction(self):
        code,out=a.collect([sys.executable,'-c',"import sys;print('result');print('secret',file=sys.stderr);sys.exit(3)"])
        self.assertEqual((code,out),(3,b'result\n'))
    def test_supervisor_allows_cooperative_worker_cleanup(self):
        with tempfile.TemporaryDirectory() as tmp:
            marker=Path(tmp)/'closed'
            script="import signal,time,pathlib,sys\ndef close(*args):\n pathlib.Path(sys.argv[1]).write_text('closed');raise SystemExit(0)\nsignal.signal(signal.SIGTERM,close)\nprint('ready',flush=True)\ntime.sleep(30)"
            with self.assertRaises(a.Stopped):a.collect([sys.executable,'-c',script,str(marker)],seconds=.3)
            self.assertEqual(marker.read_text(),'closed')
    def test_cli_unknown_argument_is_redacted(self):
        p=subprocess.run([sys.executable,str(Path(a.__file__)),'--private-do-not-echo'],capture_output=True,timeout=10)
        self.assertEqual(p.returncode,1);self.assertNotIn(b'private-do-not-echo',p.stdout+p.stderr)


class ComposedChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):fixture.Checks.setUpClass()
    @classmethod
    def tearDownClass(cls):fixture.Checks.tearDownClass()
    def setUp(self):
        self.f=fixture.Checks();self.f.setUp();self.addCleanup(self.f.doCleanups)
        self.f.stop_server();self.f.policy(until=int(time.time())+3600);self.f.runtime.chmod(0o755)
        f=self.f
        class FixtureService:
            def start(self):f.start_server()
            def stop(self):f.stop_server()
        class Driver(a.Driver):
            def __init__(self,*args):super().__init__(*args);self.service=FixtureService()
            def invoke(self,mode):
                self.recheck();status,reason,_=w.execute(f.wire({'status':1,'enroll':3,'reconcile':4}[mode]));self.recheck()
                labels={0:'refused',3:'prepared_not_enrolled',5:'credential_candidate_not_enrolled',6:'issuer_outcome_retained'}
                reasons={0:'production_suppliers_unavailable',17:'issuer_selection_or_binding_rejected',18:'issuance_closed_or_not_authorized'}
                return (1 if status==0 else 3),w.canonical(result(labels.get(status,'unexpected'),status>=4,reasons.get(reason,'unexpected')))
        self.Driver=Driver
        self.args=SimpleNamespace(binary=self.f.runtime,directory=self.f.directory,issuer_directory=self.f.issuer_dir,
                                  openssl=self.f.tool,report_directory=self.f.root/'evidence',exercise_revocation=True)
    def driver(self):return self.Driver(self.args.binary,self.args.directory,self.args.issuer_directory,self.args.openssl)
    def run_gate(self,driver=None):
        with contextlib.redirect_stdout(io.StringIO()):code=a.run(self.args,driver or self.Driver)
        report=s.decode(w.read_file(self.args.report_directory/'result.json')[0]);return code,report
    def test_complete_sequence_real_python_crypto_tls_and_private_store(self):
        code,r=self.run_gate();self.assertEqual(code,0,(r,self.f.errors))
        self.assertEqual(tuple(r['checks']),a.CASES);self.assertEqual(self.f.request_count,4)
        self.assertTrue(all(r[k] is False for k in a.FLAGS));self.assertFalse(r['keycloak_administration'])
        self.assertFalse(r['production_registered']);self.assertFalse(r['independent_retention'])
        permission=s.decode(w.read_file(self.f.issuer_dir/'permission.json')[0]);self.assertFalse(permission['issue']);self.assertFalse(permission['read'])
        self.assertEqual(self.f.state()['phase'],'issued')
        raw=w.read_file(self.args.report_directory/'result.json')[0]
        for private in (b'existing-person',self.f.token.encode(),b'ephemeral-access',b'BEGIN CERTIFICATE',b'PRIVATE KEY'):
            self.assertNotIn(private,raw)
        self.assertEqual((self.args.report_directory/'result.json').stat().st_mode&0o777,0o600)
    def test_actual_issuer_subprocess_start_stop_and_restart(self):
        service=a.Service(self.f.issuer_dir,self.f.tool);before=self.f.state()
        try:
            service.start();first=service.child.pid;service.stop()
            service.start();self.assertNotEqual(service.child.pid,first)
            self.assertEqual(self.f.state(),before)
        finally:service.stop()
    def test_same_bytes_permission_replacement_is_detected(self):
        driver=self.driver();path=self.f.issuer_dir/'permission.json';copy=self.f.issuer_dir/'permission-new'
        w.write_new(copy,path.read_bytes());os.replace(copy,path)
        with self.assertRaises(a.Stopped):driver.recheck()
    def test_preflight_is_read_only_and_does_not_start_service(self):
        before={p.name:p.read_bytes() for p in self.f.issuer_dir.iterdir() if p.is_file()};state=self.f.state()
        driver=self.driver();driver.recheck()
        self.assertEqual(self.f.state(),state)
        self.assertEqual({p.name:p.read_bytes() for p in self.f.issuer_dir.iterdir() if p.is_file()},before)
        self.assertEqual(self.f.request_count,0)
    def test_no_attempt_reuse_or_output_overwrite(self):
        self.args.exercise_revocation=False;code,r=self.run_gate();self.assertEqual(code,1)
        old=(self.args.report_directory/'result.json').read_bytes()
        with self.assertRaises(FileExistsError):self.run_gate()
        self.assertEqual((self.args.report_directory/'result.json').read_bytes(),old)
    def test_mismatched_installed_selection_fails_before_start(self):
        p=self.f.selection_dir/'issuer.json';v=s.decode(p.read_bytes());v['epoch']=2;p.write_bytes(s.encode(v))
        code,r=self.run_gate();self.assertEqual(code,1);self.assertEqual(r['stage'],'preflight')
        self.assertEqual(r['checks'],[]);self.assertEqual(self.f.state()['phase'],'empty')
    def test_no_permission_or_short_expiry_fails_before_login(self):
        self.f.policy(read=False);code,r=self.run_gate();self.assertEqual(code,1)
        self.assertEqual(r['reason'],'permission_missing_or_too_short');self.assertEqual(self.f.request_count,0)
    def test_mutation_of_runtime_and_draft_are_detected(self):
        driver=self.driver();self.f.runtime.write_bytes(b'changed')
        with self.assertRaises(a.Stopped):driver.recheck()
    def test_public_success_without_retained_effect_cannot_pass(self):
        Parent=self.Driver
        class Forged(Parent):
            def invoke(self,mode):
                if mode=='enroll':return 3,w.canonical(result('credential_candidate_not_enrolled',True))
                return super().invoke(mode)
        code,r=self.run_gate(Forged);self.assertEqual(code,1)
        self.assertEqual(r['checks'],['offline_prepared']);self.assertEqual(self.f.state()['phase'],'empty')
    def test_failure_after_issuance_preserves_outcome_and_never_resumes(self):
        Parent=self.Driver
        class Interrupted(Parent):
            def candidate(self):super().candidate();raise KeyboardInterrupt
        code,r=self.run_gate(Interrupted);self.assertEqual(code,1);self.assertEqual(r['status'],'interrupted')
        slot=self.f.state()['slot'];self.assertTrue(slot['closed']);self.assertTrue(slot['certificate'])
        with self.assertRaises(Exception):self.driver()
        self.assertEqual(self.f.state()['slot'],slot)
    def test_private_exception_is_not_in_report(self):
        def fail(*args):raise RuntimeError('credential-do-not-echo')
        code,r=self.run_gate(fail);self.assertEqual(code,1)
        self.assertNotIn('credential-do-not-echo',json.dumps(r));self.assertEqual(r['reason'],'input_or_dependency_rejected')
    def test_reconciliation_does_not_allow_extra_work_or_retained_slot_changes(self):
        driver=self.driver();driver.service.start()
        try:
            driver.check_result('enroll','credential_candidate_not_enrolled',True);driver.candidate()
            altered=copy.deepcopy(driver.retained);altered['serial']+=1
            with self.assertRaises(a.Stopped):driver.audit(altered)
            with self.assertRaises(a.Stopped):driver.unchanged(2)
        finally:driver.service.stop()

if __name__=='__main__':
    os.umask(0o077);unittest.main(verbosity=2)
