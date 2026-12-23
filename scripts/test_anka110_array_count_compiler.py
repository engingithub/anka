#!/usr/bin/env python3
"""TC151: actual PP136, both C compiler paths, artifact equivalence."""
from __future__ import annotations
import ctypes
import unittest
from pathlib import Path
from anka_preprocessing_native import Engine
from anka_regex_audit import Compilers, limits

ROOT = Path(__file__).resolve().parents[1]
HEADERS = [(n, (ROOT / 'userspace/include' / n).read_bytes())
           for n in ('stdcountof.h', 'stddef.h')]
PREFIX = '#include <stdcountof.h>\n'

class ArrayCountCompiler(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cc = Compilers(limits())
        cls.addClassCleanup(cls.cc.close)
        cls.pp = Engine()
        cls.addClassCleanup(cls.pp.close)

    def images(self, source, reject=False):
        data = self.pp.run((PREFIX + source + '\n').encode(), HEADERS,
            bindings=[('/main.c',60,'stdcountof.h','stdcountof.h'),
                      ('stdcountof.h',60,'stddef.h','stddef.h')])
        self.assertEqual(data.status, 0, (source, data.status, data.offset))
        rows = self.cc.compile(data.output)
        self.last_rows = rows
        if reject:
            for route, row in rows.items():
                self.assertNotEqual(row['status'], 0, (route, source, row))
                self.assertFalse(row['emitted'], (route, source, row))
            return
        self.assertEqual([r['status'] for r in rows.values()], [0, 0], (source, rows))
        n = rows['stage3']['artifact_bytes']
        buf = ctypes.create_string_buffer(n)
        self.cc.stage.lib.tc_copy(buf, n)
        status, image = self.cc.abi.compile(data.output, self.cc.selected['compiler_output_bytes'])
        self.assertEqual(status, 0)
        self.assertEqual(buf.raw, image, source)
        return image

    def same(self, source, expected):
        actual = self.images(source)
        query_rows = self.last_rows
        self.assertEqual(actual, self.images(expected), source)
        for route in query_rows:
            for key in ('output_front_final_bytes','scratch_tail_final_offset'):
                self.assertEqual(query_rows[route]['resources'][key],
                                 self.last_rows[route]['resources'][key], (route,key,source))

    def test_outer_shape_and_type(self):
        for prefix, expr, n in [
            ('int a[7];', 'a',7),
            ('int a[1];', 'a',1),
            ('int a[3][4];','a',3),
            ('int a[3][4];','a[0]',4),
            ('int a[3][4];','*(a+1)',4),
            ('typedef int Row[4];Row a;','a',4),
            ('typedef int Row[4];','Row',4),
            ('','unsigned long[3][5]',3),
            ('','"abc"',4),
            ('','"a" "b"',3),
            ('','"a\\0b"',4),
            ('struct S{int a[3];};struct S s;','s.a',3),
            ('struct S{int a[3];};','struct S[2]',2),
            ('struct S{int a[1];};struct S s;','s.a',1),
            ('int *a[5];','a',5),
            ('int a[]={1,2,3};','a',3),
            ('const int a[2]={1,2};','(a)',2),
            ('int a[3];','int[6]',6),
        ]:
            with self.subTest(expr=expr,prefix=prefix):
                # A whole artifact, including frame map and type manifest,
                # must match the same expression lowered as an unsigned long.
                self.same('int main(){'+prefix+'return countof('+expr+');}',
                          'int main(){'+prefix+'return '+str(n)+'UL;}')

    def test_constant_contexts_and_unsigned_result(self):
        self.same('int a[3][4];enum E{N=countof(a)};int b[countof(int[4])];unsigned long v=countof(b);int main(){int c[countof(b)];return N+v+countof(c);}',
                  'int a[3][4];enum E{N=3UL};int b[4UL];unsigned long v=4UL;int main(){int c[4UL];return N+v+4UL;}')
        self.same('int main(){int a[2];return countof(a)-3>0;}',
                  'int main(){int a[2];return 2UL-3>0;}')
        self.same('int main(){int a[2];return countof(int[countof(a)]);}',
                  'int main(){int a[2];return 2UL;}')

    def test_unevaluated_effects(self):
        for pre, expr, n in [
            ('int a[3][4];int i=0;', 'a[i++]',4),
            ('int (*p)[4]=0;', '*p++',4),
            ('int (*p)[4]=0;', '*(p++)',4),
            ('int (*p)[4]=0;', '*(p=0)',4),
            ('int (*p)[4]=0;', '*(p+1)',4),
            ('int a[3][4];int i=0;', 'a[i=i+1]',4),
            ('int a[3][4];int i=0;', 'a[sizeof("abcd")]',4),
            ('int a[3][4];int i=0;', 'a[0 ? i++ : i++]',4),
            ('int a[3][4];int i=0;', 'a[(i++,i++)]',4),
            ('int a[3][4];int i=0;', 'a[countof("hello")]',4),
        ]:
            with self.subTest(expr=expr):
                self.same('int main(){'+pre+'return countof('+expr+');}',
                          'int main(){'+pre+'return '+str(n)+'UL;}')
        # An external declaration can be type-checked without a reference.
        self.same('typedef int Row[4];Row *unknown();int main(){return countof(*unknown());}',
                  'typedef int Row[4];Row *unknown();int main(){return 4UL;}')
        self.same('extern int a[5];int main(){return countof(a);}',
                  'extern int a[5];int main(){return 5UL;}')
        self.same('typedef int Row[4];Row *unknown();enum E{N=countof(*unknown())};int main(){return N;}',
                  'typedef int Row[4];Row *unknown();enum E{N=4UL};int main(){return N;}')
        self.same('int main(){char *s="live";int a[2];int n=countof("discarded");char *t="next";return s[0]+t[0]+n;}',
                  'int main(){char *s="live";int a[2];int n=10UL;char *t="next";return s[0]+t[0]+n;}')

    def test_guest_probe_and_link(self):
        import test_anka110_main_entry as entry
        source = (ROOT/'userspace/bin/array_count_probe.c').read_text().removeprefix(PREFIX)
        image = self.images(source)
        entry.EntryChecks.setUpClass()
        try:
            linker = entry.EntryChecks('test_tc135_frame_walk_preserves_hostile_call_and_overlap_rejection')
            self.assertEqual(linker.link([image],3)[0],0)
        finally:
            entry.EntryChecks.doClassCleanups()

    def test_selected_array_ceiling(self):
        old = self.cc.structures
        chosen = min(4, old[2])
        selected = old[:2] + (chosen,) + old[3:]
        self.cc.structures = selected
        self.cc.abi.lib.set_structures(*selected)
        try:
            self.same('int main(){return countof(int[%d]);}' % chosen,
                      'int main(){return %dUL;}' % chosen)
            self.images('int main(){return countof(int[%d]);}' % (chosen+1), reject=True)
            self.images('int main(){return countof("%s");}' % ('x'*chosen), reject=True)
        finally:
            self.cc.structures = old
            self.cc.abi.lib.set_structures(*old)

    def test_rejected_operands(self):
        for source in [
            'int main(){int a[4];return countof(a+0);}',
            'int main(){int a[4];return countof(&a);}',
            'int main(){int *p=0;return countof(p);}',
            'int main(){int a[4];return countof((0,a));}',
            'int f(int a[4]){return countof(a);}int main(){return 0;}',
            'extern int a[];int main(){return countof(a);}',
            'int main(){return countof(int[]);}',
            'int main(){return countof(int[0]);}',
            'int main(){return countof(int[1/0+1]);}',
            'enum E{N=0 ? countof(int[1/0+1]) : 1};int main(){return N;}',
            'int main(){int n=2;return countof(int[n]);}',
            'int main(){return countof(no_such_variable);}',
            'int main(){return countof();}',
            'int main(){return __anka_countof "no parenthesis";}',
            'int main(){int a[2];return countof(a, a);}',
            'int main(){return countof(int named[2]);}',
            'int main(){return countof(static int[2]);}',
            'int main(){return countof(struct X{int x;}[2]);}',
            'int main(){int a[2][3];int *p=0;return countof(a[p]);}',
            'int main(){return countof("ab"[0]);}',
        ]:
            with self.subTest(source=source):
                self.images(source, reject=True)

if __name__ == '__main__':
    unittest.main(verbosity=2)
