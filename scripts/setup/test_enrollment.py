#!/usr/bin/env python3
"""SU112 actual PKCE/RSA/TLS/SQLite/file path; no Rust or real Keycloak needed."""
import copy
import json
import os
from pathlib import Path
import socket
import ssl
import sys
import threading
import time
import unittest
from unittest.mock import patch
import test_login as fixture
import hosted as w
import login
import issuance as s
import credential
import enrollment
import issuer
from issue_store import Store


class Checks(unittest.TestCase):
    setUpClass=classmethod(fixture.Checks.setUpClass.__func__)
    tearDownClass=classmethod(fixture.Checks.tearDownClass.__func__)
    wire=fixture.Checks.wire
    prepare=fixture.Checks.prepare
    snapshot=fixture.Checks.snapshot
    init_login=fixture.Checks.init_login
    port=staticmethod(fixture.Checks.port)
    fake_browser=fixture.Checks.fake_browser
    exchange=fixture.Checks.exchange
    def setUp(self):
        fixture.Checks.setUp(self);self.init_login();self.prepare()
        self.issuer_dir=self.root/'issuer';self.issuer_dir.mkdir(mode=0o700)
        self.selection_dir=self.root/'selection';self.selection_dir.mkdir(mode=0o700)
        value=w.strict(w.read_file(self.directory/'installation.json')[0])
        ca=(self.f.root/'ca.pem').read_bytes();cert=(self.f.root/'server.pem').read_bytes()
        self.selected=dict(schema=1,profile=s.PROFILE,host='127.0.0.1',port=self.port(),tls_ca_sha256=w.digest(ca),
            server_sha256=w.digest(ssl.PEM_cert_to_DER_cert(cert.decode())),credential_ca_sha256=w.digest(ca),
            identity_profile=w.digest(w.canonical(self.profile)),epoch=1,policy='a'*64,provider='e'*64)
        self.permission=dict(schema=1,policy='a'*64,version=1,until=int(time.time())+600,
            person=s.person(self.profile['issuer'],'existing-person'),installation=value['installation_id'],
            key=value['public_key_sha256'],csr=w.digest(w.read_file(self.directory/'machine.csr')[0]),
            draft=w.digest(w.read_file(self.directory/'installation.json')[0]),issue=True,read=True)
        files={'issuer.json':s.encode(self.selected),'identity.json':w.canonical(self.profile),'identity-ca.pem':ca,
               'tls-ca.pem':ca,'server.pem':cert,'server.key':(self.f.root/'server.key').read_bytes(),
               'credential-ca.pem':ca,'credential-ca.key':(self.f.root/'ca.key').read_bytes(),
               'permission.json':s.encode(self.permission)}
        for name,data in files.items():w.write_new(self.issuer_dir/name,data)
        for name in ('issuer.json','tls-ca.pem','credential-ca.pem'):w.write_new(self.selection_dir/name,files[name])
        p=patch.object(enrollment,'issuer_directory',return_value=self.selection_dir);p.start();self.addCleanup(p.stop)
        self.selection=w.digest(s.encode(self.selected));store=Store(self.issuer_dir/'issuer.sqlite',self.selection,True);store.close()
        self.errors=[];self.requests=[];self.server=None;self.thread=None;self.hook=None
        self.start_server();self.addCleanup(self.stop_server)
    def start_server(self):
        ready=threading.Event()
        def run():
            try:
                authority=issuer.Authority(self.issuer_dir,self.tool);store=Store(self.issuer_dir/'issuer.sqlite',self.selection)
                original=store.apply
                def apply(q,*args):
                    self.requests.append(copy.deepcopy(q))
                    try:
                        result=original(q,*args)
                        if self.hook:self.hook(q,store)
                        return result
                    except Exception as e:self.errors.append((type(e).__name__,getattr(e,'reason','redacted')));raise
                store.apply=apply;self.server=issuer.Server(authority,store);ready.set()
                try:self.server.serve()
                finally:store.close()
            except Exception as e:self.errors.append((type(e).__name__,getattr(e,'reason','redacted')));ready.set()
        self.thread=threading.Thread(target=run,daemon=True);self.thread.start();ready.wait(5)
        self.assertIsNotNone(self.server,self.errors)
    def stop_server(self):
        if self.server:self.server.close()
        if self.thread:self.thread.join(6)
    def state(self):
        import sqlite3
        with sqlite3.connect(str(self.issuer_dir/'issuer.sqlite')) as db:
            return s.decode(db.execute('select value from state').fetchone()[0])
    def enroll(self):return w.execute(self.wire(3))
    def reconcile(self):return w.execute(self.wire(4))
    def policy(self,**changes):
        self.permission.update(changes);(self.issuer_dir/'permission.json').write_bytes(s.encode(self.permission))
    def test_real_login_custody_issuance_take_and_read_only_reconciliation(self):
        result=self.enroll();self.assertEqual(result[:2],(5,0),self.errors)
        state=self.state();self.assertEqual(state['phase'],'issued');self.assertTrue(state['slot']['closed'])
        self.assertEqual([q['action'] for q in self.requests],['reserve','issue','take'])
        candidate=s.decode(w.read_file(self.directory/enrollment.CANDIDATE)[0]);self.assertFalse(candidate['enrolled'])
        self.assertEqual(candidate['certificate'],state['slot']['certificate'])
        before=self.snapshot();slot=state['slot'];self.assertEqual(self.reconcile()[:2],(6,0),self.errors)
        self.assertEqual(self.snapshot(),before);self.assertEqual(self.state()['slot'],slot)
        for data,_ in before.values():
            for secret in (self.token.encode(),b'ephemeral-access',b'ephemeral-refresh',b'existing-person'):self.assertNotIn(secret,data)
        self.assertEqual(w.execute(self.wire(1))[:2],(3,0));self.assertEqual(self.enroll()[0],0)
        self.assertTrue(all(w.strict(w.read_file(self.directory/'installation.json')[0])[k] is False for k in w.FLAGS))
    def test_candidate_rejects_certificate_tail_wrong_key_and_expiry(self):
        self.assertEqual(self.enroll()[0],5,self.errors);a=self.state()['slot']
        cert=a['certificate'].encode();ca=w.read_file(self.issuer_dir/'credential-ca.pem')[0]
        for value,key,now in ((cert+b'tail',a['plan']['key'],int(time.time())),
                              (cert,'b'*64,int(time.time())),(cert,a['plan']['key'],a['end'])):
            with self.assertRaises(Exception):credential.check(self.tool,value,ca,key,a['serial'],a['start'],a['end'],now)

    def test_missing_issuer_selection_stops_before_browser(self):
        with patch.object(enrollment,'issuer_directory',return_value=self.root/'absent'),patch.object(login,'browser') as browser:
            self.assertEqual(self.enroll()[0],0);browser.assert_not_called()
        self.assertEqual(self.requests,[])
    def test_no_local_permission_even_for_valid_identity(self):
        self.policy(issue=False);self.assertEqual(self.enroll()[0],0);self.assertEqual(self.state()['phase'],'empty')
        self.assertFalse((self.directory/enrollment.CANDIDATE).exists())
    def test_different_person_and_exact_key_scope_denied(self):
        self.policy(person='b'*64);self.assertEqual(self.enroll()[0],0);self.assertEqual(self.state()['phase'],'empty')
    def test_revocation_after_reservation_fences_without_certificate(self):
        def hook(q,store):
            if q['action']=='reserve':self.policy(issue=False,version=2)
        self.hook=hook;self.assertEqual(self.enroll()[0],0);self.assertEqual(self.state()['phase'],'fenced')
        self.assertFalse(self.state()['slot']['certificate'])
    def test_revocation_after_commit_preserves_effect_without_disclosure(self):
        def hook(q,store):
            if q['action']=='issue':self.policy(issue=False,version=2)
        self.hook=hook;self.assertEqual(self.enroll()[0],0);self.assertEqual(self.state()['phase'],'issued')
        self.assertTrue(self.state()['slot']['certificate']);self.assertFalse((self.directory/enrollment.CANDIDATE).exists())
        self.hook=None;slot=self.state()['slot'];self.assertEqual(self.reconcile()[0],6,self.errors);self.assertEqual(self.state()['slot'],slot)
    def test_lost_issue_reply_never_reissues_and_reconciles_without_certificate(self):
        def hook(q,store):
            if q['action']=='issue':raise OSError('injected lost acknowledgement')
        self.hook=hook;self.assertEqual(self.enroll()[0],0);slot=self.state()['slot'];self.assertTrue(slot['closed'])
        self.hook=None;self.assertEqual(self.enroll()[0],0);self.assertEqual(self.reconcile()[0],6,self.errors)
        self.assertFalse((self.directory/enrollment.CANDIDATE).exists());self.assertEqual(self.state()['slot'],slot)
    def test_fresh_read_permission_required(self):
        self.assertEqual(self.enroll()[0],5,self.errors);self.policy(read=False,version=2)
        slot=self.state()['slot'];self.assertEqual(self.reconcile()[0],0);self.assertEqual(self.state()['slot'],slot)
    def test_changed_profile_and_wrong_endpoint_pin(self):
        selected=dict(self.selected,server_sha256='d'*64)
        (self.selection_dir/'issuer.json').write_bytes(s.encode(selected))
        self.assertEqual(self.enroll()[0],0);self.assertEqual(self.requests,[])
    def test_changed_input_during_login_prevents_any_issuer_request(self):
        self.mutate=lambda:(self.directory/'machine.csr').write_bytes(b'changed')
        self.assertEqual(self.enroll()[0],0);self.assertEqual(self.requests,[])
    def test_replayed_owner_and_saved_login_do_not_issue_again(self):
        self.assertEqual(self.enroll()[0],5,self.errors);q=copy.deepcopy(self.requests[1]);slot=self.state()['slot']
        selected=enrollment.Selection(login.Deployment())
        with self.assertRaises(Exception):s.exchange(selected,q,s.Clock())
        self.assertEqual(self.state()['slot'],slot)
    def test_issuer_independently_verifies_signature_and_custody(self):
        original=s.exchange
        def corrupt(selected,q,clock):
            q=copy.deepcopy(q);q['proof']='A'*342
            return original(selected,q,clock)
        with patch.object(s,'exchange',side_effect=corrupt):self.assertEqual(self.enroll()[0],0)
        self.assertEqual(self.state()['phase'],'empty')
    def test_service_restart_preserves_issued_outcome_and_budget(self):
        self.assertEqual(self.enroll()[0],5,self.errors);before=self.state();self.stop_server();self.server=None;self.start_server()
        self.assertEqual(self.state(),before);self.assertEqual(self.reconcile()[0],6,self.errors)
        self.assertLess(self.state()['work'],before['work'])
    def test_public_report_cannot_resume_or_supply_identity(self):
        w.write_new(self.directory/'login.json',w.canonical({'login_verified':True}))
        self.assertEqual(self.enroll()[0],0);self.assertEqual(self.requests,[])
    def test_canonical_shapes_and_reserved_operations(self):
        for raw in (b'{"schema":1,"schema":1}',b'{"schema":true}',b'{} trailing'):
            with self.assertRaises(Exception):s.plan(s.decode(raw))
        base={k:'a'*64 for k in s.PLAN};base.update(schema=1,operation=True,platform='hosted')
        with self.assertRaises(Exception):s.plan(base)
    def test_independent_token_verification_rejects_signed_request_with_bad_id_signature(self):
        original=s.exchange
        def corrupt(selected,q,clock):
            import preflight as kc
            q=copy.deepcopy(q);parts=q['login']['id_token'].split('.')
            sig=bytearray(kc.unb64(parts[2]));sig[0]^=1;parts[2]=kc.b64(bytes(sig));q['login']['id_token']='.'.join(parts)
            unsigned={k:v for k,v in q.items() if k!='proof'}
            q['proof']=kc.b64(w.openssl(self.tool,['dgst','-sha256','-sign',str(self.directory/'machine.key')],s.proof_message(unsigned)))
            return original(selected,q,clock)
        with patch.object(s,'exchange',side_effect=corrupt):self.assertEqual(self.enroll()[0],0)
        self.assertEqual(self.state()['phase'],'empty')
    def test_operator_revoke_is_serialized_and_preserves_retained_effect(self):
        self.assertEqual(self.enroll()[0],5,self.errors);slot=self.state()['slot']
        issuer.revoke(self.issuer_dir,self.tool)
        self.assertFalse(s.decode(w.read_file(self.issuer_dir/'permission.json')[0])['issue'])
        self.assertEqual(self.reconcile()[0],6,self.errors);self.assertEqual(self.state()['slot'],slot)
    def test_operator_provision_and_install_are_exclusive_and_public_selection_has_no_keys(self):
        from types import SimpleNamespace
        dest=self.root/'operator issuer';subject=self.root/'subject';provider=self.root/'provider'
        w.write_new(subject,b'existing-person');w.write_new(provider,b'operator-selected-provider')
        args=SimpleNamespace(openssl=str(self.tool),deployment=str(self.deployment),installation=str(self.directory),
                             subject_file=str(subject),provider_profile=str(provider),directory=str(dest),port=self.port())
        import deployment
        original=deployment.operator_read
        def public_only(path):
            self.assertNotEqual(path.name,'machine.key')
            return original(path)
        with patch.object(deployment,'operator_read',side_effect=public_only):issuer.provision(args)
        permission=s.decode(w.read_file(dest/'permission.json')[0])
        self.assertEqual(permission['csr'],w.digest(w.read_file(self.directory/'machine.csr')[0]))
        self.assertEqual(permission['draft'],w.digest(w.read_file(self.directory/'installation.json')[0]))
        self.assertEqual({p.name for p in (dest/'selection').iterdir()},{'issuer.json','tls-ca.pem','credential-ca.pem'})
        self.assertEqual(issuer.Authority(dest,self.tool).selected['provider'],w.digest(provider.read_bytes()))
        with self.assertRaises(Exception):issuer.provision(args)
        installed=self.root/'installed'
        with patch.object(enrollment,'issuer_directory',return_value=installed),patch.object(os,'geteuid',return_value=0):
            issuer.install(dest/'selection')
            self.assertEqual(installed.stat().st_mode&0o777,0o755)
            self.assertTrue(all(p.stat().st_mode&0o777==0o644 for p in installed.iterdir()))
            with self.assertRaises(Exception):issuer.install(dest/'selection')
    def test_operator_cli_redacts_unknown_arguments(self):
        import subprocess
        r=subprocess.run([sys.executable,str(Path(issuer.__file__)),'--private-do-not-echo'],capture_output=True,timeout=5)
        self.assertEqual(r.returncode,1);self.assertNotIn(b'private-do-not-echo',r.stdout+r.stderr)
    def test_issuer_refuses_changed_selection_and_boolean_epoch(self):
        profile=dict(self.selected,epoch=True)
        with self.assertRaises(Exception):s.profile(profile,w.read_file(self.selection_dir/'tls-ca.pem')[0])
        (self.issuer_dir/'issuer.json').write_bytes(s.encode(dict(self.selected,epoch=2)))
        self.assertEqual(self.enroll()[0],0);self.assertEqual(self.state()['phase'],'empty')
    def test_frame_truncation_and_bounds(self):
        for raw in (b'',b'\x00',b'\xff'*4,b'\x00\x00\x00\x02{'):
            a,b=socket.socketpair()
            try:
                a.sendall(raw);a.shutdown(socket.SHUT_WR)
                with self.assertRaises(Exception):s.receive(b,s.Clock())
            finally:a.close();b.close()

    def test_embedded_sources_have_no_checkout_dependency(self):
        import subprocess
        root=Path(__file__).resolve().parents[2]
        names=['scripts/keycloak/preflight.py',*[f'scripts/setup/{n}.py' for n in ('hosted','login','issuance','credential','enrollment')], 'scripts/enrollment_provider/common.py','scripts/setup/local_permit.py','scripts/setup/checkpoint.py','scripts/setup/publication.py','scripts/setup/handoff.py','scripts/setup/holder_login.py','scripts/setup/enrollment_pipe.py']
        sources=[(root/p).read_bytes() for p in names];self.assertTrue(all(len(v)*2<100000 for v in sources))
        p=subprocess.run([sys.executable,'-I','-B','-c',(root/'scripts/setup/bootstrap.py').read_text(),'--source-text-v1',*[v.decode() for v in sources]],
                         input=self.wire(1),capture_output=True,timeout=30,cwd='/')
        self.assertEqual(p.returncode,0);self.assertTrue(p.stdout.startswith(w.RMAGIC+self.wire(1)))
        self.assertEqual(int.from_bytes(p.stdout[8+len(self.wire(1)):16+len(self.wire(1))],'little'),3)

