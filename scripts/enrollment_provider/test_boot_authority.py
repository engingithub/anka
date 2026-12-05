#!/usr/bin/env python3
"""Durable boot transitions with actual SQLite; no Rust execution."""
import copy
import unittest
from test_provider import DurableChecks, h, Store, MAX
from common import hash_value

class Checks(DurableChecks):
    def setUp(self):
        super().setUp();self.authorize();self.call('reserve',self.body());self.call('commit',self.body())
        m=dict(anchor=10,installation=20,artifact=900,generation=3,role=2,profile=1,size=5000,image=901,metadata=902,dependencies=903,provenance=904)
        self.grant=dict(record=self.t['candidate'],runtime=h('runtime'),bootstrap=m,bootstrap_hash=h('bootstrap'),target=dict(m,artifact=1900),target_hash=h('image'),policy=h('boot-policy'),first=self.now,until=self.now+120,work=64,attempt_limit=4,expected_version=1)
        self.assertEqual(self.call('boot-grant',self.grant,'admin')['status'],'boot_granted')
    def reserve(self,n=1):
        g=self.grant
        b=dict(record=hash_value(g['record']),runtime=g['runtime'],policy=g['policy'],image=g['target_hash'],bootstrap=g['bootstrap_hash'],nonce=h('nonce'+str(n)),incarnation=h('incarnation'+str(n)),version=2,serial=n,until=self.now+90)
        r=self.call('boot-reserve',b);self.assertEqual(r['status'],'boot_reserved',r);return r['ticket']
    def test_boot_one_use_and_fresh_process(self):
        t=self.reserve();r=self.call('boot-consume',dict(ticket=t));self.assertEqual(r['status'],'boot_consumed')
        self.assertEqual(self.call('boot-consume',dict(ticket=t))['status'],'denied')
        self.s.close();self.s=Store(self.path,self.c);self.s.startup()
        self.assertEqual(self.call('boot-current',dict(ticket=t))['status'],'boot_current')
        u=self.reserve(2);self.assertEqual(self.call('boot-current',dict(ticket=t))['status'],'denied')
        self.assertEqual(self.call('boot-consume',dict(ticket=u))['status'],'boot_consumed')
        self.assertEqual(self.s.load()['attempts'],2)
    def test_boot_restart_fences_reserved_without_refund(self):
        t=self.reserve();before=self.s.load()['boot_lane'];self.s.startup();after=self.s.load()['boot_lane']
        self.assertEqual(after['remaining'],before['remaining']);self.assertEqual(after['serial'],before['serial'])
        self.assertEqual(self.call('boot-consume',dict(ticket=t))['status'],'denied')
    def test_boot_scope_high_bits_and_boolean_ticket_rejected(self):
        t=self.reserve()
        for k in t:
            bad=copy.deepcopy(t);bad[k]=True if k in ('serial','version') else ('a' if t[k][0]!='a' else 'b')+t[k][1:]
            self.assertEqual(self.call('boot-consume',dict(ticket=bad))['status'],'denied',k)
        self.assertEqual(self.call('boot-consume',dict(ticket=t))['status'],'boot_consumed')
    def test_boot_revoke_retains_consumed_effect(self):
        t=self.reserve();self.call('boot-consume',dict(ticket=t));self.call('revoke',dict(expected_version=2),'admin')
        self.assertEqual(self.call('boot-current',dict(ticket=t))['status'],'denied');self.assertEqual(self.s.load()['attempts'],1)
    def test_boot_only_enrolled_machine_and_root_can_use_roles(self):
        self.assertEqual(self.call('boot-grant',dict(self.grant,expected_version=2))['status'],'denied')
        t=self.reserve()
        for p in ('admin','verifier','reader','foreign'):
            self.assertEqual(self.call('boot-consume',dict(ticket=t),p)['status'],'denied')
    def test_boot_exclusive_deadline_and_original_budget(self):
        t=self.reserve();self.assertEqual(self.call('boot-consume',dict(ticket=t),now=self.now+90)['status'],'denied')
        self.assertEqual(self.s.load()['boot_lane']['remaining'],62)
    def test_boot_inspection_is_readonly_and_not_consumption(self):
        before=self.path.read_bytes();r=self.call('boot-inspect',dict(record=hash_value(self.grant['record']),runtime=self.grant['runtime']))
        self.assertEqual(r['status'],'boot_selection');self.assertEqual(before,self.path.read_bytes());self.assertEqual(self.s.load()['attempts'],0)
    def test_boot_operator_regrant_preserves_sequence(self):
        self.reserve();g=dict(self.grant,expected_version=2);self.assertEqual(self.call('boot-grant',g,'admin')['serial'],1)
    def test_boot_unknown_fields_spend_work(self):
        t=self.reserve();before=self.s.load()['boot_lane']['remaining'];self.call('boot-consume',dict(ticket=t,extra=True))
        self.assertEqual(self.s.load()['boot_lane']['remaining'],before-1)

if __name__=='__main__':
    names=[n for n in unittest.defaultTestLoader.getTestCaseNames(Checks) if n.startswith('test_boot_')]
    raise SystemExit(not unittest.TextTestRunner(verbosity=2).run(unittest.TestSuite(Checks(n) for n in names)).wasSuccessful())
