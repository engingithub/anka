#!/usr/bin/env python3
"""Exercise CC_B's actual generated lexer/parser/emitter fragments natively.

Only source transport, identifier loads and instruction transport are adapted.
This is diagnostic evidence; the Rust witnesses run the real CC_A -> CC_B path.
"""
import ast
import ctypes
import operator
import os
from pathlib import Path
import re
import shlex
import struct
import subprocess
import tempfile
import unittest

from test_anka110_bootstrap_tables import check_seed_literals, native_memory
from test_anka110_short_circuit import execute, native_shifts

ROOT = Path(__file__).resolve().parents[1]
GENERATOR = (ROOT / 'src/anka64/guest_compiler/canonical_source.rs').read_text()
CONSTANTS = dict(re.findall(r'const (\w+): i64\s*=\s*([^;]+);',
                           (ROOT / 'src/anka64/guest_compiler.rs').read_text()))
RUN_POLICY = Path(os.environ.get('ANKA_COMPILER_RUN_CONFIG', ROOT/'config/compiler-run.conf'))
SOURCE_CAPACITY = int(dict(line.split('=', 1) for line in RUN_POLICY.read_text().splitlines()
                           if line and not line.startswith('#'))['bootstrap_source_bytes'])
if SOURCE_CAPACITY <= 8:
    raise ValueError('bootstrap_source_bytes must include a payload and its 8-byte envelope')


def constant(expression):
    """Read just integer constant expressions, never execute Rust or arbitrary code."""
    def visit(node):
        if isinstance(node, ast.Constant) and isinstance(node.value, int):
            return node.value
        if isinstance(node, ast.Name):
            return constant(CONSTANTS[node.id])
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
            return -visit(node.operand)
        operations = {ast.Add: operator.add, ast.Sub: operator.sub,
                      ast.Mult: operator.mul, ast.LShift: operator.lshift,
                      ast.RShift: operator.rshift, ast.BitOr: operator.or_}
        if isinstance(node, ast.BinOp) and type(node.op) in operations:
            return operations[type(node.op)](visit(node.left), visit(node.right))
        raise AssertionError(('unsupported generator constant', expression))
    return visit(ast.parse(expression.strip(), mode='eval').body)


def body(name):
    match = re.search(r'^fn ' + name + r'\([^\n]*\) -> String \{\n(.*?)^}',
                      GENERATOR, re.M | re.S)
    assert match, name
    return match[1]


def string(literal):
    # Rust's escaped physical newline removes following indentation.
    return ast.literal_eval(re.sub(r'\\\n\s*', '', literal))


def fragments(name, **bindings):
    """Render the literal format! fragments; fail on an unknown generator form."""
    text = body(name)
    result = []
    for match in re.finditer(r'format!\(\s*("(?:[^"\\]|\\[\s\S])*")\s*,', text):
        start = end = match.end()
        depth = 1
        while depth:
            depth += (text[end] == '(') - (text[end] == ')')
            end += 1
        args = re.sub(r'//[^\n]*', '', text[start:end-1]).strip()
        values = {}
        keys = list(re.finditer(r'(\w+)\s*=\s*', args))
        for i, key in enumerate(keys):
            value = args[key.end():keys[i+1].start() if i+1 < len(keys) else len(args)].strip().rstrip(',')
            if value.startswith('cmp_emit('):
                values[key[1]] = fragments('cmp_emit', skip_cond=constant(value[9:-1]))[0]
            else:
                values[key[1]] = bindings[value] if value in bindings else constant(value)
        positional = [] if keys else [constant(value) for value in args.split(',') if value.strip()]
        result.append(string(match[1]).format(*positional, **values))
    if not result:
        match = re.fullmatch(r'\s*("(?:[^"\\]|\\[\s\S])*")\.(?:to_string|into)\(\)\s*', text)
        assert match, name
        result.append(string(match[1]))
    return result


def extended_lexer():
    old, new, arithmetic = fragments('extended_nexttoken')
    seed = fragments('canonical_nexttoken')[0]
    assert seed.count(old) == 1
    return seed.replace(old, new).replace('int ch = peekchar(); ', arithmetic)


