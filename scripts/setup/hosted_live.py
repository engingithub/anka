#!/usr/bin/env python3
"""Run existing enrollment through public hosted boot. Never builds Rust or administers Keycloak."""
import argparse
import json
import os
from pathlib import Path
import socket
import ssl
import subprocess
import sys
import time
import hosted_connection as connection
import operator_selection as selections
import permit_operator
import boot_operator
import boot_worker
import boot_acceptance
import enrollment
import local_permit

w,s,ep,login = connection.w,connection.s,connection.ep,connection.login
require,Stopped = connection.require,connection.Stopped
ROOT = Path(__file__).resolve().parents[2]


def command(argv, report, name, expected=0, timeout=180):
    """One invocation; retain started marker before any possible external effect."""
    w.write_new(report/(name+'.started'),s.encode(dict(schema=1,action=name)))
    w.sync_dir(report)
    try:
        result = subprocess.run([str(x) for x in argv], cwd=str(ROOT),
                                stdout=subprocess.PIPE, stderr=None, timeout=timeout)
    except (subprocess.TimeoutExpired,KeyboardInterrupt):
        raise Stopped(name+' interrupted or timed out. Preserve logs and retained effects; do not replay this run.') from None
    w.write_new(report/(name+'.stdout'),result.stdout)
    w.write_new(report/(name+'.result'),s.encode(dict(returncode=result.returncode)))
    w.sync_dir(report)
    require(result.returncode==expected,name+' failed (exit '+str(result.returncode)+'). Preserve this run; no automatic retry.')
    return result.stdout


def ready(manifest,data,files,expected_boot=None,network=True):
    paths=manifest['paths'];connection.selected(files)
    connection.unused(paths,data)
    w.inspect(Path(paths['installation']),w.digest(data['binary']),Path('/usr/bin/openssl'))
    require(os.access(paths['binary'],os.X_OK),'Pinned binary is not executable.')
    permit=enrollment.issuer_directory()/'handoff/enrollment-permit'
    require(not permit.exists() and not permit.is_symlink(),
            'An enrollment permit is already installed. Preserve it; this fresh run will not replace or re-sign it.')
    current=selections.installed(boot_worker.root())
    require((current is None and expected_boot is None) or (current is not None and current==expected_boot),
            'Boot selection already installed or changed. Review it before running. Installed SHA-256: '+str(current))
    if network:
        # TLS probes do not dispatch authority mutations. They spend bounded service
        # ingress work. Check both actual services before any personal login.
        provider=Path(paths['provider'])
        context=ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
        context.minimum_version=ssl.TLSVersion.TLSv1_2
        context.load_verify_locations(str(provider/'ca.pem'))
        context.load_cert_chain(str(provider/'reader.pem'),str(provider/'reader.key'),password='')
        cfg=ep.configuration(s.decode(data['provider/provider.json']))
        probe(context,'127.0.0.1',manifest['port'],'localhost',cfg['selection']['endpoint'])
        issuer=s.decode(data['issuer/issuer.json'])
        context=s.profile(issuer,data['issuer/tls-ca.pem'])
        probe(context,issuer['host'],issuer['port'],'localhost',issuer['server_sha256'])


def probe(context,address,port,hostname,pin):
    with socket.create_connection((address,port),timeout=5) as raw:
        raw.settimeout(5)
        with context.wrap_socket(raw,server_hostname=hostname) as sock:
            require(w.digest(sock.getpeercert(binary_form=True))==pin,'Service endpoint pin differs.')


def enrolled(raw, installation, provider):
    require(len(raw)<=65536,'Unexpected enrollment output size.')
    # Public CLI pretty/unsorted JSON is permitted, duplicates are not.
    def pairs(items):
        value={}
        for key,item in items:
            require(key not in value,'Duplicate enrollment result field.')
            value[key]=item
        return value
    result=w.strict(w.canonical(json.loads(raw,object_pairs_hook=pairs)))
    require(type(result.get('schema')) is int and result['schema']==1 and result.get('status')=='enrolled' and
            result.get('reason')=='enrollment_committed' and result.get('login_verified') is True and
            result.get('enrolled') is True and all(result.get(k) is False for k in
                    ('boot_authorized','attempt_consumed','live_admission')),
            'Public enrollment did not report committed enrollment. No boot will follow.')
    receipt=s.decode(w.read_file(installation/'enrollment.receipt')[0])
    state=connection.database(provider/'authority.db','body')
    require(state['record']==receipt['record'] and state['slot'] is not None and
            state['slot']['status']=='committed' and state['version']==1 and state['attempts']==0 and
            state.get('boot_lane') is None,'Enrollment/provider outcome differs; preserve and reconcile.')
    return state


