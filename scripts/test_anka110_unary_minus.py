#!/usr/bin/env python3
"""TC125 native diagnostics of both real C sources; not VM/Fabric acceptance."""
import ast
import re
from pathlib import Path
import unittest
from anka_preprocessing_native import Engine
import test_anka110_short_circuit as logic
from test_anka110_subscript import AbiCompiler, code_of

class UnaryMinusChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        logic.NativeLogic.setUpClass();cls.addClassCleanup(logic.NativeLogic.doClassCleanups)
        cls.stage=logic.NativeLogic('test_truth_tables_precedence_and_normalization')
        cls.abi=AbiCompiler();cls.addClassCleanup(cls.abi.close)
        cls.preprocessor=Engine();cls.addClassCleanup(cls.preprocessor.close)

    def compile(self,source,profile,capacity=1048576):
        if profile=='abi2':
            error,image=self.abi.compile(source,capacity)
            return error,code_of(image) if not error else b''
        return self.stage.compile(source,capacity,protected=profile=='protected')

    def check(self,source,want):
        for profile in ('raw','protected','abi2'):
            error,code=self.compile(source,profile)
            self.assertEqual(error,0,(profile,source))
            # Only raw emitted code is executable by this small interpreter.
            # Protected output and ABI-2 require the real Rust/Fabric tests.
            if profile=='raw':self.assertEqual(logic.execute(code),want,source)

    def test_literals_variables_nested_and_binary_precedence(self):
        for expr,want in [('-7',-7),('-0',0),('- -7',7),('-(-7)',7),
                          ('3*-4+5',-7),('-3*4+5',-7),('3- -4',7),
                          ('-(3+4)*2',-14),('-3<0',1),('-3==0-3',1),
                          ('-1&&2',1),('0||-1',1),('-(1<<2)',-4)]:
            self.check('int main(){return '+expr+';}',want)
        self.check('int main(){int x=7;int y=-x;return -y;}',7)

    def test_char_promotes_and_result_is_scalar(self):
        self.check('int main(){char x=255;return -x;}',-255)
        self.check('int main(){char x=7;return -x+10;}',3)

    def test_checked_signed_negation_boundaries(self):
        for expr,want in [('-9223372036854775807',-9223372036854775807),
                          ('-9223372036854775807-1',-9223372036854775808),
                          ('-(-9223372036854775807)',9223372036854775807)]:
            self.check('int main(){return '+expr+';}',want)
        for expr in ('-(-9223372036854775807-1)', '-1<<2'):
            for profile in ('raw','protected','abi2'):
                error,code=self.compile('int main(){return '+expr+';}',profile)
                self.assertEqual(error,33,(profile,expr));self.assertEqual(code,b'')

    def test_guest_arithmetic_fault_skips_and_unsigned_wrap(self):
        text=(Path(__file__).resolve().parents[1]/'src/anka64/userspace_rebuild/unary_minus_tests.rs').read_text()
        block=text.split('pub(crate) const ARITHMETIC_CASES:',1)[1].split('\n];',1)[0]
        cases=re.findall(r'\((b"(?:[^"\\]|\\.)*"),ProcessResult::(ProtectionFault|Exited\(\d+\))\)',block)
        self.assertEqual(len(cases),5)
        for literal,want in cases:
            source=ast.literal_eval(literal)
            result=self.preprocessor.run(source)
            self.assertEqual(result.status,0,result);self.assertEqual(result.output,source)
            for profile in ('raw','protected','abi2'):
                error,code=self.compile(source,profile)
                self.assertEqual(error,0,(profile,source))
                if profile=='raw':
                    if want=='ProtectionFault':
                        with self.assertRaises(logic.ArithmeticFault):logic.execute(code)
                    else:self.assertEqual(logic.execute(code),int(want[7:-1]),source)

    def test_postfix_dereference_and_written_operand_runs_once(self):
        self.check('int next(int *p);int main(){int n=4;int x=-next(&n);return x+n;}int next(int *p){*p=*p+1;return *p;}',0)
        self.check('int main(){int a[2];a[0]=7;a[1]=9;return -a[1]+a[0];}',-2)
        self.check('int main(){int x=7;int *p=&x;return -*p;}',-7)
        self.check('int main(){int a[2];a[0]=7;int *p=&a[1];return -p[-1];}',-7)

    def test_short_circuit_skips_negated_fault_and_effect(self):
        self.check('int next(int *p);int main(){int n=0;int x=0&&-next(&n);return n+x;}int next(int *p){*p=*p+1;return *p;}',0)
        for profile in ('protected','abi2'):
            self.assertEqual(self.compile('int main(){int *p=0;return 1||-*p;}',profile)[0],0)

    def test_minus_comment_and_decrement_token_boundaries(self):
        self.check('int main(){return -/*separate tokens*/-7;}',7)
        self.check('int main(){return -//line break\n-7;}',7)
        for source in ['int main(){int x=7;return --x;}',
                       'int main(){int x=7;return x--;}',
                       'int main(){return 3--4;}',
                       'int main(){return --7;}']:
            for profile in ('raw','protected','abi2'):
                error,code=self.compile(source,profile)
                self.assertNotEqual(error,0,(profile,source));self.assertEqual(code,b'')

    def test_type_syntax_and_non_lvalue_fail_without_sealing(self):
        for source in ['int main(){int *p=0;return -p;}',
                       'int main(){int a[1];return -a;}',
                       'int main(){int x=1;return -&x;}',
                       'int main(){return -;}',
                       'int main(){return -(1+);}',
                       'int main(){int x=1;-x=2;return x;}',
                       'int main(){int x=1;return &(-x);}',
                       'int main(){int *p=0;return 1||-p;}',
                       'int main(){int *p=0;p=-1;return 0;}']:
            for profile in ('raw','protected','abi2'):
                error,code=self.compile(source,profile)
                self.assertNotEqual(error,0,(profile,source));self.assertEqual(code,b'')

    def test_literal_zero_retains_null_compatibility(self):
        for profile in ('protected','abi2'):
            for source in ['int main(){int *p=-0;return p==0;}',
                           'int main(){int *p=0;return p==-(-0);}',
                           'int main(){int *p=0;return -0==p;}']:
                self.assertEqual(self.compile(source,profile)[0],0,(profile,source))

    def test_exact_guest_fixtures_compile_and_reject(self):
        text=(Path(__file__).resolve().parents[1]/'src/anka64/userspace_rebuild/unary_minus_tests.rs').read_text()
        probe=re.search(r'PROBE:.*?br#"(.*?)"#;',text,re.S)[1]
        block=text.split('pub(crate) const PROTECTED_CASES:',1)[1].split('\n];',1)[0]
        cases=[ast.literal_eval(s) for s in re.findall(r'\((b"(?:[^"\\]|\\.)*"),ProcessResult::',block)]
        invalid=re.search(r'INVALID:.*?= &\[(.*?)\n\];',text,re.S)[1]
        invalid=[ast.literal_eval(s) for s in re.findall(r'b"(?:[^"\\]|\\.)*"',invalid)]
        self.assertEqual(len(cases),6);self.assertEqual(len(invalid),10)
        for source in [probe.encode()]+cases+invalid:
            result=self.preprocessor.run(source)
            self.assertEqual(result.status,0,result)
            comment=b'/* distinct unary tokens */'
            self.assertEqual(result.output,source.replace(comment,b' '*len(comment)))
        self.check(probe,0)
        for profile in ('raw','protected','abi2'):
            for source in invalid:self.assertNotEqual(self.compile(source,profile)[0],0,(profile,source))
            if profile!='raw':
                for source in cases:self.assertEqual(self.compile(source,profile)[0],0,(profile,source))

    def test_output_exhaustion_refuses_partial_image(self):
        source='int main(){int x=7;'+('x=-x;'*240)+'return x;}'
        for profile in ('raw','protected','abi2'):
            error,code=self.compile(source,profile,4096)
            self.assertNotEqual(error,0,profile);self.assertEqual(code,b'')

if __name__=='__main__':unittest.main(verbosity=2)
