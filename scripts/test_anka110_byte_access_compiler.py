#!/usr/bin/env python3
"""BA155: native compiler/linker diagnostics, not guest or Fabric acceptance."""
import struct
import unittest
import test_anka110_strings_compiler as tc134
from test_anka110_main_entry import word
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
READ=(42<<26)|(4<<22)|(2<<18)
WRITE=(43<<26)|(1<<22)|(2<<18)
MAX=(1<<64)-1

def sites(code,meta):
    at=32
    for _ in range(word(meta,24)):
        at+=32+32*word(meta,at+24)
    literals=word(meta,at);at+=8
    for _ in range(literals):
        at+=16+((word(meta,at+8)+7)&~7)
    assert meta[at:at+16]==bytes(16)
    at+=16
    if at==len(meta):return []
    assert word(meta,at)==144 and word(meta,at+8)==1
    assert word(meta,at+16)==len(meta)-at
    modules=word(meta,at+24);at+=32
    result=[]
    for _ in range(modules):
        base,length,entries,n,types=struct.unpack_from('<5Q',meta,at)
        at+=40+entries*16
        for _ in range(n):
            pc,kind=struct.unpack_from('<2Q',meta,at)
            count=word(meta,at+112)
            if kind in (2,3):
                assert count==0 and word(meta,at+120)==MAX
                assert meta[at+16:at+112]==struct.pack('<Q',1)+bytes(88)
                assert struct.unpack_from('<I',code,base+pc)[0]==(READ if kind==2 else WRITE)
                result.append((base+pc,kind,at))
            at+=128+count*96
        at+=types
    assert at==len(meta)
    return sorted(result)

def traps(code):
    return [i for i in range(4,len(code),4)
            if struct.unpack_from('<I',code,i)[0]==57<<26
            and struct.unpack_from('<I',code,i-4)[0]==(22<<26)|30]

