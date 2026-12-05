#!/usr/bin/env python3
"""RM118 durable provider migration and hostile scope tests; no Rust."""
import copy
import unittest
from unittest.mock import patch
from test_boot_authority import Checks as Fixture, h, Store
from common import hash_value
import runtime_policy

class Checks(Fixture):
    def migration(self, fence=True):
        if self.s.load()['boot_lane']['serial']==0:self.ticket=self.reserve()
        if fence:
            # apply() uses the fixture's fixed self.now. Startup must observe
            # that same clock, even if real execution crosses a second boundary.
            with patch('store.time.time',return_value=self.now):self.s.startup()
        state=self.s.load();b=state['boot_lane'];g=copy.deepcopy(b['grant'])
        m=dict(schema=1,profile=runtime_policy.PROFILE,origin=h('runtime'),previous=g['runtime'],next=h('successor'+str(state['version'])),
               record=hash_value(state['record']),policy=g['policy'],version=state['version'],serial=b['serial'],attempts=state['attempts'],
               lane=hash_value(b),selection=h('installed-tree'))
        g.update(runtime=m['next'],policy=h('new-policy'+str(state['version'])),expected_version=state['version'],first=self.now,until=self.now+120)
        return dict(migration=m,grant=g)

    def test_migration_retains_identity_attempt_and_history(self):
        q=self.migration();before=self.s.load();self.assertEqual(self.call('boot-migrate',q,'admin')['status'],'runtime_migrated')
        after=self.s.load()
        for key in ('record','last','serial','boot','attempts'):self.assertEqual(after[key],before[key])
        self.assertEqual(after['version'],before['version']+1)
        self.assertEqual(after['runtime_history'],[dict(migration=q['migration'],lane=before['boot_lane'])])
        self.assertIsNone(after['boot_lane']['slot']);self.assertEqual(after['boot_lane']['serial'],1)
        self.assertEqual(self.call('boot-consume',dict(ticket=self.ticket))['status'],'denied')
        self.assertEqual(self.call('boot-inspect',dict(record=hash_value(after['record']),runtime=q['migration']['previous']))['status'],'denied')
        self.assertEqual(self.call('boot-migrate',q,'admin')['status'],'denied')
        self.assertEqual(len(self.s.load()['runtime_history']),1)

    def test_migration_pending_attempt_denied_without_implicit_fence(self):
        q=self.migration(False);before=self.s.load()['boot_lane']
        self.assertEqual(self.call('boot-migrate',q,'admin')['reason'],'runtime_attempt_pending')
        self.assertEqual(self.s.load()['boot_lane'],before)

    def test_migration_roles_and_each_binding_rejected(self):
        q=self.migration();old=self.s.load()['boot_lane']
        for peer in ('caller','reader','verifier','foreign'):
            self.assertEqual(self.call('boot-migrate',q,peer)['status'],'denied')
        for key in q['migration']:
            bad=copy.deepcopy(q);value=bad['migration'][key]
            bad['migration'][key]=True if type(value) is int else ('changed' if key=='profile' else h('wrong-'+key))
            # origin and selected tree are host-authenticated bindings, not values
            # the provider can reconstruct. Test those in the embedded policy.
            if key in ('origin','selection'):continue
            self.assertEqual(self.call('boot-migrate',bad,'admin')['status'],'denied',key)
        self.assertEqual(self.s.load()['boot_lane'],old)

    def test_migration_cannot_change_images_or_enrollment(self):
        q=self.migration()
        for key in ('record','bootstrap','target','runtime','expected_version','first','until'):
            bad=copy.deepcopy(q)
            if key=='record':bad['grant'][key]['credential']=h('other')
            elif key in ('bootstrap','target'):bad['grant'][key]['artifact']+=1
            elif key=='runtime':bad['grant'][key]=h('other')
            elif key=='expected_version':bad['grant'][key]+=1
            elif key=='first':bad['grant'][key]=self.now+1
            else:bad['grant'][key]=self.now
            self.assertEqual(self.call('boot-migrate',bad,'admin')['status'],'denied',key)
        self.assertNotIn('runtime_history',self.s.load())

    def test_migration_direct_regrant_cannot_bypass_history(self):
        q=self.migration()
        self.assertEqual(self.call('boot-grant',q['grant'],'admin')['reason'],'runtime_migration_required')
        self.assertNotIn('runtime_history',self.s.load())

    def test_migration_revocation_cannot_be_silently_reversed(self):
        q=self.migration();self.call('revoke',dict(expected_version=2),'admin')
        self.assertEqual(self.call('boot-migrate',q,'admin')['status'],'denied')
        self.assertFalse(self.s.load()['boot_lane']['active'])

    def test_migration_fresh_reservation_advances_and_rejects_retired_nonce(self):
        q=self.migration();self.call('boot-migrate',q,'admin');m=q['migration'];g=q['grant']
        body=dict(record=m['record'],runtime=m['next'],policy=g['policy'],image=g['target_hash'],bootstrap=g['bootstrap_hash'],
                  nonce=self.ticket['nonce'],incarnation=h('new incarnation'),version=3,serial=2,until=self.now+90)
        self.assertEqual(self.call('boot-reserve',body)['reason'],'retired_boot_attempt')
        body['nonce']=h('new nonce');r=self.call('boot-reserve',body);self.assertEqual(r['status'],'boot_reserved')
        self.assertEqual(self.call('boot-consume',dict(ticket=r['ticket']))['status'],'boot_consumed')
        self.assertEqual(self.s.load()['attempts'],1);self.assertEqual(self.s.load()['boot'],2)

    def test_migration_consumed_attempt_stays_consumed_in_history(self):
        self.ticket=self.reserve();self.call('boot-consume',dict(ticket=self.ticket))
        q=self.migration();self.call('boot-migrate',q,'admin');s=self.s.load()
        self.assertEqual(s['attempts'],1);self.assertEqual(s['runtime_history'][0]['lane']['slot']['phase'],'consumed')

    def test_migration_lost_commit_reply_keeps_one_effect(self):
        q=self.migration()
        def boundary(name):
            if name=='after_commit':raise OSError('lost reply')
        with patch.object(self.s,'boundary',side_effect=boundary):
            with self.assertRaises(OSError):self.call('boot-migrate',q,'admin')
        self.s.close();self.s=Store(self.path,self.c)
        self.assertEqual(len(self.s.load()['runtime_history']),1)
        self.assertEqual(self.call('boot-migrate',q,'admin')['status'],'denied')
        self.assertEqual(len(self.s.load()['runtime_history']),1)

    def test_migration_bounded_history_is_never_pruned(self):
        # Deterministically reproduce a later wall-clock second; do not depend
        # on SQLite speed or where this test starts within a real second.
        with patch('store.time.time',return_value=self.now+1):
            for _ in range(16):
                q=self.migration();self.assertEqual(self.call('boot-migrate',q,'admin')['status'],'runtime_migrated')
        self.assertEqual(self.s.load()['wall'],self.now)
        history=self.s.load()['runtime_history'];q=self.migration()
        self.assertEqual(self.call('boot-migrate',q,'admin')['reason'],'runtime_history_capacity')
        self.assertEqual(self.s.load()['runtime_history'],history)

if __name__=='__main__':
    names=[n for n in Checks.__dict__ if n.startswith('test_migration_')]
    raise SystemExit(not unittest.TextTestRunner(verbosity=2).run(unittest.TestSuite(Checks(n) for n in names)).wasSuccessful())
