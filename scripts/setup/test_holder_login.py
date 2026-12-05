#!/usr/bin/env python3
"""SU113 registered PKCE/mTLS supplier, actual sockets/crypto/issuer; synthetic IdP."""
import copy
import hashlib
import os
from pathlib import Path
import socket
import sys
import ssl
import threading
import time
import unittest
from unittest.mock import patch
from urllib.parse import parse_qs, urlencode, urlsplit
import test_handoff as fixture
import hosted as w
import login
import enrollment
import issuance as s
import holder_login as target
import handoff_operator as operator
kc=fixture.fixture.fixture.kc

class Checks(fixture.Checks):
    def setUp(self):
        super().setUp()
        self.holder_profile=dict(schema=1,profile=target.PROFILE,client_id='holder-client',redirect_port=self.port())
        w.write_new(self.route_dir/'holder-login.json',s.encode(self.holder_profile))
        self.events=[];self.holder_id_changes={};self.holder_access_changes={};self.holder_callback_changes={}
        self.holder_mutate=None;self.interaction_error=False;self.bad_signature=False;self.bad_access=False
        self.exchanges=0;self.holder_nonce=None;self.held_access=None
    def fake_browser(self,url,budget):
        q=parse_qs(urlsplit(url).query)
        if q['client_id']==['anka-setup']:
            super().fake_browser(url,budget)
            self.first_auth=copy.deepcopy(self.auth);self.first_info=copy.deepcopy(self.f.server.info)
            self.events.append('login_browser');return
        self.events.append('holder_browser')
        self.assertEqual(q['prompt'],['none']);self.assertEqual(q['max_age'],[str(login.SECONDS)])
        self.assertNotIn('id_token_hint',q);self.assertNotIn('login_hint',q)
        self.assertEqual(q['client_id'],['holder-client']);self.assertEqual(q['scope'],['openid'])
        self.assertEqual(q['code_challenge_method'],['S256'])
        self.holder_auth=q;self.holder_nonce=q['nonce'][0]
        reply=dict(code='holder-single-use-code',state=q['state'][0],iss=self.profile['issuer'])
        if self.interaction_error:reply=dict(error='login_required',state=q['state'][0],iss=self.profile['issuer'])
        reply.update(self.holder_callback_changes)
        port=self.holder_profile['redirect_port']
        raw=('GET '+login.CALLBACK+'?'+urlencode(reply)+' HTTP/1.1\r\nHost: 127.0.0.1:'+str(port)+'\r\n\r\n').encode()
        self.f.server.callback=self.token_exchange
        def send():
            try:
                with socket.create_connection(('127.0.0.1',port),timeout=3) as c:c.sendall(raw);c.recv(4096)
            except OSError:pass
        t=threading.Thread(target=send,daemon=True);self.threads.append(t);t.start()
    def token_exchange(self):
        path,auth,body,peer=self.f.server.requests[-1]
        if path.endswith('/introspect'):
            self.events.append('introspection')
            self.assertEqual(parse_qs(body.decode())['token'],[self.held_access])
            self.assertEqual(peer,self.holder_peer)
            self.f.server.info=dict(self.access_claims,active=True,client_id='holder-client',token_type='Bearer')
            self.f.server.info.update(self.info_changes)
            return
        q=parse_qs(body.decode())
        if q['client_id']==['anka-setup']:
            self.events.append('first_token');self.auth=self.first_auth
            super().exchange();self.f.server.info=self.first_info;return
        self.exchanges+=1;self.events.append('holder_token');self.holder_peer=peer
        self.assertIsNone(auth);self.assertIsNotNone(peer)
        self.assertEqual(set(q),{'grant_type','client_id','code','redirect_uri','code_verifier'})
        self.assertEqual(q['grant_type'],['authorization_code']);self.assertEqual(q['code'],['holder-single-use-code'])
        self.assertEqual(q['redirect_uri'],self.holder_auth['redirect_uri'])
        self.assertEqual(kc.b64(hashlib.sha256(q['code_verifier'][0].encode()).digest()),self.holder_auth['code_challenge'][0])
        state=self.state();self.assertEqual(state['phase'],'issued');self.assertTrue(state['slot']['closed'])
        self.assertEqual(peer,ssl.PEM_cert_to_DER_cert(state['slot']['certificate']))
        now=int(time.time())
        self.access_claims=dict(iss=self.profile['issuer'],sub='existing-person',aud=['resource'],azp='holder-client',
                                typ='Bearer',iat=now,nbf=now,exp=now+90,cnf={'x5t#S256':kc.b64(hashlib.sha256(peer).digest())})
        self.access_claims.update(self.holder_access_changes)
        self.held_access=self.f.token(claims=self.access_claims)
        if self.bad_access:
            a=self.held_access.split('.');sig=bytearray(kc.unb64(a[-1]));sig[0]^=1;a[-1]=kc.b64(sig);self.held_access='.'.join(a)
        claims=dict(iss=self.profile['issuer'],sub='existing-person',aud='holder-client',azp='holder-client',
                    iat=now,exp=now+90,auth_time=now,nonce=self.holder_nonce,
                    at_hash=kc.b64(hashlib.sha256(self.held_access.encode()).digest()[:16]))
        claims.update(self.holder_id_changes)
        token=self.f.token(claims=claims)
        if self.bad_signature:
            a=token.split('.');sig=bytearray(kc.unb64(a[-1]));sig[0]^=1;a[-1]=kc.b64(sig);token='.'.join(a)
        self.f.server.info=dict(id_token=token,access_token=self.held_access,token_type='Bearer',refresh_token='discard-this-refresh')
        if self.holder_mutate:self.holder_mutate()
    def registered(self):return w.execute(self.wire(5))
    def denied(self):
        r=self.registered();self.assertEqual(r[0],0,r)
        self.assertFalse(w.strict((self.directory/'installation.json').read_bytes())['enrolled'])
        self.assertFalse((self.directory/enrollment.CANDIDATE).exists())
        return r
    def test_supplier_real_code_before_issuance_mtls_after_take(self):
        r=self.registered();self.assertEqual(r[:2],(9,0),self.errors)
        self.assertEqual(self.events,['login_browser','holder_browser','first_token','holder_token','introspection'])
        self.assertEqual([q['action'] for q in self.requests],['reserve','issue','take'])
        for raw,_ in self.snapshot().values():
            for token in (b'holder-single-use-code',b'discard-this-refresh',self.held_access.encode()):self.assertNotIn(token,raw)
        self.assertFalse(w.strict((self.directory/'installation.json').read_bytes())['enrolled'])
        self.assertFalse(s.decode((self.directory/enrollment.CANDIDATE).read_bytes())['enrolled'])
        before=self.snapshot();self.assertEqual(self.registered()[0],0);self.assertEqual(self.snapshot(),before)
        self.assertEqual(self.exchanges,1)
    def test_supplier_interaction_required_never_falls_back_or_issues(self):
        self.interaction_error=True;self.denied();self.assertEqual(self.requests,[]);self.assertEqual(self.exchanges,0)
    def test_supplier_wrong_callback_state_never_redeems(self):
        self.holder_callback_changes={'state':'substitution'};self.denied();self.assertEqual(self.requests,[])
    def test_supplier_wrong_callback_issuer_never_redeems(self):
        self.holder_callback_changes={'iss':'https://foreign.invalid/realms/x'};self.denied();self.assertEqual(self.requests,[])
    def test_supplier_busy_port_does_not_issue(self):
        with socket.socket() as sock:
            sock.bind(('127.0.0.1',self.holder_profile['redirect_port']));sock.listen(1)
            self.denied();self.assertEqual(self.requests,[]);self.assertEqual(self.events,['login_browser'])
    def test_supplier_missing_profile_precedes_browser(self):
        (self.route_dir/'holder-login.json').unlink();self.denied();self.assertEqual(self.events,[])
    def test_supplier_rejects_unknown_profile_before_browser(self):
        p=dict(self.holder_profile,token_file='not-allowed');(self.route_dir/'holder-login.json').write_bytes(s.encode(p))
        self.denied();self.assertEqual(self.events,[])
    def test_supplier_changed_profile_after_redemption_fences(self):
        self.holder_mutate=lambda:(self.route_dir/'holder-login.json').write_bytes(b'changed')
        self.denied();self.assertEqual(self.exchanges,1);self.assertTrue(self.state()['slot']['closed'])
    def test_supplier_bad_id_signature_never_introspects(self):
        self.bad_signature=True;self.denied();self.assertNotIn('introspection',self.events)
    def test_supplier_bad_access_signature_never_introspects(self):
        self.bad_access=True;self.denied();self.assertNotIn('introspection',self.events)
    def test_supplier_inactive_token_no_proposal(self):
        self.info_changes={'active':False};self.denied();self.assertIn('introspection',self.events)
    def test_supplier_saved_candidate_cannot_enter(self):
        self.assertEqual(self.enroll()[0],5);before=self.snapshot()
        self.assertEqual(self.registered()[0],0);self.assertEqual(self.snapshot(),before);self.assertEqual(self.exchanges,0)
    def test_supplier_close_erases_code_and_prevents_call(self):
        x=target.Supplier();x.code='ephemeral';x.verifier='ephemeral';x.close()
        self.assertIsNone(x.code);self.assertIsNone(x.verifier)
        with self.assertRaises(w.Refused):x(b'',{},{},None)
    def test_supplier_consumer_rejects_public_report(self):
        for value in ({'phase':'open'}, {'identity_verified':True}, b'wire',None):
            with self.assertRaises(w.Refused):target.Consumer()(value)
    def test_supplier_original_budget_expires_during_redemption(self):
        # No fresh clock: a late response must fail against the original login window.
        original=target.Supplier.__call__
        def late(x,*args):
            x.source.budget.deadline=x.source.budget.mono_fn()
            return original(x,*args)
        with patch.object(target.Supplier,'__call__',late):self.denied()
        self.assertTrue(self.state()['slot']['closed']);self.assertEqual(self.exchanges,0)

    def stage_route(self):
        output=self.root/'staged-handoff'
        operator.stage(output,self.route_dir/'provider.json',self.route_dir/'local-policy.json',
                       self.secret,'holder-client','resource',self.holder_profile['redirect_port'])
        return output
    def test_supplier_operator_stage_has_no_network_or_secret_copy(self):
        out=self.stage_route();self.assertEqual(set(p.name for p in out.iterdir()),set(operator.NAMES))
        for p in out.iterdir():
            self.assertEqual(p.stat().st_mode&0o777,0o600)
            self.assertNotIn(b'ordinary-client-secret',p.read_bytes())
        self.assertEqual(self.requests,[]);self.assertEqual(self.events,[])
        with self.assertRaises(FileExistsError):self.stage_route()
    def test_supplier_operator_install_is_exclusive(self):
        out=self.stage_route();before={p.name:p.read_bytes() for p in self.route_dir.iterdir()}
        with patch.object(operator.os,'geteuid',return_value=0):
            with self.assertRaises(FileExistsError):operator.install(out)
        self.assertEqual({p.name:p.read_bytes() for p in self.route_dir.iterdir()},before)
    def test_supplier_operator_install_then_registered_runtime(self):
        out=self.stage_route()
        for p in self.route_dir.iterdir():p.unlink()
        self.route_dir.rmdir()
        with patch.object(operator.os,'geteuid',return_value=0):operator.install(out)
        self.assertEqual(self.registered()[:2],(9,0),self.errors)
    def test_supplier_operator_malformed_input_creates_no_output(self):
        (self.route_dir/'provider.json').write_bytes(b'{}')
        with self.assertRaises(Exception):self.stage_route()
        self.assertFalse((self.root/'staged-handoff').exists())
    def test_supplier_operator_cli_redacts_unknown_secret_argument(self):
        import subprocess
        result=subprocess.run([sys.executable,str(Path(operator.__file__)),'stage','--private-do-not-echo'],
                              stdout=subprocess.PIPE,stderr=subprocess.PIPE)
        self.assertEqual(result.returncode,1);self.assertNotIn(b'private-do-not-echo',result.stdout+result.stderr)
    def test_supplier_replay_after_failed_redemption_is_terminal(self):
        original=target.Supplier.__call__;seen=[]
        def capture(x,*args):
            seen.append(x)
            return original(x,*args)
        self.bad_signature=True
        with patch.object(target.Supplier,'__call__',capture):self.denied()
        self.assertEqual(len(seen),1);self.assertTrue(seen[0].used)
        self.assertIsNone(seen[0].code);self.assertIsNone(seen[0].verifier)
        with self.assertRaises(w.Refused):original(seen[0],b'',{},{},None)
        self.assertEqual(self.exchanges,1)