class ByteAccessCompiler(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tc134.StringCompilerChecks.setUpClass()
        cls.addClassCleanup(tc134.StringCompilerChecks.doClassCleanups)
        cls.compiler=tc134.StringCompilerChecks('test_decoding_exact_payload_and_one_terminator')

    def compile(self,source):
        a,b=self.compiler.ok(source)
        self.assertEqual(a,b,'producer output bytes differ')
        return a

    def check(self,source,kinds,ntraps):
        a=self.compile(source);code,meta=tc134.sections(a)
        self.assertEqual([k for _,k,_ in sites(code,meta)],kinds)
        self.assertEqual(len(traps(code)),ntraps)
        status,_,size,linked=self.compiler.entry.link([a]);self.assertEqual(status,0)
        self.assertEqual([k for _,k,_ in sites(linked[:size],linked[(size+7)&~7:])],kinds)
        return a

    def test_literal_read_and_write(self):
        self.check('int main(){char s[2];anka_byte_check(s,255,3);return anka_byte_check(s,1,2);}',[3,2],0)
        # Bare-core fixture: take a scalar address, not array decay, which
        # requires SYS_ARRAY_VIEW and a kernel to resume its TRAP.
        fixture=self.compile('int main(){char s;anka_byte_check(&s,255,3);return anka_byte_check(&s,1,2);}')
        self.assertEqual(fixture,(ROOT/'scripts/fixtures/ba155-byte-sites.aom').read_bytes())
        code,meta=tc134.sections(fixture)
        self.assertEqual([k for _,k,_ in sites(code,meta)],[3,2])
        self.assertFalse(any(struct.unpack_from('<I',code,i)[0]>>26==57
                             for i in range(0,len(code),4)), 'bare-core fixture must have no TRAP of any kind')

    def test_legacy_shapes(self):
        for n,m in [(0,0),(1,1),(2,2),(256,3),(-1,3),(0,4)]:
            self.check(f'int main(){{char s[2];return anka_byte_check(s,{n},{m});}}',[],1)
        self.check('int f(char *s,int n,int m){return anka_byte_check(s,n,m);}int main(){char s[1];return f(s,1,2);}',[],1)
        self.check('int f(char *s,int n){return anka_byte_check(s,n,2);}int main(){char s[1];return f(s,1);}',[],1)

    def test_dynamic_write_has_unsigned_checked_fallback(self):
        a=self.check('int f(char *s,int n){return anka_byte_check(s,n,3);}int main(){char s[1];return f(s,255);}',[3],1)
        code,meta=tc134.sections(a);pc,_,_=sites(code,meta)[0]
        prefix=[struct.unpack_from('<I',code,i)[0] for i in range(max(0,pc-16),pc,4)]
        self.assertIn((21<<26)|(1<<18)|255,prefix)
        self.assertTrue(any(w>>26==48 and (w>>22)&15==9 for w in prefix),prefix)

    def test_ordinary_and_unevaluated_access_is_not_annotated(self):
        self.check('int main(){char s[1];s[0]=9;return s[0];}',[],0)
        self.check('int main(){char s[1];return sizeof(anka_byte_check(s,1,2));}',[],0)

    def test_real_library_and_relocation(self):
        lib=self.compile((ROOT/'userspace/lib/string.c').read_text())
        c,m=tc134.sections(lib);found=sites(c,m)
        self.assertEqual([k for _,k,_ in found],[2,3])
        frames,_=tc134.manifest(c,m)
        for pc,kind,_ in found:
            entry,end,_=next(frame for frame in frames if frame[0]<pc<frame[1])
            self.assertEqual(len(traps(c[entry:end])),0 if kind==2 else 1)
        app=self.compile((ROOT/'userspace/include/string.h').read_text()+
                         'int main(){char b[8]="abc";memmove(b+1,b,3);return strlen(b);}')
        for modules in ([app,lib],[lib,app]):
            status,_,size,image=self.compiler.entry.link(modules)
            self.assertEqual(status,0)
            self.assertEqual([k for _,k,_ in sites(image[:size],image[(size+7)&~7:])],[2,3])

    def test_hostile_site_records_refused(self):
        a=self.compile('int main(){char s[1];return anka_byte_check(s,1,2);}')
        code,meta=tc134.sections(a);pc,_,at=sites(code,meta)[0]
        base=word(a,56);code_base=word(a,32)
        for offset,value,width in [(code_base+pc,READ|1,4),(code_base+pc,READ^(1<<22),4),
                                    (base+at+8,3,8),(base+at+16,10,8),
                                    (base+at+24,1,8),(base+at+120,0,8)]:
            with self.subTest(offset=offset,value=value):
                bad=bytearray(a);bad[offset:offset+width]=value.to_bytes(width,'little')
                self.assertNotEqual(self.compiler.entry.link([bytes(bad)])[0],0)
        a=self.compile('int main(){char s[1];anka_byte_check(s,1,2);return anka_byte_check(s,1,2);}')
        code,meta=tc134.sections(a);first,second=sites(code,meta)
        duplicate=bytearray(a)
        struct.pack_into('<Q',duplicate,word(a,56)+second[2],first[0])
        self.assertNotEqual(self.compiler.entry.link([bytes(duplicate)])[0],0)

    def test_guest_probe_compiles(self):
        lib=(ROOT/'userspace/lib/string.c').read_text()
        probe=(ROOT/'userspace/bin/byte_access_probe.c').read_text()
        probe='\n'.join(s for s in probe.splitlines() if not s.startswith('#include'))
        a=self.compile(lib+'\n'+probe)
        self.assertEqual(self.compiler.entry.link([a])[0],0)
        import ast,re
        fixture=(ROOT/'src/anka64/userspace_rebuild/byte_access_tests.rs').read_text()
        cases=re.findall(r'\("[^"]+",(b"(?:[^"\\]|\\.)*"),ProcessResult::',fixture)
        self.assertEqual(len(cases),6)
        for source in cases:
            a=self.compile(ast.literal_eval(source).decode())
            self.assertEqual(self.compiler.entry.link([a])[0],0)

if __name__=='__main__':unittest.main(verbosity=2)
