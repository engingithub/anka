#!/usr/bin/env python3
"""PP136 source-level conformance of the actual guest C engine, run natively.

No Rust compilation, guest acceptance or host preprocessing fallback. Compiler
fixed-point source is compared byte-for-byte, not just by a success exit code.
"""
import ast
import json
from pathlib import Path
import re
import unittest

from anka_preprocessing_native import Engine, ROOT, SOURCE, policy

TOKEN = re.compile(rb'''(?:u8|u|U|L)?"(?:\\.|[^"\\])*"|(?:u|U|L)?'(?:\\.|[^'\\])*'|[A-Za-z_]\w*|(?:\d|\.\d)(?:[eEpP][+-]|'[A-Za-z_0-9]|[\w.])*|\.\.\.|<<=|>>=|##|&&|\|\||==|!=|<=|>=|<<|>>|->|\+\+|--|[+*/%&^|\-]=|\S''')

def tokens(data):
    return [t.decode() for t in TOKEN.findall(data)]


class Preprocessing(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.engine=Engine();cls.addClassCleanup(cls.engine.close)

    def check(self,source,want,**kwargs):
        result=self.engine.run(source.encode() if isinstance(source,str) else source,**kwargs)
        self.assertEqual(result.status,0,result)
        self.assertEqual(tokens(result.output),want,result)
        return result

    def reject(self,source,status=None,**kwargs):
        result=self.engine.run(source.encode() if isinstance(source,str) else source,**kwargs)
        self.assertNotEqual(result.status,0,result)
        if status is not None:self.assertEqual(result.status,status,result)
        self.assertEqual(result.output,b'', 'partial source escaped admission')
        return result

    def test_all_30_accepted_source_fixtures(self):
        cases=json.loads((ROOT/'docs/PREPROCESSING_CASES.json').read_text())['cases']
        self.assertEqual(len(cases),30)
        for case in cases:
            with self.subTest(case=case['name']):
                source=case.get('source')
                if source is None:
                    r=case['source_recipe'];source=r['prefix_byte']*r['prefix_count']+r['suffix']
                headers={key[1:-1]:body.encode() for key,body in case.get('authorized_headers',{}).items()}
                bindings=[(requester,ord(key[0]),key[1:-1],key[1:-1])
                          for requester in ['/main.c',*headers] for key in case.get('authorized_headers',{})]
                if 'expected_error' in case:self.reject(source,members=headers.items(),bindings=bindings)
                else:self.check(source,case['expected_tokens'],members=headers.items(),bindings=bindings)

    def test_fixed_point_source_bytes_are_unchanged(self):
        for name in ('ankacc2_stage3.c','ankapp.c','ankald.c'):
            source=(SOURCE.parent/name).read_bytes()
            result=self.engine.run(source)
            self.assertEqual(result.status,0,(name,result))
            self.assertEqual(result.output,source,name)

    def test_p107_heap_return_modules_are_complete_source_files(self):
        # Read the actual two-module fixture used by the expensive P107 guest
        # witness. Do not duplicate or repair its source bytes in this check.
        fixture=(ROOT/'src/anka64/userspace_rebuild/malloc_tests.rs').read_text()
        block=fixture.split('fn check_module_heap_return(',1)[1].split('\nfn compile(',1)[0]
        literals=re.findall(r'\bb"(?:[^"\\]|\\.)*"',block,re.S)
        self.assertEqual(len(literals),2,'expected the caller and heap-return helper modules')
        header=(ROOT/'userspace/include/stdlib.h').read_bytes()
        for literal in literals:
            source=ast.literal_eval(literal)
            with self.subTest(source=source):
                result=self.engine.run(source,root='/bin/malloc_probe.c',
                    members=[('/include/stdlib.h',header)])
                self.assertEqual(result.status,0,result)
                self.assertEqual(result.output,source)
                self.assertTrue(source.endswith(b'\n'))
                # PP136 still rejects an incomplete file; ingestion must never
                # silently append the missing byte to make a fixture pass.
                self.reject(source[:-1],9)

    def test_phase_order_splices_comments_crlf_and_physical_diagnostics(self):
        self.check('#de\\\nfine X 4\\\r\n2\r\nX\r\n',['42'])
        self.check('/*\\\n*/ int/**/x;\n',['int','x',';'])
        self.check('// one\\\n#error not active\nint x;\n',['int','x',';'])
        r=self.reject('int x;\r\n#de\\\nfine X 1\r\n#error fail\r\n',22)
        self.assertGreater(r.offset,20)
        for bad in ('x','x\\\n','x\ry\n','x\0\n','/*x\n','"x\ny"\n'):
            self.reject(bad,9)

    def test_inactive_groups_have_no_effects_but_balance(self):
        self.check('#if 0\n#define X 1\n#undef KEEP\n#error no\n#include "no"\n#if 1/0\n#endif\n#endif\nKEEP X\n',
                   ['9','X'],predefines=b'#define KEEP 9\n')
        for s in ('#else\n','#endif\n','#if 1\n','#if 0\n#else\n#else\n#endif\n',
                  '#if 1\n#else\n#elif 0\n#endif\n','#if 0\n#else junk\n#endif\n'):
            self.reject(s,10)

    def test_integer_precedence_signed_unsigned_and_checked_operations(self):
        true=['2+3*4==14','(2+3)*4==20','-7/3==-2','-7%3==-1','7%-3==1',
              '(-1>>1)==-1','0xffffffffffffffffU/3==6148914691236517205U',
              '0xffffffffffffffffU%3==0','0xffffffffffffffffU/0x8000000000000000U==1',
              '0xffffffffffffffffU+1U==0','-1>1U','(1 ? -1 : 0U)>1U',
              '(0 ? 0U : -1)>1U','010==8','0xdead==57005',"'\\n'==10", "L'A'==65",
              '1<<3==8','(12&10)==8','(12^10)==6','(12|10)==14','~0U==0xffffffffffffffffU',
              '1 || 1/0','!(0 && 1/0)','1 ? 1 : 1/0','0 ? 1/0 : 1',
              '1 ? 0 ? 0 : 1 : 0','UNDEFINED==0','(1<2)==1','(1>=2)==0']
        for e in true:
            with self.subTest(expression=e):self.check('#if '+e+'\nyes\n#else\nno\n#endif\n',['yes'])
        for e in ['1/0','1%0','9223372036854775807+1','(-9223372036854775807-1)/-1',
                  '(-9223372036854775807-1)%-1','9223372036854775807*2','1<<64','1<<-1',
                  '1<<63','0 && (1+)','1 || (2*)','1 ? 2 : (3+)','0xU','09','1.0',"'ab'"]:
            with self.subTest(expression=e):self.reject('#if '+e+'\nyes\n#endif\n',11)

    def test_unsigned_division_boundaries_use_cpu_division(self):
        values=[0,1,2,3,(1<<63)-1,1<<63,(1<<63)+1,(1<<64)-1]
        for a in values:
            for b in values[1:]:
                expr=f'{a}U/{b}U=={a//b}U && {a}U%{b}U=={a%b}U'
                self.check('#if '+expr+'\nyes\n#endif\n',['yes'])

    def test_tc137_digit_separators_survive_tokens_macros_and_splices(self):
        source=b"1'024 0xA'B 0b10'10 0'644 'a' L'A' \"1'024\"\n"
        result=self.engine.run(source)
        self.assertEqual(result.status,0,result)
        self.assertEqual(result.output,source)
        self.check("#define ID(x) x\n#define CAT(a,b) a##b\n#define S(x) #x\n"
                   "ID(1'024) CAT(0xA,1'F) CAT(0b,10'10) S(1'024)\n",
                   ["1'024","0xA1'F","0b10'10",'"1\'024"'])
        self.check("#define N 1'\\\n024\nN\n",["1'024"])
        self.check("#define N 1'\\\r\n024\r\nN\r\n",["1'024"])
        # A preprocessing number may contain a nondigit after its apostrophe.
        # Integer conversion is where an invalid complete token is rejected.
        self.check("1'Q 0x'F 42'u\n",["1'Q","0x'F","42'u"])
        self.reject("1'024\n",16,selected={'token_bytes':4})
        self.check("1'024\n",["1'024"],selected={'token_bytes':5})

    def test_tc137_conditional_integer_tokens_validate_bases_and_separators(self):
        for expression in ["1'024==1024","0xA'B==171","0b10'10==10","0B1'0==2",
                           "0'644==420","42'000ULL==42000","18'446'744'073'709'551'615U==0xffffffffffffffffU",
                           "0b1"+"0"*63+"==0x8000000000000000U"]:
            with self.subTest(expression=expression):
                self.check('#if '+expression+'\nyes\n#endif\n',['yes'])
        for expression in ["0b","0b2","0b10'2","0x'F","1'Q","42'u","0'8",
                           "18'446'744'073'709'551'616U","0b1"+"0"*64]:
            with self.subTest(expression=expression):
                self.reject('#if '+expression+'\nyes\n#endif\n',11)
        self.reject("#if 1 || 0b2\nyes\n#endif\n",11)
        for source in ["1'\n","'unterminated\n","1'024\0\n"]:
            self.reject(source,9)

    def test_tc137_guest_conditional_transport_oracles_match_exact_native_bytes(self):
        fixture=(ROOT/'src/anka64/source_bundle/pp136_tests.rs').read_text()
        block=fixture.split('fn tc137_preprocessing_integer_tokens_guest()',1)[1].split('\nfn bundle(',1)[0]
        literals=re.findall(r'\bb"(?:[^"\\]|\\.)*"',block)
        self.assertEqual(len(literals),5,'complete-file assertion, input/output pair and two rejected inputs')
        _,source,want,bad_binary,bad_suffix=map(ast.literal_eval,literals)
        result=self.engine.run(source)
        self.assertEqual(result.status,0,result)
        self.assertEqual(result.output,want)
        for source in [bad_binary,bad_suffix]:
            self.reject(source,11)

    def test_function_rescan_crosses_replacement_boundary(self):
        self.check('#define F(x) x+x\n#define A F\nA(2)\n',['2','+','2'])
        self.check('#define F(x) x\nF\n(42)\n',['42'])
        self.check('#define F(x) x\nF(F(F(1))) F(2)\n',['1','2'])
        self.check('#define A B\n#define B A\nA B A\n',['A','B','A'])
        self.check('#define F(x) x\n#define G F\nF(G)(1)\n',['F','(','1',')'])

    def test_argument_boundaries_variadic_and_empty_replacements(self):
        self.check('#define F(a,b) a b\nF((1,2),"a,b")\n',['(','1',',','2',')','"a,b"'])
        self.check('#define V(x,...) x __VA_ARGS__\nV(1,2,3)\n',['1','2',',','3'])
        self.check('#define EMPTY\n#define Z() 42\nZ() EMPTY\n',['42'])
        for s in ['#define F(x,x) x\n','#define F(a,b) a\nF(1)\n',
                  '#define F(x) x\nF({1,2})\n','#define Z() 1\nZ(2)\n',
                  '#define V(x,...) x\nV(1)\n','#define V(...) __VA_OPT__(x)\n']:
            self.reject(s,12)

    def test_stringize_padding_escapes_and_pasting_only_original_operators(self):
        self.check('#define S(x) #x\nS( a  + /*c*/ b ) S() S("a\\\\b")\n',
                   ['"a + b"','""','"\\"a\\\\\\\\b\\""'])
        self.check('#define C(a,b) a##b\nC(,x) C(x,) C(,) C(+,=)\n',['x','x','+='])
        self.check('#define HASH #\n#define JOIN(a,b) a##b\nJOIN(HASH,HASH)\n',['HASHHASH'])
        for s in ('#define F(x) ##x\n','#define F(x) x##\n','#define F(x) #3\n'):
            self.reject(s,12)
        self.reject('#define C(a,b) a##b\nC(/,*)\n',13)

    def test_compatible_redefinition_and_protected_predefines(self):
        self.check('#define X a + b\n#define X a   + b\nX\n',['a','+','b'])
        self.reject('#define X 1\n#define X 2\n',12)
        self.reject('#undef X\n',12,predefines=b'#define X 1\n')
        self.reject('#define X 1\n',12,predefines=b'#define X 1\n')
        self.reject('#define D defined\n#if D(X)\n#endif\n',11)

    def test_header_authority_distinguishes_requester_delimiter_and_exact_spelling(self):
        members=[('private',b'int x;\n'),('h',b'#include "alias"\n')]
        self.check('#include <alias>\n',['int','x',';'],members=members,bindings=[('/main.c',60,'alias','private')])
        self.reject('#include "alias"\n',2,members=members,bindings=[('/main.c',60,'alias','private')])
        self.reject('#include "./alias"\n',2,members=members,bindings=[('/main.c',34,'alias','private')])
        self.reject('#include "h"\n',2,members=members,
                    bindings=[('/main.c',34,'h','h'),('/main.c',34,'alias','private')])
        self.check('#include "h"\n',['int','x',';'],members=members,
                   bindings=[('/main.c',34,'h','h'),('h',34,'alias','private')])
        self.reject('#define H "a" "b"\n#include H\n',8)
        self.reject('#define H <a .h>\n#include H\n',2,members=[('h',b'int x;\n')],
                    bindings=[('/main.c',60,'a.h','h')])
        self.check('#define H <a .h>\n#include H\n',['int','x',';'],members=[('h',b'int x;\n')],
                   bindings=[('/main.c',60,'a .h','h')])

    def test_literals_are_single_tokens_before_macro_lookup(self):
        self.check('#define L replaced\n#define u8 replaced\nL"hi" u8"hello"\n',['L"hi"','u8"hello"'])

    def test_serialization_does_not_fuse_tokens_and_preserves_pp_numbers(self):
        self.check('#define F(x) x\nF(+) + F(/) * F(<) < F(1e+2)\n',
                   ['+','+','/','*','<','<','1e+2'])
        self.check('#define CAT(a,b) a##b\nCAT(1,e+2) CAT(L,"abc")\n',
                   ['1e','+','2','L"abc"'])

    def test_nested_suppression_remains_on_argument_tokens_after_outer_return(self):
        self.check('#define f(x) x\n#define g(x) f(x)\nf(g)(2) g(f)(3)\n',
                   ['2','f','(','3',')'])

    def test_each_resource_is_selected_and_exhaustion_has_no_output(self):
        self.reject('abcd\n',16,selected={'token_bytes':3})
        self.check('abcd\n',['abcd'],selected={'token_bytes':4})
        self.reject('#define A 1\n#define B 2\n',17,selected={'macro_count':1})
        self.check('#define A 1\n#define B 2\nA B\n',['1','2'],selected={'macro_count':2})
        self.reject('#define F(a,b) a\n',18,selected={'parameter_count':1})
        self.reject('#if 1\n#if 1\n#endif\n#endif\n',19,selected={'conditional_depth':1})
        self.reject('#define A B\n#define B C\nA\n',20,selected={'expansion_depth':1})
        self.reject('int x;\n',15,selected={'work_steps':1})
        self.reject('int x;\n',14,selected={'workspace_bytes':1024,'macro_count':1,
                    'parameter_count':1,'conditional_depth':1,'member_count':1})
        self.reject('int x;\n',7,capacity=6)
        self.check('int x;\n',['int','x',';'],capacity=7)

    def test_larger_sources_names_and_include_depth_have_no_old_caps(self):
        self.check(' '*70000+'int x;\n',['int','x',';'])
        name='n'*180
        self.check('#include "'+name+'"\n',['x'],members=[(name,b'x\n')])
        members=[('h'+str(i),('#include "h'+str(i+1)+'"\n').encode()) for i in range(40)]
        members.append(('h40',b'x\n'))
        self.check('#include "h0"\n',['x'],members=members)
        self.reject('#include "h0"\n',5,members=members,selected={'include_depth':32})

    def test_policy_invalidity_and_binding_duplicates_fail_before_copy(self):
        for key in policy():
            with self.subTest(key=key),self.assertRaises(ValueError):policy({key:0})
        with self.assertRaises(ValueError):self.engine.run(b'x\n',selected={'source_bytes':1})
        with self.assertRaises(ValueError):self.engine.run(b'x\n',bindings=[('/main.c',34,'x','/main.c')]*2)
        with self.assertRaises(ValueError):self.engine.run(b'x\n',members=[('/main.c',b'other\n')])
        with self.assertRaises(ValueError):self.engine.run(b'x\n',members=[('h',b'x\n'),('h',b'x\n')])


if __name__=='__main__':unittest.main(verbosity=2)
