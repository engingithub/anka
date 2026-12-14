#!/usr/bin/env python3
"""TC137 actual Stage-3/ABI-2 C conformance; VM acceptance is a separate gate."""
import ast
import ctypes
import re
import unittest
from anka_preprocessing_native import Engine
import test_anka110_strings_compiler as support
from test_anka110_short_circuit import execute

class Types(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        support.StringCompilerChecks.setUpClass();cls.addClassCleanup(support.StringCompilerChecks.doClassCleanups)
        cls.c=support.StringCompilerChecks('test_decoding_exact_payload_and_one_terminator')
        cls.preprocessor=Engine();cls.addClassCleanup(cls.preprocessor.close)
    def accepted(self,source,value=None):
        for profile in ('stage3','abi2'):
            status,image=self.c.compile(source,profile)
            self.assertEqual(status,0,(profile,source))
            self.assertEqual(self.c.entry.link([image],3)[0],0,(profile,source))
        if value is not None:
            status,code=self.c.entry.compiler.compile(source)
            self.assertEqual(status,0,source);self.assertEqual(execute(code),value,source)
    def rejected(self,source):
        for profile in ('stage3','abi2'):
            status,image=self.c.compile(source,profile)
            self.assertNotEqual(status,0,(profile,source));self.assertEqual(image,b'')
    def test_integer_tokens_and_widths(self):
        cases={'0644':420,'0xFF':255,'0b101010':42,"1'024":1024,"0xF'F":255,
               '42UL':42,'42llu':42,'42uLL':42,'sizeof(_Bool)':1,'sizeof(short)':2,
               'sizeof(unsigned int)':8,'sizeof(long long)':8,'sizeof(char *)':16,
               '0xffffffffffffffff':-1,'18446744073709551615U':-1}
        for expr,n in cases.items():
            with self.subTest(expr=expr):self.accepted('int main(){return '+expr+';}',n)
        for token in ['09','0x','0b2','12foo','42lL','42UU',"1''2", "1'",'18446744073709551615','18446744073709551616U']:
            with self.subTest(token=token):self.rejected('int main(){return '+token+';}')
    def test_promotions_conversion_and_arithmetic(self):
        cases=[('unsigned char a=511;return a;',255),('signed char a=255;return a;',-1),
               ('short a=65535;return a;',-1),('unsigned short a=65537;return a;',1),
               ('_Bool a=256;return a;',1),('return (signed char)255;',-1),
               ('return (unsigned short)-1;',65535),('return (unsigned int)-1<1;',0),
               ('return 1U<18446744073709551615U;',1),('return 18446744073709551615U/2U;',9223372036854775807),
               ('return 18446744073709551615U%10U;',5),('return 18446744073709551615U+1U;',0),
               ('return -8>>2;',-2),('return 1UL<<63;',-(1<<63)),('return ~0U;',-1),
               ('unsigned char a=255;return a+1;',256),('return !42;',0)]
        for body,n in cases:
            with self.subTest(body=body):self.accepted('int main(){'+body+'}',n)
    def test_pointer_truth_and_unsupported_increment(self):
        # The raw scalar diagnostic runner cannot represent protected pointers.
        # Compile/link here; exact execution belongs to both real guest routes.
        self.accepted('int main(){int *p=0;return !p;}')
        self.accepted('int main(){int a=1;int *p=&a;return !p;}')
        for expr in ['++a','a++','--a','a--']:
            self.rejected('int main(){int a=0;return '+expr+';}')
    def test_constant_errors_and_unevaluated_operands(self):
        for expr in ['9223372036854775807+1','(-9223372036854775807-1)/-1','1/0','1%0','1<<64','1<<-1','-1<<1','1<<63']:
            with self.subTest(expr=expr):self.rejected('int main(){return '+expr+';}')
        for expr,n in [('0&&(1/0)',0),('1||(1/0)',1),('sizeof(1/0)',8)]:
            self.accepted('int main(){return '+expr+';}',n)
    def test_scopes_multiple_declarators_and_enum_ice(self):
        cases=[('typedef unsigned long size_t;int main(){size_t a=40,b=2;return a+b;}',42),
               ('int main(){int a=1;{int a=42;}return a;}',1),
               ('typedef int T;int main(){int T=42;return T;}',42),
               ('typedef int T;typedef int T;int main(){T a=42;return a;}',42),
               ('enum E{A=-2,B=A+44,C};int main(){return C;}',43),
               ('typedef enum E{A=(short)65535,B=A+43} E;int main(){E a=B;return a;}',42),
               ('int main(){int a[2+1];a[2]=42;return a[2];}',42)]
        for source,n in cases:
            with self.subTest(source=source):self.accepted(source,n)
        for source in ['typedef int T;typedef long T;int main(){return 0;}',
                       'int main(){int a;int a;return 0;}',
                       'enum E{A=9223372036854775807,B};int main(){return 0;}',
                       'enum E{A=18446744073709551615U};int main(){return 0;}',
                       'int main(){int a[1/0];return 0;}',
                       'int main(){unsigned signed a;return 0;}',
                       'int main(){short long a;return 0;}']:
            self.rejected(source)
    def test_aggregate_declarations_and_qualifiers(self):
        for source in ['typedef struct X{short a;unsigned char b;int *p;} X;int main(){X x={42,1,0};return x.a;}',
                       'typedef struct {int x;} X;int main(){X v={42};return v.x;}',
                       'struct A{int x;struct B{short y;} b;int z;};int main(){struct A a={1,{40},1};return a.x+a.b.y+a.z;}',
                       'int main(){const int a=42;const int *p=&a;return *p;}',
                       'int main(){int a=42;const int *p=&a;return *p;}',
                       'int main(){volatile short a=42;return a;}']:
            with self.subTest(source=source):self.accepted(source)
        for source in ['int main(){const int a=1;a=2;return a;}',
                       'int main(){const int a=42;int *p=&a;return *p;}',
                       'int main(){int *p=0;const int **q=&p;return 0;}',
                       'struct S{int x;};int main(){const struct S a={1};a.x=2;return a.x;}']:
            self.rejected(source)
    def test_narrow_function_boundaries(self):
        self.accepted('short f(short a);int main(){return f(65535);}short f(short a){return a;}',-1)
        self.accepted('_Bool f(_Bool a);int main(){return f(256);}_Bool f(_Bool a){return a;}',1)
    def test_parameter_adjustment_and_qualification(self):
        self.accepted('int f(const int x);int main(){return f(42);}int f(int x){return x;}',42)
        self.accepted('int f(int a[2+1]);int main(){int a[3];a[0]=42;return f(a);}int f(int a[3]){return a[0];}',42)
        self.rejected('static int f(){return 1;}int main(){return f();}')
        self.rejected('int f(int a[0]){return 1;}int main(){return 0;}')
    def test_large_stage3_source_uses_actual_backing(self):
        c=self.c.entry.compiler
        from test_anka110_bootstrap_tables import header
        def compile(source):
            c.reset()
            for at,value in [(68480,2),(68472,1048576),(68488,3*1048576),(68496,len(source)),(73216,2*1048576)]:c.lib.tc_put(at,value)
            words=header(256,4096,structures=(1048576,131056,4095,2048,64))
            for i in (5,6,7):words[i]+=1048576
            for i,value in enumerate(words):c.lib.tc_put(2*1048576+i*8,value)
            c.lib.tc_compile(source,len(source));self.assertEqual(c.lib.tc_get(49176),0)
            self.assertEqual(c.lib.tc_get(49152),len(source));self.assertEqual(c.lib.tc_sealed(),1)
            n=c.lib.tc_get(49224);buf=ctypes.create_string_buffer(n);c.lib.tc_copy(buf,n)
            return buf.raw
        fixture=(support.ROOT/'src/anka64/userspace_rebuild/types_tests.rs').read_text()
        match=re.search(r"let mut large=vec!\[b' ';(\d+)\];large.extend_from_slice\((b\"(?:[^\"\\]|\\.)*\")\)",fixture)
        self.assertIsNotNone(match)
        small=ast.literal_eval(match[2]);large=b' '*int(match[1])+small
        module=compile(large)
        self.assertEqual(module,compile(small),'source padding must not change code, symbols or metadata')
        status,entry,code,image=self.c.entry.link([module],3)
        self.assertEqual(status,0);self.assertEqual(entry,0)
        self.assertIn(56,[int.from_bytes(image[i:i+4],'little')>>26 for i in range(0,code,4)])  # RET requires the C launcher.
    def test_exact_guest_probe(self):
        source=(support.ROOT/"userspace/bin/types_probe.c").read_bytes()
        result=self.preprocessor.run(source)
        self.assertEqual(result.status,0,result)
        self.assertEqual(result.output,source)
        self.accepted(result.output.decode())
    def test_guest_fixture_sources_preprocess_without_repair(self):
        stage3=(support.ROOT/'src/anka64/userspace_rebuild/types_tests.rs').read_text()
        block=stage3.split('pub(crate) const CASES:',1)[1].split('\n];',1)[0]
        literals=re.findall(r'\bb"(?:[^"\\]|\\.)*"',block)
        self.assertTrue(literals)
        for literal in literals:
            source=ast.literal_eval(literal)
            with self.subTest(source=source):
                self.assertTrue(source.endswith(b'\n'))
                result=self.preprocessor.run(source)
                self.assertEqual(result.status,0,result)
                self.assertEqual(result.output,source)
                self.assertEqual(self.preprocessor.run(source[:-1]).status,9)
        service=(support.ROOT/'src/anka64/os/compiler_retry/service/tests.rs').read_text()
        service=service.split('fn tc137_types_real_service()',1)[1]
        for fixture in [stage3,service]:
            match=re.search(r"let mut large=vec!\[b' ';(\d+)\];large.extend_from_slice\((b\"(?:[^\"\\]|\\.)*\")\)",fixture)
            self.assertIsNotNone(match,'locate the actual large-source fixture')
            source=b' '*int(match[1])+ast.literal_eval(match[2])
            self.assertTrue(source.endswith(b'\n'))
            result=self.preprocessor.run(source)
            self.assertEqual(result.status,0,result)
            self.assertEqual(result.output,source)
    def test_p107_inline_and_included_source_expectations(self):
        # Read the actual integration fixtures and their asserted rejection
        # codes before paying for a guest fixed-point rebuild. Do not repair C.
        text=(support.ROOT/'src/anka64/userspace_rebuild.rs').read_text()
        body=text.split('fn p107_concrete_cc2_rebuild_runs_typed_pointer_and_rejects_raw_address()',1)[1]
        literal=r'\bb"(?:[^"\\]|\\.)*"'
        def sources(text):
            return [ast.literal_eval(s) for s in re.findall(literal,text)]
        expected={source:0 for source in sources(body)}
        def reject(block):
            match=re.search(r'CompilerRejected\((\d+)\)',block)
            if match:
                for source in sources(block):expected[source]=int(match[1])
        # Balanced assertion parentheses; C string contents are opaque tokens.
        for start in re.finditer(r'assert!\(',body):
            depth=0
            for token in re.finditer(r'"(?:[^"\\]|\\.)*"|//[^\n]*|[()]',body[start.end()-1:]):
                if token[0]=='(':depth+=1
                elif token[0]==')':
                    depth-=1
                    if depth==0:
                        reject(body[start.start():start.end()-1+token.end()]);break
            else:self.fail('unterminated P107 assertion')
        # The typed read/write rejection fixtures are arrays used by a loop.
        for match in re.finditer(r'for source in \[(.*?)\] \{(.*?)\n        \}',body,re.S):
            reject(match[0])
        self.assertEqual(len(expected),20)
        self.assertEqual(sorted(expected.values()),[0]*9+[3]+[9]*10)
        for source,status in expected.items():
            with self.subTest(source=source):
                result=self.preprocessor.run(source)
                self.assertEqual(result.status,0,result)
                for profile in ('stage3','abi2'):
                    error,image=self.c.compile(result.output,profile)
                    self.assertEqual(error,status,(profile,source))
                    if status:self.assertEqual(image,b'')
                    else:self.assertEqual(self.c.entry.link([image],3)[0],0,(profile,source))
        programs=re.findall(r'include_bytes!\("\.\./\.\./(userspace/bin/[^"\n]+)"\)',body)
        self.assertEqual(len(programs),6)
        for path in programs:
            with self.subTest(path=path):
                result=self.preprocessor.run((support.ROOT/path).read_bytes())
                self.assertEqual(result.status,0,result)
                self.accepted(result.output)
        scoped=next(source for source in expected if b'if(1){char b;}' in source)
        self.accepted(scoped,0)
        print('P107 native preflight: 20 inline cases and six included programs passed preprocessing, compiler and linker checks; guest runtime remains separate.')
    def test_literal_tokens_cross_preprocessing_and_both_compilers(self):
        for literal,value in [("1'024",1024),("0xF'F",255),("0b10'1010",42),("0'644",420),
                              ("42'000UL",42000),("18'446'744'073'709'551'615U",-1)]:
            source=('int main(){return '+literal+';}\n').encode()
            result=self.preprocessor.run(source)
            self.assertEqual(result.status,0,result)
            self.accepted(result.output.decode(),value)
        for literal in ["0x'F","1'Q","42'u","0'8","0b10'2"]:
            source=('int main(){return '+literal+';}\n').encode()
            result=self.preprocessor.run(source)
            self.assertEqual(result.status,0,result)
            self.rejected(result.output.decode())
    def test_large_service_source_and_selected_refusal(self):
        fixture=(support.ROOT/'src/anka64/os/compiler_retry/service/tests.rs').read_text().split('fn tc137_types_real_service()',1)[1]
        match=re.search(r"let mut large=vec!\[b' ';(\d+)\];large.extend_from_slice\((b\"(?:[^\"\\]|\\.)*\")\)",fixture)
        self.assertIsNotNone(match)
        small=ast.literal_eval(match[2]);source=b' '*int(match[1])+small
        status,image=self.c.abi.compile(source);self.assertEqual(status,0);self.assertTrue(image)
        status,small_image=self.c.abi.compile(small);self.assertEqual(status,0)
        self.assertEqual(image,small_image,'source padding must not change the ABI-2 module')
        self.assertEqual(self.c.entry.link([image],3)[0],0)
        try:
            n=len(source)+8
            self.c.abi.lib.set_source_policy(n,n,n,n)
            self.assertEqual(self.c.abi.compile(source)[0],0)
            self.c.abi.lib.set_source_policy(n,n,n,n-1)
            self.assertNotEqual(self.c.abi.compile(source)[0],0)
        finally:self.c.abi.lib.set_source_policy(262144,262144,1048576,4194304)

if __name__=='__main__':unittest.main(verbosity=2)
