#!/usr/bin/env python3
"""Laptop-only actual Rust/embedded-worker/private-file/TLS acceptance."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shlex
import signal
import subprocess
import sys
import time


def main():
    p=argparse.ArgumentParser();p.add_argument('--binary',required=True);args=p.parse_args()
    binary=Path(args.binary).resolve(strict=True)
    spec=importlib.util.spec_from_file_location('ie110_command_fixtures',Path(__file__).with_name('test_enrollment.py'))
    fixtures=importlib.util.module_from_spec(spec);spec.loader.exec_module(fixtures)
    def setup(cls):
        f=cls();f.setUp()
        f.f.runtime=binary
        f.f.m['files'][0].update(path=str(binary),sha256=hashlib.sha256(binary.read_bytes()).hexdigest(),uid=binary.stat().st_uid)
        f.f.save();f.m['readiness_sha256']=f.f.pin.hex();f.m['candidate']['bundle']=f.f.pin.hex();f.save()
        opts=['--candidate',str(f.path),'--candidate-sha256',f.pin.hex(),'--python',str(Path(sys.executable).resolve())]
        return f,opts
    def run(opts):
        r=subprocess.run([str(binary),'installation-enrollment',*opts],stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=330)
        assert r.stderr==b'' and len(r.stdout)<=4096,'unexpected output'
        return r
    def denied(r):
        d=json.loads(r.stdout);assert r.returncode==1 and d['status']=='not_enrolled',d
        for key in ('published','boot_authorized','attempt_consumed','live_admission'):assert d[key] is False,d
        assert len(d['missing_suppliers'])==3
        return d
    f,opts=setup(fixtures.Checks)
    try:
        before=f.path.read_bytes();r=run(opts);d=denied(r)
        assert d['candidate_observed'] and not d['identity_observed'] and d['reason']=='identity_supplier_unavailable',d
        assert d['remaining_work']==23 and f.path.read_bytes()==before,d
        assert str(f.path).encode() not in r.stdout
        print('PASS: ie110_real_rust_private_files_and_missing_identity_gap')
        wrong=list(opts);wrong[3]='aa'*32;d=denied(run(wrong));assert not d['candidate_observed']
        print('PASS: ie110_wrong_candidate_pin_denies')
        bad=run(['--approval','private-do-not-echo']);assert bad.returncode==2 and b'private-do-not-echo' not in bad.stdout
        print('PASS: ie110_public_verdict_arguments_rejected_and_redacted')
        help_result=run(['--help']);assert help_result.returncode==0 and b'--candidate-sha256' in help_result.stdout
        print('PASS: ie110_help_entrypoint')
        pidfile=f.root/'worker.pid';helper=f.root/'blocked-python'
        helper.write_text('#!/bin/sh\nprintf "%s\\n" "$$" > '+shlex.quote(str(pidfile))+'\nsleep 30\n');helper.chmod(0o700)
        stalled=list(opts);stalled[-1]=str(helper)
        child=subprocess.Popen([str(binary),'installation-enrollment',*stalled],stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
        try:
            end=time.monotonic()+5
            while not pidfile.exists() and child.poll() is None and time.monotonic()<end:time.sleep(.01)
            assert pidfile.exists(),'worker did not start'
            pid=int(pidfile.read_text());child.send_signal(signal.SIGTERM);out,err=child.communicate(timeout=5)
            assert child.returncode==1 and not err and json.loads(out)['status']=='not_enrolled'
            try:os.kill(pid,0)
            except ProcessLookupError:pass
            else:raise AssertionError('worker not reaped')
            print('PASS: ie110_cancellation_reaps_private_worker')
        finally:
            if child.poll() is None:child.kill();child.wait()
    finally:f.doCleanups()
    fixtures.IdentityChecks.setUpClass()
    try:
        f,opts=setup(fixtures.IdentityChecks)
        try:
            d=denied(run(opts))
            assert d['candidate_observed'] and d['identity_observed'] and d['reason']=='production_suppliers_unavailable',d
            assert len(f.f.fixture.server.requests)==1
            print('PASS: ie110_real_rust_worker_mtls_identity_still_has_no_enrollment_authority')
        finally:f.doCleanups()
    finally:fixtures.IdentityChecks.tearDownClass()

if __name__=='__main__':main()
