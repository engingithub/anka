#!/usr/bin/env python3
"""SU112 existing-Keycloak acceptance, never installation or boot authority.

Exercises a dedicated, already provisioned one-slot localhost issuer. No Cargo,
Podman, Keycloak administration, trust installation or automatic mutation retry.
"""
import argparse
import os
from pathlib import Path
import selectors
import signal
import sqlite3
import subprocess
import sys
import time
from urllib.parse import quote
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'keycloak'))
import preflight as kc
import hosted as w
import login
import enrollment
import issuance as s
import credential
import issuer
from issue_store import Store

ROOT=Path(__file__).resolve().parents[2]
SOURCES=('scripts/setup/acceptance.py','scripts/setup/issuer.py','scripts/setup/issue_store.py',
         'scripts/setup/hosted.py','scripts/setup/login.py','scripts/setup/issuance.py',
         'scripts/setup/credential.py','scripts/setup/enrollment.py','scripts/keycloak/preflight.py')
READY=b'Reference issuer listening on selected localhost endpoint.\n'
CASES=('offline_prepared','fresh_login_certificate_candidate','original_owner_cannot_retry',
       'issuer_restart_preserves_outcome','fresh_reader_after_restart',
       'issuance_revocation_preserves_effect','fresh_reader_after_issuance_revocation',
       'read_revocation_denies_disclosure','installation_stays_unenrolled')
FLAGS=('enrolled','boot_authorized','attempt_consumed','live_admission')


class Stopped(Exception):
    def __init__(self,reason):self.reason=reason

def safe_reason(error):
    if isinstance(error,Stopped):return error.reason
    if isinstance(error,FileNotFoundError):return 'required_file_missing'
    if isinstance(error,PermissionError):return 'private_file_permissions'
    if isinstance(error,w.Refused):
        return {1:'unsafe_path',6:'inputs_changed',8:'runtime_draft_mismatch',9:'unsafe_file',
                11:'deployment_untrusted',17:'issuer_selection_rejected',18:'issuer_permission_rejected'}.get(error.reason,'input_rejected')
    return 'input_or_dependency_rejected'

def need(ok,reason='evidence_rejected'):
    if not ok:raise Stopped(reason)

def environment():
    value={'PATH':'/usr/bin:/bin:/usr/sbin:/sbin','OPENSSL_CONF':'/dev/null','PYTHONDONTWRITEBYTECODE':'1'}
    for key in ('HOME','DISPLAY','WAYLAND_DISPLAY','XDG_RUNTIME_DIR','DBUS_SESSION_BUS_ADDRESS'):
        if key in os.environ:value[key]=os.environ[key]
    return value

def kill_group(child):
    # Even an exited parent may have left descendants holding inherited pipes.
    # Let the Rust CLI's SIGTERM handler close its separately grouped worker.
    try:os.killpg(child.pid,signal.SIGTERM)
    except ProcessLookupError:pass
    try:child.wait(timeout=3)
    except subprocess.TimeoutExpired:pass
    try:os.killpg(child.pid,signal.SIGKILL)
    except ProcessLookupError:pass
    child.wait(timeout=5)

def collect(argv,seconds=360,limit=8192):
    child=subprocess.Popen(argv,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,
                           start_new_session=True,close_fds=True,env=environment())
    output=bytearray();deadline=time.monotonic()+seconds
    try:
        with selectors.DefaultSelector() as selector:
            selector.register(child.stdout,selectors.EVENT_READ)
            while selector.get_map():
                remaining=deadline-time.monotonic();need(remaining>0,'child_timeout')
                for key,_ in selector.select(min(.1,remaining)):
                    data=os.read(key.fileobj.fileno(),min(4096,limit+1-len(output)))
                    if not data:selector.unregister(key.fileobj);break
                    output.extend(data);need(len(output)<=limit,'child_output_limit')
            remaining=deadline-time.monotonic();need(remaining>0,'child_timeout')
            try:code=child.wait(timeout=remaining)
            except subprocess.TimeoutExpired:raise Stopped('child_timeout') from None
        return code,bytes(output)
    finally:
        kill_group(child);child.stdout.close()


