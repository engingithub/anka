#!/usr/bin/env python3
"""TC140 producer/linker diagnostics. These do not substitute for guest execution."""
import ctypes
import json
import struct
import unittest
from pathlib import Path
import test_anka110_strings_compiler as strings
from test_anka110_strings_compiler import sections
from test_anka110_main_entry import word

ROOT=Path(__file__).resolve().parents[1]
CASES=json.loads((ROOT/'docs/STATIC_STORAGE_SOURCE_CASES.json').read_text())['cases']

def static_manifest(meta):
    magic,version,size,count=struct.unpack_from('<4Q',meta)
    assert magic==1345400887 and version==7
    at=32
    for _ in range(count):at+=32+word(meta,at+24)*32
    if version==7:
        n=word(meta,at);at+=8
        for _ in range(n):at+=16+((word(meta,at+8)+7)&~7)
    objects=[];sites=[]
    if version==7:
        n,ns=struct.unpack_from('<2Q',meta,at);at+=16
        for _ in range(n):
            start=at;sym,length,alignment,rights,nc,nr,recipe=struct.unpack_from('<7Q',meta,at);at+=56
            data=meta[at:at+length];at+=(length+7)&~7
            cells=[word(meta,at+i*8) for i in range(nc)];at+=nc*8
            reloc_at=at;rels=[];guards=[]
            for _ in range(nr):
                rels.append(struct.unpack_from('<5Q',meta,at));nb=word(meta,at+40);at+=48
                guards.append(meta[at:at+nb]);at+=nb
            union_recipe=meta[at:at+recipe];at+=(recipe+7)&~7
            objects.append(dict(at=start,symbol=sym,length=length,alignment=alignment,writable=rights,
                data=data,cells=cells,union_recipe=union_recipe,relocations=rels,guards=guards,reloc_at=reloc_at))
        for _ in range(ns):sites.append(struct.unpack_from('<2Q',meta,at));at+=16
    if at<len(meta):
        assert word(meta,at)==144 and word(meta,at+8)==1 and word(meta,at+16)==len(meta)-at
        at=len(meta)
    assert at==len(meta),(at,len(meta));return objects,sites

