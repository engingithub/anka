#!/usr/bin/env python3
"""EP110 real SQLite, TLS and process-crash checks; no Rust or deployed Keycloak."""
import copy
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import socket
import ssl
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from unittest.mock import patch

from common import *
from store import Store
from server import Server, configuration, envelope, tls_context
from client import Client, Owner
ROOT=Path(__file__).resolve().parents[2]

def module(path,name):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m

def h(value):return hashlib.sha256(str(value).encode()).hexdigest()
def config():
    return configuration(dict(schema=1,selection=dict(installation=h('installation'),bootstrap=h('root'),issuer=h('issuer'),provider=h('provider'),endpoint=h('endpoint'),epoch=1,client_domain=h('client-domain'),provider_domain=h('provider-domain')),
        roots={h('root'):h('admin')},people={h('person'):dict(issuer=h('issuer'),kind='person')},verifier=h('verifier'),reader=h('reader'),max_calls=1000))
def proposal(c):
    s=c['selection']
    return dict(operation='enroll',transaction=h('transaction'),provider=s['provider'],baseline=None,candidate=dict(installation=s['installation'],revision=1,root=s['bootstrap'],issuer=s['issuer'],trust=h('trust'),credential=h('caller'),policy=h('policy'),bundle=h('bundle'),person=next(iter(c['people'])),platform=1))
def owner(n=1):return dict(session=h('session'+str(n)),owner=n,incarnation=n,query=n)
def req(action,body):return dict(action=action,body=body)