def run(directory,report,expected_boot=None,revoke=False):
    require(not report.exists() and not report.is_symlink(),'Report directory exists; a prior live run cannot be replayed.')
    manifest,data,files=connection.load(directory)
    ready(manifest,data,files,expected_boot)
    paths=manifest['paths'];installation=Path(paths['installation']);provider=Path(paths['provider'])
    w.directory_parents(report);report.mkdir(mode=0o700);w.sync_dir(report.parent)
    w.write_new(report/'run.started',s.encode(dict(schema=1,profile='anka-live-enrollment-boot-v1',
                connection=manifest['selection'],runtime=w.digest(data['binary']),exercise_revocation=revoke)))
    w.sync_dir(report)
    evidence=dict(schema=1,status='failed',enrolled=False,hosted_boot=False,
                  rust_compiled=False,keycloak_administration=False,exercise_revocation=revoke)
    try:
        # Offline CC2 is explicit preparation, performed before consuming live enrollment.
        print('Building selected guest images with the existing executable (offline CC2).',flush=True)
        command([paths['binary'],'boot-image','--directory',report/'images'],report,'images',timeout=600)
        connection.load(directory);ready(manifest,data,files,expected_boot,network=False)
        print('Signing and installing the exact local enrollment permit. Host sudo may prompt.',flush=True)
        permit_operator.stage(report/'permit',installation,Path(paths['subject']),provider/'admin.pem',
                              provider/'admin.key',Path('/usr/bin/openssl'),3600,0)
        command(['sudo','/usr/bin/python3',ROOT/'scripts/setup/permit_operator.py','install',
                 '--source',report/'permit','--installation',installation],report,'permit-install')
        print('Starting the one live public setup handoff. Complete the browser sign-in.',flush=True)
        raw=command([paths['binary'],'setup','handoff','--directory',installation,'--json'],
                    report,'enrollment',timeout=360)
        state=enrolled(raw,installation,provider);evidence['enrolled']=True
        connection.load(directory);connection.selected(files)
        print('Selecting the enrolled machine and precompiled boot images.',flush=True)
        boot_operator.stage(report/'boot-selection',installation,report/'images',provider,manifest['port'])
        args=['sudo','/usr/bin/python3',ROOT/'scripts/setup/boot_operator.py','install','--source',report/'boot-selection']
        if expected_boot is not None:args+=['--expected-installed-sha256',expected_boot]
        command(args,report,'boot-install')
        # Record the mutation boundary. Never automatically resend an uncertain grant.
        w.write_new(report/'boot-grant.started',s.encode(dict(expected_version=state['version'])))
        w.sync_dir(report)
        boot_operator.authorize(provider,state['version'],3600)
        w.write_new(report/'boot-grant.completed',b'Granted; see provider retained state.\n');w.sync_dir(report)
        print('Running public hosted boot and a fresh-process restart.',flush=True)
        boot_acceptance.run(Path(paths['binary']),installation,provider,report/'boot-acceptance',revoke)
        evidence.update(status='passed',hosted_boot=True)
        print('PASS: real enrollment, hosted guest exit 42 and fresh-process restart'+
              ('; revoked-run denial verified.' if revoke else '. Revocation was not exercised.'),flush=True)
    finally:
        w.write_new(report/'result.json',s.encode(evidence));w.sync_dir(report)


def serve(directory,role):
    manifest,data,_=connection.load(directory);paths=manifest['paths']
    require(os.geteuid()!=0,'Run reference services as the installation owner, not sudo.')
    if role=='issuer':
        argv=[sys.executable,str(ROOT/'scripts/setup/issuer.py'),'serve','--directory',paths['issuer']]
    else:
        provider=Path(paths['provider'])
        argv=[sys.executable,str(ROOT/'scripts/enrollment_provider/server.py'),'serve',
              '--config',str(provider/'provider.json'),'--config-sha256',w.digest(data['provider/provider.json']),
              '--database',str(provider/'authority.db'),'--cert',str(provider/'server.pem'),
              '--key',str(provider/'server.key'),'--ca',str(directory/'provider-clients.pem'),
              '--listen','127.0.0.1','--port',str(manifest['port'])]
    # Exec forwards signals directly. No background orphan, hidden service restart or init.
    os.execv(sys.executable,argv)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('action',choices=('preflight','serve-provider','serve-issuer','run'))
    p.add_argument('--connection',type=Path,default=ROOT/'target/hosted-connection-02')
    p.add_argument('--report-directory',type=Path,default=ROOT/'target/hosted-live-02')
    p.add_argument('--expected-boot-sha256')
    p.add_argument('--exercise-revocation',action='store_true')
    args=p.parse_args();os.umask(0o077)
    try:
        directory=args.connection.absolute()
        if args.action.startswith('serve-'):serve(directory,args.action[6:])
        elif args.action=='run':
            require(os.geteuid()!=0,'Run as the installation owner; only selection installers use sudo.')
            run(directory,args.report_directory.absolute(),args.expected_boot_sha256,args.exercise_revocation)
        else:
            manifest,data,files=connection.load(directory)
            ready(manifest,data,files,args.expected_boot_sha256)
            print('Ready for a fresh live enrollment and hosted boot run. No identity created or authority granted.')
        return 0
    except Stopped as error:
        print('Live workflow stopped: '+str(error),file=sys.stderr)
    except (Exception,KeyboardInterrupt):
        print('Live workflow refused: prerequisite, live operation or dependency failed. Preserve all state and logs; no automatic retry.',file=sys.stderr)
    return 1


if __name__=='__main__':raise SystemExit(main())
