#!/usr/bin/env python3
"""TC127 actual C parser/emitter diagnostics; real protected execution is laptop-only."""
import ast
import re
import ctypes
import struct
import unittest
from pathlib import Path
import test_anka110_short_circuit as logic
from test_anka110_subscript import AbiCompiler,code_of

class Comparisons(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        logic.NativeLogic.setUpClass();cls.addClassCleanup(logic.NativeLogic.doClassCleanups)
        cls.stage=logic.NativeLogic('test_truth_tables_precedence_and_normalization')
        cls.abi=AbiCompiler();cls.addClassCleanup(cls.abi.close)

    def compile(self,source,profile,capacity=1048576):
        if profile=='abi2':
            error,image=self.abi.compile(source,capacity)
            return error,code_of(image) if not error else b''
        return self.stage.compile(source,capacity,protected=profile=='protected')

    def check(self,source,want):
        for profile in ('raw','protected','abi2'):
            error,code=self.compile(source,profile)
            self.assertEqual(error,0,(profile,source))
            if profile=='raw':self.assertEqual(logic.execute(code),want,source)

    def reject(self,source):
        for profile in ('raw','protected','abi2'):
            error,code=self.compile(source,profile)
            self.assertNotEqual(error,0,(profile,source));self.assertEqual(code,b'')

    def test_signed_truth_table_and_extreme_boundaries(self):
        values=[-(1<<63),-(1<<63)+1,-255,-1,0,1,255,(1<<63)-2,(1<<63)-1]
        def literal(n):return '(0-9223372036854775807-1)' if n==-(1<<63) else f'({n})'
        for a in values:
            for b in values:
                for op,want in [('>',a>b),('>=',a>=b)]:
                    self.check('int main(){return '+literal(a)+op+literal(b)+';}',int(want))

    def test_actual_abi2_scalar_emitter_signed_boundaries_and_type_refusal(self):
        # Execute the real qbinary output with independently loaded 64-bit operands.
        def load(reg,value):
            words=[(22<<26)|(reg<<22), (22<<26)|(13<<22)|16]
            for shift in (48,32,16,0):
                words.extend([(6<<26)|(reg<<22)|(reg<<18)|(13<<14),
                              (22<<26)|(12<<22)|((value>>shift)&65535),
                              (4<<26)|(reg<<22)|(reg<<18)|(12<<14)])
            return struct.pack('<'+'I'*len(words),*words)
        lib=self.stage.lib
        values=[-(1<<63),-(1<<63)+1,-1,0,1,(1<<63)-2,(1<<63)-1]
        for op in (46,47):
            self.stage.reset()
            self.assertEqual(lib.abi_qbinary(None,1|(op<<32),1),1)
            self.assertEqual(lib.tc_get(49176),0)
            n=lib.tc_get(49224);out=ctypes.create_string_buffer(n);lib.tc_copy(out,n)
            suffix=struct.pack('<II',(10<<26)|(4<<18),56<<26)
            for a in values:
                for b in values:
                    code=load(6,a)+load(4,b)+out.raw+suffix
                    self.assertEqual(logic.execute(code),int(a>b if op==46 else a>=b),(op,a,b))
            for typ in (0,3,100,65537,65538):
                for left,right in ((typ,1),(1,typ),(typ,typ)):
                    self.stage.reset()
                    # TC168 lowers compatible object pairs to the checked service.
                    if left==right and typ in (65537,65538):
                        self.assertEqual(lib.abi_qbinary(None,left|(op<<32),right),1)
                        self.assertEqual(lib.tc_get(49176),0)
                        continue
                    self.assertEqual(lib.abi_qbinary(None,left|(op<<32)|(1<<40),right|(1<<32)),0)
                    self.assertEqual(lib.tc_get(49176),9)

    def test_precedence_associativity_and_boolean_result(self):
        for expr,want in [('8>>1>3',1),('8>>1>=4',1),('1<<3>=8',1),
            ('3>2>1',0),('3>=2>=1',1),('3>2<2',1),('3<=2>=0',1),
            ('1==3>2',1),('0!=3>=3',1),('1&3>2',1),('0||3>=3',1),
            ('3>2&&0',0),('(3>2)+(2>=2)',2),('3>2+2',0),('3*2>=6',1)]:
            self.check('int main(){return '+expr+';}',want)

    def test_char_promotion_and_loads(self):
        self.check('int main(){char c=255;int a[2];a[0]=2;a[1]=3;return (c>254)+(c>=255)+(a[1]>a[0]);}',3)
        self.check('int main(){char c=255;return c>-1;}',1)
        self.check('int main(){int n=7;int *p=&n;return *p>=7;}',1)

    def test_calls_preserve_written_order_and_execute_once(self):
        for op in ('>','>='):
            self.check('int step(int *n);int main(){int n=0;int x=step(&n)'+op+'step(&n);return n*10+x;}int step(int *n){*n=*n+1;return *n;}',20)
        self.check('int step(int *n);int main(){int n=0;int x=0&&(step(&n)>0);int y=1||(step(&n)>=0);return n+x+y;}int step(int *n){*n=*n+1;return *n;}',1)

    def test_maximal_munch_comment_boundaries_and_shift_regression(self):
        for source in ['int main(){return 3>/*gap*/2;}', 'int main(){return 3>=/*gap*/3;}',
                       'int main(){return 3>\n2;}', 'int main(){return 3>//gap\n2;}']:
            self.check(source,1)
        self.check('int main(){return (16>>2)+(16>>1);}',12)
        for source in ['int main(){return 3> =2;}','int main(){return 3>/**/=2;}',
                       'int main(){return 3>\n=2;}','int main(){return 3>==2;}',
                       'int main(){return 3>>=2;}','int main(){return 3>>>2;}']:
            self.reject(source)

    def test_relational_pointer_profiles_and_skipped_ill_typed_operands(self):
        for op in ('>','>='):
            for expr in ['p'+op+'0','0'+op+'p','1||(p'+op+'0)','0&&(p'+op+'0)']:
                self.reject('int main(){int *p=0;return '+expr+';}')
            for source in ('int main(){int *p=0;return p'+op+'p;}',
                           'int main(){int a[2];return &a[1]'+op+'&a[0];}',
                           'int main(){int a[1];return a'+op+'a;}'):
                # A null pointer pair compiles and faults at execution.
                error, code = self.compile(source,'raw')
                self.assertNotEqual(error,0,source)
                self.assertEqual(code,b'')
                for profile in ('protected','abi2'):
                    error, code = self.compile(source,profile)
                    self.assertEqual(error,0,(profile,source))
                    self.assertTrue(code)

    def test_comparison_is_rvalue_and_does_not_invent_null_literal(self):
        for source in ['int main(){int x=1;(x>0)=2;return x;}',
            'int main(){int x=1;return &(x>=0);}',
            'int main(){int *p=0;p=1>2;return 0;}',
            'int main(){return 1>;}', 'int main(){return >=1;}']:
            self.reject(source)

    def test_protected_fault_operands_still_compile(self):
        for expr in ['0&&(*p>0)','1||(*p>=0)','*p>0','0>=*p']:
            for profile in ('protected','abi2'):
                self.assertEqual(self.compile('int main(){int *p=0;return '+expr+';}',profile)[0],0)

    def test_existing_abi2_arrow_remains_a_postfix_operator(self):
        source='struct S { int n; };int read(struct S *p){p->n=4;return p->n>=4;}'
        self.assertEqual(self.compile(source,'abi2')[0],0)

    def test_exact_laptop_fixtures_compile_and_reject(self):
        text=(Path(__file__).resolve().parents[1]/'src/anka64/userspace_rebuild/comparison_tests.rs').read_text()
        probe=re.search(r'PROBE:.*?br#"(.*?)"#;',text,re.S)[1]
        cases=[ast.literal_eval(s) for s in re.findall(r'\((b"(?:[^"\\]|\\.)*"),ProcessResult::',text)]
        invalid=[ast.literal_eval(s) for s in re.findall(r'b"(?:[^"\\]|\\.)*"',re.search(r'INVALID:.*?= &\[(.*?)\n\];',text,re.S)[1])]
        self.assertEqual(len(cases),7);self.assertEqual(len(invalid),18)
        self.check(probe,0)
        for source in invalid:self.reject(source)
        for profile in ('protected','abi2'):
            for source in cases:self.assertEqual(self.compile(source,profile)[0],0,(profile,source))

    def test_exhausted_output_never_returns_a_partial_image(self):
        for profile in ('raw','protected','abi2'):
            error,code=self.compile('int main(){int x=0;'+('x=x>=0;'*240)+'return x;}',profile,4096)
            self.assertNotEqual(error,0,profile);self.assertEqual(code,b'')

if __name__=='__main__':unittest.main(verbosity=2)
