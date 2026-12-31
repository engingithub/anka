"""TC202. Exercise target stdio with TC145 file receipts and moving allocations."""
import ctypes as c
import unittest
from anka_stdio_native import Native


class Lines(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.native = Native()
        cls.lib = lib = cls.native.lib
        lib.tc_getline.argtypes = [c.POINTER(c.c_void_p), c.POINTER(c.c_uint64), c.c_void_p]
        lib.tc_getline.restype = c.c_int64
        lib.tc_clearerr.argtypes = lib.native_release_line.argtypes = [c.c_void_p]
        lib.native_line_errno.restype = c.c_int64

    @classmethod
    def tearDownClass(cls):
        cls.native.reset()
        cls.native.close()

    def start(self, data, mode=b'r'):
        self.native.reset()
        self.lib.native_seed(data, len(data))
        self.s = self.lib.native_open(mode)
        self.assertTrue(self.s)
        self.p, self.cap = c.c_void_p(), c.c_uint64()

    def read(self):
        return self.lib.tc_getline(self.p, self.cap, self.s)

    def record(self, data):
        self.assertEqual(self.read(), len(data))
        self.assertGreater(self.cap.value, len(data))
        self.assertEqual(c.string_at(self.p, len(data)+1), data+b'\0')

    def failure(self, code):
        self.assertEqual(self.read(), -1)
        self.assertEqual(self.lib.native_line_errno(), code)
        self.assertTrue(self.lib.tc_ferror(self.s))
        self.lib.tc_clearerr(self.s)

    def test_binary_and_reuse(self):
        data = b'\xffa\0b\r\n'
        self.start(data+b'\ntail')
        self.record(data)
        saved = self.p.value, self.cap.value
        self.record(b'\n')
        self.assertEqual(saved, (self.p.value, self.cap.value))
        self.record(b'tail')
        self.assertEqual(self.read(), -1)
        self.assertTrue(self.lib.tc_feof(self.s))
        self.assertFalse(self.lib.tc_ferror(self.s))
        self.assertEqual(self.lib.tc_fclose(self.s), 0)
        self.assertEqual(c.string_at(self.p), b'tail')
        self.lib.native_release_line(self.p)

    def test_growth(self):
        data = b'x'*4096+b'\n'
        self.start(data*2)
        self.record(data)
        self.lib.native_resize_fail(1)
        self.record(data)

    def test_empty(self):
        self.start(b'')
        self.assertEqual(self.read(), -1)
        self.assertTrue(self.lib.tc_feof(self.s))
        self.assertFalse(self.p.value)

    def test_invalid_arguments(self):
        self.start(b'a')
        for p, n in [(self.p, None), (None, self.cap)]:
            self.assertEqual(self.lib.tc_getline(p, n, self.s), -1)
            self.assertEqual(self.lib.native_line_errno(), 4)
            self.lib.tc_clearerr(self.s)
        self.record(b'a')
        self.lib.tc_fclose(self.s)
        self.assertEqual(self.read(), -1)
        self.assertEqual(self.lib.native_line_errno(), 4)
        self.start(b'', b'w')
        self.failure(4)

    def test_bad_span(self):
        self.start(b'\nb')
        self.record(b'\n')
        self.cap.value += 1
        self.failure(4)
        self.cap.value -= 1
        self.record(b'b')

    def test_initial_failure(self):
        self.start(b'a')
        self.lib.native_resize_fail(1)
        self.failure(5)
        self.assertFalse(self.p.value)
        self.assertEqual(self.cap.value, 0)
        self.lib.native_resize_fail(0)
        self.record(b'a')

    def test_growth_failure(self):
        self.start(b'\nabc\n')
        self.record(b'\n')
        saved = self.p.value
        self.lib.native_resize_fail(1)
        self.failure(5)
        self.assertEqual((self.p.value, self.cap.value), (saved, 2))
        self.assertEqual(c.string_at(self.p, 2), b'a\0')
        self.lib.native_resize_fail(0)
        self.record(b'bc\n')

    def test_limits(self):
        for index in (3, 6):
            self.start(b'ab\n1234\n')
            self.lib.native_limit(index, 3)
            self.record(b'ab\n')
            self.failure(6)
            self.assertEqual(c.string_at(self.p, 4), b'123\0')
            self.record(b'4\n')


if __name__ == '__main__':
    unittest.main(verbosity=2)
