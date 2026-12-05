#!/usr/bin/env python3
"""Real live setup continuation through the private wire, with a protocol peer.
Rust execution remains a separate laptop gate; this peer is not an authorizer.
"""
import copy
import os
import socket
import struct
import threading
import unittest
from unittest.mock import patch
import test_holder_login as fixture
import enrollment_pipe as target
import hosted as w
import holder_login
import handoff

class Checks(fixture.Checks):
    def setUp(self):
        super().setUp();self.packet_change=None;self.receipt_change=None;self.after_ack=None
        self.packets=[];self.peer_errors=[];self.consumer=None
    def run_pipe(self):
        worker,parent=socket.socketpair();worker.settimeout(5);parent.settimeout(5)
        self.addCleanup(worker.close);self.addCleanup(parent.close)
        nonce=bytes([42])*32
        def take(n):
            b=b''
            while len(b)<n:
                a=parent.recv(n-len(b))
                if not a:raise EOFError()
                b+=a
            return b
        def read():
            n=struct.unpack('<I',take(4))[0];self.assertLessEqual(n,target.LIMIT);return take(n)
        def send(b):parent.sendall(struct.pack('<I',len(b))+b)
        def peer():
            try:
                first=read();self.packets.append(first)
                self.assertEqual(len(first),getattr(self,'expected_packet',640));self.assertEqual(first[:40],b'SH113P1\0'+nonce)
                ack=b'SH113A1\0'+first+struct.pack('<Q',struct.unpack_from('<Q',first,64)[0]-1)
                if self.packet_change:ack=self.packet_change(ack)
                send(ack)
                if self.after_ack:self.after_ack()
                second=read();self.packets.append(second)
                self.assertEqual(struct.unpack_from('<Q',second,40)[0],2)
                remaining=struct.unpack_from('<Q',second,64)[0]-(4 if len(second)==888 else 2 if len(second)==744 else 1)
                reply=b'SH113C1\0'+second+struct.pack('<Q',remaining)
                if self.receipt_change:reply=self.receipt_change(reply)
                send(reply);parent.shutdown(socket.SHUT_WR)
            except (OSError,EOFError):pass
            except BaseException as e:self.peer_errors.append(e)
            finally:parent.close()
        thread=threading.Thread(target=peer,daemon=True);thread.start()
        self.consumer=target.Consumer(nonce,worker.fileno(),worker.fileno())
        try:
            with patch.object(w,'HANDOFF_CONSUMER',self.consumer):result=self.registered()
        finally:worker.close();thread.join(6)
        self.assertFalse(thread.is_alive());self.assertEqual(self.peer_errors,[])
        return result
    def test_pipe_live_proposal_round_trip_preserves_binding_and_budget(self):
        self.assertEqual(self.run_pipe()[:2],(9,0),self.errors);self.assertTrue(self.consumer.checked)
        a,b=self.packets;wa=struct.unpack_from('<15Q',a,40);wb=struct.unpack_from('<15Q',b,40)
        self.assertEqual(a[160:],b[160:]);self.assertLess(wb[3],wa[3]);self.assertEqual(wa[4:6],wb[4:6])
        self.assertLessEqual(wa[6],wb[6]);self.assertEqual([q['action'] for q in self.requests],['reserve','issue','take'])
        self.assertFalse(w.strict((self.directory/'installation.json').read_bytes())['enrolled'])
        for data,_ in self.snapshot().values():self.assertNotIn(a,data);self.assertNotIn(self.held_access.encode(),data)
    def test_pipe_wrong_nonce_ack_never_reaches_second_packet(self):
        self.packet_change=lambda b:b[:16]+bytes([b[16]^1])+b[17:]
        self.assertEqual(self.run_pipe()[0],0);self.assertEqual(len(self.packets),1)
    def test_pipe_ack_cannot_refill_work(self):
        self.packet_change=lambda b:b[:-8]+struct.pack('<Q',4096)
        self.assertEqual(self.run_pipe()[0],0);self.assertEqual(len(self.packets),1)
    def test_pipe_ack_must_charge_parent_import(self):
        self.packet_change=lambda b:b[:-8]+struct.pack('<Q',struct.unpack_from('<Q',b,8+64)[0])
        self.assertEqual(self.run_pipe()[0],0);self.assertEqual(len(self.packets),1)
    def test_pipe_ack_tail_is_rejected(self):
        self.packet_change=lambda b:b+b'x';self.assertEqual(self.run_pipe()[0],0);self.assertFalse(self.consumer.checked)
    def test_pipe_ack_truncation_is_rejected(self):
        self.packet_change=lambda b:b[:-1];self.assertEqual(self.run_pipe()[0],0)
    def test_pipe_receipt_cannot_refill_work(self):
        self.receipt_change=lambda b:b[:-8]+struct.pack('<Q',4096)
        self.assertEqual(self.run_pipe()[0],0);self.assertFalse(self.consumer.checked)
    def test_pipe_receipt_must_charge_work(self):
        self.receipt_change=lambda b:b[:-8]+struct.pack('<Q',struct.unpack_from('<Q',b,8+64)[0])
        self.assertEqual(self.run_pipe()[0],0)
    def test_pipe_receipt_zero_work_is_terminal(self):
        self.receipt_change=lambda b:b[:-8]+bytes(8);self.assertEqual(self.run_pipe()[0],0)
    def test_pipe_receipt_echo_substitution_is_rejected(self):
        self.receipt_change=lambda b:b[:200]+bytes([b[200]^1])+b[201:]
        self.assertEqual(self.run_pipe()[0],0)
    def test_pipe_changed_input_after_import_prevents_completion(self):
        self.after_ack=lambda:(self.directory/'machine.pub').write_bytes(b'changed')
        self.assertEqual(self.run_pipe()[0],0);self.assertTrue(self.state()['slot']['closed'])
    def test_pipe_callback_is_one_use_and_rejects_public_report(self):
        c=target.Consumer(bytes([1])*32,0,1)
        with self.assertRaises(w.Refused):c({'phase':'open'})
        self.assertEqual(self.run_pipe()[0],9)
        with self.assertRaises(w.Refused):self.consumer(None)
    def test_pipe_microseconds_never_round_deadline_up(self):
        for value in (0.0000001,1.23456789,1234567.000001,300.0):
            n,d=value.as_integer_ratio();floor=target.micros(value);ceil=target.micros(value,True)
            self.assertLessEqual(floor*d,n*1000000);self.assertGreaterEqual(ceil*d,n*1000000)
            self.assertLessEqual(ceil-floor,1)
        for value in (True,-1,float('nan'),float('inf')):
            with self.assertRaises(w.Refused):target.micros(value)
    def test_pipe_short_or_oversized_frame_never_reads_payload(self):
        a,b=socket.socketpair()
        try:
            for size in (0,16385):
                b.sendall(struct.pack('<I',size));c=target.Channel(a.fileno(),a.fileno(),lambda:1)
                with self.assertRaises(w.Refused):c.receive()
        finally:a.close();b.close()
    def test_pipe_parent_eof_and_tail_are_rejected(self):
        a,b=socket.socketpair()
        try:
            b.sendall(b'x');b.shutdown(socket.SHUT_WR)
            c=target.Channel(a.fileno(),a.fileno(),lambda:1)
            with self.assertRaises(w.Refused):c.end()
            with self.assertRaises(w.Refused):c.take(1)
        finally:a.close();b.close()

if __name__=='__main__':
    os.umask(0o077)
    suite=unittest.TestSuite(Checks(n) for n in unittest.defaultTestLoader.getTestCaseNames(Checks) if n.startswith('test_pipe_'))
    raise SystemExit(not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful())