def claim_test(changes,access=False):
    def test(self):
        if access:self.holder_access_changes=changes()
        else:self.holder_id_changes=changes()
        self.denied();self.assertEqual(self.exchanges,1);self.assertNotIn('introspection',self.events)
    return test
for name,changes in {
    'nonce':lambda:{'nonce':'wrong'}, 'subject':lambda:{'sub':'other-person'},
    'audience':lambda:{'aud':'other-client'},'auth_time':lambda:{'auth_time':0},
    'expiry':lambda:{'exp':int(time.time())},'at_hash':lambda:{'at_hash':'wrong'},
}.items():setattr(Checks,'test_supplier_bad_id_'+name,claim_test(changes))
for name,changes in {
    'holder':lambda:{'cnf':{'x5t#S256':'A'*43}}, 'bearer':lambda:{'cnf':{}},
    'subject':lambda:{'sub':'other-person'},'audience':lambda:{'aud':['other']},
}.items():setattr(Checks,'test_supplier_bad_access_'+name,claim_test(changes,True))
if __name__=='__main__':
    os.umask(0o077)
    suite=unittest.TestSuite(Checks(n) for n in unittest.defaultTestLoader.getTestCaseNames(Checks) if n.startswith('test_supplier_'))
    raise SystemExit(not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful())
