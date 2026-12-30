"""Run the actual exit and stdio providers with TC145 receipt doubles."""
import ctypes as C
import unittest
from anka_stdio_native import Native


class Exit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.n = Native(termination=True)
        cls.addClassCleanup(cls.n.close)
        cls.l = cls.n.lib
        cls.l.native_exit.argtypes = [C.c_int64,C.c_int]
        cls.l.native_status.restype = C.c_int64

    def setUp(self):
        self.n.reset()
        self.l.native_exit(0,0)
        self.before = self.l.native_attempts()

    def dirty(self):
        stream = self.l.native_open(b'wb')
        self.assertTrue(stream)
        data = C.create_string_buffer(b'abcdef')
        self.n.register(data)
        self.assertEqual(self.l.tc_fwrite(data,1,6,stream),6)
        self.assertEqual(self.l.native_file_size(),0)
        return stream

    def check_exit(self, status, expected, writes):
        self.assertEqual(self.l.native_exit(status,0),1)
        self.assertEqual(self.l.native_status(),expected)
        self.assertEqual(self.l.native_attempts()-self.before,writes)

    def test_full_status(self):
        for n in (0,1,2,4,5,6,11,42,256,-1,2**63-1):
            self.check_exit(n,n,0)

    def test_transport_return_aborts(self):
        self.assertEqual(self.l.native_exit(42,1),2)

    def test_bound_stream(self):
        self.assertEqual(self.l.tc_anka_stdio_bind(1,self.dirty()),0)
        self.check_exit(0,0,2)
        self.assertFalse(self.l.native_standard(1))
        self.assertEqual(bytes(self.l.native_file_byte(i) for i in range(6)),b'abcdef')
        self.assertEqual(self.l.native_used(),0)

    def test_exact_work(self):
        self.dirty()
        self.l.native_limit(6,8)
        self.check_exit(0,0,2)

    def test_short_work(self):
        self.dirty()
        self.l.native_limit(6,7)
        self.check_exit(0,1,1)
        self.assertEqual(self.l.native_file_size(),4)

    def test_failed_write(self):
        self.dirty()
        self.l.native_write_fault(1)
        self.check_exit(0,1,1)

    def test_nonzero_preserved(self):
        self.dirty()
        self.l.native_write_fault(1)
        self.check_exit(11,11,1)

    def test_close_failure(self):
        self.dirty()
        self.l.native_close_fault(1)
        self.check_exit(0,1,0)

    def test_unknown_publication(self):
        self.dirty()
        self.l.native_write_fault(2)
        self.check_exit(0,1,1)

    def test_pending_open(self):
        f = self.dirty()
        self.l.native_write_fault(2)
        self.assertLess(self.l.tc_fflush(f),0)
        self.check_exit(0,1,1)

    def test_pending_closed(self):
        f = self.dirty()
        self.l.native_write_fault(2)
        self.assertLess(self.l.tc_fclose(f),0)
        self.check_exit(0,1,1)


if __name__ == '__main__':
    unittest.main()