class BootstrapComparisons(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory(prefix='anka-ccb-comparisons-')
        cls.addClassCleanup(cls.temp.cleanup)
        names = ('peekchar', 'advance', 'skipws', 'classifykw', 'setchartok',
                 'scannumber', 'scanident', 'validateutf8', 'scanstring',
                 'enci', 'encr', 'encb', 'emit', 'exprsave', 'exprrestore',
                 'compileunary', 'compilemult', 'compileadd', 'compileshift',
                 'compileeq', 'compilebitor')
        pieces = [fragments('extended_compilemult' if name == 'compilemult' else 'canonical_' + name)[0] for name in names]
        pieces += [extended_lexer(), fragments('extended_compilerel')[0],
                   fragments('canonical_compilebitand')[0].replace('compileshift();', 'compileeq();'),
                   fragments('canonical_compileexpr')[0].replace('compileeq();', 'compilebitor();'),
                   fragments('canonical_nexttoken')[0].replace('int nexttoken()', 'int seednexttoken()')]
        source = re.sub(r'\bword\b', 'encoded_word', '\n'.join(pieces))
        check_seed_literals(source)
        prototypes = '\n'.join(m[0].rsplit('{', 1)[0] + ';'
                               for m in re.finditer(r'int \w+\([^;{}]*\)\s*\{', source))
        source = native_memory(native_shifts(source))
        source = re.sub(r'\b(\d+)\b', r'\1LL', source).replace(';', ';\n')
        pre = r'''
#include <stdint.h>
#include <string.h>
#include <assert.h>
typedef int64_t word;
static word memory[262144];
static unsigned char input[TC_SOURCE_CAPACITY];
#define M(a) memory[(a)/8]
word tc_shr(word a,word b){return (word)((uint64_t)a>>(b&63));}
word tc_shl(word a,word b){return (word)((uint64_t)a<<(b&63));}
word readbyte(word i){assert(i>=0 && i<M(49160));return input[i];}
word compileprimary(void);
'''
        post = r'''
word compileprimary(void){
 word tok=M(49184), value=M(49192), name=M(49200), len=M(49208);
 if(tok==1){nexttoken();emit(enci(22,4,0,value));return 0;}
 if(tok==2 && len==1 && (input[name]=='a' || input[name]=='b')){
  nexttoken();emit(encr(10,4,input[name]=='a'?1:2,0));return 0;}
 if(tok==10){nexttoken();compileexpr();if(M(49184)!=11){M(49176)=1;return 0;}
  nexttoken();return 0;}
 M(49176)=1;M(49184)=0;return 0;
}
void reset(const char *s,word n){assert(n>=0 && n<=sizeof(input)-8);memset(memory,0,sizeof(memory));
 memcpy(input,s,n);M(49160)=n;M(49232)=-2048;M(68456)=262144;}
word token(word seed){if(seed)seednexttoken();else nexttoken();return M(49184);}
word error(void){return M(49176);}
word position(void){return M(49152);}
word expression(char *out){nexttoken();compileexpr();
 if(M(49184)!=0 || M(49176))return -1;
 emit(encr(10,0,4,0));emit(56LL<<26);
 word n=M(49224);memcpy(out,(char*)memory+73728,n);return n;}
'''
        path = Path(cls.temp.name)
        code = pre.replace('TC_SOURCE_CAPACITY', str(SOURCE_CAPACITY)) + prototypes.replace('int ', 'word ') + source + post
        # Avoid libc symbol interposition (notably the old regex advance()).
        functions = set(re.findall(r'\b(?:word|void) (\w+)\s*\(', code))
        code = re.sub(r'\b(' + '|'.join(sorted(functions)) + r')\b', r'ccb_\1', code)
        (path / 'checks.c').write_text(code)
        cp = subprocess.run(shlex.split(os.environ.get('CC', 'cc')) +
                            ['-std=c99', '-O0', '-fwrapv', '-shared', '-fPIC',
                             str(path/'checks.c'), '-o', str(path/'checks.so')],
                            capture_output=True, text=True)
        if cp.returncode:
            raise AssertionError(cp.stderr[-6000:])
        cls.lib = ctypes.CDLL(str(path/'checks.so'))
        for name, args in [('reset', [ctypes.c_char_p, ctypes.c_int64]),
                           ('token', [ctypes.c_int64]), ('error', []), ('position', []),
                           ('expression', [ctypes.c_void_p])]:
            f = getattr(cls.lib, 'ccb_' + name)
            setattr(cls.lib, name, f)
            f.argtypes = args
            f.restype = ctypes.c_int64 if name != 'reset' else None

    def scan(self, source, seed=False):
        raw = source.encode()
        self.lib.reset(raw, len(raw))
        tokens = []
        for _ in range(len(raw)+1):
            tok = self.lib.token(int(seed))
            if tok == 0 or self.lib.error():
                return tokens, self.lib.error()
            tokens.append(tok)
        self.fail('lexer made no bounded progress')

    def compile(self, expression):
        raw = expression.encode()
        self.lib.reset(raw, len(raw))
        out = ctypes.create_string_buffer(262144)
        size = self.lib.expression(out)
        return None if size < 0 else out.raw[:size]

    @staticmethod
    def load(reg, value):
        words = [(22<<26)|(reg<<22), (22<<26)|(13<<22)|16]
        for shift in (48, 32, 16, 0):
            words += [(6<<26)|(reg<<22)|(reg<<18)|(13<<14),
                      (22<<26)|(12<<22)|((value>>shift)&65535),
                      (4<<26)|(reg<<22)|(reg<<18)|(12<<14)]
        return struct.pack('<'+'I'*len(words), *words)

    def test_all_six_comparisons_on_signed_word_boundaries(self):
        values = [-(1<<63), -(1<<63)+1, -255, -1, 0, 1, 255, (1<<63)-2, (1<<63)-1]
        for op, compare in [('<', operator.lt), ('<=', operator.le), ('>', operator.gt),
                            ('>=', operator.ge), ('==', operator.eq), ('!=', operator.ne)]:
            code = self.compile('a'+op+'b')
            self.assertIsNotNone(code, op)
            for a in values:
                for b in values:
                    self.assertEqual(execute(self.load(1, a)+self.load(2, b)+code),
                                     int(compare(a, b)), (a, op, b))

    def test_c_precedence_associativity_and_normalized_results(self):
        for expr, want in [('8>>1>3', 1), ('8>>1>=4', 1), ('1<<3>=8', 1),
                           ('3>2>1', 0), ('3>=2>=1', 1), ('3>2<2', 1),
                           ('1==3>2', 1), ('0!=3>=3', 1), ('2&3>1', 0),
                           ('2|1==3', 2), ('1==1&2', 0), ('0|1&2', 0),
                           ('(3>2)+(2>=2)', 2), ('3>2+2', 0), ('3*2>=6', 1)]:
            code = self.compile(expr)
            self.assertIsNotNone(code, expr)
            self.assertEqual(execute(code), want, expr)

    def test_maximal_munch_keeps_shifts_and_assignment_distinct(self):
        self.assertEqual(self.scan('< <= > >= == != << >> ='),
                         ([16, 21, 30, 31, 19, 20, 22, 23, 6], 0))
        self.assertEqual(self.scan('> = >>='), ([30, 6, 23, 6], 0))
        for expr in ('3> =2', '3>==2', '3>>=2', '3>>>2', '3>=', '>=3'):
            self.assertIsNone(self.compile(expr), expr)

    def test_pp136_checked_cpu_division_and_remainder_in_extended_bootstrap(self):
        self.assertEqual(self.scan('/ %'),([32,33],0))
        for op,opcode in [('/',12),('%',13)]:
            code=self.compile('a'+op+'b')
            self.assertIsNotNone(code)
            self.assertIn(opcode,[w[0]>>26 for w in struct.iter_unpack('<I',code)])
            for a in [-9223372036854775807,-37,-1,0,1,37,9223372036854775807]:
                for b in [-7,-1,1,7]:
                    q=abs(a)//abs(b)*(1 if (a<0)==(b<0) else -1)
                    want=q if op=='/' else a-q*b
                    self.assertEqual(execute(self.load(1,a)+self.load(2,b)+code),want,(a,op,b))
        for expression,want in [('24/3*2',16),('25%7*3',12),('17%5+8/2',6)]:
            self.assertEqual(execute(self.compile(expression)),want)

    def test_actual_bootstrap_sources_scan_and_seed_reproduces_original_failure(self):
        directory = ROOT/'userspace/system/compiler'
        for name in ('ankacc2_stage3.c', 'ankapp.c', 'ankald.c'):
            source = (directory/name).read_text()
            self.assertEqual(self.scan(source)[1], 0, name)
            self.assertEqual(self.lib.position(), len(source.encode()))
        # Keep the original comparison regression independent of whichever new
        # construct happens to occur first in today's complete compiler source.
        stage = 'int f(int rec,int count){return *(rec+8)-1>count;}'
        self.assertNotEqual(self.scan(stage, seed=True)[1], 0)
        pos = self.lib.position()
        self.assertIn('*(rec+8)-1>count', stage[pos-20:pos+20])

    def test_tc142_shared_initializer_exposes_the_preceding_seed_edge(self):
        # Rust bootstrap_table_source prepends this exact byte slice to CC_B.
        # The old seed fails on its division token, while the extended language
        # admits it. The actual active AST seed is exercised by the Rust test.
        source=(ROOT/'userspace/system/compiler/ankacc2_stage3.c').read_text()
        source=source[source.index('int btinit(){'):]
        source=source[:source.index('int qsglimit(')]
        check_seed_literals(source)
        self.assertNotEqual(self.scan(source,seed=True)[1],0)
        self.assertEqual(self.lib.position(),source.index('/'))
        self.assertEqual(self.scan(source)[1],0)
        self.assertEqual(self.lib.position(),len(source))

    def test_extended_compiler_fragments_still_scan_with_frozen_seed(self):
        for source in (extended_lexer(), fragments('extended_compilerel')[0],fragments('extended_compilemult')[0]):
            check_seed_literals(source)
            self.assertEqual(self.scan(source, seed=True)[1], 0)
            self.assertEqual(self.lib.position(), len(source.encode()))
        self.assertEqual(self.scan('>')[1], 0)
        self.assertNotEqual(self.scan('>', seed=True)[1], 0)


if __name__ == '__main__':
    unittest.main(verbosity=2)
