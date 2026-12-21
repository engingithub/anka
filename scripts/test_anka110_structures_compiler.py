#!/usr/bin/env python3
"""TC135 actual compiler/linker diagnostics. Guest protection is tested in Rust."""
import ast
import ctypes
from pathlib import Path
import re
import struct
import unittest
import test_anka110_strings_compiler as strings
import test_anka110_main_entry as entry
from test_anka110_bootstrap_tables import header

ROOT=Path(__file__).resolve().parents[1]
POLICY=(1048576,131056,4095,2048,64)
class Structures(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        strings.StringCompilerChecks.setUpClass()
        cls.addClassCleanup(strings.StringCompilerChecks.doClassCleanups)
        cls.c=strings.StringCompilerChecks('test_decoding_exact_payload_and_one_terminator')

    def test_abi2_refuses_obsolete_request_formats_before_emission(self):
        try:
            for profile in (0, 1, 2, 3, 4):
                self.c.abi.lib.set_request_profile(profile)
                status, image = self.c.abi.compile('int main(){return 42;}')
                self.assertNotEqual(status, 0, profile)
                self.assertEqual(image, b'')
        finally:
            self.c.abi.lib.set_request_profile(5)
        self.assertEqual(self.compile('int main(){return 42;}', 'abi2')[0], 0)

    def test_abi2_requires_explicit_valid_structure_policy(self):
        try:
            for field in range(5):
                policy = list(POLICY)
                policy[field] = 0
                self.c.abi.lib.set_structures(*policy)
                status, image = self.c.abi.compile('int main(){return 42;}')
                self.assertNotEqual(status, 0, field)
                self.assertEqual(image, b'')
        finally:
            self.c.abi.lib.set_structures(*POLICY)

    def compile(self,text,profile,policy=POLICY,counts=(256,2048,1024)):
        if profile=='abi2':
            self.c.abi.lib.set_structures(*policy)
            return self.c.abi.compile(text)
        compiler=self.c.entry.compiler
        status,_=compiler.compile(text,1048576,protected=True,structures=policy,counts=counts)
        if status:return status,b''
        n=compiler.lib.tc_get(49224);buf=ctypes.create_string_buffer(n);compiler.lib.tc_copy(buf,n)
        return 0,buf.raw

    def test_exact_guest_cases_compile_and_link_in_both_profiles(self):
        source=(ROOT/'src/anka64/userspace_rebuild/structures_tests.rs').read_text()
        cases=[(ROOT/'userspace/bin/structure_probe.c').read_text()]
        cases.extend(ast.literal_eval(m[1]) for m in re.finditer(r'b("(?:[^"\\]|\\.)*")',source))
        for profile in ('stage3','abi2'):
            for source in cases:
                with self.subTest(profile=profile,source=source):
                    status,image=self.compile(source,profile);self.assertEqual(status,0)
                    status,_,_,linked=self.c.entry.link([image],3)
                    self.assertEqual(status,0);self.assertTrue(linked)

    def test_array_sizeof_preserves_extent_without_evaluating_operand(self):
        prefix='struct S{int a[3];char text[7];};int main(){struct S s;struct S list[2];int *p[3];return '
        for expr,want in [('sizeof(s.a)',24),('sizeof(s.text)',7),('sizeof(list)',64),('sizeof(p)',48),('sizeof(s.a+0)',16),('sizeof((s.a))',24)]:
            for profile in ('stage3','abi2'):
                status,image=self.compile(prefix+expr+';}',profile);self.assertEqual(status,0)
                code,_=strings.sections(image)
                constants=[struct.unpack_from('<I',code,i)[0]&262143 for i in range(0,len(code),4) if (struct.unpack_from('<I',code,i)[0]&0xffffffff)>>26==22 and ((struct.unpack_from('<I',code,i)[0]>>22)&15)==4]
                self.assertEqual(constants[-1],want,(profile,expr))

    def test_descriptor_preserves_typed_leaves_and_excludes_padding(self):
        source='struct I{char a;int *p;};struct S{int n;struct I i;char text[3];};int main(){struct S a={};struct S b=a;return 0;}'
        expected=[(0,8,0),(16,1,0),(32,16,1),(48,3,0)]
        for profile in ('stage3','abi2'):
            status,image=self.compile(source,profile);self.assertEqual(status,0)
            code,meta=strings.sections(image);_,literals=strings.manifest(code,meta)
            self.assertEqual(len(literals),2)
            for _,blob,_ in literals:
                self.assertEqual(struct.unpack_from('<3Q',blob),(135,64,4))
                self.assertEqual([struct.unpack_from('<3Q',blob,24+i*24) for i in range(4)],expected)
                self.assertEqual(blob[-1],0)

    def test_larger_configured_layout_and_array_profile(self):
        source='struct S{char bytes[2048];int values[1025];};int main(){struct S a={.values[1024]=42};return a.values[1024];}'
        for profile in ('stage3','abi2'):
            self.assertEqual(self.compile(source,profile)[0],0)
            self.assertNotEqual(self.compile(source,profile,(8192,8192,1024,2048,64))[0],0)
        names=''.join('struct T'+str(i)+'{int value;};' for i in range(40))
        source=names+'int main(){struct T39 a={42};return a.value;}'
        self.assertEqual(self.compile(source,'stage3')[0],0)
        self.assertNotEqual(self.compile(source,'stage3',counts=(16,2048,1024))[0],0)

    def test_object_policy_can_grow_beyond_one_mebibyte(self):
        source='struct I{char bytes[4095];};struct S{struct I items[1024];};int f(struct S *p){return sizeof(struct S);}int main(){return 0;}'
        for profile in ('stage3','abi2'):
            self.assertNotEqual(self.compile(source,profile)[0],0)
            self.assertEqual(self.compile(source,profile,(8388608,131056,4095,2048,64))[0],0)

    def test_shape_count_and_geometry_boundaries_fail_without_publication(self):
        source='struct S{int a;int *p;};int main(){struct S a={};return 0;}'
        for profile in ('stage3','abi2'):
            self.assertEqual(self.compile(source,profile,(32,8192,8,2,4))[0],0)
            for p in [(31,8192,8,2,4),(32,8192,8,1,4),(32,32,8,2,4)]:
                status,image=self.compile(source,profile,p);self.assertNotEqual(status,0);self.assertEqual(image,b'')

    def test_bad_types_initializers_and_cycles_are_rejected(self):
        for source in [
            'struct S{int x;};int main(){struct S a={1,2};return 0;}',
            'struct S{int x;};int main(){struct S a={.bad=1};return 0;}',
            'struct S{int a[2];};int main(){struct S a={.a[2]=1};return 0;}',
            'struct S{int *p;};int main(){struct S a={.p=7};return 0;}',
            'struct S{int x;};struct T{int x;};int main(){struct S a={1};struct T b={2};a=b;return 0;}',
            'struct S{int x;struct S self;};int main(){return 0;}',
            'struct S;struct T{struct S member;};int main(){return 0;}',
            'struct S{int x;};struct S f(){struct S a={1};return a;}int main(){return 0;}',
        ]:
            for profile in ('stage3','abi2'):
                status,image=self.compile(source,profile);self.assertNotEqual(status,0,(profile,source));self.assertEqual(image,b'')

    def test_cross_profile_struct_pointer_modules_match(self):
        declarations='struct N{int value;struct N *next;};'
        provider=declarations+'int read(struct N *n){return n->value;}'
        consumer=declarations+'int read(struct N *n);int main(){struct N n={42,0};return read(&n);}'
        for left,right in [('stage3','abi2'),('abi2','stage3')]:
            a=self.compile(provider,left);b=self.compile(consumer,right)
            self.assertEqual((a[0],b[0]),(0,0))
            for modules in ([a[1],b[1]],[b[1],a[1]]):self.assertEqual(self.c.entry.link(modules,3)[0],0)

    def test_pointer_scaling_emission_is_independent_of_structure_size(self):
        for profile in ('stage3','abi2'):
            sizes=[]
            for count in (2,2000):
                status,image=self.compile('struct S{char a['+str(count)+'];};int f(struct S *p,int n){return p[n].a[0];}int main(){return 0;}',profile)
                self.assertEqual(status,0);code,_=strings.sections(image);sizes.append(len(code))
            self.assertEqual(sizes[0],sizes[1])

if __name__=='__main__':unittest.main(verbosity=2)
