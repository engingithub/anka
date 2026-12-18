#!/usr/bin/env python3
"""Compile the complete Stage-3 source with native CC_B parser/emitter bodies.

Unlike Stage-3 self-compilation, this checks the preceding bootstrap language.
Raw memory and shifts are adapted to host C; no parser is replaced by a stub.
The Rust tc135_ccb_exact_stage3_source test checks the actual guest bootstrap.
"""
import ctypes
import os
from pathlib import Path
import re
import shlex
import subprocess
import tempfile
import unittest

from test_anka110_bootstrap_comparisons import CONSTANTS, ROOT, body, constant, extended_lexer, fragments, string
from test_anka110_bootstrap_symbols import generated_symbols, POLICY
from test_anka110_bootstrap_tables import BASE, SOURCE, header, native_memory
from test_anka110_compiler_comments import function
from test_anka110_short_circuit import native_shifts

OUT = 73728
RUN_POLICY=Path(os.environ.get('ANKA_COMPILER_RUN_CONFIG',ROOT/'config/compiler-run.conf'))
SELECTED=dict(line.split('=',1) for line in RUN_POLICY.read_text().splitlines() if line and not line.startswith('#'))
CAPACITY=int(SELECTED['bootstrap_output_bytes'])
TABLE_AT=(OUT+CAPACITY+4095)&~4095
SOURCE_AT=TABLE_AT+int(SELECTED['bootstrap_table_bytes'])
MEMORY_BYTES=SOURCE_AT+int(SELECTED['bootstrap_source_bytes'])+8
CONSTANTS.update(re.findall(r'const (CCB_MODE_COMPILE_ONLY): u64\s*=\s*([^;]+);',
                           (ROOT/'src/anka64/guest_compiler.rs').read_text()))


def generated_parser():
    """Extract the real parser bodies and install the active BT121 geometry."""
    names = re.findall(r'\b(canonical_\w+)\(\)', body('canonical_expr_prelude'))
    names += ['canonical_compilerel', 'canonical_compileeq', 'canonical_compileexpr',
              'canonical_compilestmt', 'canonical_compileblock', 'canonical_compilefuncdef',
              'canonical_findmain', 'extended_compilermain']
    pieces = []
    for name in names:
        if name == 'canonical_writebyte':
            # This format! has escaped braces but no format arguments.
            match = re.search(r'format!\(\s*("(?:[^"\\]|\\[\s\S])*")\s*\)', body(name))
            assert match, name
            pieces.append(string(match[1]).format())
        else:
            pieces.append(fragments(name)[0])
    source = ''.join(pieces)
    changes = [(fragments('canonical_emit')[0], fragments('compact_emit')[0]),
               (fragments('canonical_encb')[0], fragments('compact_encb')[0]),
               (fragments('canonical_patchbranch')[0], fragments('compact_patchbranch')[0]),
               (fragments('canonical_patchcall')[0], fragments('compact_patchcall')[0]),
               (fragments('canonical_nexttoken')[0], extended_lexer()),
               (fragments('canonical_compilemult')[0], fragments('extended_compilemult')[0]),
               (fragments('canonical_compilerel')[0], fragments('extended_compilerel')[0]),
               (fragments('canonical_compilebitand')[0],
                fragments('canonical_compilebitand')[0].replace('compileshift();', 'compileeq();')),
               (fragments('canonical_compileexpr')[0],
                fragments('canonical_compileexpr')[0].replace('compileeq();', 'compilebitor();')),
               (fragments('canonical_addsymbol')[0] + fragments('canonical_lookupsymbol')[0],
                generated_symbols())]
    for old, new in changes:
        assert source.count(old) == 1
        source = source.replace(old, new)
    for cond in range(6):
        source=source.replace(f'emit(encb({cond}, 4));',f'emit(encb({cond}, 2));')
    for old,new in re.findall(r'\.replace\(\"([^\"]*)\", \"([^\"]*)\"\)',body('compact_compilefuncdef')):
        assert source.count(old)==1,(old,source.count(old))
        source=source.replace(old,new)
    marker=f'int pos = *{constant("WS_OUT_POS")}; emit({constant("OP_CALL")} << 26);'
    assert source.count(marker)==1
    source=source.replace(marker,fragments('compact_builtin')[0]+marker)
    marker=f'if (*{constant("WS_TOK_TYPE")} != {constant("TOK_LBRACE")}) {{ *{constant("WS_ERROR")} = 1; }} nexttoken(); addfunc(ns, fnl, pc); '
    assert source.count(marker)==1
    source=source.replace(marker,f'if (*{constant("WS_TOK_TYPE")} == {constant("TOK_SEMI")}) {{ nexttoken(); return 0; }} '+marker)
    eager, guard = fragments('extended_stmt_prelude')
    assert source.count('addfixup(pos, ns, nl, argc);') == 1
    source = source.replace('addfixup(pos, ns, nl, argc);', eager)
    for signature in ('int patchbranch(int pos, int cond, int target) { ',
                      'int patchcall(int pos, int addr) { '):
        assert source.count(signature) == 1
        source = source.replace(signature, signature + guard)
    for index in ('i', 'cnt'):
        source = source.replace(f'{constant("WS_FUNC_TABLE")} + {index} * 32',
                                f'*73224 + {index} * 80')
    source = source.replace(f'{constant("WS_FIX_TABLE")} + ', '*73240 + ')
    for old, selected in ((64, 73232), (512, 73248)):
        before = f'if ({old} <= cnt) {{ *49176 = 1; return 0; }}'
        assert source.count(before) == 1
        source = source.replace(before, f'if (*{selected} <= cnt) {{ *49176 = 28; return 0; }}')
    for marker, count in (('addfunc(ns, fnl, pc); ', 1), ('ns = compileblock(); ', 2),
                          ('compilefuncdef(); } ', 1)):
        assert source.count(marker) == count
        source = source.replace(marker, marker + 'if (*49176 != 0) { return 0 - 1; } ')
    source = source.replace('int main() { ',
                            'int main() { *49176 = 0; if (btinit() == 0) { return 0 - 1; } ')
    return function(SOURCE.read_text(), 'btinit') + source


