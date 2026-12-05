#!/usr/bin/env python3
"""HB117 actual enrollment/machine mTLS/SQLite boot authority; Rust peer modeled."""
import copy
import os
from pathlib import Path
import struct
import time
import unittest
from unittest.mock import patch
import test_publication as fixture
import boot_worker as target
import hosted as w
import common as ep

class Checks(fixture.Checks):
    def setUp(self):
        super().setUp();self.assertEqual(self.run_publication()[:2],(12,0))
        self.boot_root=self.root/'boot-selection';self.boot_root.mkdir(mode=0o700)
        receipt=ep.parse((self.directory/'enrollment.receipt').read_bytes());state=self.provider_state()
        ca=(self.f.root/'ca.pem').read_bytes();w.write_new(self.boot_root/'ca.pem',ca)
        self.p=dict(schema=1,profile=target.PROFILE,record=receipt['record'],runtime=w.digest(self.runtime.read_bytes()),selection=self.cfg['selection'],address='127.0.0.1',hostname='localhost',port=self.service.address[1],ca=dict(path=str(self.boot_root/'ca.pem'),sha256=w.digest(ca)),dependencies=[])
        for index,name in enumerate(('bootstrap','target')):
            path=self.boot_root/name;path.mkdir(mode=0o700);raw=(name.encode()+b' image ')*100
            m=dict(anchor=1,installation=1,artifact=100+index*100,generation=1,role=2,profile=1,size=len(raw),image=101+index*100,metadata=102+index*100,dependencies=103+index*100,provenance=104+index*100)
            w.write_new(path/'artifact.bytes',raw);w.write_new(path/'artifact.record',b'fixture ledger');w.write_new(path/'module.aom',b'fixture module')
            self.p[name]=dict(path=str(path),manifest=m,sha256=w.digest(raw));self.p['dependencies'].append(dict(path=str(path/'module.aom'),sha256=w.digest(b'fixture module')))
        target.validate(self.p);w.write_new(self.boot_root/'boot.json',ep.canonical(self.p))
        q=patch.object(target,'root',return_value=self.boot_root);q.start();self.addCleanup(q.stop)
        self.g=dict(record=self.p['record'],runtime=self.p['runtime'],bootstrap=self.p['bootstrap']['manifest'],bootstrap_hash=self.p['bootstrap']['sha256'],target=self.p['target']['manifest'],target_hash=self.p['target']['sha256'],policy=ep.hash_value(self.p),first=int(time.time()),until=int(time.time())+120,work=1000,attempt_limit=8,expected_version=state['version'])
        self.db_apply('boot-grant',self.g,self.cfg['roots'][self.cfg['selection']['bootstrap']])
        self.session=None;self.addCleanup(lambda:self.session.close() if self.session else None)
    def db_apply(self,action,body,peer):
        db=fixture.fixture.provider_store.Store(self.db,self.cfg)
        try:return db.apply(dict(action=action,body=body),peer,now=int(time.time()))
        finally:db.close()
    def start(self,n=71):
        self.session=target.Session(self.directory,self.runtime,bytes([n])*32);self.seq=0;return self.session
    def call(self,op):
        self.seq+=1;q=bytes([op])+struct.pack('<Q',self.seq)+self.session.nonce;r=self.session.step(q);self.assertEqual(r[:41],q);self.assertEqual(len(r),57);return r
    def test_boot_real_enrolled_machine_reserve_consume_and_fresh_process(self):
        browsers=self.events.count('login_browser');s=self.start();self.assertTrue(s.initial().startswith(b'HB117B1\0'))
        self.call(1);self.call(2);self.call(3);self.call(4)
        with self.assertRaises(ep.Refused):self.call(2)
        self.assertEqual(self.provider_state()['attempts'],1);s.close();self.start(72);self.call(2)
        self.assertEqual(self.provider_state()['attempts'],2);self.assertEqual(self.events.count('login_browser'),browsers)
    def test_boot_missing_enrollment_receipt_never_reserves(self):
        (self.directory/'enrollment.receipt').unlink();before=self.provider_state()
        with self.assertRaises(Exception):self.start()
        self.assertEqual(self.provider_state(),before)
    def test_boot_changed_runtime_denied_before_provider(self):
        self.runtime.write_bytes(b'changed');before=self.provider_state()
        with self.assertRaises(Exception):self.start()
        self.assertEqual(self.provider_state(),before)
    def test_boot_changed_selected_dependency_denies_before_consume(self):
        self.start();(self.boot_root/'target/module.aom').write_bytes(b'changed')
        with self.assertRaises(Exception):self.call(2)
        self.assertEqual(self.provider_state()['attempts'],0)
    def test_boot_revocation_after_consume_denies_fresh_admission(self):
        self.start();self.call(2);version=self.provider_state()['version']
        self.db_apply('revoke',dict(expected_version=version),self.cfg['roots'][self.cfg['selection']['bootstrap']])
        with self.assertRaises(Exception):self.call(4)
        self.assertEqual(self.provider_state()['attempts'],1)
    def test_boot_nonce_sequence_and_extra_fields_are_rejected(self):
        self.start()
        for raw in (b'',bytes([1])+struct.pack('<Q',1)+bytes([72])*32,bytes([1])+struct.pack('<Q',2)+self.session.nonce):
            with self.assertRaises(Exception):self.session.step(raw)
        self.assertEqual(self.provider_state()['attempts'],0)
    def test_boot_original_deadline_and_clock_rollback(self):
        self.start();self.session.last_wall+=10
        with self.assertRaises(Exception):self.call(2)
        self.assertEqual(self.provider_state()['attempts'],0)
    def test_boot_profile_scope_and_types_are_exact(self):
        for change in ({'schema':True},{'port':True},{'address':'example.com'},{'extra':1}):
            with self.subTest(change=change),self.assertRaises(Exception):target.validate(dict(self.p,**change))

if __name__=='__main__':
    os.umask(0o077)
    names=[n for n in unittest.defaultTestLoader.getTestCaseNames(Checks) if n.startswith('test_boot_')]
    raise SystemExit(not unittest.TextTestRunner(verbosity=2).run(unittest.TestSuite(Checks(n) for n in names)).wasSuccessful())
