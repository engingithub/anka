#!/usr/bin/env python3
"""Real compiled hosted boot/restart acceptance. Never compiles Rust or provisions Keycloak."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import time
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'keycloak'))
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'enrollment_provider'))
import common as ep
from client import Client
import hosted as w
import boot_worker as boot
import boot_operator as operator

def state(path):
    # Acceptance-only observation, not a runtime authority supplier.
    p=path.resolve(strict=True);ep.need(path==p)
    db=sqlite3.connect(p.as_uri()+'?mode=ro',uri=True)
    try:return ep.parse(db.execute('SELECT body FROM state WHERE id=1').fetchone()[0])
    finally:db.close()

def run(binary,directory,provider,report,revoke=False):
    binary=binary.resolve(strict=True);directory=directory.resolve(strict=True);provider=provider.resolve(strict=True)
    p=boot.validate(ep.parse(w.read_file(boot.root()/'boot.json',False)[0]));boot.login.trusted_path(boot.root()/'boot.json')
    ep.need(w.digest(w.read_file(binary,False,w.MAX_FILE)[0])==p['runtime'],'runtime_selection')
    report.mkdir(mode=0o700);w.sync_dir(report.parent)
    evidence=dict(schema=1,profile='hb117-hosted-acceptance-v1',status='failed',checks=[],rust_compiled_by_runner=False,keycloak_administration=False)
    files=[Path(p[n]['path'])/f for n in ('bootstrap','target') for f in ('artifact.record','artifact.bytes','module.aom')]
    before_files={str(f):hashlib.sha256(f.read_bytes()).hexdigest() for f in files};last=state(provider/'authority.db')
    def execute(name,success):
        nonlocal last
        prior=set(directory.glob('boot-*'));started=time.monotonic()
        cp=subprocess.run([str(binary),'boot','--directory',str(directory)],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=150,env={'PATH':'/usr/bin:/bin:/usr/sbin:/sbin'})
        raw=cp.stdout;w.write_new(report/(name+'.log'),raw)
        now=state(provider/'authority.db');new=set(directory.glob('boot-*'))-prior
        if success:
            ep.need(cp.returncode==0 and b'guest result Exited(42)' in raw and b'Hosted boot completed; selected guest exited with 42.' in raw,'actual_guest_completion')
            ep.need(now['attempts']==last['attempts']+1 and now['boot_lane']['serial']==last['boot_lane']['serial']+1 and now['record']==last['record'],'provider_consumption')
            ep.need(len(new)==1);attempt=new.pop();saved=ep.parse(w.read_file(attempt/'consumed.json')[0]);ep.need(saved['ticket']==now['boot_lane']['slot']['ticket'])
        else:
            ep.need(cp.returncode!=0 and b'Hosted boot completed' not in raw and now['attempts']==last['attempts'],'revoked_boot_denial')
        ep.need({str(f):hashlib.sha256(f.read_bytes()).hexdigest() for f in files}==before_files,'stored_images_changed')
        evidence['checks'].append(dict(name=name,status='passed',elapsed_seconds=round(time.monotonic()-started,3)));last=now
        print('PASS '+name,flush=True)
    try:
        execute('initial_real_guest',True);execute('fresh_host_process_real_guest',True)
        if revoke:
            cfg=ep.configuration(ep.parse(w.read_file(provider/'provider.json')[0]));ep.need(cfg['selection']==p['selection'])
            c=Client((p['address'],p['port']),p['hostname'],p['selection'],str(provider/'admin.pem'),str(provider/'admin.key'),str(provider/'ca.pem'))
            r=c.request('revoke',dict(expected_version=last['version']));ep.need(r.get('status')=='revoked');last=state(provider/'authority.db')
            execute('revoked_boot_denied_without_execution',False)
        evidence['status']='passed';print('PASS: HB117 real hosted boot acceptance',flush=True)
    finally:
        w.write_new(report/'result.json',w.canonical(evidence));w.sync_dir(report)
    return 0

def main():
    os.umask(0o077);p=operator.Parser(description=__doc__)
    for n in ('binary','directory','provider-directory','report-directory'):p.add_argument('--'+n,type=Path,required=True)
    p.add_argument('--exercise-revocation',action='store_true')
    try:
        a=p.parse_args();return run(a.binary,a.directory,a.provider_directory,a.report_directory.absolute(),a.exercise_revocation)
    except Exception:
        print('Hosted boot acceptance stopped. Preserve logs and authority state; do not automatically retry an uncertain attempt.',file=sys.stderr);return 1
if __name__=='__main__':raise SystemExit(main())