class BootstrapSource(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory(prefix='anka-ccb-source-')
        cls.addClassCleanup(cls.temp.cleanup)
        source = re.sub(r'\bword\b', 'encoded_word', generated_parser())
        prototypes = '\n'.join(m[0].rsplit('{', 1)[0] + ';'
                               for m in re.finditer(r'int \w+\([^;{}]*\)\s*\{', source))
        source = native_memory(native_shifts(source))
        source = re.sub(r'\b(\d+)\b', r'\1LL', source).replace(';', ';\n')
        pre = r'''
#include <stdint.h>
#include <string.h>
#include <assert.h>
typedef int64_t word;
static word memory[TC_MEMORY_WORDS];
static word *cell(word a){assert(a>=0 && a<sizeof(memory) && a%8==0);return &memory[a/8];}
#define M(a) (*cell(a))
word tc_shr(word a,word b){return (word)((uint64_t)a>>(b&63));}
word tc_shl(word a,word b){return (word)((uint64_t)a<<(b&63));}
word syscall(word n,word a,word b,word c){assert(n==5);return 0;}
word ankastore32(word a,word v){assert(a>=0 && a%4==0 && a<=sizeof(memory)-4);uint32_t n=(uint32_t)v;memcpy((char*)memory+a,&n,4);return 0;}
word ankaload32(word a){assert(a>=0 && a%4==0 && a<=sizeof(memory)-4);uint32_t n;memcpy(&n,(char*)memory+a,4);return n;}
void reset(void){memset(memory,0,sizeof(memory));}
void put(word a,word v){M(a)=v;}
word get(word a){return M(a);}
void load(word a,const char *s,word n){assert(a>=0 && a+n<sizeof(memory));memcpy((char*)memory+a,s,n);}
'''
        pre=pre.replace('TC_MEMORY_WORDS',str((MEMORY_BYTES+7)//8))
        code = pre + prototypes.replace('int ', 'word ') + source
        functions = set(re.findall(r'\b(?:word|void) (\w+)\s*\(', code))
        code = re.sub(r'\b(' + '|'.join(sorted(functions)) + r')\b', r'ccb_\1', code)
        path = Path(cls.temp.name)
        (path/'checks.c').write_text(code)
        result = subprocess.run(shlex.split(os.environ.get('CC', 'cc')) +
                                ['-std=c99', '-O0', '-fwrapv', '-shared', '-fPIC',
                                 str(path/'checks.c'), '-o', str(path/'checks.so')],
                                capture_output=True, text=True)
        if result.returncode:
            raise AssertionError(result.stderr[-6000:])
        cls.lib = ctypes.CDLL(str(path/'checks.so'))
        word = ctypes.c_int64
        for name, args in [('reset', []), ('put', [word, word]), ('get', [word]),
                           ('load', [word, ctypes.c_char_p, word]), ('main', [])]:
            f = getattr(cls.lib, 'ccb_' + name)
            setattr(cls.lib, name, f)
            f.argtypes = args
            f.restype = None if name in ('reset', 'put', 'load') else word

    def compile(self, source, tables=None):
        raw = source.encode() if isinstance(source, str) else source
        self.lib.reset()
        words=list(header(int(SELECTED['bootstrap_functions']),int(SELECTED['bootstrap_fixups']),structures=POLICY,
            counts=tuple(int(SELECTED[k]) for k in ('bootstrap_aliases','bootstrap_locals','bootstrap_enums'))) if tables is None else tables)
        if words[2]>int(SELECTED['bootstrap_table_bytes']):raise ValueError('bootstrap tables exceed selected reservation')
        if len(raw)+8>int(SELECTED['bootstrap_source_bytes']):raise ValueError('bootstrap source exceeds selected ceiling')
        for i in (5,6,7):words[i]+=TABLE_AT-BASE
        for i,value in enumerate(words):self.lib.put(TABLE_AT+8*i,value)
        for at, value in ((73216, TABLE_AT), (68472, CAPACITY), (68488, SOURCE_AT),
                          (68496, len(raw)), (SOURCE_AT, len(raw)),
                          (constant('WS_MODE'), constant('CCB_MODE_COMPILE_ONLY'))):
            self.lib.put(at, value)
        self.lib.load(SOURCE_AT+8, raw, len(raw))
        self.lib.main()
        return self.lib.get(49176), self.lib.get(49152), self.lib.get(49224)

    def test_forward_fixups_use_the_explicit_reservation(self):
        for fixups in (2,1025):
            for calls in (fixups,fixups+1):
                source='int main(){int v=0;'+'v=later(7);'*calls+'return v;}int later(int x){return x;}'
                status,position,output=self.compile(source,header(2,fixups))
                self.assertEqual(status,0 if calls==fixups else 28,(fixups,calls,status))
                if calls==fixups:
                    self.assertEqual(position,len(source));self.assertGreater(output,0)

    def test_complete_stage3_source_is_in_bootstrap_language(self):
        source = SOURCE.read_bytes()
        error, position, used = self.compile(source)
        self.assertEqual(error, 0, f'error={error} source_position={position} near={source[max(0, position-80):position+80]!r}')
        self.assertEqual(position, len(source))
        self.assertGreater(used, 0)
        self.assertLessEqual(used, CAPACITY)

    def test_tc135_complete_linker_source_is_in_bootstrap_language(self):
        source=(ROOT/'userspace/system/compiler/ankald.c').read_bytes()
        error,position,used=self.compile(source)
        self.assertEqual(error,0,f'error={error} source_position={position} near={source[max(0,position-80):position+80]!r}')
        self.assertEqual(position,len(source))
        self.assertGreater(used,0)
        self.assertLessEqual(used,CAPACITY)  # Code maps after the fixed control ABI.

    def test_pp136_complete_preprocessor_uses_real_bootstrap_parser_and_emitter(self):
        source=(ROOT/'userspace/system/compiler/ankapp.c').read_bytes()
        error,position,used=self.compile(source)
        self.assertEqual(error,0,f'error={error} source_position={position} near={source[max(0,position-80):position+80]!r}')
        self.assertEqual(position,len(source))
        self.assertGreater(used,0)
        # Compact code is smaller; keep the old 128 KiB overlap boundary covered
        # with real emitted statements instead of assuming the tool's size.
        large=source+b'\nint capacityprobe(){int x=0;'+b'x=x+1;'*1200+b'return x;}\n'
        error,position,used=self.compile(large)
        self.assertEqual(error,0,(error,position))
        self.assertEqual(position,len(large))
        self.assertGreater(used,131072)
        self.assertLessEqual(used,1048576)  # PP136 immutable manifest ABI anchor.

    def test_bootstrap_rejects_standalone_block_without_exhausting_output(self):
        error, position, used = self.compile('int main(){int x=8;{x=16;}return x;}')
        self.assertEqual(error, 1)
        self.assertEqual(position, len('int main(){int x=8;{'))
        self.assertLess(used, CAPACITY)

    def test_bootstrap_identifier_boundary_is_checked(self):
        self.assertEqual(self.compile('int main(){int arraycount=16;return arraycount;}')[0], 0)
        error, position, used = self.compile('int main(){int array_count=16;return array_count;}')
        self.assertEqual(error, 1)
        self.assertEqual(position, len('int main(){int array'))
        self.assertLess(used, CAPACITY)


if __name__ == '__main__':
    unittest.main(verbosity=2)
