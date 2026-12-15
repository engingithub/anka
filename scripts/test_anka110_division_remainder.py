#!/usr/bin/env python3
"""TC133: execute actual emitted C arithmetic; protected Fabric acceptance is separate."""
import ast
import ctypes
import random
import re
import struct
import unittest
from pathlib import Path
import test_anka110_short_circuit as logic
from test_anka110_subscript import AbiCompiler, code_of

MIN=-(1<<63)
MAX=(1<<63)-1

def literal(n):
    return '(0-9223372036854775807-1)' if n==MIN else f'({n})'

def oracle(a,b):
    if b==0 or (a==MIN and b==-1):raise logic.ArithmeticFault()
    q=abs(a)//abs(b)
    if (a<0)!=(b<0):q=-q
    return q,a-q*b

def load(reg,value):
    # Independent literal construction. R13 is untouched by DIV/REM.
    words=[(22<<26)|(reg<<22),(22<<26)|(13<<22)|16]
    for shift in (48,32,16,0):
        words.extend([(6<<26)|(reg<<22)|(reg<<18)|(13<<14),
                      (22<<26)|(12<<22)|((value>>shift)&65535),
                      (4<<26)|(reg<<22)|(reg<<18)|(12<<14)])
    return struct.pack('<'+'I'*len(words),*words)

