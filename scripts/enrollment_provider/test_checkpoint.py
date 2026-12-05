#!/usr/bin/env python3
"""Read-only provider checkpoint serialization, full-width bindings and roles."""
import copy
import os
import unittest
from test_provider import DurableChecks,config,h,proposal
from common import MAX
class Checks(DurableChecks):
    def body_checkpoint(self):return dict(intent=self.t,binding={k:h(k) for k in ('nonce','owner','incarnation','query')},expected_version=self.s.load()['version'])
    def read_checkpoint(self,body=None,peer='reader',now=None):return self.call('checkpoint',body or self.body_checkpoint(),peer,now)
    def test_checkpoint_snapshot_does_not_change_any_database_byte(self):
        before=self.path.read_bytes();r=self.read_checkpoint()
        self.assertEqual(r,dict(status='checkpoint',record=None,root=self.c['selection']['bootstrap'],version=0,serial=0,epoch=1,pending=False,observed=self.now,until=self.now+5))
        self.assertEqual(before,self.path.read_bytes())
    def test_checkpoint_reader_role_required_and_denial_is_read_only(self):
        before=self.path.read_bytes()
        for peer in ('caller','admin','verifier'):
            self.assertEqual(self.read_checkpoint(peer=peer)['status'],'denied');self.assertEqual(before,self.path.read_bytes())
    def test_checkpoint_full_width_binding_and_strict_shapes(self):
        for key,value in [('owner',1),('incarnation',True),('query','0'*64),('nonce','bad')]:
            b=self.body_checkpoint();b['binding'][key]=value
            self.assertEqual(self.read_checkpoint(b)['status'],'denied')
        b=self.body_checkpoint();b['binding']['session']=b['binding'].pop('nonce')
        self.assertEqual(self.read_checkpoint(b)['status'],'denied')
    def test_checkpoint_boolean_version_and_unknown_fields_rejected(self):
        b=self.body_checkpoint();b['expected_version']=False;self.assertEqual(self.read_checkpoint(b)['status'],'denied')
        b=self.body_checkpoint();b['grant']=True;self.assertEqual(self.read_checkpoint(b)['status'],'denied')
    def test_checkpoint_empty_record_does_not_prove_uncommitted(self):
        self.authorize();self.call('reserve',self.body());r=self.read_checkpoint()
        self.assertIsNone(r['record']);self.assertTrue(r['pending']);self.assertEqual(r['serial'],1)
        self.assertNotIn('uncommitted',r.values())
    def test_checkpoint_revocation_changes_version_and_stale_read_denies(self):
        self.authorize();old=self.body_checkpoint();self.call('revoke',{'expected_version':1},'admin')
        self.assertEqual(self.read_checkpoint(old)['status'],'denied')
        self.assertEqual(self.read_checkpoint()['version'],2)
    def test_checkpoint_actual_committed_record_is_returned_without_republication(self):
        self.authorize();self.call('reserve',self.body());self.call('commit',self.body())
        before=self.path.read_bytes();r=self.read_checkpoint();self.assertEqual(r['record'],self.t['candidate'])
        self.assertFalse(r['pending']);self.assertEqual(before,self.path.read_bytes())
    def test_checkpoint_clock_rollback_refuses_without_mutation(self):
        before=self.path.read_bytes()
        with self.assertRaises(Exception):self.read_checkpoint(now=self.now-1)
        self.assertEqual(before,self.path.read_bytes())
    def test_checkpoint_reader_does_not_refill_spent_work_or_calls(self):
        self.authorize(work=2);self.call('reserve',self.body());self.call('commit',self.body())
        before=self.s.load();self.read_checkpoint();self.read_checkpoint();self.assertEqual(before,self.s.load())
if __name__=='__main__':
    os.umask(0o077)
    suite=unittest.TestSuite(Checks(n) for n in unittest.defaultTestLoader.getTestCaseNames(Checks) if n.startswith('test_checkpoint_'))
    raise SystemExit(not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful())
