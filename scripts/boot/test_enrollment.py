#!/usr/bin/env python3
"""IE110 actual files/private pipes and local real RSA/mTLS observations. No Rust."""
import copy
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import struct
import subprocess
import sys
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[2]
def module(name,path):
    spec=importlib.util.spec_from_file_location(name,path)
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
b=module('ie110_br_fixtures',ROOT/'scripts/boot/test_readiness.py')
w=module('ie110_worker',ROOT/'scripts/boot/enrollment.py')

class Checks(unittest.TestCase):
    fixture_class=b.Checks
    def setUp(self):
        self.f=self.fixture_class();self.f.setUp();self.addCleanup(self.f.doCleanups)
        self.root=self.f.root
        self.path=self.root/'enrollment.json'
        self.m={'schema':1,'operation':'enroll','bootstrap':'22'*32,'provider':'33'*32,'transaction':'44'*32,
            'baseline':None,'readiness_manifest':str(self.f.path),'readiness_sha256':self.f.pin.hex(),
            'candidate':{'installation':self.f.m['installation'],'revision':1,'root':'22'*32,'issuer':'55'*32,
                'trust':'66'*32,'credential':'77'*32,'policy':'88'*32,'bundle':self.f.pin.hex(),'person':'99'*32,'platform':1}}
        self.save()
    def save(self,raw=None):
        raw=json.dumps(self.m).encode() if raw is None else raw
        self.path.write_bytes(raw);self.path.chmod(0o600);self.pin=hashlib.sha256(raw).digest()
    def request(self,kind=0,binding=w.ZERO):
        words=(0,0,0,0) if kind==0 else (1,1,2,3)
        raw=b'IE110Q1\0'+struct.pack('<4Q',*words)+(w.ZERO if kind==0 else b'\x11'*32)+self.pin+binding
        for path in (self.path,self.f.runtime):
            v=os.fsencode(path);raw+=len(v).to_bytes(4,'little')+v
        return raw
    def result(self,raw=None):
        raw=self.request() if raw is None else raw
        reply=w.execute(raw,b.w,b.p)
        self.assertEqual(len(reply),8+len(raw)+w.PAYLOAD)
        self.assertEqual(reply[:8],b'IE110R1\0');self.assertEqual(reply[8:8+len(raw)],raw)
        payload=reply[-w.PAYLOAD:]
        return struct.unpack('<9Q',payload[:72]),payload[264:296],reply
    def test_actual_files_and_explicit_missing_identity_supplier(self):
        words,binding,_=self.result();self.assertEqual(words[:2],(1,0))
        self.assertEqual(self.result(self.request(1,binding))[0][:2],(2,7))
        self.assertEqual(self.path.read_bytes(),json.dumps(self.m).encode())
    def test_wrong_pin_and_unknown_public_verdict_fields_reject(self):
        self.pin=b'\x44'*32;self.assertEqual(self.result()[0][0],0)
        self.m['approved']=True;self.save();self.assertEqual(self.result()[0][0],0)
    def test_every_request_truncation_tail_and_reserved_kind_reject(self):
        raw=self.request()
        for end in range(len(raw)):
            with self.assertRaises(Exception):w.request(raw[:end])
        with self.assertRaises(Exception):w.request(raw+b'x')
        with self.assertRaises(Exception):w.request(raw[:8]+struct.pack('<Q',2)+raw[16:])
    def test_duplicate_json_bool_revision_and_native_profile_reject(self):
        self.save(b'{"schema":1,"schema":1}');self.assertEqual(self.result()[0][0],0)
        self.m['candidate']['revision']=True;self.save();self.assertEqual(self.result()[0][0],0)
        self.m['candidate']['revision']=1;self.m['candidate']['platform']=2;self.save();self.assertEqual(self.result()[0][0],0)
    def test_wrong_candidate_bundle_and_installation_reject(self):
        for name in ('bundle','installation','root'):
            old=self.m['candidate'][name];self.m['candidate'][name]='aa'*32;self.save()
            self.assertEqual(self.result()[0][0],0);self.m['candidate'][name]=old
    def test_symlink_fifo_and_public_candidate_reject(self):
        self.path.chmod(0o644);self.assertEqual(self.result()[0][0],0)
        original=self.path;alias=self.root/'alias';alias.symlink_to(original);self.path=alias
        self.assertEqual(self.result()[0][0],0)
        fifo=self.root/'fifo';os.mkfifo(fifo,0o600);self.path=fifo;self.assertEqual(self.result()[0][0],0)
    def test_changed_selected_file_and_same_bytes_replacement_reject(self):
        _,binding,_=self.result()
        raw=self.f.runtime.read_bytes();self.f.runtime.unlink();self.f.runtime.write_bytes(raw);self.f.runtime.chmod(0o600)
        self.assertEqual(self.result(self.request(1,binding))[0][0],0)
    def test_changed_candidate_during_observation_rejects(self):
        _,binding,_=self.result()
        def change(*_):
            self.path.write_bytes(b'changed');return 2,7
        with patch.object(w,'observe',side_effect=change):
            self.assertEqual(self.result(self.request(1,binding))[0][0],0)
    def test_rotation_shapes_recovery_and_overflow(self):
        base=copy.deepcopy(self.m['candidate'])
        for op in ('rotate-credential','recover-credential'):
            self.m['operation']=op;self.m['baseline']=copy.deepcopy(base)
            self.m['candidate']=dict(base,revision=2,credential='ab'*32,bundle='ac'*32)
            w.shape(self.m,b.w)
            self.m['candidate']['root']='ad'*32
            with self.assertRaises(Exception):w.shape(self.m,b.w)
        self.m['operation']='rotate-trust';self.m['candidate']=dict(base,revision=2,trust='ab'*32,root='ad'*32,bundle='ac'*32)
        w.shape(self.m,b.w)
        self.m['baseline']['revision']=2**64-1;self.m['candidate']['revision']=0
        with self.assertRaises(Exception):w.shape(self.m,b.w)
    def test_private_pipe_exact_echo_and_no_raw_exception(self):
        raw=self.request();source=(ROOT/'scripts/boot/enrollment.py').read_text()
        source+='\nraise SystemExit(main(bytes.fromhex('+repr((ROOT/'scripts/boot/readiness.py').read_bytes().hex())+'),bytes.fromhex('+repr((ROOT/'scripts/keycloak/preflight.py').read_bytes().hex())+')))'
        r=subprocess.run([sys.executable,'-I','-c',source],input=raw,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=15)
        self.assertEqual(r.returncode,0);self.assertEqual(r.stderr,b'');self.assertEqual(r.stdout,w.execute(raw,b.w,b.p))
        with patch.object(w,'load',side_effect=RuntimeError('private-text-do-not-echo')):
            self.assertNotIn(b'private-text-do-not-echo',w.execute(raw,b.w,b.p))
    def test_model_age_and_total_reply_limits_narrow_hosted_profile(self):
        self.f.m['age_seconds']=6;self.f.save();self.m['readiness_sha256']=self.f.pin.hex();self.m['candidate']['bundle']=self.f.pin.hex();self.save()
        self.assertEqual(self.result()[0][0],0)
    def test_issuer_and_subject_hashes_use_unambiguous_full_strings(self):
        self.assertNotEqual(w.identity_handle('ab','c'),w.identity_handle('a','bc'))
        self.assertNotEqual(w.identity_handle('issuer'),w.identity_handle('issuer',''))

