#!/usr/bin/env python3
"""TC156 actual C producers and native linker; not architectural execution."""
import struct, unittest, re, ast
from pathlib import Path
from anka_preprocessing_native import Engine
import test_anka110_structures_compiler as tc135
import test_anka110_strings_compiler as tc134
ROOT=Path(__file__).resolve().parents[1]
MARK=1<<31
def count(width,shift=0):return MARK|width|(shift<<7)
def leaf(width,shift=0):return 7|((width|(shift<<7))<<8)
def layout(blob,name):
    at=blob.index(b'ANKATY1\0')
    version,_,dc,_=struct.unpack_from('<4Q',blob,at+8)
    at+=40
    for _ in range(dc):
        n=blob[at:at+64].split(b'\0')[0].decode()
        _,size,align,fields,rank,kind=struct.unpack_from('<6Q',blob,at+64)
        if n==name:
            return version,size,align,[(blob[f:f+64].split(b'\0')[0].decode(),struct.unpack_from('<Q',blob,f+64)[0],*struct.unpack_from('<2Q',blob,f+160),f) for f in range(at+112,at+112+fields*176,176)]
        at+=112+fields*176
    raise AssertionError(name)
def aggregate_modes(code):
    w=list(struct.unpack('<'+'I'*(len(code)//4),code))
    return [w[i-2]&262143 for i in range(2,len(w))
            if w[i]==57<<26 and w[i-1]==(22<<26)|33
            and w[i-2]>>26==22 and (w[i-2]>>22)&15==1]
class BitFieldCompiler(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tc135.Structures.setUpClass()
        cls.addClassCleanup(tc135.Structures.doClassCleanups)
        cls.c=tc135.Structures()
    def compile(self,source,policy=tc135.POLICY):
        a,b=[self.c.compile(source,p,policy=policy) for p in ('stage3','abi2')]
        self.assertEqual(a,b,'both producers must emit identical bytes or identical refusal')
        self.assertEqual(a[0],0,source);self.assertTrue(a[1])
        self.assertEqual(self.c.c.entry.link([a[1]],3)[0],0,source)
        return a[1]
    def refuse(self,source,policy=tc135.POLICY):
        for p in ('stage3','abi2'):
            status,image=self.c.compile(source,p,policy=policy)
            self.assertNotEqual(status,0,(p,source));self.assertEqual(image,b'')
    def test_selected_layout_metadata_and_version(self):
        source='struct S{unsigned a:3;int b:4;unsigned :2;unsigned c:4;unsigned :0;_Bool flag:1;signed char tiny:3;int *p;};struct S g={};int main(){return sizeof(g);}'
        image=self.compile(source)
        version,size,alignment,fields=layout(image,'S')
        self.assertEqual((version,size,alignment),(7,32,16))
        self.assertEqual([(n,t,o,c) for n,t,o,c,_ in fields],[
            ('a',10,0,count(3)),('b',1,0,count(4,3)),('',10,0,count(2,7)),('c',10,0,count(4,9)),
            ('',10,8,count(0)),('flag',5,8,count(1)),('tiny',6,9,count(3)),('p',1,16,1)])
        image=self.compile('struct S{int x;};struct S g={};int main(){return sizeof(g);}')
        self.assertEqual(layout(image,'S')[0],6)
        image=self.compile('struct S{unsigned :0;int value;};struct S g={};int main(){return sizeof(g);}')
        self.assertEqual(layout(image,'S')[0],7)
        image=self.compile('int main(){struct Local{unsigned a:3;};struct Local s={1};return s.a;}')
        self.assertEqual(struct.unpack_from('<Q',image,image.index(b'ANKATY1\0')+8)[0],6)
    def test_complete_probe_and_cast_refusals(self):
        image=self.compile((ROOT/'userspace/bin/bit_fields_probe.c').read_text())
        code,_=tc134.sections(image)
        modes=aggregate_modes(code)
        self.assertIn(7,modes);self.assertIn(8,modes);self.assertIn(9,modes)
    def test_guest_fault_witnesses_compile_and_link(self):
        # Feed exact checked-in C bytes through PP136, not just the parsers.
        # A missing final newline is a source refusal, not a protection fault.
        raw=(ROOT/'src/anka64/userspace_rebuild/bit_fields_tests.rs').read_text()
        cases=re.findall(r'b"((?:[^"\\]|\\.)*)",ProcessResult::ProtectionFault',raw)
        self.assertEqual(len(cases),6)
        sources=[(ROOT/'userspace/bin/bit_fields_probe.c').read_bytes()]
        sources.extend(ast.literal_eval('b"'+case+'"') for case in cases)
        engine=Engine()
        try:
            for source in sources:
                with self.subTest(source=source):
                    self.assertTrue(source.endswith(b'\n'), 'guest C member must end in LF')
                    result=engine.run(source,root='main.c',bindings=[])
                    self.assertEqual(result.status,0,result)
                    self.assertTrue(result.output)
                    self.compile(result.output.decode('ascii'))
                    if source in sources[1:]:
                        missing=engine.run(source[:-1],root='main.c',bindings=[])
                        self.assertEqual((missing.status,missing.offset,missing.output),
                                         (9,len(source)-2,b''))
        finally:
            engine.close()
    def test_compound_updates_emit_one_checked_operation(self):
        for expr in ('s.a++','++s.a','s.a+=v','s.a-=v','s.a*=v','s.a/=v','s.a%=v','s.a<<=v','s.a>>=v','s.a&=v','s.a|=v','s.a^=v'):
            code,_=tc134.sections(self.compile('struct S{unsigned a:4;};int f(struct S *p,int v){return p->a;}int main(){struct S s;int v=2;return '+expr+';}'))
            modes=aggregate_modes(code)
            # The independent f contains the only read. main uses one fused RMW.
            self.assertEqual(modes.count(7),1,expr)
            self.assertEqual(modes.count(8),0,expr)
            self.assertEqual(modes.count(9),1,expr)
    def test_typed_copy_named_masks_no_padding(self):
        image=self.compile('struct S{unsigned a:2;unsigned :3;int b:5;unsigned :0;int *p;};int main(){struct S a={};struct S b=a;return 0;}')
        code,meta=tc134.sections(image);_,literals=tc134.manifest(code,meta)
        shapes=[x for _,x,_ in literals if len(x)>=25 and struct.unpack_from('<Q',x)[0]==135]
        self.assertEqual(len(shapes),2)
        for shape in shapes:
            self.assertEqual(struct.unpack_from('<3Q',shape),(135,32,3))
            self.assertEqual([struct.unpack_from('<3Q',shape,24+24*i) for i in range(3)],[(0,8,leaf(2)),(0,8,leaf(5,5)),(16,16,1)])
    def test_unsupported_declarations_and_nonobjects(self):
        for decl in ('int a:0','int a:65','unsigned a:-1','_Bool a:2','int *a:2','int a:1;int a:2','int :2','int a[2]:1','enum E{X} a:1'):
            self.refuse('struct S{'+decl+';};int main(){return 0;}')
        self.refuse('union U{int a:2;int b;};int main(){return 0;}')
        for expr in ('&s.a','sizeof(s.a)','sizeof((s.a))'):
            self.refuse('struct S{int a:2;};int main(){struct S s;return '+expr+';}')
        self.refuse('struct S{const int a:2;};int main(){struct S s={1};return s.a=2;}')
        self.refuse('struct S{int a:2;};struct S g;int *p=&g.a;int main(){return 0;}')
    def test_hostile_metadata_rejected_before_link(self):
        img=self.compile('struct S{unsigned a:3;int b:4;};struct S g={};int main(){return g.a;}')
        _,_,_,fields=layout(img,'S');a,b=fields
        for off,value in [(img.index(b'ANKATY1\0')+8,6),(img.index(b'ANKATY1\0')+8,8),
                          (b[-1]+168,count(4,2)),(a[-1]+168,count(0)),(b[-1]+160,8),
                          (a[-1]+168,count(65)),(a[-1]+168,count(3)|(1<<22)),(a[-1]+72,1)]:
            raw=bytearray(img);struct.pack_into('<Q',raw,off,value)
            self.assertNotEqual(self.c.c.entry.link([bytes(raw)],3)[0],0,(off,value))
        # Change every complete copy of the type evidence together: an exact
        # copy mismatch alone must not make these canonical-version tests pass.
        def reject_version(blob,original,invalid):
            raw=bytearray(blob)
            offsets=[m.start()+8 for m in re.finditer(b'ANKATY1\0',blob)]
            self.assertTrue(offsets)
            for at in offsets:
                self.assertEqual(struct.unpack_from('<Q',blob,at)[0],original)
                struct.pack_into('<Q',raw,at,invalid)
            self.assertNotEqual(self.c.c.entry.link([bytes(raw)],3)[0],0,(original,invalid))
        reject_version(img,7,6)
        reject_version(img,7,8)
        for source in ('int main(){return 42;}',
                       'struct S{int x;};struct S g={};int main(){return g.x;}'):
            ordinary=self.compile(source)
            reject_version(ordinary,6,7)
            reject_version(ordinary,6,8)
        # The exact immutable TC144 fixture, not a newly generated equivalent.
        for profile in ('stage3','abi2'):
            fixture=(ROOT/'src/anka64/userspace_rebuild/calls_fixtures'/f'{profile}-indirect_spill-0.aom').read_bytes()
            self.assertEqual(self.c.c.entry.link([fixture],3)[0],0)
            reject_version(fixture,6,7)
    def test_cross_module_and_opaque_bridge(self):
        for other in ('unsigned a:3;int b:4','unsigned a:4;int b:3'):
            src='struct S{unsigned a:3;int b:4;};int f(struct S *p);int main(){struct S s={1,2};return f(&s);}'
            provider='struct S{'+other+';};int f(struct S *p){return p->a;}'
            a=self.c.compile(src,'stage3')[1];b=self.c.compile(provider,'abi2')[1]
            self.assertTrue(a and b)
            self.assertEqual(self.c.c.entry.link([a,b],3)[0]==0,other.startswith('unsigned a:3'))
    def test_configured_object_and_shape_boundaries(self):
        src='struct S{unsigned a:2;unsigned b:3;};int main(){struct S s={};return s.a;}'
        self.compile(src,policy=(8,131056,4095,2,64))
        self.refuse(src,policy=(7,131056,4095,2,64))
        self.refuse(src,policy=(8,131056,4095,1,64))
if __name__=='__main__':unittest.main(verbosity=2)
