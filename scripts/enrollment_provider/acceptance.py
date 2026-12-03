#!/usr/bin/env python3
"""Existing Keycloak identity + compiled Rust + disposable EP110 acceptance.

No Keycloak provisioning, admin calls, production registration or independence claim.
"""
import argparse
import copy
import hashlib
import json
import os
from pathlib import Path
import secrets
import select
import signal
import ssl
import subprocess
import sys
import time
from common import *
from client import Client
from store import Store
import acceptance_support as a

sys.path.insert(0,str(a.ROOT/'scripts/keycloak'))
import preflight as kc


def openssl(argv):
    return subprocess.run(['openssl',*argv],check=True,stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,timeout=20).stdout


def provider_certificates(root):
    # Test-provider PKI only: never creates Keycloak keys, users, clients or realms.
    a.put(root/'ca.cnf',b'[req]\ndistinguished_name=dn\nx509_extensions=ca\n[dn]\nCN=EP110 provider CA\n[ca]\nbasicConstraints=critical,CA:TRUE\nkeyUsage=critical,keyCertSign,cRLSign\nsubjectKeyIdentifier=hash\n')
    openssl(['req','-config',str(root/'ca.cnf'),'-x509','-newkey','rsa:2048','-nodes','-sha256','-days','7',
             '-subj','/CN=EP110 disposable provider CA','-keyout',str(root/'ca.key'),'-out',str(root/'ca.pem')])
    for i,name in enumerate(('server','admin','verifier','reader')):
        openssl(['req','-new','-newkey','rsa:2048','-nodes','-sha256','-subj','/CN='+name,'-keyout',str(root/(name+'.key')),'-out',str(root/(name+'.csr'))])
        ext=b'basicConstraints=critical,CA:FALSE\nkeyUsage=critical,digitalSignature,keyEncipherment\nsubjectKeyIdentifier=hash\nauthorityKeyIdentifier=keyid:always,issuer\n'
        ext+=b'extendedKeyUsage=serverAuth\nsubjectAltName=DNS:localhost,IP:127.0.0.1\n' if name=='server' else b'extendedKeyUsage=clientAuth\n'
        a.put(root/(name+'.ext'),ext)
        openssl(['x509','-req','-in',str(root/(name+'.csr')),'-CA',str(root/'ca.pem'),'-CAkey',str(root/'ca.key'),'-set_serial',str(400+i),
                 '-days','7','-sha256','-extfile',str(root/(name+'.ext')),'-out',str(root/(name+'.pem'))])
    for path in root.iterdir():path.chmod(0o600)


def identities(path,pin):
    raw=private(str(path));need(hashlib.sha256(raw).hexdigest()==digest(pin),'identity_bundle_pin')
    bundle=kc.strict_json(raw)
    exact(bundle,{'schema','profile','kind','subject','identities','holder_ca_file','holder_ca_sha256'})
    need(type(bundle['schema']) is int and bundle['schema']==1 and bundle['profile']=='ep110-preprovisioned-identity-v1' and bundle['kind']=='person','identity_profile')
    subject=kc.text(bundle['subject'],256)
    holder_ca=private(bundle['holder_ca_file']);need(hashlib.sha256(holder_ca).hexdigest()==digest(bundle['holder_ca_sha256']),'holder_ca_pin')
    exact(bundle['identities'],{'initial','replacement','recovery'})
    loaded={};inputs=kc.Inputs()
    for role,entry in bundle['identities'].items():
        exact(entry,{'config','sha256'})
        need(hashlib.sha256(private(entry['config'])).hexdigest()==digest(entry['sha256']),'identity_config_pin')
        cfg=kc.load_config(entry['config'],inputs)
        files={k:inputs.read(v,private=k in ('token_file','holder_key_file','introspection_secret_file')) for k,v in cfg.items() if k.endswith('_file')}
        loaded[role]=(cfg,files)
    first=loaded['initial'][0]
    for cfg,_ in loaded.values():
        need(all(cfg[k]==first[k] for k in ('issuer','audience','issuing_client','introspection_client')),'identity_scope')
    need(len({files['holder_cert_file'] for _,files in loaded.values()})==3,'distinct_holders_required')
    need(len({files['ca_file'] for _,files in loaded.values()})==1,'stable_identity_trust_required')
    inputs.recheck()
    return subject,loaded,holder_ca


def atomic(path,value):
    temp=path.with_name(path.name+'.'+secrets.token_hex(8));a.put(temp,value);os.replace(temp,path)
    fd=os.open(path.parent,os.O_RDONLY)
    try:os.fsync(fd)
    finally:os.close(fd)


