#!/usr/bin/env python3
"""TC142 actual C compiler/linker preflight. Guest acceptance is separate."""
import struct
import unittest
import test_anka110_structures_compiler as structures

class Unions(structures.Structures):
    def test_tc142_bool_representation_guard_obeys_pointer_operand_encoding(self):
        from test_anka110_strings_compiler import sections
        for profile in ('stage3','abi2'):
            for value in (0,1,2):
                source='int main(){union U{unsigned char c;_Bool b;};union U u={.c=%d};return u.b;}'%value
                status,module=self.compile(source,profile)
                self.assertEqual(status,0,(profile,value))
                self.assertEqual(self.c.entry.link([module],3)[0],0)
                code,_=sections(module)
                # ISA PointerWidth: scalar destination <= R12, protected base
                # is an even pair <= R10, rs2 is zero, func selects 1/2/4/8 bytes.
                for pc in range(0,len(code),4):
                    word=struct.unpack_from('<I',code,pc)[0]
                    if word>>26 not in (42,43):continue
                    self.assertLessEqual((word>>22)&15,12,(profile,value,pc))
                    self.assertIn((word>>18)&15,(0,2,4,6,8,10),(profile,value,pc))
                    self.assertEqual((word>>14)&15,0,(profile,value,pc))
                    self.assertLessEqual(word&16383,3,(profile,value,pc))

    def test_tc142_large_array_selected_policy_and_no_expression_packing(self):
        for profile in ('stage3','abi2'):
            source='int data[4736];int main(){data[4735]=42;return data[4735]+sizeof(data)-37888;}'
            status,module=self.compile(source,profile,(1048576,131056,65536,2048,64))
            self.assertEqual(status,0,profile)
            self.assertEqual(self.c.entry.link([module],3)[0],0,profile)
            self.assertNotEqual(self.compile(source,profile,(1048576,131056,4735,2048,64))[0],0)
            source='int main(){int a[4736];return sizeof(a);}'
            self.assertEqual(self.compile(source,profile,(1048576,131056,65536,2048,64))[0],0)
    def test_tc142_layout_arithmetic_ceiling_tracks_selected_array_count(self):
        for profile in ('stage3','abi2'):
            for count in (4095,65536,1073741823):
                ceiling=((1<<63)-1)//(count+1)-15
                policy=(ceiling,131056,count,2048,64)
                self.assertEqual(self.compile('int main(){return 42;}',profile,policy)[0],0,(profile,count))
                policy=(ceiling+1,131056,count,2048,64)
                self.assertNotEqual(self.compile('int main(){return 42;}',profile,policy)[0],0,(profile,count))

    def test_tc142_union_layout_and_public_identity(self):
        for profile in ('stage3','abi2'):
            source='union U{char c;int n;int *p;};int f(union U *p){return sizeof(union U);}int main(){return sizeof(union U);}'
            status,module=self.compile(source,profile)
            self.assertEqual(status,0,profile)
            self.assertEqual(self.c.entry.link([module],3)[0],0,profile)
            start=module.index(b'ANKATY1\0')
            self.assertEqual(struct.unpack_from('<Q',module,start+8)[0],5)
            self.assertEqual(struct.unpack_from('<QQ',module,start+40+72),(16,16))
            self.assertEqual(struct.unpack_from('<Q',module,start+40+104)[0],3)
            other='struct U{char c;int n;int *p;};int f(struct U *p);int main(){struct U x;return f(&x);}'
            provider=source.split('int main()')[0]
            a=self.compile(provider,profile)[1];b=self.compile(other,profile)[1]
            self.assertNotEqual(self.c.entry.link([a,b],3)[0],0)
    def test_tc142_anonymous_nested_union_and_wrong_tag(self):
        for profile in ('stage3','abi2'):
            for source in ['struct E{int n;union {unsigned long num;struct E *args[3];} value;};int main(){return sizeof(struct E);}',
                           'union U;union U{int x;union U *p;};int main(){return sizeof(union U);}',
                           'typedef union {int a;char b;} U;int main(){return sizeof(U);}']:
                status,module=self.compile(source,profile);self.assertEqual(status,0,(profile,source))
                self.assertEqual(self.c.entry.link([module],3)[0],0)
            for source in ['struct S;union S;int main(){return 0;}', 'union U{union U self;};int main(){return 0;}',
                           'union U{};int main(){return 0;}']:
                self.assertNotEqual(self.compile(source,profile)[0],0,(profile,source))
    def test_tc142_union_access_initialization_copy_and_static_recipe_compile(self):
        import json
        from pathlib import Path
        from test_anka110_strings_compiler import sections
        from test_anka110_static_storage import static_manifest
        cases=json.loads((Path(__file__).resolve().parents[1]/'docs/UNIONS_LOCALE_SOURCE_CASES.json').read_text())['cases']
        for profile in ('stage3','abi2'):
            for case in cases[:10]:
                source=case['source']
                if 'main(' not in source:source+='int main(){return 42;}'
                status,module=self.compile(source,profile,(1048576,131056,65536,2048,64))
                self.assertEqual(status,0,(profile,case['name']))
                linked=self.c.entry.link([module],3)
                self.assertEqual(linked[0],0,(profile,case['name']))
                objects,_=static_manifest(linked[3][(linked[2]+7)&~7:])
                if case['name'] in ('named union array','pointer first initializer','designated initializer'):
                    self.assertTrue(any(o['union_recipe'] for o in objects))
                    if case['name']=='designated initializer':
                        u=next(o for o in objects if o['union_recipe'])
                        self.assertEqual(u['cells'],[0])
                        self.assertEqual(struct.unpack_from('<Q',u['union_recipe'],40)[0],258)
if __name__=='__main__':unittest.main(verbosity=2)