class StoreChecks(unittest.TestCase):
    def setUp(self):
        import tempfile
        self.temp=tempfile.TemporaryDirectory(prefix='anka issuer state ');self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name).resolve();self.now=10000;self.tick=10
        self.plan={k:'a'*64 for k in s.PLAN}
        self.plan.update(schema=1,operation=1,platform='hosted',baseline='empty',certificate_until=20000,bytes=100)
        self.owner={k:('%064x'%(i+1)) for i,k in enumerate(sorted(s.BINDING))}
        self.q=dict(schema=1,action='reserve',plan=self.plan,binding=self.owner,
                    base=dict(started=10000,original=w.digest(s.encode(self.owner))),login={'private':'test observation'},csr='test request',proof='test proof')
        self.until=10100;self.version=1;self.active=True
        self.store=Store(self.root/'state.sqlite','a'*64,True,lambda:self.now,lambda:self.tick)
        self.addCleanup(lambda:self.store.close())
    def verify(self,q):return dict(until=self.until,version=self.version,active=self.active,read=q['action']=='query',recheck=lambda:None)
    def call(self,action):
        self.q['action']=action
        return self.store.apply(self.q,self.verify,lambda *a:b'unit-test certificate',lambda *a:None)
    def reopen(self):
        self.store.close();self.store=Store(self.root/'state.sqlite','a'*64,False,lambda:self.now,lambda:self.tick)
    def test_python39_path_api_create_save_load_and_reopen(self):
        import issue_store
        class Python39Path(type(Path())):
            # Python 3.9 has no follow_symlinks keyword on Path.stat. Its
            # lstat uses the separate os.lstat API, unlike newer pathlib.
            def stat(self):return os.stat(self)
            def lstat(self):return os.lstat(self)
        with patch.object(issue_store,'Path',Python39Path):
            path=self.root/'python39.sqlite'
            store=Store(path,'a'*64,True,lambda:self.now,lambda:self.tick)
            try:
                self.assertIsInstance(store.path,Python39Path)
                value=store.load();value['work']-=1;store.save(value)
                self.assertEqual(store.load(),value)
            finally:store.close()
            store=Store(path,'a'*64,False,lambda:self.now,lambda:self.tick)
            try:self.assertEqual(store.load(),value)
            finally:store.close()
    def test_database_symlink_replacement_is_not_followed(self):
        path=self.root/'state.sqlite';saved=self.root/'retained.sqlite'
        path.rename(saved);path.symlink_to(saved)
        before=saved.read_bytes()
        with self.assertRaises(w.Refused):self.store.load()
        with self.assertRaises(w.Refused):self.store.save(dict(schema=1,selection='a'*64,work=1,phase='empty',slot=None,wall=0,version=0))
        self.assertEqual(saved.read_bytes(),before)
    def test_same_bytes_database_replacement_still_refused(self):
        value=self.store.load();path=self.root/'state.sqlite';saved=self.root/'retained.sqlite'
        path.rename(saved);w.write_new(path,saved.read_bytes())
        with self.assertRaises(w.Refused):self.store.load()
        with self.assertRaises(w.Refused):self.store.save(value)
        self.assertEqual(path.read_bytes(),saved.read_bytes())
    def test_original_login_observation_age_is_not_refreshed(self):
        self.call('reserve');self.tick+=5
        with self.assertRaises(Exception):self.call('issue')
        self.assertEqual(self.store.load()['phase'],'fenced')
    def test_exclusive_expiry_and_wall_or_monotonic_rollback(self):
        self.call('reserve');self.now=self.until
        with self.assertRaises(Exception):self.call('issue')
        self.assertEqual(self.store.load()['phase'],'fenced')
        self.now=9999
        with self.assertRaises(Exception):self.store.spend()
    def test_earliest_expiry_and_policy_version_cannot_refresh(self):
        self.call('reserve');self.until+=100;self.call('issue')
        self.assertEqual(self.store.load()['slot']['until'],10100)
        self.version=2
        with self.assertRaises(Exception):self.call('take')
        self.assertEqual(self.store.load()['phase'],'issued');self.assertTrue(self.store.load()['slot']['closed'])
    def test_finite_budget_survives_malformed_requests_and_reopen(self):
        v=self.store.load();v['work']=1;self.store.save(v)
        with self.assertRaises(Exception):self.store.apply({},self.verify,None,None)
        self.reopen();self.assertEqual(self.store.load()['work'],0)
        with self.assertRaises(Exception):self.call('reserve')
    def test_restart_fences_pending_and_preserves_issued(self):
        self.call('reserve');work=self.store.load()['work'];self.reopen()
        self.assertEqual(self.store.load()['phase'],'fenced');self.assertEqual(self.store.load()['work'],work)
        with self.assertRaises(Exception):self.call('issue')
    def test_read_only_query_requires_distinct_reader_and_never_copies_certificate(self):
        self.call('reserve');self.call('issue');self.call('take');slot=self.store.load()['slot']
        with self.assertRaises(Exception):self.call('query')
        self.q['binding']={k:'f'*64 for k in s.BINDING}
        outcome,certificate=self.call('query');self.assertEqual((outcome,certificate),('issued',''))
        self.assertEqual(self.store.load()['slot'],slot)
    def test_missing_retained_outcome_is_unknown_not_negative_commit_proof(self):
        self.q['binding']={k:'f'*64 for k in s.BINDING}
        self.assertEqual(self.call('query'),('unknown',''))
        self.assertIsNone(self.store.load()['slot'])

    def test_changed_token_and_inactive_permission_close_owner(self):
        self.call('reserve');self.q['login']={'private':'replacement'}
        with self.assertRaises(Exception):self.call('issue')
        self.assertEqual(self.store.load()['phase'],'fenced')
    def test_corrupt_database_refuses_without_reinitialization(self):
        self.store.close();(self.root/'state.sqlite').write_bytes(b'corrupt')
        with self.assertRaises(Exception):Store(self.root/'state.sqlite','a'*64)
        self.assertEqual((self.root/'state.sqlite').read_bytes(),b'corrupt')
    def test_process_crashes_around_sqlite_commit(self):
        import subprocess
        self.call('reserve');reserved=self.store.load();self.call('issue');issued=self.store.load()
        script="""
import os,sys
from pathlib import Path
sys.path.insert(0,sys.argv[1]);sys.path.insert(0,sys.argv[2])
import issuance as s
from issue_store import Store
store=Store(Path(sys.argv[3]),'a'*64,wall=lambda:10000,mono=lambda:10)
value=s.decode(Path(sys.argv[4]).read_bytes())
store.checkpoint=lambda point:os._exit(73) if point==sys.argv[5] else None
store.save(value)
raise SystemExit(74)
"""
        root=Path(__file__).resolve().parents[2]
        for phase,value in (('reserved',reserved),('issued',issued)):
            for point in ('before_write','before_commit','after_commit'):
                with self.subTest(phase=phase,point=point):
                    d=self.root/(phase+point);d.mkdir(mode=0o700)
                    store=Store(d/'db','a'*64,True,lambda:10000,lambda:10)
                    if phase=='issued':store.save(reserved)
                    store.close();w.write_new(d/'target',s.encode(value))
                    result=subprocess.run([sys.executable,'-I','-B','-c',script,str(root/'scripts/setup'),str(root/'scripts/keycloak'),str(d/'db'),str(d/'target'),point],capture_output=True,timeout=10)
                    self.assertEqual(result.returncode,73,result.stderr)
                    store=Store(d/'db','a'*64,False,lambda:10000,lambda:10)
                    after=store.load();store.close()
                    expected=('fenced' if phase=='reserved' else 'issued') if point=='after_commit' else ('empty' if phase=='reserved' else 'fenced')
                    self.assertEqual(after['phase'],expected)
                    if after['slot']:self.assertTrue(after['slot']['closed'])

if __name__=='__main__':
    os.umask(0o077);unittest.main(verbosity=2)