class Fixture:
    def __init__(self,identity,pin,run,binary):
        self.subject,self.identities,self.holder_ca=identities(identity,pin);self.run=run;self.binary=binary
        self.provider=None;self.address=None;self.cfg=None;self.stage='prepare'
        self.version=0;self.serial=0;self.record=None;self.number=0
        self.installation=secrets.token_hex(32);self.bootstrap=secrets.token_hex(32);self.scope=secrets.token_hex(32)
        self.report=dict(schema=1,status='running',cases=[],real_keycloak=True,compiled_rust=True,
            keycloak_administration=False,realm_created=False,credential_inputs_modified=False,
            independent_retention=False,production_registered=False,boot_authorized=False,live_admission=False)
    def save_report(self):atomic(self.run/'evidence.json',self.report)
    def check(self,name,condition):
        self.stage=name
        if not condition:
            self.report['cases'].append({'case':name,'status':'failed'});self.save_report()
            raise Refused('acceptance_case_failed')
        self.report['cases'].append({'case':name,'status':'passed'});self.save_report();print('PASS: '+name,flush=True)
    def setup(self):
        self.stage='copy_selected_identity'
        self.tls=self.run/'provider-tls';self.tls.mkdir(mode=0o700);provider_certificates(self.tls)
        self.selected={}
        for role,(cfg,files) in self.identities.items():
            d=self.run/('identity-'+role);d.mkdir(mode=0o700)
            c=copy.deepcopy(cfg)
            for key,data in files.items():
                path=d/key;a.put(path,data);c[key]=str(path)
            self.selected[role]=c
        # The provider accepts the supplied holder chains; no certificate is
        # issued by or installed into Keycloak during this acceptance run.
        chains=(self.tls/'ca.pem').read_bytes()+self.holder_ca
        a.put(self.tls/'client-ca.pem',chains)
        initial=self.selected['initial'];self.issuer=initial['issuer']
        import importlib.util
        spec=importlib.util.spec_from_file_location('ep_ie',a.ROOT/'scripts/boot/enrollment.py');ie=importlib.util.module_from_spec(spec);spec.loader.exec_module(ie)
        self.person=ie.identity_handle(self.issuer,self.subject);self.issuer_handle=ie.identity_handle(self.issuer)
        self.cfg=configuration(dict(schema=1,selection=dict(installation=self.installation,bootstrap=self.bootstrap,issuer=self.issuer_handle,
            provider=secrets.token_hex(32),endpoint=a.pin(self.tls,'server'),epoch=1,client_domain=secrets.token_hex(32),provider_domain=secrets.token_hex(32)),
            roots={self.bootstrap:a.pin(self.tls,'admin')},people={self.person:dict(issuer=self.issuer_handle,kind='person')},
            verifier=a.pin(self.tls,'verifier'),reader=a.pin(self.tls,'reader'),max_calls=1000))
        self.cfg_path=self.run/'provider.json';a.put(self.cfg_path,self.cfg)
        self.dbdir=self.run/'provider-state';self.dbdir.mkdir(mode=0o700);self.db=self.dbdir/'authority.db'
        Store(self.db,self.cfg,True).close()
        self.policy=self.run/'local-policy.json';a.put(self.policy,dict(schema=1,installation=self.installation,scope=self.scope,revision=1,live_admission=False,boot_authorized=False))
        self.start()
    def start(self,drop=None):
        self.stop()
        self.provider=subprocess.Popen([sys.executable,'-I','-c',
            'import sys;sys.path.insert(0,sys.argv[1]);import fixture_service;raise SystemExit(fixture_service.main())',str(Path(__file__).resolve().parent)],
            stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,start_new_session=True,
            env={'PATH':'/usr/bin:/bin:/usr/sbin:/sbin'},close_fds=True)
        q=dict(database=str(self.db),config=str(self.cfg_path),cert=str(self.tls/'server.pem'),key=str(self.tls/'server.key'),
               ca=str(self.tls/'client-ca.pem'),drop_transaction=drop)
        self.provider.stdin.write(canonical(q)+b'\n');self.provider.stdin.flush()
        need(select.select([self.provider.stdout],[],[],10)[0],'provider_start_timeout')
        line=self.provider.stdout.readline(1025);v=json.loads(line);exact(v,{'port'});uint(v['port'],1024,65535)
        self.address=('127.0.0.1',v['port'])
    def stop(self):
        if self.provider is not None:
            if self.provider.stdin:self.provider.stdin.close()
            try:self.provider.wait(timeout=3)
            except subprocess.TimeoutExpired:
                os.killpg(self.provider.pid,signal.SIGKILL);self.provider.wait()
            if self.provider.stdout:self.provider.stdout.close()
            self.provider=None
    def client(self,role):return Client(self.address,'localhost',self.cfg['selection'],**self.client_args(role))
    def client_args(self,role):
        c=a.connection(self.tls,role);return dict(cert=c['cert'],key=c['key'],ca=c['ca'])
    def candidate(self,operation,holder,expanded=False,baseline='current'):
        self.number+=1;d=self.run/('case-'+str(self.number));d.mkdir(mode=0o700)
        config=copy.deepcopy(self.selected[holder])
        if expanded:
            path=d/'expanded-ca.pem';a.put(path,Path(config['ca_file']).read_bytes()+(self.tls/'ca.pem').read_bytes());config['ca_file']=str(path)
        holder_pin=hashlib.sha256(ssl.PEM_cert_to_DER_cert(Path(config['holder_cert_file']).read_text())).hexdigest()
        a.put(d/'identity.json',config)
        sys.path.insert(0,str(a.ROOT/'scripts/boot'))
        import readiness
        inv=dict(schema=1,installation=self.installation,scope=self.scope,revision=1,platform='hosted',profile='online',clock='host-monotonic-seconds+unix-seconds',
            closure_policy='operator-reviewed-host-closure-v1',timeout_seconds=30,age_seconds=5,work=25,max_reply_bytes=16384,
            files=[],roles=[dict(role=r,supplier=s,files=[]) for r,s in zip(readiness.ROLES,readiness.SUPPLIERS)],
            identity=dict(config='identity_config',subject=self.subject,holder_sha256=holder_pin))
        def entry(name,path,slot,private_flag):
            p=Path(path).resolve(strict=True);z=p.stat();need(z.st_size<=readiness.FILE_LIMIT and not z.st_mode&0o022,'unsafe_selected_file')
            inv['files'].append(dict(id=name,path=str(p),sha256=hashlib.sha256(p.read_bytes()).hexdigest(),private=private_flag,uid=z.st_uid));inv['roles'][slot-1]['files'].append(name)
        import shutil
        entry('runtime',self.binary,1,False);entry('python',sys.executable,2,False);entry('openssl',shutil.which('openssl'),3,False)
        entry('identity_config',d/'identity.json',6,True)
        for k,v in config.items():
            if k.endswith('_file'):entry(k,v,6,k in ('token_file','holder_key_file','introspection_secret_file'))
        entry('local_policy',self.policy,7,True)
        bundle=a.put(d/'readiness.json',inv)
        b=copy.deepcopy(self.record) if baseline=='current' else baseline
        r=dict(installation=self.installation,revision=1 if b is None else b['revision']+1,root=self.bootstrap,issuer=self.issuer_handle,
            trust=hashlib.sha256(Path(config['ca_file']).read_bytes()).hexdigest(),credential=holder_pin,policy=hashlib.sha256(self.policy.read_bytes()).hexdigest(),
            bundle=bundle,person=self.person,platform=1)
        t=dict(operation=operation,transaction=secrets.token_hex(32),provider=self.cfg['selection']['provider'],baseline=b,candidate=r)
        candidate=dict(schema=1,bootstrap=self.bootstrap,readiness_manifest=str(d/'readiness.json'),readiness_sha256=bundle,**t)
        candidate_pin=a.put(d/'candidate.json',candidate)
        binding_value=dict(session=secrets.token_hex(32),owner=self.number,incarnation=self.number,query=self.number)
        caller=dict(cert=config['holder_cert_file'],key=config['holder_key_file'],ca=str(self.tls/'ca.pem'))
        params=dict(candidate=str(d/'candidate.json'),candidate_sha256=candidate_pin,caller=caller,verifier=a.connection(self.tls,'verifier'),binding=binding_value,
            serial=self.serial+1,version=self.version+1,until=int(time.time())+120,journal=str(d/'intent.json'))
        return d,t,params
    def grant(self,t,p):
        result=self.client('admin').request('grant',dict(intent=t,binding=p['binding'],peer=t['candidate']['credential'],until=p['until'],work=8,expected_version=self.version))
        need(result.get('status')=='granted','local_grant_failed');self.version=result['version'];p['version']=self.version
    def invoke(self,d,p,action='publish'):
        m=a.manifest(self.cfg_path,self.cfg,self.address,self.binary,p,action);path=d/('command-'+secrets.token_hex(4)+'.json');pin=a.put(path,m)
        return a.rust_call(self.binary,path,pin)
    def query(self,d,p):
        q=dict(journal=p['journal'],reader=a.connection(self.tls,'reader'),reader_binding=dict(session=secrets.token_hex(32),owner=10000+self.number,incarnation=1,query=10000+self.number),version=self.version)
        return self.invoke(d,q,'query')
    def committed(self,label,operation,holder,expanded=False):
        self.stage=label
        d,t,p=self.candidate(operation,holder,expanded);self.grant(t,p);r=self.invoke(d,p)
        self.check(label,r['status']=='committed' and r['serial']==self.serial+1 and r['version']==self.version and r['revision']==t['candidate']['revision'])
        self.serial=p['serial'];self.record=t['candidate'];return d,t,p
    def cases_run(self):
        self.stage='identity_without_local_grant'
        d,t,p=self.candidate('enroll','initial');self.check(self.stage,self.invoke(d,p)['status']=='rejected_or_unknown')
        first=self.committed('real_person_initial_enrollment','enroll','initial')
        self.committed('real_credential_rotation','rotate-credential','replacement')
        Path(self.selected['replacement']['holder_key_file']).unlink()  # only the disposable copy
        self.committed('lost_old_key_recovery','recover-credential','recovery')
        last=self.committed('real_trust_bundle_rotation','rotate-trust','recovery',True)
        self.stage='committed_state_after_provider_restart';self.start()
        self.check(self.stage,self.query(last[0],last[2])['status']=='committed')
        before=self.db.read_bytes();self.check('read_only_reconciliation',self.query(last[0],last[2])['status']=='committed' and self.db.read_bytes()==before)
        self.stage='lost_commit_reply'
        d,t,p=self.candidate('rotate-credential','initial',True);self.grant(t,p);self.start(t['transaction'])
        result=self.invoke(d,p);self.check(self.stage,result['status']=='rejected_or_unknown')
        self.provider.wait(timeout=5);self.check('intentional_post_commit_crash',self.provider.returncode==73)
        self.start();self.check('fresh_reader_recovers_committed_effect',self.query(d,p)['status']=='committed')
        self.record=t['candidate'];self.serial=p['serial']
        self.check('original_owner_cannot_retry',self.invoke(d,p)['status']=='rejected_or_unknown')
        self.stage='revoked_local_grant'
        d,t,p=self.candidate('rotate-credential','recovery',True);self.grant(t,p)
        r=self.client('admin').request('revoke',dict(expected_version=self.version));need(r['status']=='revoked');self.version=r['version']
        self.check(self.stage,self.invoke(d,p)['status']=='rejected_or_unknown')
        self.stage='stale_client_snapshot_denied'
        _,old_t,old_p=first
        g=dict(intent=old_t,binding=old_p['binding'],peer=old_t['candidate']['credential'],until=int(time.time())+60,work=8,expected_version=self.version)
        self.check(self.stage,self.client('admin').request('grant',g)['status']=='denied')
        self.stage='provider_markers_unchanged'
        self.stop();s=Store(self.db,self.cfg)
        try:self.check(self.stage,s.load()['record']==self.record and (s.load()['boot'],s.load()['attempts'],s.load()['grants'])==(0,0,0))
        finally:s.close()