class DivisionRemainder(unittest.TestCase):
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

    def test_direct_instructions_match_oracle_and_have_no_loop(self):
        lib=self.stage.lib
        values=[MIN,MIN+1,-65536,-255,-7,-3,-2,-1,0,1,2,3,7,255,65536,MAX-1,MAX]
        pairs=[(a,b) for a in values for b in values]
        rng=random.Random(133)
        pairs += [(logic.signed(rng.getrandbits(64)),logic.signed(rng.getrandbits(64))) for _ in range(300)]
        suffix=struct.pack('<II',(10<<26)|(4<<18),56<<26)
        for op in (51,52):
            for profile in ('stage3','abi2'):
                self.stage.reset()
                if profile=='abi2':self.assertEqual(lib.abi_qbinary(None,1|(op<<32),1),1)
                else:
                    error,code=self.compile('int main(){return 7'+('/' if op==51 else '%')+'3;}','raw')
                    self.assertEqual(error,0)
                    instructions=struct.unpack('<'+'I'*(len(code)//4),code)
                    emitted=[w for w in instructions if w>>26==op-39]
                    self.assertEqual(len(emitted),1)
                    self.stage.reset()
                    # Isolate the one instruction emitted by the actual Stage-3 parser.
                    lib.tc_put(73728,emitted[0]);lib.tc_put(49224,4)
                self.assertEqual(lib.tc_get(49176),0)
                n=lib.tc_get(49224);out=ctypes.create_string_buffer(n);lib.tc_copy(out,n)
                self.assertEqual(n,16 if profile=='abi2' else 4)
                self.assertFalse(any(w>>26 in (48,50,57) for w in struct.unpack('<'+'I'*(n//4),out.raw)))
                for a,b in pairs:
                    code=load(6 if profile=='abi2' else 5,a)+load(4,b)+out.raw+suffix
                    if b==0 or (a==MIN and b==-1):
                        with self.assertRaises(logic.ArithmeticFault,msg=(profile,op,a,b)):
                            logic.execute(code,100)
                    else:
                        q,r=oracle(a,b)
                        self.assertEqual(logic.execute(code,100),q if op==51 else r,(profile,op,a,b))
                        self.assertEqual(a,q*b+r)
                        self.assertLess(abs(r),abs(b))

    def test_parser_signed_boundaries_in_all_profiles(self):
        for a,b in [(7,3),(-7,3),(7,-3),(-7,-3),(MIN,1),(MIN,MIN),(MAX,MIN),(MIN,MAX),(MIN,2),(MIN,-2),(0,-1),(MAX,1)]:
            for op,want in zip(('/','%'),oracle(a,b)):
                self.check('int main(){return '+literal(a)+op+literal(b)+';}',want)

    def test_precedence_associativity_parentheses_and_nested_calls(self):
        for expr,want in [('20/3*2',12),('20/3/2',3),('20%6*2',4),('20/3%2',0),
            ('20%6/2',1),('20/(3+2)',4),('3+20/4*2',13),('20/(8/2)',5),
            ('20/4<<1',10),('1+7%3==2',1),('7/3>1&&7%3==1',1)]:
            self.check('int main(){return '+expr+';}',want)
        self.check('int f(int n);int main(){return f(60)/f(10);}int f(int n){return n/2+1;}',5)

    def test_char_promotion_and_scalar_loads(self):
        self.check('int main(){char c=255;int a[2];a[0]=7;a[1]=3;return c/10+c%10+a[0]/a[1]+a[0]%a[1];}',33)
        self.check('int main(){int n=-7;int *p=&n;return *p/3+*p%3;}',-3)

    def test_once_left_to_right_operands_and_live_values(self):
        self.check('int step(int *n);int main(){int n=0;int x=step(&n)/step(&n);int y=step(&n)%step(&n);return n*100+x*10+y;}int step(int *n){*n=*n+1;return *n;}',403)
        self.check('int step(int *n);int main(){int n=0;int x=0&&(step(&n)/0);int y=1||(step(&n)%0);return n+x+y;}int step(int *n){*n=*n+1;return *n;}',1)
        self.check('int f(int a,int b);int main(){return f(77,10);}int f(int a,int b){int x=19;int y=a/b;int z=a%b;return a+b+x+y+z;}',120)

    def test_faults_and_short_circuit(self):
        for expr in ('7/z','7%z','n/-1','n%-1'):
            declarations='int z=0;int n=0-9223372036854775807-1;'
            for body in ('return '+expr+';', 'int x='+expr+';return syscall(0,99,0,0);'):
                source='int main(){'+declarations+body+'}'
                for profile in ('raw','protected','abi2'):
                    error,code=self.compile(source,profile);self.assertEqual(error,0,(profile,source))
                    if profile=='raw':
                        with self.assertRaises(logic.ArithmeticFault):logic.execute(code)
            self.check('int main(){'+declarations+'return 0&&('+expr+');}',0)
            self.check('int main(){'+declarations+'return 1||('+expr+');}',1)
            for prefix in ('1&&','0||','0&','1|'):
                error,code=self.compile('int main(){'+declarations+'return '+prefix+'('+expr+');}','raw')
                self.assertEqual(error,0)
                with self.assertRaises(logic.ArithmeticFault):logic.execute(code)

    def test_reject_nonscalars_including_skipped_operands(self):
        for op in ('/','%'):
            for expr in ('p'+op+'1','1'+op+'p','p'+op+'p','0&&(p'+op+'1)','1||(1'+op+'p)'):
                self.reject('int main(){int *p=0;return '+expr+';}')
            self.reject('int main(){int a[2];return a'+op+'2;}')
            self.reject('void f();int main(){return f()'+op+'1;}void f(){return;}')
            self.reject('void f();int main(){return 1'+op+'f();}void f(){return;}')
            self.reject('struct S{int n;};int f(struct S *p){return *p'+op+'1;}')
        lib=self.stage.lib
        for op in (51,52):
            for typ in (0,3,100,65537,65538):
                for left,right in ((typ,1),(1,typ),(typ,typ)):
                    self.stage.reset()
                    self.assertEqual(lib.abi_qbinary(None,left|(op<<32)|(1<<40),right|(1<<32)),0)
                    self.assertEqual(lib.tc_get(49176),9)

    def test_rvalue_and_null_provenance(self):
        for op in ('/','%'):
            for source in ['int main(){int x=1;(x'+op+'2)=3;return x;}',
                           'int main(){int x=1;return &(x'+op+'2);}',
                           'int main(){int *p=0;p=0'+op+'1;return 0;}']:
                self.reject(source)

    def test_comments_and_malformed_tokens(self):
        self.check('int main(){int a=7;a/=3;return a;}',2)
        self.check('int main(){int a=7;a%=3;return a;}',1)
        for source in ('int main(){return 7/ /* gap */3;}', 'int main(){return 7%/**/3;}','int main(){return 7/ // gap\n3;}'):
            self.check(source,2 if '7/' in source else 1)
        for source in ('int main(){return 7//comment\n/3;}','int main(){return 7/ /* gap */ /3;}',
            'int main(){return 7%%3;}','int main(){return /3;}','int main(){return 7%;}',
            'int main(){int a=7;a/ =3;return a;}','int main(){int a=7;a% =3;return a;}',
            'int main(){int a=7;a/ /**/=3;return a;}'):
            # The first source has a genuine line comment followed by one division.
            if source.startswith('int main(){return 7//'):self.check(source,2)
            else:self.reject(source)

    def test_exhaustion_never_seals_partial_arithmetic(self):
        for profile in ('raw','protected','abi2'):
            error,code=self.compile('int main(){int x=7;'+('x=x/3+x%3;'*24)+'return x;}',profile,4096)
            self.assertNotEqual(error,0,profile);self.assertEqual(code,b'')

    def test_abi2_self_source_and_parser_frame_bound(self):
        root=Path(__file__).resolve().parents[1]
        # The privileged producer uses trusted construction profile 3. It is
        # word-oriented implementation code, not an ordinary application TU.
        frames=self.stage.producer_frames()
        self.assertLessEqual(frames['q47'],2048)
        self.assertLessEqual(len(frames),256)
        self.assertNotIn('qdivrem',frames)

    def test_cpu_opcode_contract_matches_both_emitters(self):
        root=Path(__file__).resolve().parents[1]
        desc=(root/'src/anka64/desc.rs').read_text()
        for name,opcode in [('div',12),('rem',13)]:
            row=re.search(r'InsnDesc \{ name: "'+name+r'".*?\}',desc)[0]
            self.assertIn(f'opcode: 0x{opcode:02X}',row)
            self.assertIn('Format::R',row);self.assertIn('MemEffect::None',row);self.assertIn('FlagEffect::None',row)
            self.assertIn(f'define op_{name} = bvconst({opcode}, 8)',(root/'theories/anka64_isa_semantics.kleis').read_text())
        for profile in ('raw','protected','abi2'):
            for symbol,opcode in [('/',12),('%',13)]:
                error,code=self.compile('int main(){return 7'+symbol+'3;}',profile)
                self.assertEqual(error,0)
                words=struct.unpack('<'+'I'*(len(code)//4),code)
                selected=[w for w in words if w>>26 in (12,13)]
                self.assertEqual(selected,[(opcode<<26)|(4<<22)|(5<<18)|(4<<14)])
                self.assertFalse(any(w>>26 in (48,57) for w in words))

    def test_exact_laptop_fixtures(self):
        text=(Path(__file__).resolve().parents[1]/'src/anka64/userspace_rebuild/division_remainder_tests.rs').read_text()
        probe=re.search(r'PROBE:.*?br#"(.*?)"#;',text,re.S)[1]
        cases=[ast.literal_eval('b"'+x+'"') for x in re.findall(r'\(b"(.*?)",ProcessResult::',text)]
        invalid=re.findall(r'b"(.*?)"',re.search(r'INVALID:.*?= &\[(.*?)\n\];',text,re.S)[1])
        self.check(probe,0)
        for source in invalid:self.reject(source)
        for profile in ('protected','abi2'):
            for source in cases:self.assertEqual(self.compile(source,profile)[0],0,(profile,source))

if __name__=='__main__':unittest.main(verbosity=2)
