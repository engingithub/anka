#!/usr/bin/env python3
"""Real PP136 -> both AnkaCC emitters/linker; scalar execution is diagnostic."""
import unittest
from anka_preprocessing_native import Engine,ROOT
import test_anka110_types as types_support
from test_anka110_preprocessing import tokens


class TargetLimits(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        types_support.Types.setUpClass();cls.addClassCleanup(types_support.Types.doClassCleanups)
        cls.native=types_support.Types('test_integer_tokens_and_widths')
        cls.engine=Engine();cls.addClassCleanup(cls.engine.close)
        cls.header=(ROOT/'userspace/include/limits.h').read_bytes()

    def preprocess(self,body):
        source=b'#include <limits.h>\n#include <limits.h>\n'+body.encode()
        r=self.engine.run(source,[('limits',self.header)],bindings=[('/main.c',60,'limits.h','limits')])
        self.assertEqual(r.status,0,(r.status,r.member,r.offset))
        return r.output.decode()

    def test_every_integer_bound_runs_and_links_in_target_model(self):
        values={'CHAR_BIT':8,'CHAR_MIN':0,'CHAR_MAX':255,'SCHAR_MIN':-128,
            'SCHAR_MAX':127,'UCHAR_MAX':255,'SHRT_MIN':-32768,'SHRT_MAX':32767,
            'USHRT_MAX':65535,'INT_MIN':-(1<<63),'INT_MAX':(1<<63)-1,'UINT_MAX':-1,
            'LONG_MIN':-(1<<63),'LONG_MAX':(1<<63)-1,'ULONG_MAX':-1,
            'LLONG_MIN':-(1<<63),'LLONG_MAX':(1<<63)-1,'ULLONG_MAX':-1}
        for expr,value in values.items():
            with self.subTest(expr=expr):
                self.native.accepted(self.preprocess('int main(){return '+expr+';}\n'),value)

    def test_promoted_small_limits_and_unsigned_boundary_arithmetic(self):
        for expr,value in [('sizeof(UCHAR_MAX)',8),('sizeof(USHRT_MAX)',8),
            ('SHRT_MIN-1',-32769),('UCHAR_MAX+1',256),('USHRT_MAX+1',65536),
            ('UINT_MAX+1U',0),('ULONG_MAX+1UL',0),('ULLONG_MAX+1ULL',0),
            ('UINT_MAX/2U', (1<<63)-1),('INT_MIN+INT_MAX',-1),
            ('LONG_MIN+LONG_MAX',-1),('LLONG_MIN+LLONG_MAX',-1)]:
            with self.subTest(expr=expr):
                self.native.accepted(self.preprocess('int main(){return '+expr+';}\n'),value)
        for expr in ('INT_MAX+1','INT_MIN-1','LONG_MAX+1L','LLONG_MIN-1LL'):
            with self.subTest(expr=expr):self.native.rejected(self.preprocess('int main(){return '+expr+';}\n'))

    def test_preprocessor_uses_target_limits_and_keeps_unknown_locale_visible(self):
        source='''#if CHAR_BIT != 8 || INT_MAX != 9223372036854775807 || UINT_MAX != 18446744073709551615U
#error wrong target model
#endif
#if CHAR_MIN != 0 || SHRT_MIN != -32768 || LONG_MIN != (-9223372036854775807L-1L)
#error wrong signed limits
#endif
#ifdef MB_LEN_MAX
#error locale contract was not supplied
#endif
target_limits_ok
'''
        self.assertEqual(tokens(self.preprocess(source).encode()),['target_limits_ok'])

    def test_header_file_presence_never_supplies_include_authority(self):
        r=self.engine.run(b'#include <limits.h>\nint main(){return 42;}\n',
                          [('limits',self.header)],bindings=[])
        self.assertEqual((r.status,r.output),(2,b''))


if __name__=='__main__':unittest.main(verbosity=2)
