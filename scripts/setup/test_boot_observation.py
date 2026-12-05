#!/usr/bin/env python3
"""Deterministic HB117 observation/cache boundary tests; no services or Rust."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'enrollment_provider'))
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'keycloak'))
import struct
import unittest
from unittest.mock import patch, Mock
import boot_worker as worker
import common as ep

class Checks(unittest.TestCase):
    def setUp(self):
        self.wall=100;self.tick=10.;self.calls=[];self.reply_until=105
        self.session=worker.Session.__new__(worker.Session)
        s=self.session;s.nonce=b'N'*32;s.sequence=0;s.phase='consumed';s.cached=None;s.until=220;s.ticket={'fixture':'same-ticket'}
        s.check=lambda:self.wall
        def request(action,body):
            self.calls.append(action)
            return dict(status='boot_current',ticket=s.ticket,observed=self.wall,until=self.reply_until)
        s.request=request
        self.clock=patch.object(worker.time,'monotonic',side_effect=lambda:self.tick);self.clock.start();self.addCleanup(self.clock.stop)
    def step(self,op=3):
        s=self.session;reply=s.step(bytes([op])+struct.pack('<Q',s.sequence+1)+s.nonce)
        return struct.unpack('<2Q',reply[41:])
    def test_next_second_preserves_provider_window(self):
        self.session.check=Mock(side_effect=[100,100,101])
        observed,until=self.step()
        self.assertEqual((observed,until),(101,105))
        self.assertLess(observed,until) # old clamp returns (101,101)
    def test_parent_receiving_after_second_boundary_is_still_current(self):
        observed,until=self.step();parent_wall=101
        self.assertLessEqual(observed,parent_wall);self.assertLess(parent_wall,until)
        self.assertLessEqual(until,observed+5)
    def test_cache_never_slides_original_provider_expiry(self):
        self.step();self.tick+=.1;self.wall=101
        self.assertEqual(self.step(),(101,105));self.assertEqual(len(self.calls),1)
        self.assertEqual(self.session.cached,(10.25,105))
    def test_monotonic_cache_boundary_refreshes(self):
        self.step();self.tick=10.249;self.step();self.assertEqual(len(self.calls),1)
        self.tick=10.25;self.step();self.assertEqual(len(self.calls),2)
    def test_force_current_does_not_use_cache(self):
        self.step();self.step(4);self.assertEqual(self.calls,['boot-current','boot-current'])
    def test_expired_provider_reply_is_refused(self):
        self.reply_until=100
        with self.assertRaises(ep.Refused):self.step()
    def test_expiry_during_final_check_is_refused(self):
        self.session.check=Mock(side_effect=[100,100,105])
        with self.assertRaises(ep.Refused):self.step()
    def test_provider_cannot_extend_attempt_deadline(self):
        self.session.until=103
        with self.assertRaises(ep.Refused):self.step()
        self.reply_until=103;self.assertEqual(self.step(),(100,103))
    def test_expired_cache_does_not_replay_when_provider_denies(self):
        self.step();self.wall=105;self.tick=10.1
        self.session.request=lambda *args:dict(status='denied',reason='revoked')
        with self.assertRaises(ep.Refused):self.step()

if __name__=='__main__':unittest.main(verbosity=2)