def reply(code,raw,status,verified,reason=None):
    try:value=kc.strict_json(raw)
    except Exception:raise Stopped('command_reply') from None
    need(type(value) is dict and set(value)=={'schema','status','reason','login_verified',*FLAGS},'command_reply')
    need(type(value['schema']) is int and value['schema']==1 and value['status']==status and
         value['login_verified'] is verified and all(value[k] is False for k in FLAGS),'command_reply')
    expected=1 if status=='refused' else 3
    need(type(code) is int and code==expected,'command_exit')
    need(value['reason']==(reason if reason else 'production_suppliers_unavailable'),'command_reply')
    return value


def readonly_store(path):
    before=w.read_file(path,True,1024*1024)
    conn=sqlite3.connect('file:'+quote(str(path),safe='/')+'?mode=ro',uri=True,timeout=.1)
    try:
        need(conn.execute('PRAGMA quick_check').fetchall()==[('ok',)],'store_rejected')
        view=object.__new__(Store);view.path=path
        stat=path.lstat();view.inode=(stat.st_dev,stat.st_ino);view.db=conn
        value=view.load()
    finally:conn.close()
    need(w.read_file(path,True,1024*1024)==before,'store_changed')
    return value


class Service:
    def __init__(self,directory,tool):self.directory=directory;self.tool=tool;self.child=None
    def start(self):
        need(self.child is None,'service_owned')
        self.child=subprocess.Popen([sys.executable,'-B',str(ROOT/'scripts/setup/issuer.py'),'serve',
                                      '--directory',str(self.directory),'--openssl',str(self.tool)],
                                     stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,
                                     start_new_session=True,close_fds=True,env=environment())
        data=bytearray();deadline=time.monotonic()+15
        try:
            with selectors.DefaultSelector() as selector:
                selector.register(self.child.stdout,selectors.EVENT_READ)
                while b'\n' not in data:
                    need(time.monotonic()<deadline,'service_timeout')
                    for key,_ in selector.select(.1):
                        part=os.read(key.fileobj.fileno(),256-len(data))
                        need(part and len(data)+len(part)<256,'service_start')
                        data.extend(part)
                need(bytes(data)==READY and self.child.poll() is None,'service_start')
        except BaseException:self.stop();raise
    def stop(self):
        if self.child is not None:
            child=self.child;self.child=None
            try:kill_group(child)
            finally:child.stdout.close()