class Parser(argparse.ArgumentParser):
    def error(self,message):self.exit(2,'{"status":"failed","reason":"arguments_rejected"}\n')

def main(argv=None):
    os.umask(0o077)
    p=Parser(description=__doc__)
    p.add_argument('--identity',required=True);p.add_argument('--identity-sha256',required=True)
    p.add_argument('--run',required=True);p.add_argument('--binary',required=True)
    args=p.parse_args(argv);fixture=None;run=Path(args.run).absolute()
    try:
        binary=Path(args.binary).resolve(strict=True)
        need(binary.is_file() and os.access(binary,os.X_OK) and binary.stat().st_size<=64*1024*1024 and not binary.stat().st_mode&0o022,'unsafe_binary')
        identity=Path(args.identity).resolve(strict=True)
        # Validate supplied identities before creating any fixture files.
        identities(identity,args.identity_sha256)
        run.mkdir(mode=0o700,parents=True,exist_ok=False);run=run.resolve(strict=True)
        fixture=Fixture(identity,args.identity_sha256,run,binary);fixture.save_report()
        try:fixture.setup();fixture.cases_run()
        finally:fixture.stop()
        fixture.report.update(status='passed',cleanup='provider_stopped',binary_sha256=hashlib.sha256(binary.read_bytes()).hexdigest())
        fixture.save_report();print('Evidence: '+str(run/'evidence.json'));return 0
    except (Exception,KeyboardInterrupt):
        if fixture:
            fixture.report.update(status='failed',stage=fixture.stage);fixture.save_report()
        print('{"status":"failed","reason":"acceptance_failed","keycloak_administration":false,"production_registered":false}')
        if fixture:print('Evidence: '+str(run/'evidence.json'))
        return 1
    finally:
        if fixture:fixture.stop()

if __name__=='__main__':raise SystemExit(main())
