#!/usr/bin/env python3
"""TC120 native C scanner/preprocessor checks. Not guest execution evidence.

Compile only extracted, unchanged C scanner/parser bodies with a bounded host
transport in a temporary directory. Never compile Rust or access laptop state.
"""
import ctypes
import itertools
import os
from pathlib import Path
import re
import shlex
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
COMPILER = ROOT / 'userspace/system/compiler'


def function(text, name):
    match = re.search(r'int ' + name + r'\([^;{}]*\)\s*\{', text)
    if match is None:
        raise AssertionError('missing C definition: ' + name)
    start = match.start()
    pos = match.end()
    depth = 1
    while depth:
        depth += (text[pos] == '{') - (text[pos] == '}')
        pos += 1
    return text[start:pos]


def words(text):
    return re.sub(r'\bint\b', 'word', text)


TRANSPORT = r'''
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <assert.h>
typedef int64_t word;
static word cursor, limit, diagnostic;
static unsigned char *scan_source;
word legacy_q0(word c){assert(c>=0 && c<limit);return scan_source[c];}
word legacy_q1(void){return cursor<limit?legacy_q0(cursor):0;}
word legacy_q2(void){cursor++;return 0;}
word legacy_q3(word e){if(!diagnostic)diagnostic=e;return 0;}
word protected_q0(word **cx,word c){assert(c>=0 && c<cx[18][1]);
 return ((unsigned char *)cx[10])[c];}
word protected_q3(word **cx,word e){if(!cx[18][3])cx[18][3]=e;return 0;}
'''


class NativeChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory(prefix='anka-comment-tests-')
        cls.addClassCleanup(cls.temp.cleanup)
        pre = (COMPILER / 'ankapp.c').read_text()
        legacy = (COMPILER / 'ankacc2_stage3.c').read_text()
        protected = (COMPILER / 'ankacc2_abi2.c').read_text()
        # BT121 extracts the common transition now that bootstrap tables grow.
        comment = function(legacy, 'qcomment')
        assert comment == function(protected, 'qcomment')
        lq = function(legacy, 'q4')
        for address, name in [(49152, 'cursor'), (49160, 'limit'), (49176, 'diagnostic')]:
            lq = lq.replace('*' + str(address), name)
        for name in ('q0', 'q1', 'q2', 'q3', 'q4'):
            lq = re.sub(r'\b' + name + r'\b', 'legacy_' + name, lq)
        pq = function(protected, 'q4')
        for name in ('q0', 'q3', 'q4'):
            pq = re.sub(r'\b' + name + r'\b', 'protected_' + name, pq)
        bodies = '\n'.join(function(pre, name) for name in ('cmstep','cmbyte','cmfinish'))
        from anka_preprocessing_native import Engine
        cls.engine = Engine()
        cls.addClassCleanup(cls.engine.close)
        code = TRANSPORT + words(bodies + '\n' + comment + '\n' + lq + '\n' + pq) + r'''
word scan(word kind,const char *source,word n,word start){
 assert(start>=0 && start<=n);cursor=start;limit=n;diagnostic=0;
 if(kind==0){scan_source=(unsigned char *)source;legacy_q4();}
 else{word *padded=calloc((n+7)/8+1,8), w[4]={start,n,0,0}, *cx[19]={0};
 memcpy(padded,source,n);cx[10]=padded;cx[18]=w;protected_q4(cx);
 cursor=w[0];diagnostic=w[3];free(padded);}return diagnostic;}
word scan_cursor(void){return cursor;}
'''
        path = Path(cls.temp.name)
        (path / 'checks.c').write_text(code)
        command = shlex.split(os.environ.get('CC', 'cc'))
        subprocess.run(command + ['-std=c99', '-O2', '-Wall', '-Wextra', '-Werror',
            '-shared', '-fPIC', str(path / 'checks.c'), '-o', str(path / 'checks.so')], check=True)
        cls.lib = ctypes.CDLL(str(path / 'checks.so'))
        word = ctypes.c_int64
        for name, args in {
            'cmstep': [word, word, word], 'cmbyte': [word, word, word],
            'cmfinish': [word],
            'scan': [word, ctypes.c_char_p, word, word], 'scan_cursor': [],
        }.items():
            f = getattr(cls.lib, name)
            f.argtypes = args
            f.restype = word if name not in ('reset', 'add', 'out_copy') else None

    def preprocess(self, source, members=(), capacity=131072):
        result = self.engine.run(source,members,capacity=capacity)
        return result.status,result.output

    def scan(self, source, start=0):
        values = []
        for kind in (0, 1):
            error = self.lib.scan(kind, source, len(source), start)
            values.append((error, self.lib.scan_cursor()))
        self.assertEqual(*values, 'legacy/protected scanners diverged')
        return values[0]

    def test_direct_scanners_preserve_token_boundaries_and_offsets(self):
        for before, comment, after in itertools.product(
                [b'int', b'1', b'+', b'<', b'&'], [b'/**/', b'/* x\r\ny */'], [b'x', b'2', b'+', b'=', b'&']):
            source = before + comment + after
            with self.subTest(source=source):
                self.assertEqual(self.scan(source, len(before)), (0, len(before + comment)))
        self.assertEqual(self.scan(b' ' * 70000 + b'/* hi */ x'), (0, 70009))

    def test_direct_line_comments_eof_and_non_nested_blocks(self):
        for source in (b'//', b'// no LF', b'/* /* */', b'/***/', b'/* */ //tail'):
            self.assertEqual(self.scan(source), (0, len(source)))
        for newline in (b'\n', b'\r', b'\r\n'):
            source = b'//comment' + newline + b'x'
            self.assertEqual(self.scan(source), (0, len(source)-1))

    def test_direct_malformed_comments_report_27_at_bounded_cursor(self):
        for source in (b'/*', b'/*/', b'/**', b'/*x*', b'//a\\\nb', b'/*a\\\rb*/', b'/*\0*/'):
            with self.subTest(source=source):
                error, cursor = self.scan(source)
                self.assertEqual(error, 27)
                self.assertLessEqual(cursor, len(source))
        self.assertEqual(self.scan(b'/*/'), (27, 3))
        self.assertEqual(self.scan(b'//a\\\nb'), (27, 3))

    def test_direct_noncomments_are_left_to_token_parser(self):
        for source in (b'/', b'/x', b'"/* text */"', b"'/'", b'x', b''):
            self.assertEqual(self.scan(source), (0, 0))

    def test_phase2_then_comments_preserve_boundaries(self):
        source=b'int/**/x;/*abc\r\ndef*/\n//tail\n'
        expected=b'int    x;     \n     \n      \n'
        self.assertEqual(self.preprocess(source),(0,expected))
        self.assertEqual(self.preprocess(b'//hidden\\\n#error hidden\nint x;\n')[0],0)

    def test_literals_and_escapes_shield_comment_markers(self):
        source=b'"http://host/*path*/" \'/\' "escaped\\\"//still string"\n'
        self.assertEqual(self.preprocess(source),(0,source))

    def test_commented_directives_never_resolve_members(self):
        for source in (b'/*\n#include "missing"\n*/x\n',b'// #include "missing"\nx\n'):
            status,output=self.preprocess(source)
            self.assertEqual(status,0);self.assertNotIn(b'include',output)
            self.assertTrue(output.endswith(b'x\n'))

    def test_comments_around_include_and_multiline_tail(self):
        source=b'/* before */ # /* gap */ include /* gap */ "h" /* tail\n#include "missing"\n*/int x;\n'
        status,output=self.preprocess(source,[('h',b'int answer();\n')])
        self.assertEqual(status,0);self.assertIn(b'int answer();\n',output)
        self.assertNotIn(b'include',output);self.assertTrue(output.endswith(b'int x;\n'))

    def test_include_names_are_literal_and_keywords_not_concatenated(self):
        self.assertEqual(self.preprocess(b'#include "a//b"\n',[('a//b',b'H\n')]),(0,b'H\n\n'))
        self.assertEqual(self.preprocess(b'#include "a\\"\n',[('a\\',b'H\n')]),(0,b'H\n\n'))
        for source in (b'#in/**/clude "h"\n',b'#includeX "h"\n',b'#include "h" junk\n'):
            self.assertIn(self.preprocess(source,[('h',b'H\n')])[0],(6,8))

    def test_unterminated_member_cannot_be_closed_by_parent(self):
        self.assertEqual(self.preprocess(b'#include "h"\n*/\n',[('h',b'/*\n')])[0],9)
        self.assertEqual(self.preprocess(b'/*\n#include "h"\n',[('h',b'*/\n')])[0],9)

    def test_include_failures_and_capacity_remain_closed(self):
        self.assertEqual(self.preprocess(b'#include "missing"\n')[0],2)
        self.assertEqual(self.preprocess(b'#include "/main.c"\n')[0],5)
        self.assertEqual(self.preprocess(b'int/**/x\n',capacity=8)[0],7)
        self.assertEqual(self.preprocess(b'int/**/x\n',capacity=9),(0,b'int    x\n'))

    def test_nul_unclosed_literals_and_invalid_eof_rejected(self):
        for source in (b'/*/\n',b'/**\n',b'\0\n',b'"x\n',b"'x\n",b'"x\ny"\n',b'x',b'x\\\n'):
            self.assertEqual(self.preprocess(source)[0],9,source)

    def test_bootstrap_source_matches_selected_function_profile(self):
        selected = os.environ.get('ANKA_COMPILER_RUN_CONFIG', str(ROOT / 'config/compiler-run.conf'))
        self.assertTrue(selected, 'ANKA_COMPILER_RUN_CONFIG must name a policy file')
        lines = Path(selected).read_text().splitlines()
        limits = [line for line in lines if line.partition('=')[0] == 'bootstrap_functions']
        self.assertEqual(len(limits), 1, 'selected policy must have exactly one bootstrap_functions key')
        self.assertRegex(limits[0], r'\Abootstrap_functions=[0-9]+\Z')
        limit = int(limits[0].split('=', 1)[1])
        self.assertGreaterEqual(limit, 1)
        self.assertLessEqual(limit, 4096)  # BT121 table encoding, not the selected budget.
        for name in ('ankacc2_stage3.c', 'ankacc2_abi2.c', 'ankapp.c'):
            text = (COMPILER / name).read_text()
            definitions = re.findall(r'^int\s+\**\w+\([^;{}]*\)\s*\{', text, re.M)
            self.assertLessEqual(len(definitions), limit, f'{name}: selected policy {selected}')
            # Bootstrap CC_B requires braced else arms; source must not rely on
            # comment support to bootstrap the newly capable compiler itself.
            if name != 'ankacc2_abi2.c':
                self.assertNotRegex(text, r'\belse\s+[^\s{]')
                self.assertNotIn('/*', text)
                self.assertNotIn('//', text)
            # ABI-2 is compiled after TC120 comment support; its existing TC134
            # comments are legal and it is not a CC_B seed source.

    def test_short_comment_strings_match_both_direct_scanners(self):
        # Compare the specialized direct paths with the complete preprocessor
        # state machine over every short delimiter/line-ending combination.
        for opener in (b'/*', b'//'):
            for size in range(5):
                for tail in itertools.product(b'*/x\n', repeat=size):
                    source = opener + bytes(tail)
                    mode = 0
                    cursor = 0
                    while cursor < len(source):
                        ch = source[cursor]
                        nxt = source[cursor+1] if cursor+1 < len(source) else 0
                        mode = self.lib.cmstep(mode, ch, nxt)
                        cursor += 1
                        if mode == 0:
                            break
                    # q4 also skips whitespace and subsequent comments; adding
                    # 'x' only where the first comment runs to EOF isolates EOF.
                    if cursor == len(source):
                        error, actual = self.scan(source)
                        self.assertEqual(error, 0 if mode in (0, 5) else 27, source)
                        self.assertEqual(actual, cursor, source)

    def test_exhaustive_transition_classes(self):
        # Independent small reference model; exhaust all state/byte/lookahead
        # combinations over punctuation, whitespace, ordinary and invalid input.
        chars = (0, 9, 10, 13, 32, 34, 35, 39, 42, 47, 92, 120, 255)
        for mode, ch, nxt in itertools.product(range(10), chars, chars):
            if mode == 9 or ch == 0 or (ch == 92 and nxt in (10, 13)):
                expected = 9
            elif mode == 0:
                expected = 8 if (ch, nxt) == (47, 42) else 5 if (ch, nxt) == (47, 47) else {34: 1, 39: 2}.get(ch, 0)
            elif mode in (1, 2):
                expected = 9 if ch in (10, 13) else mode+2 if ch == 92 else 0 if ch == (34 if mode == 1 else 39) else mode
            elif mode in (3, 4):
                expected = 9 if ch in (10, 13) else mode-2
            elif mode == 5:
                expected = 0 if ch in (10, 13) else 5
            elif mode == 8:
                expected = 6
            else:
                expected = 0 if mode == 7 and ch == 47 else 7 if ch == 42 else 6
            self.assertEqual(self.lib.cmstep(mode, ch, nxt), expected, (mode, ch, nxt))
            masked = 32 if (5 <= mode <= 8 or (mode == 0 and ch == 47 and nxt in (42, 47))) and ch not in (10, 13) else ch
            self.assertEqual(self.lib.cmbyte(mode, ch, nxt), masked)


if __name__ == '__main__':
    unittest.main(verbosity=2)