class StaticStorage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        strings.StringCompilerChecks.setUpClass();cls.addClassCleanup(strings.StringCompilerChecks.doClassCleanups)
        cls.c=strings.StringCompilerChecks('test_decoding_exact_payload_and_one_terminator')
    def compile(self,source,profile):
        status,b=self.c.compile(source,profile)
        self.assertEqual(status,0,(profile,source));return b
    def link(self,modules):
        result=self.c.entry.link(modules,3)
        self.assertEqual(result[0],0)
        objects,sites=static_manifest(result[3][(result[2]+7)&~7:])
        for i,o in enumerate(objects):
            self.assertEqual(o['symbol'],i)
            self.assertEqual(len(set(o['cells'])),len(o['cells']))
            for cell,target,pos,base,length in o['relocations']:
                self.assertIn(cell,o['cells']);self.assertEqual(o['data'][cell:cell+16],bytes(16))
                self.assertGreater(length,0);self.assertLessEqual(base,pos);self.assertLessEqual(pos,base+length)
                self.assertLessEqual(base+length,objects[target]['length'])
        for site,target in sites:self.assertLess(target,len(objects));self.assertLess(site,result[2])
        return result,objects,sites
    def test_all_formal_source_cases_in_both_producers_and_both_module_orders(self):
        for case in CASES:
            for profile in ('stage3','abi2'):
                with self.subTest(case=case['id'],profile=profile):
                    outcomes=[self.c.compile(src,profile) for src in case['modules'].values()]
                    want=case['expected']['compile']
                    if want=='reject':
                        self.assertTrue(any(e for e,_ in outcomes));self.assertTrue(all(not b for e,b in outcomes if e));continue
                    self.assertTrue(all(e==0 for e,_ in outcomes),[(e,src) for (e,_),src in zip(outcomes,case['modules'].values())])
                    modules=[b for _,b in outcomes]
                    if want=='reject_at_link':
                        status,_,_,b=self.c.entry.link(modules,3);self.assertNotEqual(status,0);self.assertEqual(b,b'');continue
                    for order in [modules,modules[::-1]]:self.link(order)
    def test_templates_nulls_const_and_one_past(self):
        source='const int answer=42;int a[3]={1,2};int *p=&a[3];char *nil=(void*)0;char text[5]="hi";int main(){return answer;}'
        for profile in ('stage3','abi2'):
            _,objects,_=self.link([self.compile(source,profile)])
            self.assertEqual([o['data'] for o in objects],[struct.pack('<Q',42),struct.pack('<3Q',1,2,0),bytes(16),bytes(16),b'hi\0\0\0'])
            self.assertEqual([o['writable'] for o in objects],[0,1,1,1,1])
            self.assertEqual(objects[2]['relocations'],[(0,1,24,0,24)])
            self.assertEqual(objects[3]['cells'],[0]);self.assertEqual(objects[3]['relocations'],[])
    def test_parenthesized_addresses_member_arrays_and_named_nulls(self):
        source='enum E{ZERO=0};struct S{int a[3];};struct S s={{10,20,12}};int *p=(&s.a[0])+2;int *nil=ZERO;int main(){return *p+30;}'
        for profile in ('stage3','abi2'):
            _,objects,_=self.link([self.compile(source,profile)])
            self.assertEqual(objects[1]['relocations'],[(0,0,16,0,24)])
            self.assertEqual(objects[2]['relocations'],[])
            self.assertEqual(objects[2]['cells'],[0])

    def test_initializer_and_linkage_errors_publish_no_module(self):
        sources=['int x=1;int x=2;int main(){return x;}',
            'extern int x;static int x;int main(){return 0;}',
            'int x;char x;int main(){return 0;}',
            'int *p=(int*)42;int main(){return 0;}',
            'int a[2];int *p=&a[3];int main(){return 0;}',
            'int f(){return 1;}int x=f();int main(){return x;}',
            'int main(){int x=1;static int *p=&x;return 0;}',
            'static int f();int main(){return f();}',
            'int main(){extern int x=42;return x;}',
            'int g;int main(){return g++ + g++;}']
        for source in sources:
            for profile in ('stage3','abi2'):
                with self.subTest(source=source,profile=profile):
                    e,b=self.c.compile(source,profile);self.assertNotEqual(e,0);self.assertEqual(b,b'')
    def test_relocations_reject_bad_bounds_cells_and_targets(self):
        source='int a[2]={40,2};int *p=&a[1];int main(){return *p;}'
        for profile in ('stage3','abi2'):
            module=self.compile(source,profile);_,meta=sections(module);objects,_=static_manifest(meta)
            o=objects[1];base=word(module,56);r=base+o['reloc_at']
            for at,value in [(r,8),(r+8,0),(r+16,32),(r+24,8),(r+32,24),(r+32,0),
                             (base+o['at']+56,123),(base+o['at']+16,3)]:
                with self.subTest(profile=profile,at=at,value=value):
                    b=bytearray(module);struct.pack_into('<Q',b,at,value)
                    status,_,_,out=self.c.entry.link([bytes(b)],3);self.assertNotEqual(status,0);self.assertEqual(out,b'')
    def test_unused_extern_and_private_names(self):
        for profile in ('stage3','abi2'):
            module=self.compile('extern int absent;int main(){return 42;}',profile)
            self.assertEqual(word(module,88),1)
            a=self.compile('static int n=19;static int get(){return n;}int left(){return get();}',profile)
            b=self.compile('static int n=23;static int get(){return n;}int right(){return get();}',profile)
            c=self.compile('int left();int right();int main(){return left()+right();}',profile)
            _,objects,_=self.link([a,b,c]);self.assertEqual(len(objects),2)
            self.assertEqual([word(o['data'],0) for o in objects],[19,23])
    def test_private_record_tags_do_not_create_public_identity(self):
        sources=['struct N{int x;};static struct N n={19};int left(){return n.x;}',
            'struct N{short y;};static struct N n={23};int right(){return n.y;}',
            'int left();int right();int main(){return left()+right();}']
        for profile in ('stage3','abi2'):self.link([self.compile(s,profile) for s in sources])

    def test_selected_work_exhaustion_has_no_linked_output(self):
        module=self.compile('int a=42;int *p=&a;int main(){return *p;}','stage3')
        for work in (1,10000000):
            status,_,_,out=self.c.entry.link([module],3,type_work=work)
            self.assertEqual(status==0,work==10000000)
            if status:self.assertEqual(out,b'')
            # The guest changes this counter on both success and refusal. The
            # host terminal-state check must not treat it as an input mutation.
            self.assertEqual(self.c.entry.linker.get(0x20000+120),work)
            remaining=self.c.entry.linker.get(0x20000+128)
            self.assertGreaterEqual(remaining,0)
            self.assertLess(remaining,work)
    def test_rust_schema_fixture_matches_current_emitter_and_guest_cases(self):
        import re,ast,subprocess
        fixture=(ROOT/'src/anka64/static_storage/fixtures.rs').read_text()
        source=ast.literal_eval(re.search(r'const SOURCE:&str=("(?:[^"\\]|\\.)*");',fixture)[1])
        module=self.compile(source,'stage3');result,_,_=self.link([module])
        for name,want in [('MODULE',module),('IMAGE',result[3])]:
            raw=re.search(r'const '+name+r':&\[u8\]=&\[([^]]*)\]',fixture,re.S)[1]
            self.assertEqual(bytes(map(int,re.findall(r'\d+',raw))),want,name)
        subprocess.run(['python3',str(ROOT/'scripts/generate-anka110-static-storage-cases.py'),'--check'],check=True)
        guest=(ROOT/'src/anka64/userspace_rebuild/static_storage_tests.rs').read_text()
        for literal in re.findall(r'("(?:[^"\\]|\\.)*"),b("(?:[^"\\]|\\.)*")',guest):
            source=ast.literal_eval(literal[1])
            for profile in ('stage3','abi2'):self.link([self.compile(source,profile)])

    def test_complete_self_source_compiles_with_selected_arenas(self):
        # Raw Stage-3 is deliberately compiled as the actual producer source.
        source=(ROOT/'userspace/system/compiler/ankacc2_stage3.c').read_bytes()
        config=dict(line.split('=',1) for line in (ROOT/'config/compiler-run.conf').read_text().splitlines() if line and not line.startswith('#'))
        native=self.c.entry.compiler
        from test_anka110_bootstrap_tables import BASE,header
        native.reset();words=header(int(config['bootstrap_functions']),int(config['bootstrap_fixups']),structures=(1048576,131056,4095,2048,64))
        for i in (5,6,7):words[i]+=9*BASE
        native.lib.tc_put(73216,10*BASE)
        for i,v in enumerate(words):native.lib.tc_put(10*BASE+8*i,v)
        for at,v in [(68480,1),(68472,int(config['producer_output_bytes'])),(68488,12*BASE),(68496,int(config['producer_source_bytes'])-8)]:native.lib.tc_put(at,v)
        native.lib.tc_compile(source,len(source));status=native.lib.tc_get(49176)
        self.assertEqual(status,0,f'cursor={native.lib.tc_get(49152)}')
        self.assertLessEqual(len(source)+8,int(config['producer_source_bytes']))
        self.assertLessEqual(len((ROOT/'userspace/system/compiler/ankacc2_abi2.c').read_bytes())+8,int(config['producer_source_bytes']))

    def test_callable_entry_inputs_follow_exact_preprocessing(self):
        import subprocess,sys
        subprocess.run([sys.executable,str(ROOT/'scripts/generate-anka110-static-storage-execution.py'),
                        '--check'],check=True)

if __name__=='__main__':unittest.main(verbosity=2)