class Driver:
    def __init__(self,binary,directory,issuer_directory,tool):
        self.binary,self.directory,self.issuer_directory,self.tool=map(lambda p:Path(p).resolve(strict=True),
                                                                     (binary,directory,issuer_directory,tool))
        self.assets={p:w.read_file(p,False,w.MAX_FILE) for p in [self.binary,self.tool,*[ROOT/n for n in SOURCES]]}
        need(os.access(self.binary,os.X_OK) and os.access(self.tool,os.X_OK),'dependencies')
        self.runtime=w.digest(self.assets[self.binary][0])
        self.identity=login.Deployment();self.selected=enrollment.Selection(self.identity)
        self.authority=issuer.Authority(self.issuer_directory,self.tool)
        need(self.authority.selection==self.selected.digest,'selection_mismatch')
        self.value=w.inspect(self.directory,self.runtime,self.tool)
        need(not (self.directory/enrollment.INTENT).exists() and not (self.directory/enrollment.CANDIDATE).exists(),
             'existing_issuance_preserve_and_reconcile')
        self.initial={name:w.read_file(self.directory/name) for name in (*w.FILES,'installation.json')}
        self.permission,self.permission_mark=self.authority.policy()
        now=int(time.time())
        need(self.permission['issue'] and self.permission['read'] and now+1800<self.permission['until'],
             'permission_missing_or_too_short')
        need(self.permission['installation']==self.value['installation_id'] and self.permission['key']==self.value['public_key_sha256'] and
             self.permission['csr']==w.digest(self.initial['machine.csr'][0]) and
             self.permission['draft']==w.digest(self.initial['installation.json'][0]),'permission_scope')
        current=self.state();need(current['phase']=='empty' and current['slot'] is None and current['work']>=64,'issuer_not_fresh')
        self.current=current;self.expected_permission=self.permission.copy();self.retained=None
        self.service=Service(self.issuer_directory,self.tool);self.started=time.monotonic()
    def state(self):return readonly_store(self.issuer_directory/'issuer.sqlite')
    def recheck(self):
        need(time.monotonic()<self.started+1500,'session_timeout')
        for p,saved in self.assets.items():need(w.read_file(p,False,w.MAX_FILE)==saved,'inputs_changed')
        self.identity.recheck();self.selected.recheck();self.authority.recheck()
        for name,saved in self.initial.items():need(w.read_file(self.directory/name)==saved,'installation_changed')
        p,mark=self.authority.policy();need(p==self.expected_permission and mark==self.permission_mark,'permission_changed')
    def invoke(self,mode):
        self.recheck()
        argv=[str(self.binary),'setup',mode,'--directory',str(self.directory),'--json',
              '--python',str(Path(sys.executable).resolve()),'--openssl',str(self.tool)]
        code,raw=collect(argv,seconds=min(360,max(.001,self.started+1500-time.monotonic())))
        self.recheck();return code,raw
    def check_result(self,mode,status,verified,reason=None):return reply(*self.invoke(mode),status,verified,reason)
    def snapshot(self):return {p.name:w.read_file(p) for p in self.directory.iterdir()}
    def audit(self,slot=None,work_delta=None):
        self.recheck();current=self.state()
        need(current['selection']==self.selected.digest and current['work']<=self.current['work'],'store_rejected')
        if work_delta is not None:need(self.current['work']-current['work']==work_delta,'unexpected_service_work')
        if slot is not None:need(current['phase']=='issued' and current['slot']==slot,'retained_outcome_changed')
        self.current=current;return current
    def candidate(self):
        current=self.audit(work_delta=6);slot=current['slot']
        need(current['phase']=='issued' and slot is not None and slot['closed'] is True,'candidate_missing')
        intent=s.decode(w.read_file(self.directory/enrollment.INTENT)[0])
        candidate=s.decode(w.read_file(self.directory/enrollment.CANDIDATE)[0])
        enrollment.inspect_extra(self.directory,self.value)
        need(intent['plan']==slot['plan'] and intent['binding']==slot['binding'] and
             candidate['certificate']==slot['certificate'] and candidate['intent']==w.digest(s.encode(intent)), 'candidate_mismatch')
        expected=dict(serial=slot['serial'],start=slot['start'],end=slot['end'],until=slot['until'],
                      plan=w.digest(s.encode(slot['plan'])),binding=w.digest(s.encode(slot['binding'])))
        need(candidate['outcome']==expected and candidate['enrolled'] is False,'candidate_mismatch')
        credential.check(self.tool,slot['certificate'].encode('ascii'),self.selected.saved['credential-ca.pem'][0],
                         self.value['public_key_sha256'],slot['serial'],slot['start'],slot['end'],int(time.time()))
        need(slot['plan']['person']==self.permission['person'],'person_mismatch')
        self.retained=slot;self.after=self.snapshot()
    def unchanged(self,delta=0):
        need(self.snapshot()==self.after,'installation_changed');self.audit(self.retained,delta)
    def revoke(self,read=False):
        self.recheck();issuer.revoke(self.issuer_directory,self.tool,read)
        self.expected_permission=dict(self.expected_permission,version=self.expected_permission['version']+1,issue=False)
        if read:self.expected_permission['read']=False
        p,mark=self.authority.policy();need(p==self.expected_permission,'permission_changed');self.permission_mark=mark
        self.recheck()


def sequence(driver,record,stage):
    def begin(name):stage(name);driver.recheck()
    begin(CASES[0]);driver.check_result('status','prepared_not_enrolled',False);record(CASES[0])
    driver.service.start()
    begin(CASES[1]);driver.check_result('enroll','credential_candidate_not_enrolled',True);driver.candidate();record(CASES[1])
    begin(CASES[2]);driver.check_result('enroll','refused',False,'issuance_closed_or_not_authorized');driver.unchanged();record(CASES[2])
    begin(CASES[3]);driver.service.stop();driver.service.start();driver.unchanged();record(CASES[3])
    begin(CASES[4]);driver.check_result('reconcile','issuer_outcome_retained',True);driver.unchanged(2);record(CASES[4])
    begin(CASES[5]);driver.revoke();driver.unchanged();record(CASES[5])
    begin(CASES[6]);driver.check_result('reconcile','issuer_outcome_retained',True);driver.unchanged(2);record(CASES[6])
    begin(CASES[7]);driver.revoke(True)
    driver.check_result('reconcile','refused',False,'issuer_selection_or_binding_rejected');driver.unchanged(2);record(CASES[7])
    begin(CASES[8]);driver.check_result('status','prepared_not_enrolled',False);driver.unchanged();record(CASES[8])