class DurableChecks(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(prefix='ep110 durable ');self.addCleanup(self.temp.cleanup)
        self.path=Path(self.temp.name).resolve()/'authority.db';self.c=config();self.t=proposal(self.c);self.b=owner()
        self.s=Store(self.path,self.c,True);self.addCleanup(lambda:self.s.close())
        self.now=int(time.time())
    def call(self,action,body,peer='caller',now=None):
        return self.s.apply(req(action,body),h(peer),now=self.now if now is None else now)
    def authorize(self,work=6,version=0):
        g=dict(intent=self.t,binding=self.b,peer=h('caller'),until=self.now+60,work=work,expected_version=version)
        self.assertEqual(self.call('grant',g,'admin'),dict(status='granted',version=version+1))
        self.v=version+1
        self.observe()
    def observe(self):
        self.obs=dict(intent=self.t,binding=self.b,peer=h('caller'),version=self.v,observed=self.now,until=self.now+5,input_binding=h('input'),journal=h('journal'),serial=min(MAX,self.s.load()['serial']+1))
        self.assertEqual(self.call('observe',self.obs,'verifier'),{'status':'observed'})
    def body(self,serial=1):return dict(intent=self.t,binding=self.b,serial=serial,version=self.v)
    def query(self,serial=1,version=None):
        return self.call('query',dict(intent=self.t,binding=self.b,reader=owner(9),serial=serial,version=self.v if version is None else version),'reader')
    def test_atomic_commit_exact_outcome_and_read_only_reconciliation(self):
        self.authorize(work=2)
        self.assertEqual(self.call('reserve',self.body())['status'],'reserved')
        self.assertEqual(self.query()['status'],'unknown')
        self.assertEqual(self.call('commit',self.body())['record'],self.t['candidate'])
        before=self.path.read_bytes()
        self.assertEqual(self.query()['status'],'committed');self.assertEqual(before,self.path.read_bytes())
        self.assertEqual(self.s.load()['slot']['remaining'],0)
        self.assertEqual(self.call('commit',self.body())['status'],'denied')
        self.assertEqual(self.s.load()['record']['revision'],1)
    def test_revocation_between_reservation_and_commit_preserves_baseline(self):
        self.authorize();self.call('reserve',self.body())
        self.assertEqual(self.call('revoke',{'expected_version':1},'admin')['version'],2)
        self.assertEqual(self.call('commit',self.body())['status'],'denied')
        self.assertEqual(self.query(version=2)['status'],'unknown')
        self.call('fence',{'serial':1},'admin');self.assertEqual(self.query(version=2)['status'],'uncommitted')
        self.assertIsNone(self.s.load()['record'])
    def test_revocation_after_commit_never_undoes_the_effect(self):
        self.authorize();self.call('reserve',self.body());self.call('commit',self.body())
        self.call('revoke',{'expected_version':1},'admin')
        self.assertEqual(self.query()['status'],'denied');self.assertEqual(self.query(version=2)['status'],'committed')
        self.assertEqual(self.call('fence',{'serial':1},'admin')['status'],'committed')
    def test_missing_observation_and_wrong_verifier_have_no_commit_effect(self):
        g=dict(intent=self.t,binding=self.b,peer=h('caller'),until=self.now+60,work=6,expected_version=0)
        self.assertEqual(self.call('grant',g,'caller')['status'],'denied')
        self.call('grant',g,'admin');self.v=1
        self.assertEqual(self.call('reserve',self.body())['reason'],'observation_required')
        o=dict(intent=self.t,binding=self.b,peer=h('caller'),version=1,observed=self.now,until=self.now+5,input_binding=h('input'),journal=h('journal'),serial=min(MAX,self.s.load()['serial']+1))
        self.assertEqual(self.call('observe',o,'caller')['status'],'denied')
        self.assertIsNone(self.s.load()['record'])
    def test_service_identity_cannot_perform_person_enrollment(self):
        self.s.close();self.path.unlink();self.c['people'][h('person')]['kind']='service';self.s=Store(self.path,self.c,True)
        g=dict(intent=self.t,binding=self.b,peer=h('caller'),until=self.now+60,work=6,expected_version=0)
        self.assertEqual(self.call('grant',g,'admin')['reason'],'person_required')
    def test_malformed_attempt_spends_owner_work_and_reconnect_never_refills(self):
        self.authorize(work=3);self.call('reserve',self.body())
        self.assertEqual(self.call('commit',dict(self.body(),smuggled=True))['status'],'denied')
        self.assertEqual(self.s.load()['slot']['remaining'],1)
        self.assertEqual(self.call('reserve',self.body())['status'],'denied')
        self.s.close();self.s=Store(self.path,self.c)
        self.assertEqual(self.s.load()['slot']['remaining'],0)
        self.assertEqual(self.call('commit',self.body())['reason'],'owner_exhausted')
    def test_exclusive_observation_expiry_and_clock_rollback_deny(self):
        self.authorize();self.call('reserve',self.body())
        self.assertEqual(self.call('commit',self.body(),now=self.now+5)['status'],'denied')
        with self.assertRaises(Refused):self.call('commit',self.body(),now=self.now+4)
        self.assertTrue(self.s.poisoned);self.assertIsNone(self.s.load()['record'])
    def test_startup_fences_pending_clears_observation_and_preserves_quota(self):
        self.authorize();self.call('reserve',self.body());old=self.s.load()
        self.s.close();self.s=Store(self.path,self.c);self.s.startup()
        new=self.s.load();self.assertEqual(new['slot']['status'],'aborted');self.assertIsNone(new['observation'])
        self.assertEqual((new['calls'],new['serial'],new['version']),(old['calls'],old['serial'],old['version']))
        self.assertEqual(self.query()['status'],'uncommitted')
    def test_fenced_slot_requires_fresh_transaction_owner_query_and_authority(self):
        self.authorize();self.call('reserve',self.body());self.call('fence',{'serial':1},'admin')
        g=dict(intent=self.t,binding=self.b,peer=h('caller'),until=self.now+60,work=6,expected_version=1)
        self.assertEqual(self.call('grant',g,'admin')['status'],'denied')
        self.t=copy.deepcopy(self.t);self.t['transaction']=h('next');self.b=owner(2)
        self.authorize(version=1)
        self.assertEqual(self.call('reserve',self.body())['status'],'denied')
        self.assertEqual(self.call('reserve',self.body(2))['status'],'reserved')
        self.assertEqual(self.call('commit',self.body(2))['status'],'committed')
    def test_all_rotation_shapes_and_current_root_authority(self):
        self.authorize();self.call('reserve',self.body());self.call('commit',self.body())
        for n,op in enumerate(('rotate-credential','recover-credential','rotate-trust'),2):
            base=copy.deepcopy(self.t['candidate']);candidate=dict(base,revision=n,bundle=h('bundle'+str(n)))
            candidate['trust' if op=='rotate-trust' else 'credential']=h('replacement'+str(n))
            self.t=dict(operation=op,transaction=h('tx'+str(n)),provider=self.c['selection']['provider'],baseline=base,candidate=candidate);self.b=owner(n)
            self.authorize(version=n-1)
            self.assertEqual(self.call('reserve',self.body(n))['status'],'reserved')
            self.assertEqual(self.call('commit',self.body(n))['record'],candidate)
        self.assertEqual(self.s.load()['record']['revision'],4)
    def test_current_baseline_is_not_evidence_of_noncommitment(self):
        self.authorize();self.assertEqual(self.query()['status'],'unknown')
        self.assertEqual(self.call('query',dict(intent=self.t,binding=self.b,reader=self.b,serial=1,version=1),'reader')['status'],'denied')
    def test_config_epoch_change_corruption_and_missing_store_refuse(self):
        self.s.close();changed=copy.deepcopy(self.c);changed['selection']['epoch']=2
        with self.assertRaises(Refused):Store(self.path,changed)
        with self.assertRaises(FileNotFoundError):Store(self.path.parent/'missing',self.c)
        self.s=Store(self.path,self.c);state=self.s.load();state['grant']={'active':True}
        self.s.db.execute('UPDATE state SET body=?',(canonical(state),))
        with self.assertRaises(Refused):self.s.validate(self.s.load())
    def test_private_paths_symlink_fifo_public_and_replacement_are_rejected(self):
        p=self.path.parent/'input';p.write_bytes(b'abc');p.chmod(0o600)
        self.assertEqual(private(str(p)),b'abc');p.chmod(0o644)
        with self.assertRaises(Refused):private(str(p))
        alias=p.parent/'alias';alias.symlink_to(p)
        with self.assertRaises(Refused):private(str(alias))
        fifo=p.parent/'fifo';os.mkfifo(fifo,0o600)
        with self.assertRaises(Refused):private(str(fifo))
        raw=self.path.read_bytes();self.path.rename(self.path.with_suffix('.old'));self.path.write_bytes(raw);self.path.chmod(0o600)
        with self.assertRaises(Refused):self.s.check_files()
    def test_serial_authority_and_revision_never_wrap(self):
        self.authorize();self.call('reserve',self.body());self.call('fence',{'serial':1},'admin')
        state=self.s.load();state['serial']=MAX;state['slot']['serial']=MAX
        self.s.db.execute('UPDATE state SET body=?',(canonical(state),))
        self.t=copy.deepcopy(self.t);self.t['transaction']=h('next');self.b=owner(2);self.authorize(version=1)
        self.assertEqual(self.call('reserve',self.body(MAX))['status'],'denied')
        state=self.s.load();state['version']=MAX;state['grant']['active']=False;state['observation']=None
        self.s.db.execute('UPDATE state SET body=?',(canonical(state),))
        g=dict(intent=self.t,binding=self.b,peer=h('caller'),until=self.now+60,work=6,expected_version=MAX)
        self.assertEqual(self.call('grant',g,'admin')['status'],'denied')
        self.assertEqual(self.call('revoke',{'expected_version':MAX},'admin')['version'],MAX)
        bad=copy.deepcopy(self.t);bad['operation']='rotate-credential';bad['baseline']=dict(bad['candidate'],revision=MAX);bad['candidate']['revision']=0
        with self.assertRaises(Refused):intent(bad,self.c['selection'])
    def test_strict_json_reserved_fields_bool_epoch_and_noncanonical_wire(self):
        for raw in (b'{"a":1,"a":1}',b'{"a":1.0}',b'{ "a":1}',b'{"a":NaN}'):
            with self.assertRaises(Refused):parse(raw)
        q=dict(schema=1,selection=copy.deepcopy(self.c['selection']),nonce=h('nonce'),expires=self.now+5,action='query',body={})
        q['selection']['epoch']=True
        with self.assertRaises(Refused):envelope(q,self.c['selection'],self.now)
        bad=copy.deepcopy(self.t);bad['candidate']['revision']=True
        with self.assertRaises(Refused):intent(bad,self.c['selection'])
    def test_competing_writer_cannot_pass_baseline_twice(self):
        self.authorize();self.call('reserve',self.body())
        other=Store(self.path,self.c)
        try:
            self.s.db.execute('BEGIN IMMEDIATE')
            with self.assertRaises(Exception):other.apply(req('commit',self.body()),h('caller'),now=self.now)
            self.s.db.execute('ROLLBACK')
            self.assertEqual(self.call('commit',self.body())['status'],'committed')
            self.assertEqual(other.apply(req('commit',self.body()),h('caller'),now=self.now)['status'],'denied')
        finally:other.close()
    def crash_at(self, action, point, snapshot):
        # Start a new interpreter before importing SQLite or opening the store.
        # Do not execute Python/native-library work in an os.fork() child.
        entry = """
import os, sys
os.umask(0o077)
sys.path.insert(0, sys.argv[1])
from common import canonical, parse, LIMIT
from store import Store
q = parse(sys.stdin.buffer.read(LIMIT + 1))
class Crash(Store):
    def boundary(self, name):
        if name == q['point']:
            os.write(1, canonical({'action': q['request']['action'], 'point': name}))
            os._exit(73)
child = Crash(q['path'], q['config'])
child.apply(q['request'], q['peer'], now=q['now'])
os._exit(74)  # Reaching this line means the requested boundary was not hit.
"""
        self.s.close()
        self.path.write_bytes(snapshot);self.path.chmod(0o600)
        payload=dict(path=str(self.path), config=self.c, point=point,
                     request=req(action,self.body()), peer=h('caller'), now=self.now)
        try:
            result=subprocess.run(
                [sys.executable,'-I','-B','-c',entry,str(Path(__file__).resolve().parent)],
                input=canonical(payload),stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                timeout=15,close_fds=True,env={'PATH':'/usr/bin:/bin:/usr/sbin:/sbin'})
        finally:
            # Recover any hot journal before another subtest restores its baseline.
            # Opening the service fences pending reservations and never retries them.
            self.s=Store(self.path,self.c)
            # The transaction already uses an explicit fixture clock. Keep recovery
            # on that same clock so interpreter startup latency is not an expiry test.
            with patch('store.time.time',return_value=self.now):self.s.startup()
        self.assertEqual(result.returncode,73,
                         'crash fixture did not reach its intentional exit; stderr='+repr(result.stderr))
        self.assertEqual(result.stdout,canonical({'action':action,'point':point}))
        self.assertEqual(result.stderr,b'')

    def test_process_crash_before_or_after_sqlite_commit(self):
        self.authorize();self.call('reserve',self.body());snapshot=self.path.read_bytes()
        for point,expected in [('before_write','uncommitted'),('before_commit','uncommitted'),('after_commit','committed')]:
            with self.subTest(point=point):
                self.crash_at('commit',point,snapshot)
                self.assertEqual(self.query()['status'],expected)
                self.assertEqual(self.s.load()['boot'],0);self.assertEqual(self.s.load()['attempts'],0)

    def test_process_crash_during_reservation_never_claims_baseline_as_proof(self):
        self.authorize();snapshot=self.path.read_bytes()
        for point,expected in [('before_write','unknown'),('before_commit','unknown'),('after_commit','uncommitted')]:
            with self.subTest(point=point):
                self.crash_at('reserve',point,snapshot)
                self.assertEqual(self.query()['status'],expected)
                self.assertIsNone(self.s.load()['record'])
    def test_persistent_service_budget_stops_even_after_reopen(self):
        state=self.s.load();state['calls']=self.c['max_calls']-1
        self.s.db.execute('UPDATE state SET body=?',(canonical(state),))
        self.assertEqual(self.call('revoke',{'expected_version':0},'other')['status'],'denied')
        self.s.close();self.s=Store(self.path,self.c);self.s.startup()
        with self.assertRaises(Refused):self.call('revoke',{'expected_version':0},'admin')
        self.assertEqual(self.s.load()['version'],0)
    def test_changed_scope_stale_baseline_and_journal_serial_are_rejected(self):
        self.authorize()
        bad=copy.deepcopy(self.body());bad['intent']['candidate']['installation']=h('other-installation')
        self.assertEqual(self.call('reserve',bad)['status'],'denied')
        bad=copy.deepcopy(self.body());bad['binding']['query']=2
        self.assertEqual(self.call('reserve',bad)['status'],'denied')
        self.obs['serial']=2;self.call('observe',self.obs,'verifier')
        self.assertEqual(self.call('reserve',self.body())['status'],'denied')
        self.assertEqual(self.s.load()['serial'],0)
    def test_corrupt_database_never_reinitializes(self):
        self.s.close();self.path.write_bytes(b'corrupt database')
        with self.assertRaises(Exception):Store(self.path,self.c)
        self.assertEqual(self.path.read_bytes(),b'corrupt database')
        self.path.unlink();self.s=Store(self.path,self.c,True)
        broken=self.s.load();broken['record']=self.t['candidate']
        with self.assertRaises(Refused):self.s.validate(broken)

class TransportChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp=tempfile.TemporaryDirectory(prefix='ep110 TLS ');cls.root=Path(cls.temp.name).resolve()
        with patch.object(sys,'path',[str(ROOT/'scripts/keycloak'),*sys.path]):lab=module(ROOT/'scripts/keycloak/lab.py','ep_lab')
        lab.certificates(cls.root)
        for i,name in enumerate(('admin','verifier','reader')):
            lab.run(['openssl','req','-new','-newkey','rsa:2048','-nodes','-sha256','-subj','/CN='+name,'-keyout',str(cls.root/(name+'.key')),'-out',str(cls.root/(name+'.csr'))])
            lab.run(['openssl','x509','-req','-in',str(cls.root/(name+'.csr')),'-CA',str(cls.root/'ca.pem'),'-CAkey',str(cls.root/'ca.key'),'-set_serial',str(200+i),'-days','7','-sha256','-extfile',str(cls.root/'holder.ext'),'-out',str(cls.root/(name+'.pem'))])
        for p in cls.root.iterdir():p.chmod(0o600)
    @classmethod
    def tearDownClass(cls):cls.temp.cleanup()
    @classmethod
    def pin(cls,name):return hashlib.sha256(ssl.PEM_cert_to_DER_cert((cls.root/(name+'.pem')).read_text())).hexdigest()
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(prefix='ep110 service ');self.addCleanup(self.tmp.cleanup)
        self.path=Path(self.tmp.name).resolve()/'state.db';self.c=config()
        self.c['selection']['endpoint']=self.pin('server');self.c['roots']={h('root'):self.pin('admin')}
        self.c['verifier']=self.pin('verifier');self.c['reader']=self.pin('reader')
        self.t=proposal(self.c);self.t['candidate']['credential']=self.pin('holder');self.b=owner()
        Store(self.path,self.c,True).close()
        self.service=None;self.thread=None;self.errors=[];self.journals=0
        self.addCleanup(self.stop)
    def start(self,storeclass=Store,serverclass=Server):
        self.ready=threading.Event()
        def run():
            s=None
            try:
                s=storeclass(self.path,self.c);s.startup()
                ctx,_=tls_context(*(str(self.root/x) for x in ('server.pem','server.key','ca.pem')))
                self.service=serverclass(s,ctx);self.ready.set();self.service.serve()
            except BaseException as e:self.errors.append(e);self.ready.set()
            finally:
                if s:s.close()
        self.thread=threading.Thread(target=run,daemon=True);self.thread.start();self.assertTrue(self.ready.wait(5));self.assertEqual(self.errors,[])
    def stop(self):
        if self.service:self.service.close()
        if self.thread:self.thread.join(7)
    def journal(self):
        self.journals+=1;return self.path.parent/('journal-'+str(self.journals))
    def client(self,name='holder',selection=None):
        return Client(self.service.address,'localhost',selection or self.c['selection'],*(str(self.root/x) for x in (name+'.pem',name+'.key','ca.pem')))
    def auth(self,observation=True):
        now=int(time.time());self.until=now+60
        g=dict(intent=self.t,binding=self.b,peer=self.pin('holder'),until=self.until,work=6,expected_version=0)
        self.assertEqual(self.client('admin').request('grant',g),{'status':'granted','version':1})
        if observation:
            o=dict(intent=self.t,binding=self.b,peer=self.pin('holder'),version=1,observed=now,until=now+5,input_binding=h('input'),journal=h('journal'),serial=1)
            self.assertEqual(self.client('verifier').request('observe',o),{'status':'observed'})
    def test_real_mtls_grant_reserve_commit_and_reader(self):
        self.start();self.auth();o=Owner(self.client(),self.t,self.b,1,1,self.journal())
        self.assertEqual(o.step('reserve')['status'],'reserved');self.assertEqual(o.step('commit')['status'],'committed')
        with self.assertRaises(Refused):o.step('commit')
        q=dict(intent=self.t,binding=self.b,reader=owner(9),serial=1,version=1)
        self.assertEqual(self.client('reader').request('query',q)['status'],'committed')
        self.assertEqual(self.client('other').request('query',q)['status'],'denied')
    def test_endpoint_pin_wrong_hostname_and_unauthorized_peer_deny(self):
        self.start();self.auth();s=dict(self.c['selection'],endpoint=h('wrong'))
        with self.assertRaises(Refused):self.client(selection=s).request('query',{})
        c=self.client();c.hostname='wrong.invalid'
        with self.assertRaises(ssl.SSLError):c.request('query',{})
        o=Owner(self.client('other'),self.t,self.b,1,1,self.journal())
        with self.assertRaises(Refused):o.step('reserve')
        self.assertEqual(o.phase,'closed')
    def test_lost_commit_reply_closes_owner_and_reconciles_one_effect(self):
        class Drop(Store):
            def boundary(self,name):
                if name=='before_reply' and self.load()['record'] is not None:raise OSError('test-owned lost reply')
        self.start(Drop);self.auth();o=Owner(self.client(),self.t,self.b,1,1,self.journal());o.step('reserve')
        with self.assertRaises((Refused,OSError)):o.step('commit')
        with self.assertRaises(Refused):o.step('commit')
        self.stop();self.start()
        q=dict(intent=self.t,binding=self.b,reader=owner(9),serial=1,version=1)
        self.assertEqual(self.client('reader').request('query',q)['status'],'committed')
    def test_reply_substitution_tail_and_bool_echo_fail_closed(self):
        for mode in ('nonce','tail','bool'):
            with self.subTest(mode=mode):
                class Bad(Server):
                    def once(inner,raw):
                        with raw,inner.context.wrap_socket(raw,server_side=True) as sock:
                            d=Deadline();q=read_frame(sock,d)
                            result={'status':'reserved','serial':True if mode=='bool' else 1,'version':1}
                            reply=dict(schema=1,selection=q['selection'],nonce=h('wrong') if mode=='nonce' else q['nonce'],request_sha256=hash_value(q),result=result,boot_authorized=False,live_admission=False)
                            write_frame(sock,d,reply)
                            if mode=='tail':sock.sendall(b'x')
                self.start(serverclass=Bad);o=Owner(self.client(),self.t,self.b,1,1,self.journal())
                with self.assertRaises(Refused):o.step('reserve')
                self.assertEqual(o.phase,'closed');self.stop()
    def test_owner_lost_reservation_and_deadline_never_retry(self):
        class Broken:
            selection=self.c['selection']
            def request(*args):raise OSError('unavailable')
        o=Owner(Broken(),self.t,self.b,1,1,self.journal())
        with self.assertRaises(OSError):o.step('reserve')
        with self.assertRaises(Refused):o.step('reserve')
        self.assertEqual(o.work,1)
        self.start();o=Owner(self.client(),self.t,self.b,1,1,self.journal());o.deadline.end=0
        with self.assertRaises(Refused):o.step('reserve')
        self.assertEqual(o.phase,'closed')
    def test_public_cli_init_is_exclusive_and_missing_store_cannot_initialize(self):
        cfg=self.path.parent/'config.json';cfg.write_bytes(canonical(self.c));cfg.chmod(0o600)
        args=[sys.executable,str(ROOT/'scripts/enrollment_provider/server.py'),'init','--config',str(cfg),'--config-sha256',hashlib.sha256(cfg.read_bytes()).hexdigest(),'--database',str(self.path)]
        r=subprocess.run(args,capture_output=True,timeout=10);self.assertEqual(r.returncode,1);self.assertNotIn(str(self.path).encode(),r.stderr)
        args[2]='serve';args[-1]=str(self.path.parent/'missing.db')
        r=subprocess.run(args,capture_output=True,timeout=10);self.assertEqual(r.returncode,1);self.assertFalse(Path(args[-1]).exists())

    def test_intent_journal_is_durable_immutable_and_not_a_resume_command(self):
        self.start();path=self.journal();o=Owner(self.client(),self.t,self.b,1,1,path)
        self.assertEqual(parse(private(str(path)))['body'],o.body)
        with self.assertRaises(FileExistsError):Owner(self.client(),self.t,self.b,1,1,path)
        path.write_bytes(b'changed')
        with self.assertRaises(Refused):o.step('reserve')
        self.assertEqual(o.phase,'closed')
        self.stop();s=Store(self.path,self.c)
        try:self.assertEqual(s.load()['calls'],0)
        finally:s.close()
    def test_framing_truncations_oversize_and_no_body_do_not_dispatch(self):
        self.start()
        c=self.client()
        for raw in (b'',b'\0',b'\0\0\0\x10{}', (LIMIT+1).to_bytes(4,'big'),b'\0\0\0\x02[]'):
            with socket.create_connection(self.service.address,timeout=2) as plain:
                with c.context.wrap_socket(plain,server_hostname='localhost') as sock:sock.sendall(raw)
        self.stop();s=Store(self.path,self.c)
        try:self.assertEqual(s.load()['calls'],0);self.assertIsNone(s.load()['slot'])
        finally:s.close()
    def test_untrusted_ca_and_expired_observation_fail_closed(self):
        self.start();self.auth()
        c=self.client();c.context=ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
        with self.assertRaises(ssl.SSLError):c.request('query',{})
        # Exercise exclusive server time checks deterministically in durable cases;
        # here no valid observation is replaced by an expired verifier message.
        now=int(time.time())
        o=dict(intent=self.t,binding=self.b,peer=self.pin('holder'),version=1,observed=now-6,until=now,input_binding=h('input'),journal=h('journal'),serial=1)
        self.assertEqual(self.client('verifier').request('observe',o)['status'],'denied')

    def test_verifier_deadline_kills_worker_and_inherited_pipe_descendant(self):
        import verifier
        real=subprocess.Popen;children=[]
        def slow(*args,**kwargs):
            code='import subprocess,sys,time;subprocess.Popen([sys.executable,"-c","import time;time.sleep(60)"]);time.sleep(60)'
            child=real([sys.executable,'-I','-c',code],**kwargs);children.append(child);return child
        start=time.monotonic()
        with patch.object(verifier.subprocess,'Popen',side_effect=slow):
            with self.assertRaises(subprocess.TimeoutExpired):verifier.supervised({},Deadline(.3))
        self.assertLess(time.monotonic()-start,3)
        self.assertEqual(children[0].returncode,-9)

class IdentityAdapterChecks(TransportChecks):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.ie=module(ROOT/'scripts/boot/test_enrollment.py','ep_ie_tests')
        cls.ie.IdentityChecks.setUpClass()
    @classmethod
    def tearDownClass(cls):
        cls.ie.IdentityChecks.tearDownClass();super().tearDownClass()
    def setUp(self):
        super().setUp()
        self.e=self.ie.IdentityChecks();self.e.setUp();self.addCleanup(self.e.doCleanups)
        f=self.e.f;kc=f.fixture
        # T1 fixture identity is explicitly provisioned as a person by local policy.
        kc.claims['sub']='ep110-person-fixture';kc.token();f.m['identity']['subject']=kc.claims['sub']
        for entry in f.m['files']:
            entry['sha256']=hashlib.sha256(Path(entry['path']).read_bytes()).hexdigest()
        f.save();self.e.m['readiness_sha256']=f.pin.hex()
        self.e.m['candidate'].update(bundle=f.pin.hex(),person=self.ie.w.identity_handle(kc.config['issuer'],kc.claims['sub']))
        self.e.save();self.t={k:self.e.m[k] for k in ('operation','transaction','provider','baseline','candidate')}
        n=self.t['candidate'];self.c['selection'].update(installation=n['installation'],bootstrap=n['root'],issuer=n['issuer'],provider=self.t['provider'])
        self.c['roots']={n['root']:self.pin('admin')};self.c['people']={n['person']:dict(issuer=n['issuer'],kind='person')}
        self.path.unlink();Store(self.path,self.c,True).close()
        identity_ca=str(kc.root/'ca.pem')
        class BothCAs(Server):
            def __init__(inner,store,context,*args,**kwargs):
                context.load_verify_locations(identity_ca);super().__init__(store,context,*args,**kwargs)
        self.start(serverclass=BothCAs)
        root=self.e.f.fixture.root
        caller=Client(self.service.address,'localhost',self.c['selection'],str((root/'holder.pem').resolve()),str((root/'holder.key').resolve()),str(self.root/'ca.pem'))
        self.attempt=Owner(caller,self.t,self.b,1,1,self.journal())
    def grant(self):
        self.until=int(time.time())+60
        g=dict(intent=self.t,binding=self.b,peer=self.t['candidate']['credential'],until=self.until,work=6,expected_version=0)
        self.assertEqual(self.client('admin').request('grant',g)['status'],'granted')
    def publish(self):
        import verifier
        with patch.dict(os.environ):
            return verifier.publish(self.client('verifier'),self.e.path,self.e.pin.hex(),self.e.f.runtime,self.t,self.b,self.t['candidate']['credential'],1,self.until,self.attempt.journal_path)
    def test_real_identity_files_key_custody_adapter_and_durable_commit(self):
        import verifier
        self.grant()
        result=verifier.run(self.attempt,self.client('verifier'),self.e.path,self.e.pin.hex(),self.e.f.runtime,self.until)
        self.assertEqual(result['record'],self.t['candidate'])
        self.assertEqual(len(self.e.f.fixture.server.requests),2)
        self.stop();state=Store(self.path,self.c)
        try:
            raw=canonical(state.load());self.assertNotIn(self.e.f.fixture.raw_token.encode(),raw)
            self.assertEqual((state.load()['boot'],state.load()['attempts'],state.load()['grants']),(0,0,0))
        finally:state.close()
    def test_real_identity_without_local_action_grant_cannot_enroll(self):
        self.until=int(time.time())+60
        with self.assertRaises(Refused):self.publish()
        self.assertEqual(len(self.e.f.fixture.server.requests),1)
    def test_inactive_identity_and_changed_file_never_create_observation(self):
        self.grant();self.e.f.fixture.server.info={'active':False}
        with self.assertRaises(Refused):self.publish()
        self.e.f.fixture.token();self.e.f.runtime.write_bytes(b'changed')
        with self.assertRaises(Exception):self.publish()
        self.stop();state=Store(self.path,self.c)
        try:self.assertIsNone(state.load()['observation']);self.assertIsNone(state.load()['record'])
        finally:state.close()

    def test_trusted_adapter_rejects_journal_substitution_before_identity_io(self):
        self.grant();p=self.attempt.journal_path;j=parse(private(str(p)));j['body']['serial']=True;p.write_bytes(canonical(j))
        with self.assertRaises(Refused):self.publish()
        self.assertEqual(self.e.f.fixture.server.requests,[])

    def test_changed_file_before_commit_closes_composed_owner_without_publication(self):
        import verifier
        self.grant();count=[0]
        def change():
            count[0]+=1
            if count[0]==2:self.e.f.runtime.write_bytes(b'changed during commit observation')
        self.e.f.fixture.server.callback=change
        with self.assertRaises(Refused):
            verifier.run(self.attempt,self.client('verifier'),self.e.path,self.e.pin.hex(),self.e.f.runtime,self.until)
        self.assertEqual(self.attempt.phase,'closed');self.assertEqual(count[0],2)
        self.stop();s=Store(self.path,self.c)
        try:self.assertIsNone(s.load()['record']);self.assertEqual(s.load()['slot']['status'],'reserved')
        finally:s.close()

if __name__=='__main__':
    os.umask(0o077)
    suite=unittest.TestSuite()
    for cls in (DurableChecks,TransportChecks,IdentityAdapterChecks):
        suite.addTests(cls(n) for n in cls.__dict__ if n.startswith('test_'))
    raise SystemExit(not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful())
