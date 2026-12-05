#!/usr/bin/env python3
"""Full-width setup bindings through existing EP110 mutation, journal and recovery."""
import copy
import os
import unittest
from test_provider import DurableChecks,TransportChecks,Owner,h,Store
from common import binding,fresh_owner,Refused

def wide(n=1):return {k:h(k+str(n)) for k in ('nonce','owner','incarnation','query')}
class Durable(DurableChecks):
    def setUp(self):super().setUp();self.b=wide()
    def test_wide_grant_observe_reserve_commit_and_reopen(self):
        self.authorize();body=self.body();self.call('reserve',body);self.assertEqual(self.call('commit',body)['status'],'committed')
        self.s.close();self.s=Store(self.path,self.c)
        self.assertEqual(self.s.load()['slot']['binding'],self.b)
        q=dict(intent=self.t,binding=self.b,reader=wide(2),serial=1,version=1)
        self.assertEqual(self.call('query',q,'reader')['status'],'committed')
    def test_wide_no_high_bits_truncated_or_ignored(self):
        self.authorize();self.call('reserve',self.body())
        for k in ('nonce','owner','incarnation','query'):
            b=self.body();b['binding']=dict(self.b);b['binding'][k]=b['binding'][k][:-1]+('f' if b['binding'][k][-1]!='f' else 'e')
            self.assertEqual(self.call('commit',b)['status'],'denied')
        self.assertIsNone(self.s.load()['record'])
    def test_wide_mixed_legacy_and_setup_fields_reject(self):
        for key,value in [('owner',1),('incarnation',True),('nonce','0'*64)]:
            b=wide();b[key]=value
            with self.assertRaises(Refused):binding(b)
        b=wide();b['session']=b['nonce']
        with self.assertRaises(Refused):binding(b)
        b=wide();b['session']=b.pop('nonce')
        with self.assertRaises(Refused):binding(b)
    def test_wide_replay_reader_must_be_distinct(self):
        self.authorize();self.call('reserve',self.body());self.call('commit',self.body())
        q=dict(intent=self.t,binding=self.b,reader=self.b,serial=1,version=1)
        self.assertEqual(self.call('query',q,'reader')['status'],'denied')
        self.assertFalse(fresh_owner(dict(self.b,owner=h('new')),self.b))
    def test_wide_revocation_between_reserve_and_commit_denies(self):
        self.authorize();self.call('reserve',self.body());self.call('revoke',{'expected_version':1},'admin')
        self.assertEqual(self.call('commit',self.body())['status'],'denied');self.assertIsNone(self.s.load()['record'])
class Transport(TransportChecks):
    def test_wide_real_mtls_immutable_journal_commit_and_reader(self):
        self.b=wide();self.start();self.auth();path=self.journal()
        owner=Owner(self.client(),self.t,self.b,1,1,path);before=path.read_bytes()
        self.assertEqual(owner.step('reserve')['status'],'reserved');self.assertEqual(owner.step('commit')['status'],'committed')
        self.assertEqual(path.read_bytes(),before)
        with self.assertRaises(Refused):owner.step('commit')
        q=dict(intent=self.t,binding=self.b,reader=wide(2),serial=1,version=1)
        self.assertEqual(self.client('reader').request('query',q)['status'],'committed')
    def test_wide_real_revocation_preserves_baseline_and_readonly_fence(self):
        self.b=wide();self.start();self.auth();owner=Owner(self.client(),self.t,self.b,1,1,self.journal())
        owner.step('reserve');self.client('admin').request('revoke',{'expected_version':1})
        with self.assertRaises(Refused):owner.step('commit')
        self.assertEqual(owner.phase,'closed')
        self.client('admin').request('fence',{'serial':1})
        q=dict(intent=self.t,binding=self.b,reader=wide(2),serial=1,version=2)
        self.assertEqual(self.client('reader').request('query',q)['status'],'uncommitted')
if __name__=='__main__':
    os.umask(0o077)
    suite=unittest.TestSuite(C(n) for C in (Durable,Transport) for n in unittest.defaultTestLoader.getTestCaseNames(C) if n.startswith('test_wide_'))
    raise SystemExit(not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful())
