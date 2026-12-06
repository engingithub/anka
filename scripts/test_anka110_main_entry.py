#!/usr/bin/env python3
"""TC123 actual guest linker diagnostics; host C is not real VM acceptance."""
import ctypes
import os
from pathlib import Path
import re
import shlex
import struct
import subprocess
import tempfile
import unittest
import test_anka110_short_circuit as logic
from test_anka110_short_circuit import native_shifts
from test_anka110_bootstrap_tables import native_memory

ROOT=Path(__file__).resolve().parents[1]

def word(data,at):return struct.unpack_from('<Q',data,at)[0]
def symbols(aom):
    start,count=word(aom,80),word(aom,88)
    return {aom[start+i*160+8:start+i*160+8+word(aom,start+i*160)].decode():start+i*160 for i in range(count)}

class EntryChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        logic.NativeLogic.setUpClass()
        cls.addClassCleanup(logic.NativeLogic.doClassCleanups)
        cls.compiler=logic.NativeLogic('test_truth_tables_precedence_and_normalization')
        cls.temp=tempfile.TemporaryDirectory(prefix='anka-tc123-');cls.addClassCleanup(cls.temp.cleanup)
        raw=(ROOT/'userspace/system/compiler/ankald.c').read_text().replace('int main()','int link_main()')
        raw=re.sub(r'\bword\b','encoded_word',raw)
        raw=re.sub(r'\*(\w+\([^()]*\))',r'*(\1)',raw)
        prototypes='\n'.join(m[0].rsplit('{',1)[0]+';' for m in re.finditer(r'int \w+\([^;{}]*\)\s*\{',raw))
        raw=re.sub(r'(\*\([^()]*\))(?=\s*(?:<<|>>))',r'(\1)',raw)
        bodies=native_memory(native_shifts(raw))
        bodies=re.sub(r'\b(\d+)\b',r'\1LL',bodies).replace(';',';\n')
        pre=r'''
#include <stdint.h>
#include <string.h>
#include <assert.h>
typedef int64_t word;
static word memory[1048576];
word tc_shr(word a,word b){return (word)((uint64_t)a >> (b&63));}
word tc_shl(word a,word b){return (word)((uint64_t)a << (b&63));}
static word *cell(word a){assert(a>=0 && a<=8388600 && a%8==0);return &memory[a/8];}
#define M(a) (*cell(a))
void reset(void){memset(memory,0,sizeof(memory));}
void put(word a,word v){M(a)=v;}
word get(word a){return M(a);}
void load(word a,const char *p,word n){assert(a>=0 && n>=0 && a+n<=8388608);memcpy((char*)memory+a,p,n);}
void copy(word a,char *p,word n){assert(a>=0 && n>=0 && a+n<=8388608);memcpy(p,(char*)memory+a,n);}
'''
        code=pre+re.sub(r'\bint\b','word',prototypes)+'\n'+bodies
        p=Path(cls.temp.name);(p/'link.c').write_text(code)
        cp=subprocess.run(shlex.split(os.environ.get('CC','cc'))+['-std=c99','-O0','-fwrapv','-shared','-fPIC',str(p/'link.c'),'-o',str(p/'link.so')],capture_output=True,text=True)
        if cp.returncode:raise AssertionError(cp.stderr[-6000:])
        cls.linker=ctypes.CDLL(str(p/'link.so'));w=ctypes.c_int64
        for n,args in [('reset',[]),('put',[w,w]),('get',[w]),('load',[w,ctypes.c_char_p,w]),('copy',[w,ctypes.c_void_p,w]),('link_main',[])]:
            f=getattr(cls.linker,n);f.argtypes=args;f.restype=w if n in ('get','link_main') else None

    def compile(self,source,protected=True):
        error,_=self.compiler.compile(source,protected=protected)
        self.assertEqual(error,0,source)
        n=self.compiler.lib.tc_get(49224);buf=ctypes.create_string_buffer(n);self.compiler.lib.tc_copy(buf,n)
        return buf.raw

    def link(self,modules,profile=0,entry=b'main',capacity=1048576):
        lib=self.linker;lib.reset();d=0x30000;ep=0x31000;out=0x400000;at=0x40000
        for i,m in enumerate(modules):
            lib.load(at,m,len(m));lib.put(d+16*i,at);lib.put(d+16*i+8,len(m));at+=(len(m)+4095)&~4095
        lib.load(ep,entry,len(entry))
        for off,v in [(72,len(modules)),(80,d),(88,out),(96,capacity),(104,ep),(112,len(entry)),(160,profile)]:lib.put(131000+off,v)
        self.assertEqual(lib.get(out),0)
        lib.link_main();status=lib.get(131000+120)
        n=lib.get(131000+152);buf=ctypes.create_string_buffer(n);lib.copy(out,buf,n)
        return status,lib.get(131000+144),lib.get(131000+128),buf.raw

    def test_source_order_and_exact_selected_symbol_both_stage3_profiles(self):
        for protected in [False,True]:
            for source in ['int main(){return 42;}int helper(){return 9;}',
                           'int helper(){return 9;}int main(){return helper()+33;}',
                           'int main();int helper(){return 9;}int main(){return helper()+33;}int tail(){return 1;}']:
                aom=self.compile(source,protected);status,entry,code,image=self.link([aom])
                self.assertEqual(status,0)
                self.assertEqual(entry,word(aom,symbols(aom)['main']+96))
                self.assertEqual(image[:code],aom[word(aom,32):word(aom,32)+code])

    def test_module_permutations_rebase_main_and_call_without_reordering(self):
        library=self.compile('int helper(){return 40;}')
        app=self.compile('int helper();int decoy(){return 99;}int main(){return helper()+2;}')
        for modules in [[library,app],[app,library]]:
            for profile in [0,3]:
                status,entry,code,image=self.link(modules,profile)
                self.assertEqual(status,0)
                base=word(library,40) if modules[0]==library else 0
                self.assertEqual(entry,base+word(app,symbols(app)['main']+96))
                self.assertGreater(entry,0)
                self.assertEqual(code,word(library,40)+word(app,40))
                # An unrelated first helper's non-relocated words remain first.
                first=modules[0];start=word(first,32)
                self.assertEqual(image[8:16],first[start+8:start+16])

    def test_missing_duplicate_and_bad_signature_main_rejected_before_output(self):
        helper=self.compile('int helper(){return 1;}')
        main=self.compile('int main(){return 0;}')
        cases=[[helper],[main,main],[self.compile('int main(int x){return x;}')],
               [self.compile('char main(){return 1;}')],[self.compile('int *main(){int *p;return p;}')]]
        for modules in cases:
            status,_,_,image=self.link(modules)
            self.assertNotEqual(status,0);self.assertEqual(image,b'');self.assertEqual(self.linker.get(0x400000),0)

    def test_import_only_main_and_wrong_name_are_not_entry(self):
        for aom,name in [(self.compile('int main();int helper(){return main();}'),b'main'),
                         (self.compile('int helper(){return 42;}'),b'helper')]:
            status,_,_,image=self.link([aom],entry=name)
            self.assertNotEqual(status,0);self.assertEqual(image,b'')

    def test_changed_symbol_entry_cannot_select_interior_or_metadata(self):
        aom=self.compile('int helper(){return 3;}int main(){return 42;}');symbol=symbols(aom)['main']
        for offset in [1,4,8,word(aom,40),word(aom,40)+8,(1<<64)-8]:
            changed=bytearray(aom);struct.pack_into('<Q',changed,symbol+96,offset)
            status,_,_,image=self.link([bytes(changed)])
            self.assertNotEqual(status,0);self.assertEqual(image,b'')

    def test_output_capacity_and_unresolved_import_fail_before_output(self):
        app=self.compile('int missing();int helper(){return 2;}int main(){return missing();}')
        for modules,cap in [([app],1048576),([self.compile('int helper(){return 1;}int main(){return 2;}')],8)]:
            status,_,_,image=self.link(modules,capacity=cap)
            self.assertNotEqual(status,0);self.assertEqual(image,b'')

    def test_compiler_tool_profile_keeps_distinct_two_pointer_entry_contract(self):
        for source,ok in [('int main(int **cx,int *reply){return 0;}',True),
                          ('int helper(){return 1;}int main(int **cx,int *reply){return 0;}',False),
                          ('int main(){return 0;}',False)]:
            status,_,_,_=self.link([self.compile(source)],profile=2)
            self.assertEqual(status==0,ok)

if __name__=='__main__':unittest.main(verbosity=2)