class IdentityChecks(Checks):
    fixture_class=b.IdentityChecks
    @classmethod
    def setUpClass(cls):b.IdentityChecks.setUpClass()
    @classmethod
    def tearDownClass(cls):b.IdentityChecks.tearDownClass()
    def setUp(self):
        super().setUp()
        policy={'schema':1,'installation':self.f.m['installation'],'scope':self.f.m['scope'],
                'revision':self.f.m['revision'],'live_admission':False,'boot_authorized':False}
        path=self.root/'policy.json';path.write_bytes(json.dumps(policy).encode());path.chmod(0o600)
        self.f.file('local_policy',path,7,True);self.f.save()
        config=self.f.fixture.config
        self.m['readiness_sha256']=self.f.pin.hex()
        self.m['candidate'].update(bundle=self.f.pin.hex(),issuer=w.identity_handle(config['issuer']),
            person=w.identity_handle(config['issuer'],self.f.m['identity']['subject']),
            credential=self.f.m['identity']['holder_sha256'],
            trust=next(x['sha256'] for x in self.f.m['files'] if x['id']=='ca_file'),
            policy=hashlib.sha256(path.read_bytes()).hexdigest())
        self.save()
    def test_real_identity_keypair_and_policy_still_cannot_enroll(self):
        _,binding,_=self.result()
        with patch.dict(os.environ):words,_,reply=self.result(self.request(1,binding))
        self.assertEqual(words[:2],(2,3));self.assertEqual(len(self.f.fixture.server.requests),1)
        self.assertNotIn(self.f.fixture.raw_token.encode(),reply)
    def test_substituted_person_holder_and_trust_reject_before_network(self):
        for field in ('person','credential','trust','issuer','policy'):
            old=self.m['candidate'][field];self.m['candidate'][field]='ab'*32;self.save()
            _,binding,_=self.result()
            with patch.dict(os.environ):self.assertEqual(self.result(self.request(1,binding))[0][0],0)
            self.m['candidate'][field]=old
        self.assertEqual(self.f.fixture.server.requests,[])
    def test_mid_introspection_file_change_denies(self):
        _,binding,_=self.result();self.f.fixture.server.callback=lambda:self.f.runtime.write_bytes(b'changed')
        with patch.dict(os.environ):self.assertEqual(self.result(self.request(1,binding))[0][0],0)
    def test_real_inactive_identity_is_not_local_authority(self):
        _,binding,_=self.result();self.f.fixture.server.info={'active':False}
        with patch.dict(os.environ):self.assertEqual(self.result(self.request(1,binding))[0][0],0)
    def test_real_mismatched_replacement_key_rejected(self):
        # Fixture configuration paths may use macOS /var aliases. Inventory paths
        # are canonical. Resolve the selected key before locating its inventory
        # entry, otherwise its old hash silently survives the fixture mutation.
        alias=self.root/'identity-directory-alias'
        alias.symlink_to(self.f.fixture.path.parent, target_is_directory=True)
        for config_path in (self.f.fixture.path, alias/self.f.fixture.path.name):
            with self.subTest(directory_alias=config_path.parent==alias):
                config=b.p.load_config(config_path,b.p.Inputs())
                key=Path(config['holder_key_file']).resolve(strict=True)
                entries=[f for f in self.f.m['files'] if f['path']==str(key)]
                self.assertEqual(len(entries),1,'selected key must match exactly one inventory entry')
                original=key.read_bytes()
                try:
                    # A different real RSA key, with the original holder cert.
                    key.write_bytes((self.f.fixture.root/'other.key').read_bytes())
                    entries[0]['sha256']=hashlib.sha256(key.read_bytes()).hexdigest()
                    self.f.save();self.m['readiness_sha256']=self.f.pin.hex()
                    self.m['candidate']['bundle']=self.f.pin.hex();self.save()
                    words,binding,_=self.result()
                    self.assertEqual(words[:2],(1,0),'structural snapshot must succeed before the keypair probe')
                    self.assertNotEqual(binding,w.ZERO)
                    with patch.dict(os.environ):
                        self.assertEqual(self.result(self.request(1,binding))[0][0],0)
                    self.assertEqual(self.f.fixture.server.requests,[],'mismatched key must fail before introspection')
                finally:
                    key.write_bytes(original)

if __name__=='__main__':
    suite=unittest.defaultTestLoader.loadTestsFromTestCase(Checks)
    suite.addTests(IdentityChecks(n) for n in IdentityChecks.__dict__ if n.startswith('test_'))
    raise SystemExit(not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful())