def run(args,driver_class=Driver):
    # Exclusive report directory is the one-run fence. Never resume a mutation
    # from a saved public report, even when an earlier run was interrupted.
    output=Path(args.report_directory).absolute();w.directory_parents(output);output.mkdir(mode=0o700);w.private_dir(output)
    w.sync_dir(output.parent)
    report=dict(schema=1,run_id=os.urandom(32).hex(),profile='su112-existing-keycloak-acceptance-v1',status='incomplete',stage='preflight',
                checks=[],reason='not_completed',keycloak_administration=False,production_registered=False,
                independent_retention=False,**{k:False for k in FLAGS})
    w.write_new(output/'attempt.json',w.canonical(report));w.sync_dir(output)
    driver=None
    try:
        need(args.exercise_revocation,'revocation_opt_in_required')
        driver=driver_class(args.binary,args.directory,args.issuer_directory,args.openssl)
        report['binary_sha256']=driver.runtime;report['selection_sha256']=driver.selected.digest
        def stage(name):
            report['stage']=name
            print('CHECK '+name+(' — complete the fresh browser sign-in.' if name in (CASES[1],CASES[4],CASES[6],CASES[7]) else ''),flush=True)
        def record(name):report['checks'].append(name);print('PASS '+name,flush=True)
        sequence(driver,record,stage)
        need(tuple(report['checks'])==CASES,'incomplete_cases')
        report.update(status='passed',stage='complete',reason='none')
    except KeyboardInterrupt:report.update(status='interrupted',reason='cancelled')
    except Exception as error:
        report.update(status='failed',reason=safe_reason(error))
    finally:
        if driver is not None:
            try:driver.service.stop()
            except Exception:report.update(status='failed',reason='cleanup_failed')
        w.write_new(output/'result.json',w.canonical(report));w.sync_dir(output)
    print(('PASS' if report['status']=='passed' else 'FAIL')+': SU112 existing-Keycloak acceptance')
    print('Evidence: '+str(output/'result.json'))
    print('No installation was enrolled and no boot authority was created. Issuer state and local permission were preserved at their last completed step.')
    return 0 if report['status']=='passed' else 1


class Parser(argparse.ArgumentParser):
    def error(self,message):raise Stopped('arguments_rejected')

def main():
    p=Parser(description=__doc__);p.add_argument('action',choices=('check','run'))
    p.add_argument('--binary',required=True);p.add_argument('--directory',required=True)
    p.add_argument('--issuer-directory',required=True);p.add_argument('--openssl',default='/usr/bin/openssl')
    p.add_argument('--report-directory');p.add_argument('--exercise-revocation',action='store_true')
    os.umask(0o077)
    def interrupted(signum,frame):raise KeyboardInterrupt
    previous=signal.signal(signal.SIGTERM,interrupted)
    try:
        args=p.parse_args()
        if args.action=='check':
            need(args.report_directory is None and not args.exercise_revocation,'arguments_rejected')
            driver=Driver(args.binary,args.directory,args.issuer_directory,args.openssl);driver.recheck()
            print('Inputs checked locally. No issuer started, login performed, permission changed or credential issued.');return 0
        need(args.report_directory is not None and args.exercise_revocation,'arguments_rejected')
        return run(args)
    except (Exception,KeyboardInterrupt) as error:
        print('Acceptance stopped: '+('cancelled' if isinstance(error,KeyboardInterrupt) else safe_reason(error))+'. Preserve existing state.',file=sys.stderr);return 1
    finally:signal.signal(signal.SIGTERM,previous)

if __name__=='__main__':raise SystemExit(main())
