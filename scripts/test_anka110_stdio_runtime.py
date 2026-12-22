#!/usr/bin/env python3
"""Execute guest C algorithms with explicit typed/receipt doubles and both compilers."""
from __future__ import annotations
import ctypes as C
import unittest
from anka_stdio_native import Native,Arg,Engine,preprocess,ROOT,LIBRARIES
from anka_regex_audit import Compilers,limits

class Algorithms(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.n=Native();cls.addClassCleanup(cls.n.close)
    def setUp(self):self.n.reset();self.l=self.n.lib
    def check(self,fmt,args,want,**kw):
        result,out=self.n.format(fmt,args,**kw)
        self.assertEqual(result,len(want));self.assertEqual(out.split(b'\0')[0],want);self.assertEqual(self.l.native_used(),0)
    def buf(self,data,writable=True):
        b=C.create_string_buffer(data);self.n.register(b,writable);return b
    def argp(self,b,tag):return Arg(tag,0,C.addressof(b))
    def test_integer_extremes_ranks_and_flags(self):
        self.check(b'%d %lu %lld',[Arg(1,1<<63),Arg(12,(1<<64)-1),Arg(13,-7)],b'-9223372036854775808 18446744073709551615 -7')
        self.check(b'%+08d %#08x %#o %.0u %hhd %hhu',[Arg(1,42),Arg(10,42),Arg(10,9),Arg(10,0),Arg(1,255),Arg(1,255)],b'+0000042 0x00002a 011  -1 255')
    def test_positional_width_precision_and_reuse(self):
        self.check(b'%3$*1$.*2$s %4$ld %4$ld',[Arg(1,6),Arg(1,3),self.argp(self.buf(b'abcdef',False),1282),Arg(11,42)],b'   abc 42 42')
        self.check(b'%*d',[Arg(1,-4),Arg(1,7)],b'7   ')
    def test_mixed_holes_wrong_rank_and_missing_args_refuse(self):
        for fmt,args in ((b'%2$d',[Arg(1,0),Arg(1,1)]),(b'%1$d %d',[Arg(1,0)]),(b'%ld',[Arg(1,42)]),(b'%d',[]),(b'%f',[Arg(1,0)]),(b'%1$d %1$ld',[Arg(1,0)])):
            with self.subTest(fmt=fmt):self.assertLess(self.n.format(fmt,args)[0],0);self.assertEqual(self.l.native_used(),0)
    def test_corresponding_signed_unsigned_extension_is_representable_only(self):
        self.check(b'%u %d',[Arg(1,42),Arg(10,42)],b'42 42')
        for fmt,arg in ((b'%u',Arg(1,-1)),(b'%d',Arg(10,1<<63))):self.assertLess(self.n.format(fmt,[arg])[0],0)
    def test_truncation_returns_would_length(self):
        result,out=self.n.format(b'hello',capacity=4);self.assertEqual((result,out),(5,b'hel\0'))
        result,out=self.n.format(b'hello',capacity=1);self.assertEqual((result,out),(5,b'\0'))
        self.assertEqual(self.n.format(b'hello',capacity=0)[0],5)
    def test_n_zero_still_writes_count_and_bad_plan_writes_nothing(self):
        n=C.c_int64(-9);self.n.register(n)
        self.assertEqual(self.n.format(b'abc%n',[self.argp(n,257)],capacity=0)[0],3);self.assertEqual(n.value,3)
        n.value=-9;self.assertLess(self.n.format(b'a%n%f',[self.argp(n,257)])[0],0);self.assertEqual(n.value,-9)
    def test_n_const_readonly_narrow_overflow_and_alias_refuse(self):
        n=C.c_int64(-9);self.n.register(n)
        self.assertLess(self.n.format(b'%n',[self.argp(n,1281)])[0],0);self.assertEqual(n.value,-9)
        self.assertLess(self.n.format(b'%n%n',[self.argp(n,257),self.argp(n,257)])[0],0)
        b=C.c_int8(-9);self.n.register(b)
        self.assertLess(self.n.format(b'%128d%hhn',[Arg(1,0),self.argp(b,262)],capacity=256)[0],0);self.assertEqual(b.value,-9)
    def test_overlap_refuses_before_output(self):
        b=self.buf(b'unchanged');f=self.buf(b'%s',False);args=(Arg*1)(self.argp(b,258))
        self.assertLess(self.l.native_format(b,10,f,args,1,0),0);self.assertEqual(b.value,b'unchanged')
    def test_opaque_pointer_never_prints_bits(self):
        b=self.buf(b'x');self.check(b'%p %p',[self.argp(b,259),Arg(259,0,None)],b'<protected> (nil)')
    def test_precision_zero_does_not_read(self):self.check(b'%.0s',[Arg(258,0,None)],b'')
    def test_utf8_precision_scalar_validation_and_c_locale(self):
        w=(C.c_int64*3)(0x20ac,0x1f642,0);self.n.register(w,False)
        self.check(b'%.5ls',[self.argp(w,1281)],'€'.encode(),utf8=True)
        self.check(b'%lc',[Arg(1,0x1f642)],'🙂'.encode(),utf8=True)
        self.assertLess(self.n.format(b'%lc',[Arg(1,0xd800)],utf8=True)[0],0)
        self.assertLess(self.n.format(b'%ls',[self.argp(w,257)])[0],0)
    def test_each_selected_format_budget_refuses_and_refunds(self):
        for index,value,fmt,args in ((2,2,b'abc',[]),(3,1,b'%%x',[]),(4,1,b'%d%d',[Arg(1,1),Arg(1,2)]),(5,1,b'%d%d',[Arg(1,1),Arg(1,2)]),(6,1,b'abc',[]),(7,1,b'a',[])):
            with self.subTest(index=index):self.n.reset();self.l.native_limit(index,value);self.assertLess(self.n.format(fmt,args)[0],0);self.assertEqual(self.l.native_used(),0)
    def test_exact_percent_field_and_zero_output_budgets(self):
        self.l.native_limit(5,1);self.check(b'%%',[],b'%');self.l.native_limit(3,0);self.check(b'',[],b'',capacity=0)
        self.assertLess(self.n.format(b'%%',capacity=0)[0],0)
    def test_buffered_write_flush_seek_and_close(self):
        s=self.l.native_open(b'r+');self.assertTrue(s);b=self.buf(b'abcdefghij')
        self.assertEqual(self.l.tc_fwrite(b,2,5,s),5);self.assertEqual(self.l.native_file_size(),0)
        self.assertEqual(self.l.tc_fflush(s),0);self.assertEqual(self.l.native_file_size(),10)
        self.assertEqual(self.l.tc_fseek(s,0,0),0);out=self.buf(b'XXXXXXXXXX')
        self.assertEqual(self.l.tc_fread(out,2,5,s),5);self.assertEqual(out.raw[:10],b'abcdefghij')
        self.assertEqual(self.l.tc_fclose(s),0);self.assertEqual(self.l.native_used(),0)
        # Native addresses do not model Anka's retired capability transport.
        # The separate protected close probe requires a fault on stale reuse.
    def test_close_clears_each_selected_standard_binding(self):
        for mask in range(8):
            with self.subTest(mask=mask):
                self.n.reset();s=self.l.native_open(b'r+')
                for i in range(3):
                    if mask&(1<<i):self.assertEqual(self.l.tc_anka_stdio_bind(i,s),0)
                self.assertEqual(self.l.tc_fclose(s),0)
                self.assertEqual([self.l.native_standard(i) for i in range(3)],[None]*3)
                self.assertEqual(self.l.native_used(),0)
    def test_close_preserves_unrelated_standard_binding(self):
        s=self.l.native_open(b'r+');other=self.l.native_open(b'r+')
        self.assertEqual(self.l.tc_anka_stdio_bind(0,s),0)
        self.assertEqual(self.l.tc_anka_stdio_bind(1,s),0)
        self.assertEqual(self.l.tc_anka_stdio_bind(2,other),0)
        self.assertEqual(self.l.tc_fclose(s),0)
        self.assertEqual([self.l.native_standard(i) for i in range(3)],[None,None,other])
    def test_failed_public_retirement_preserves_bindings_and_can_retry(self):
        s=self.l.native_open(b'r+')
        for i in range(3):self.assertEqual(self.l.tc_anka_stdio_bind(i,s),0)
        before=self.l.native_used();self.l.native_close_fault(1)
        self.assertLess(self.l.tc_fclose(s),0)
        self.assertEqual([self.l.native_standard(i) for i in range(3)],[s]*3)
        self.assertEqual(self.l.native_used(),before)
        self.l.native_close_fault(0);self.assertEqual(self.l.tc_fclose(s),0)
        self.assertEqual([self.l.native_standard(i) for i in range(3)],[None]*3)
        self.assertEqual(self.l.native_used(),0)
    def test_pending_close_clears_bindings_but_keeps_private_state_until_observed(self):
        s=self.l.native_open(b'r+')
        for i in range(3):self.assertEqual(self.l.tc_anka_stdio_bind(i,s),0)
        self.assertEqual(self.l.tc_fwrite(self.buf(b'abcd'),1,4,s),4)
        self.l.native_write_fault(2);self.assertLess(self.l.tc_fclose(s),0)
        self.assertEqual([self.l.native_standard(i) for i in range(3)],[None]*3)
        self.assertGreater(self.l.native_used(),0)
        self.assertEqual(self.l.tc_anka_stdio_observe(),0)
        self.assertEqual(self.l.native_used(),0);self.assertEqual(self.l.native_file_size(),4)
    def test_eof_partial_items_byte_255_pushback_and_fgets_one(self):
        self.l.native_seed(b'\xffab',3);s=self.l.native_open(b'r');self.assertEqual(self.l.tc_fgetc(s),255)
        out=self.buf(b'XXXXX');self.assertEqual(self.l.tc_fread(out,2,2,s),1);self.assertEqual(out.raw[:2],b'ab');self.assertEqual(self.l.tc_feof(s),1)
        self.assertEqual(self.l.tc_ungetc(255,s),255);self.assertEqual(self.l.tc_feof(s),0);self.assertEqual(self.l.tc_fgetc(s),255)
        self.assertEqual(self.l.tc_fgets(out,1,s),C.addressof(out));self.assertEqual(out[0],b'\0')
        self.assertEqual(self.l.tc_fclose(s),0)
    def test_failed_seek_preserves_position_and_buffer(self):
        s=self.l.native_open(b'r+');b=self.buf(b'ab');self.assertEqual(self.l.tc_fwrite(b,1,2,s),2)
        self.assertLess(self.l.tc_fseek(s,20,0),0);self.assertEqual(self.l.tc_ftell(s),2);self.assertEqual(self.l.native_file_size(),0)
    def test_exact_string_output_limit_and_empty_fputs(self):
        self.l.native_limit(3,3);self.check(b'%s',[self.argp(self.buf(b'abc',False),258)],b'abc')
        self.assertLess(self.n.format(b'%s',[self.argp(self.buf(b'abcd',False),258)])[0],0)
        s=self.l.native_open(b'w');self.assertEqual(self.l.tc_fputs(self.buf(b'abc'),s),0)
        self.assertEqual(self.l.tc_fflush(s),0);self.assertEqual(self.l.native_file_size(),3)
        self.l.native_limit(3,0);self.assertEqual(self.l.tc_fputs(self.buf(b''),s),0)
        self.assertEqual(self.l.tc_fclose(s),0);self.assertEqual(self.l.native_used(),0)
    def test_unknown_write_is_observed_without_duplicate_effect(self):
        s=self.l.native_open(b'r+');b=self.buf(b'abcd');self.l.tc_fwrite(b,1,4,s);self.l.native_write_fault(2)
        self.assertLess(self.l.tc_fflush(s),0);self.assertEqual(self.l.native_file_size(),4)
        self.assertLess(self.l.tc_fflush(s),0);self.assertEqual(self.l.native_file_size(),4)
        self.assertLess(self.l.tc_fclose(s),0);self.assertGreater(self.l.native_used(),0)
        self.assertEqual(self.l.tc_anka_stdio_observe(),0);self.assertEqual(self.l.native_used(),0);self.assertEqual(self.l.native_file_size(),4)
    def test_external_buffer_uncertainty_freezes_exact_payload(self):
        s=self.l.native_open(b'r+');external=self.buf(b'........');source=self.buf(b'abcdefgh')
        self.assertEqual(self.l.tc_setvbuf(s,external,0,8),0)
        self.assertEqual(self.l.tc_fwrite(source,1,8,s),8);self.l.native_write_fault(2)
        self.assertLess(self.l.tc_fflush(s),0);external.value=b'changed!'
        self.l.native_write_fault(0);self.assertEqual(self.l.tc_anka_stdio_observe(),0)
        self.assertEqual(self.l.tc_fflush(s),0)
        self.assertEqual(bytes(self.l.native_file_byte(i) for i in range(8)),b'abcdefgh')
        self.assertEqual(self.l.tc_fclose(s),0);self.assertEqual(self.l.native_used(),0)
    def test_known_write_failure_and_mode_gaps(self):
        self.assertFalse(self.l.native_open(b'a'));s=self.l.native_open(b'w');self.assertTrue(s)
        b=self.buf(b'abcd');self.l.tc_fwrite(b,1,4,s);self.l.native_write_fault(1)
        self.assertLess(self.l.tc_fflush(s),0);self.assertEqual(self.l.native_file_size(),0);self.assertLess(self.l.tc_fclose(s),0);self.assertEqual(self.l.native_used(),0)
    def test_stream_quota_zero_buffer_locks_and_pushback(self):
        self.l.native_limit(0,1);self.l.native_limit(1,0);self.l.native_limit(8,1);self.l.native_limit(9,1)
        s=self.l.native_open(b'r+');self.assertTrue(s);self.assertFalse(self.l.native_open(b'r'))
        self.assertLess(self.l.tc_setvbuf(s,None,2,0),0)
        self.assertEqual(self.l.tc_ftrylockfile(s),0);self.assertLess(self.l.tc_ftrylockfile(s),0)
        self.assertEqual(self.l.tc_ungetc(1,s),1);self.assertEqual(self.l.tc_ungetc(2,s),-1)
        self.assertEqual(self.l.tc_fclose(s),0);self.assertEqual(self.l.native_used(),0)

class RealCompilers(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pp=Engine();cls.addClassCleanup(cls.pp.close)
        cls.cc=Compilers(limits());cls.addClassCleanup(cls.cc.close)
    def test_all_guest_library_units_compile_on_both_paths(self):
        for name in LIBRARIES:
            with self.subTest(unit=name):
                source=preprocess(self.pp,(ROOT/'userspace/lib'/name).read_bytes())
                results=self.cc.compile(source)
                for route in ('stage3','abi2'):
                    self.assertEqual(results[route]['status'],0,results[route])
                self.assertEqual(results['stage3']['artifact_sha256'],results['abi2']['artifact_sha256'])

if __name__=='__main__':unittest.main(verbosity=2)
