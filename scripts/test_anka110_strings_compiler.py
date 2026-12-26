#!/usr/bin/env python3
"""TC134 actual compiler/linker native diagnostics; not Fabric acceptance."""
import ast
import re
import ctypes
from pathlib import Path
import struct
import unittest
import test_anka110_main_entry as entry_support
from test_anka110_main_entry import word
from test_anka110_subscript import AbiCompiler
from anka_compiler_policy import selected

ROOT=Path(__file__).resolve().parents[1]

def preprocessed_headers():
    from anka_preprocessing_native import Engine
    pp=Engine()
    try:
        names=('string.h','strings.h','stddef.h')
        files=[(n,(ROOT/'userspace/include'/n).read_bytes()) for n in names]
        edges=[('/main.c',60,n,n) for n in names[:2]]
        edges+=[(n,60,'stddef.h','stddef.h') for n in names[:2]]
        result=pp.run(b'#include <string.h>\n#include <strings.h>\n',files,bindings=edges)
        if result.status: raise AssertionError(('TC159 headers',result))
        return result.output.decode()+'\n'
    finally:
        pp.close()

def manifest(code, metadata):
    magic,version,size,count=struct.unpack_from('<4Q',metadata)
    assert magic==1345400887 and version==7 and size==len(code)
    at=32;frames=[]
    for _ in range(count):
        entry,end,extent,n=struct.unpack_from('<4Q',metadata,at)
        frames.append((entry,end,extent));at+=32+n*32
    literals=[]
    if version==7:
        n=word(metadata,at);at+=8
        for _ in range(n):
            site,length=struct.unpack_from('<2Q',metadata,at);at+=16
            literals.append((site,metadata[at:at+length],at));at+=(length+7)&~7
    assert metadata[at:at+16]==bytes(16);at+=16
    if at<len(metadata):
        assert word(metadata,at)==144 and word(metadata,at+8)==1 and word(metadata,at+16)==len(metadata)-at
        at=len(metadata)
    assert at==len(metadata)
    return frames,literals

def sections(image):
    code=image[word(image,32):word(image,32)+word(image,40)]
    meta=image[word(image,56):word(image,56)+word(image,64)]
    return code,meta

class StringCompilerChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        entry_support.EntryChecks.setUpClass();cls.addClassCleanup(entry_support.EntryChecks.doClassCleanups)
        cls.entry=entry_support.EntryChecks('test_module_permutations_rebase_main_and_call_without_reordering')
        cls.abi=AbiCompiler();cls.addClassCleanup(cls.abi.close)

    def compile(self,source,profile):
        cap=selected()['application_output_bytes']
        if profile=='abi2':return self.abi.compile(source,cap)
        s=self.entry.compiler;e,_=s.compile(source,cap,protected=True)
        if e:return e,b''
        n=s.lib.tc_get(49224);buf=ctypes.create_string_buffer(n);s.lib.tc_copy(buf,n)
        return 0,buf.raw

    def ok(self,source):
        images=[]
        for profile in ('stage3','abi2'):
            e,b=self.compile(source,profile);self.assertEqual(e,0,(profile,source));images.append(b)
        return images

    def test_stage3_remains_within_ccb_seed_numeric_and_syntax_profile(self):
        from test_anka110_bootstrap_tables import check_seed_literals
        source=(ROOT/'userspace/system/compiler/ankacc2_stage3.c').read_text()
        check_seed_literals(source)
        self.assertNotRegex(source,r'else\s+if')
        config=selected()
        self.assertLessEqual(len(source.encode())+8,int(config['bootstrap_source_bytes']))
        self.assertRegex(source,r'int\s+\w+\([^;{}]*\)\s*;')  # Extended CC_B now accepts helper declarations.

    def test_decoding_exact_payload_and_one_terminator(self):
        cases=[('""',b'\0'),('"a\\0b"',b'a\0b\0'),
               ('"\\a\\b\\f\\n\\r\\t\\v\\\\\\\"\\\'\\?"',bytes([7,8,12,10,13,9,11,92,34,39,63,0])),
               ('"\\101\\12Z\\0"',b'A\nZ\0\0'),('"\\xFF"',b'\xff\0'),
               ('"\\x00000041" "f"',b'Af\0'),('"İzmir"','İzmir\0'.encode()),
               ('"\\u0130" /* adjacent */ "zmir"','İzmir\0'.encode()),
               ('"\\U0001F600"','😀\0'.encode()),('"a\\\nb"',b'ab\0')]
        for literal,want in cases:
            for b in self.ok('char *get(){return '+literal+';}int main(){return get()[0];}'):
                code,meta=sections(b);_,lits=manifest(code,meta)
                self.assertEqual([x[1] for x in lits],[want])
                site=lits[0][0];self.assertEqual(code[site:site+4],struct.pack('<I',57<<26))
                self.assertEqual(code[site-4:site],struct.pack('<I',(22<<26)|29))

    def test_sizeof_initialization_and_address_of_array(self):
        for src in ['int main(){char s[]="a\\0b";return sizeof(s);}',
                    'int main(){char s[3]="abc";return s[2];}',
                    'int main(){char s[8]="a";return s[7];}',
                    'int main(){return sizeof("a\\0b")+sizeof *(&"xy"+1);}',
                    'int main(){return (*(&"abc"+0))[2];}',
                    "int main(){return '\\n'+'A'+'\\377';}"]:
            self.ok(src)
        for b in self.ok('int f(){return 9;}int main(){return sizeof(f())+sizeof("abc");}'):
            code,meta=sections(b);frames,lits=manifest(code,meta)
            self.assertEqual(lits,[])
            body=code[frames[-1][0]:frames[-1][1]]
            self.assertNotIn(50,[word(body,i)>>26 & 63 for i in range(0,len(body),8)])

    def test_sizeof_does_not_require_or_relocate_unevaluated_external_calls(self):
        for expr in ('sizeof(external())','sizeof(1||external())','sizeof(sizeof(external()))'):
            for b in self.ok('int external();int main(){return '+expr+';}'):
                self.assertEqual(word(b,104),0) # no relocation for an unevaluated call
                self.assertEqual(word(b,88),1) # only main, no import obligation
                self.assertEqual(self.entry.link([b])[0],0)
        for b in self.ok('int external();int main(){return sizeof(external())+external();}'
                         'int external(){return 42;}'):
            self.assertEqual(self.entry.link([b])[0],0)

    def test_diagnostics_and_no_partial_publication(self):
        bad=['"\\x"','"\\x41f"','"\\400"','"\\q"','"\\u123"','"\\u0041"',
             '"\\uD800"','"\\U00110000"','"unterminated','"raw\nline"','L"wide"','u8"prefixed"']
        sources=['int main(){char *p='+s+';return 0;}' for s in bad]
        sources += ['int main(){char s[2]="abc";return 0;}',
                    'int main(){char s[0]="";return 0;}',
                    'int main(){return 1||"\\x"[0];}',
                    'int main(){char s[];return 0;}',"int main(){return '';}","int main(){return 'ab';}"]
        sources += [b'int main(){char *p="'+s+b'";return 0;}' for s in
                    [b'\xc0\x80',b'\x80',b'\xed\xa0\x80',b'\xf4\x90\x80\x80',b'\xe2\x82',b'\0']]
        for src in sources:
            for profile in ('stage3','abi2'):
                e,b=self.compile(src,profile);self.assertNotEqual(e,0,(profile,src));self.assertEqual(b,b'')

    def test_all_library_functions_compile_and_link_with_six_argument_lanes(self):
        library=(ROOT/'userspace/lib/string.c').read_text()
        header=preprocessed_headers()
        src=header+'int main(){char x[32]="abc";memmove(x+1,x,3);return strcmp(x,"aabc");}'
        for profile in ('stage3','abi2'):
            e,lib=self.compile(library,profile);self.assertEqual(e,0)
            e,app=self.compile(src,profile);self.assertEqual(e,0)
            for modules in ([app,lib],[lib,app]):
                status,_,size,linked=self.entry.link(modules);self.assertEqual(status,0)
                _,lits=manifest(linked[:size],linked[(size+7)&~7:]);self.assertEqual([x[1] for x in lits],
                    [b'aabc\0',struct.pack('<6Q',135,32,1,0,32,0)+b'\0'])
        self.ok('int f(char *a,char *b,char *c,char *d){return a[0]+b[0]+c[0]+d[0];}'
                'int main(){return f("a","b","c","d");}')

    def test_real_guest_acceptance_sources_compile_in_both_producers(self):
        library=(ROOT/'userspace/lib/string.c').read_text()
        header=preprocessed_headers()
        probe=(ROOT/'userspace/bin/string_probe.c').read_text()
        probe='\n'.join(line for line in probe.splitlines() if not line.startswith('#include'))
        self.ok(library+'\n'+probe)
        fixture=(ROOT/'src/anka64/userspace_rebuild/strings_tests.rs').read_text()
        cases=re.findall(r'\("[^"]+",(b"(?:[^"\\]|\\.)*"),ProcessResult::',fixture)
        self.assertEqual(len(cases),17)
        for literal in cases:
            src=ast.literal_eval(literal).decode()
            self.ok(library+'\n'+src)
        for profile in ('stage3','abi2'):
            e,lib=self.compile(library,profile);self.assertEqual(e,0)
            e,app=self.compile(header+'\n'+probe,profile);self.assertEqual(e,0)
            self.assertEqual(self.entry.link([app,lib])[0],0)
            self.assertEqual(self.entry.link([lib,app])[0],0)

    def test_literal_relocations_follow_module_permutation(self):
        a=self.ok('char *a(){return "one";}')[0]
        b=self.ok('char *a();int main(){char *p="two";return a()[0]+p[0];}')[0]
        for modules in ([a,b],[b,a]):
            status,_,n,image=self.entry.link(modules);self.assertEqual(status,0)
            _,after=manifest(image[:n],image[n:]);expected=[];base=0
            for m in modules:
                code,meta=sections(m);_,before=manifest(code,meta)
                expected += [(base+site,data) for site,data,_ in before];base+=len(code)
            self.assertEqual([(site,data) for site,data,_ in after],expected)

    def test_linker_rejects_malformed_or_redirected_literal_records(self):
        b=self.ok('int main(){char *p="abc";char *q="q";return p[0]+q[0];}')[0]
        code,meta=sections(b);_,lits=manifest(code,meta);offset=word(b,56)
        fields=[(offset+8,4),(offset+lits[0][2]-16,0),(offset+lits[0][2]-8,0),
                (offset+lits[0][2]-8,65536),(offset+lits[1][2]-16,lits[0][0])]
        for at,value in fields:
            changed=bytearray(b);struct.pack_into('<Q',changed,at,value)
            status,_,_,image=self.entry.link([bytes(changed)])
            self.assertNotEqual(status,0);self.assertEqual(image,b'')
        for at in [offset+lits[0][2]+len(lits[0][1])-1,offset+lits[0][2]+len(lits[0][1])]:
            changed=bytearray(b);changed[at]=7
            self.assertNotEqual(self.entry.link([bytes(changed)])[0],0)

if __name__=='__main__':unittest.main(verbosity=2)
