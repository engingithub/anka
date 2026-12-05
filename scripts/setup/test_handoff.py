#!/usr/bin/env python3
"""SU113 live PKCE/issuer/RSA/mTLS/file handoff tests. No Rust or deployed Keycloak."""
import base64
import copy
import hashlib
import importlib.util
import os
from pathlib import Path
import pickle
import ssl
import sys
import time
import unittest
from unittest.mock import patch
from urllib.parse import parse_qs
import test_enrollment as fixture
import hosted as w
import login
import issuance as s
import enrollment
from issue_store import Store

root=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('enrollment_common',root/'scripts/enrollment_provider/common.py')
ep=importlib.util.module_from_spec(spec);sys.modules[spec.name]=ep;spec.loader.exec_module(ep)
import handoff as h


class Checks(fixture.Checks):
    # Inherit fixture helpers, but the gate below selects only SU113 methods.
    def setUp(self):
        super().setUp();self.stop_server();self.server=None
        value=w.strict(w.read_file(self.directory/'installation.json')[0])
        self.route_dir=self.selection_dir/'handoff';self.route_dir.mkdir(mode=0o700)
        person=h.identity_handle(self.profile['issuer'],'existing-person')
        selection=dict(installation=value['installation_id'],bootstrap='1'*64,
                       issuer=h.identity_handle(self.profile['issuer']),provider='2'*64,endpoint='3'*64,
                       epoch=1,client_domain='4'*64,provider_domain='5'*64)
        provider=dict(schema=1,selection=selection,roots={'1'*64:'6'*64},
                      people={person:dict(issuer=selection['issuer'],kind='person')},
                      verifier='7'*64,reader='8'*64,max_calls=128)
        raw=s.encode(provider);self.selected['provider']=w.digest(raw)
        for directory in (self.issuer_dir,self.selection_dir):
            (directory/'issuer.json').write_bytes(s.encode(self.selected))
        self.selection=w.digest(s.encode(self.selected));(self.issuer_dir/'issuer.sqlite').unlink()
        store=Store(self.issuer_dir/'issuer.sqlite',self.selection,True);store.close();self.start_server()
        self.secret=self.root/'resource.secret';w.write_new(self.secret,b'ordinary-client-secret')
        policy=b'{"enrollment_permission":false}'
        p=dict(schema=1,profile=h.PROFILE,issuer_selection=self.selection,
               identity_profile=w.digest(w.canonical(self.profile)),issuer=self.profile['issuer'],
               audience='resource',issuing_client='holder-client',introspection_client='resource',
               introspection_secret_file=str(self.secret),introspection_secret_sha256=w.digest(self.secret.read_bytes()),
               ca_sha256=w.digest((self.f.root/'ca.pem').read_bytes()),policy_sha256=w.digest(policy),
               age_seconds=5,max_bundle_bytes=65536)
        for name,data in {'handoff.json':s.encode(p),'provider.json':raw,'local-policy.json':policy,
                          'ca.pem':(self.f.root/'ca.pem').read_bytes()}.items():w.write_new(self.route_dir/name,data)
        self.f.server.socket.context.verify_mode=ssl.CERT_OPTIONAL
        self.views=[];self.leases=[];self.access_changes={};self.info_changes={}
        self.raw_change=None;self.on_observe=None;self.on_supply=None;self.token_bytes=None;self.peers=[]

    def supply(self,cert,plan,binding,budget):
        self.supplier_binding=copy.deepcopy(binding);self.supplier_plan=copy.deepcopy(plan)
        self.supplier_deadline=budget._source.budget.deadline;self.supplier_work=budget._source.work
        now=int(time.time());self.cert=cert
        claims=dict(iss=self.profile['issuer'],sub='existing-person',aud=['resource'],azp='holder-client',
                    typ='Bearer',iat=now,nbf=now,exp=now+90,
                    cnf={'x5t#S256':fixture.fixture.kc.b64(hashlib.sha256(ssl.PEM_cert_to_DER_cert(cert.decode())).digest())})
        claims.update(self.access_changes);kc=fixture.fixture.kc
        encode=lambda value:kc.b64(w.canonical(value))
        raw=(encode(dict(alg='RS256',typ='JWT',kid='key-1'))+'.'+encode(claims)).encode()
        signature=w.openssl(self.tool,['dgst','-sha256','-sign',str(self.f.issuer)],raw)
        self.token_bytes=raw+b'.'+kc.b64(signature).encode()
        if self.raw_change:self.token_bytes=self.raw_change(self.token_bytes)
        self.f.server.info=dict(claims,active=True,client_id='holder-client',token_type='Bearer')
        self.f.server.info.update(self.info_changes)
        def observe():
            path,auth,body,peer=self.f.server.requests[-1]
            self.assertTrue(path.endswith('/protocol/openid-connect/token/introspect'))
            self.assertEqual(auth,'Basic '+base64.b64encode(b'resource:ordinary-client-secret').decode())
            self.assertEqual(parse_qs(body.decode()),{'token':[self.token_bytes.decode()],'token_type_hint':['access_token']})
            self.assertEqual(peer,ssl.PEM_cert_to_DER_cert(cert.decode()));self.peers.append(peer)
            if self.on_observe:self.on_observe()
        self.f.server.callback=observe
        if self.on_supply:self.on_supply()
        return self.token_bytes

    def consume(self,proposal):
        self.leases.append(proposal);self.views.append(proposal.inspect())

    def run_private(self,consumer=None):
        self.adapter=h.Adapter(self.supply,consumer or self.consume,runtime=self.runtime)
        self.continuation=enrollment.Continuation(handoff=self.adapter)
        return login.login(self.directory,w.digest(self.runtime.read_bytes()),self.tool,self.continuation)

    def refused(self):
        with self.assertRaises(Exception):self.run_private()
        self.assertEqual(self.views,[])
        if self.requests:
            state=self.state();self.assertEqual(state['phase'],'issued');self.assertTrue(state['slot']['closed'])
        self.assertTrue(all(w.strict(w.read_file(self.directory/'installation.json')[0])[k] is False for k in w.FLAGS))

    def test_su113_live_take_constructs_exact_ie110_proposal(self):
        self.run_private();v=self.views[0];t=v['intent'];n=t['candidate'];sel=self.adapter.route.selection
        ep.intent(t,sel)
        self.assertEqual(n['person'],h.identity_handle(self.profile['issuer'],'existing-person'))
        self.assertNotEqual(n['person'],self.supplier_plan['person'])
        self.assertEqual(t['provider'],sel['provider']);self.assertNotEqual(t['provider'],self.selected['provider'])
        self.assertEqual(n['credential'],w.digest(ssl.PEM_cert_to_DER_cert(self.cert.decode())))
        self.assertEqual(n['bundle'],w.digest(s.encode(v['bundle'])))
        self.assertEqual(t['transaction'],self.supplier_plan['transaction']);self.assertIsNone(t['baseline'])
        self.assertEqual(v['binding'],self.supplier_binding);self.assertEqual(v['deadline'],self.supplier_deadline)
        self.assertLess(v['remaining_work'],self.supplier_work);self.assertEqual(v['phase'],'open')
        self.assertEqual([q['action'] for q in self.requests],['reserve','issue','take'])
        self.assertEqual(len(self.peers),1);self.assertTrue(self.state()['slot']['closed'])
        for raw,_ in self.snapshot().values():
            self.assertNotIn(self.token_bytes,raw);self.assertNotIn(b'ordinary-client-secret',raw)
        self.assertFalse(w.strict(w.read_file(self.directory/'installation.json')[0])['enrolled'])
        with self.assertRaises(w.Refused):self.leases[0].inspect()

    def test_su113_mapping_matches_existing_ie110_full_string_encoding(self):
        spec=importlib.util.spec_from_file_location('ie_candidate',root/'scripts/boot/enrollment.py')
        ie=importlib.util.module_from_spec(spec);spec.loader.exec_module(ie)
        for issuer,subject in [('https://example/realms/r','a:b'),('https://example/realms/r:a','b'),('https://example/realms/r','Türkçe')]:
            self.assertEqual(h.identity_handle(issuer,subject),ie.identity_handle(issuer,subject))
            self.assertEqual(h.identity_handle(issuer),ie.identity_handle(issuer))
        self.assertNotEqual(h.identity_handle('a','bc'),h.identity_handle('ab','c'))

    def test_su113_missing_route_stops_before_login_or_issuance(self):
        (self.route_dir/'handoff.json').unlink()
        with patch.object(login,'browser') as browser:self.refused();browser.assert_not_called()
        self.assertEqual(self.requests,[])

    def test_su113_provider_file_pin_substitution_stops_before_network(self):
        p=self.route_dir/'provider.json';v=s.decode(p.read_bytes());v['selection']['epoch']=2;p.write_bytes(s.encode(v))
        with patch.object(login,'browser') as browser:self.refused();browser.assert_not_called()
        self.assertEqual(self.requests,[])

    def test_su113_route_rejects_duplicate_json(self):
        p=self.route_dir/'handoff.json';p.write_bytes(b'{"schema":1,"schema":1}')
        self.refused();self.assertEqual(self.requests,[])

    def test_su113_missing_supplier_is_not_a_public_report(self):
        for supplier in (None,{},dict(identity_verified=True),b'token'):
            with self.assertRaises(w.Refused):h.Adapter(supplier,self.consume)
        with self.assertRaises(w.Refused):enrollment.Continuation(True,handoff=h.Adapter(self.supply,self.consume))

    def test_su113_callback_result_copy_is_not_authority(self):
        def consumer(p):
            v=p.inspect();v['intent']['candidate']['person']='a'*64
            self.assertNotEqual(p.inspect()['intent']['candidate']['person'],v['intent']['candidate']['person'])
            for operation in (copy.copy,copy.deepcopy,pickle.dumps):
                with self.assertRaises(TypeError):operation(p)
            self.consume(p)
        self.run_private(consumer)
        with self.assertRaises(w.Refused):self.adapter.finish(self.continuation,{},b'',{})

    def test_su113_saved_candidate_cannot_reopen_handoff(self):
        self.assertEqual(self.enroll()[0],5);slot=self.state()['slot']
        self.f.server.callback=self.exchange
        self.refused();self.assertEqual(self.state()['slot'],slot);self.assertIsNone(self.token_bytes)

    def test_su113_route_same_bytes_replacement_during_introspection_denies(self):
        def replace():
            p=self.route_dir/'local-policy.json';raw=p.read_bytes();p.rename(self.route_dir/'old-policy');w.write_new(p,raw)
        self.on_observe=replace;self.refused();self.assertEqual(len(self.peers),1)

    def test_su113_machine_replacement_during_introspection_denies(self):
        def replace():
            p=self.directory/'machine.pub';raw=p.read_bytes();p.unlink();w.write_new(p,raw)
        self.on_observe=replace;self.refused()

    def test_su113_secret_change_during_supplier_denies(self):
        self.on_supply=lambda:self.secret.write_bytes(b'changed-secret')
        self.refused();self.assertEqual(self.peers,[])

    def test_su113_original_deadline_never_resets(self):
        def expire():self.continuation.budget.deadline=self.continuation.budget.mono_fn()
        self.on_supply=expire;self.refused();self.assertEqual(self.peers,[])

    def test_su113_supplier_cannot_refill_work(self):
        self.on_supply=lambda:setattr(self.continuation.clock,'work',64)
        self.refused();self.assertEqual(self.peers,[])

    def test_su113_consumer_cannot_extend_original_deadline(self):
        def consumer(p):
            self.consume(p);self.continuation.budget.deadline+=60
        with self.assertRaises(w.Refused):self.run_private(consumer)
        self.assertTrue(self.state()['slot']['closed'])
        with self.assertRaises(w.Refused):self.leases[0].inspect()

    def test_su113_exhausted_work_cannot_be_refilled(self):
        self.on_supply=lambda:setattr(self.continuation.clock,'work',0)
        self.refused();self.assertEqual(self.peers,[])

    def test_su113_original_login_clock_rollback_denies(self):
        def rollback():self.continuation.budget.wall_fn=lambda:0
        self.on_supply=rollback;self.refused()

    def test_su113_late_access_observation_is_not_refreshed(self):
        def late():
            original=self.continuation.budget.mono_fn
            self.continuation.budget.mono_fn=lambda:original()+5
        self.on_observe=late;self.refused()

    def test_su113_consumer_failure_preserves_retained_issuer_effect(self):
        def consumer(p):self.consume(p);raise RuntimeError('fixture failure')
        with self.assertRaises(RuntimeError):self.run_private(consumer)
        self.assertEqual(self.state()['phase'],'issued');self.assertTrue(self.state()['slot']['closed'])
        with self.assertRaises(w.Refused):self.leases[0].inspect()
        self.assertFalse((self.directory/enrollment.CANDIDATE).exists())

    def test_su113_consumer_cannot_extend_token_ceiling(self):
        self.access_changes={'exp':int(time.time())+20}
        def consumer(p):
            self.consume(p);v=self.views[-1]
            self.assertEqual(v['until'],self.access_changes['exp'])
            self.continuation.budget.wall_fn=lambda:v['until']
            with self.assertRaises(Exception):p.inspect()
        with self.assertRaises(Exception):self.run_private(consumer)
        self.assertTrue(self.state()['slot']['closed'])

    def test_su113_runtime_same_bytes_replacement_denies_before_proposal(self):
        def replace():
            raw=self.runtime.read_bytes();self.runtime.unlink();w.write_new(self.runtime,raw)
        self.on_observe=replace;self.refused()

    def test_su113_source_clock_and_config_survive_handoff(self):
        self.run_private();v=self.views[0]
        self.assertEqual(v['start'],self.continuation.budget.login_started_tick)
        self.assertEqual(v['wallfloor'],self.continuation.budget.login_started_wall)
        self.assertEqual(v['config']['snapshot'],v['intent']['candidate']['bundle'])
        self.assertEqual(v['size'],len(s.encode(v['bundle'])))
        self.assertLessEqual(v['config']['age'],5)
        self.assertIs(self.leases[0]._clock,self.continuation.clock)

    def test_su113_exhaustion_inside_consumer_denies_completion(self):
        def consumer(p):
            self.consume(p);self.continuation.clock.work=0
        with self.assertRaises(w.Refused):self.run_private(consumer)
        self.assertTrue(self.state()['slot']['closed'])
        with self.assertRaises(w.Refused):self.leases[0].inspect()

    def test_su113_stale_or_unopened_source_cannot_invoke_adapter(self):
        adapter=h.Adapter(self.supply,self.consume,runtime=self.runtime)
        source=enrollment.Continuation(handoff=adapter)
        with self.assertRaises(w.Refused):adapter.finish(source,{},b'',{})
        self.assertTrue(adapter.used);self.assertEqual(self.requests,[])

    def test_su113_route_bounds_and_unknown_fields_fail_before_login(self):
        path=self.route_dir/'handoff.json';original=s.decode(path.read_bytes())
        for change in ({'age_seconds':True},{'age_seconds':6},{'max_bundle_bytes':65537},
                       {'max_bundle_bytes':0},{'schema':True},{'caller_verified':True},
                       {'issuer':'https://foreign.invalid/realms/x'}):
            path.write_bytes(s.encode(dict(original,**change)));self.refused()
            self.assertEqual(self.requests,[])

    def test_su113_public_secret_permissions_refused_before_login(self):
        self.secret.chmod(0o644);self.refused();self.assertEqual(self.requests,[])

    def test_su113_symbolic_secret_path_refused_before_login(self):
        saved=self.secret.with_name('retained-secret');self.secret.rename(saved);self.secret.symlink_to(saved)
        self.refused();self.assertEqual(self.requests,[])

    def test_su113_bundle_limit_never_returns_partial_proposal(self):
        path=self.route_dir/'handoff.json';value=s.decode(path.read_bytes());value['max_bundle_bytes']=1
        path.write_bytes(s.encode(value));self.refused();self.assertEqual(len(self.peers),1)

    def test_su113_introspection_nonboolean_active_refused(self):
        self.info_changes={'active':1};self.refused()

    def test_su113_bad_signature_never_introspects(self):
        self.raw_change=lambda raw:raw[:-1]+(b'A' if raw[-1:]!=b'A' else b'B')
        self.refused();self.assertEqual(self.peers,[])

    def test_su113_inactive_identity_does_not_construct_proposal(self):
        self.info_changes={'active':False};self.refused();self.assertEqual(len(self.peers),1)

    def test_su113_introspection_must_correlate_the_same_token(self):
        self.info_changes={'sub':'different-person'};self.refused();self.assertEqual(len(self.peers),1)


def claim_test(changes):
    def test(self):self.access_changes=changes();self.refused();self.assertEqual(self.peers,[])
    return test
for name,changes in {
    'wrong_issuer':lambda:{'iss':'https://foreign.invalid/realms/x'},
    'wrong_subject':lambda:{'sub':'other-person'},
    'wrong_client':lambda:{'azp':'other-client'},
    'wrong_audience':lambda:{'aud':['other-resource']},
    'wrong_holder':lambda:{'cnf':{'x5t#S256':'A'*43}},
    'id_token_type':lambda:{'typ':'ID'},
    'boolean_expiry':lambda:{'exp':True},
    'expired_token':lambda:{'exp':int(time.time())},
    'future_issued':lambda:{'iat':int(time.time())+30},
    'old_issued':lambda:{'iat':1},
    'future_notbefore':lambda:{'nbf':int(time.time())+30},
}.items():setattr(Checks,'test_su113_'+name,claim_test(changes))

if __name__=='__main__':
    os.umask(0o077)
    suite=unittest.TestSuite(Checks(name) for name in unittest.defaultTestLoader.getTestCaseNames(Checks) if name.startswith('test_su113_'))
    raise SystemExit(not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful())
