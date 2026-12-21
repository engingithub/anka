#!/usr/bin/env python3
"""TC123 actual guest linker diagnostics; host C is not real VM acceptance."""
from anka_compiler_policy import selected as compiler_policy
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
from anka_linker_memory import selected as linker_memory

ROOT=Path(__file__).resolve().parents[1]
RUN_POLICY=compiler_policy()
NATIVE_BYTES=max(p['ram_bytes'] for p in linker_memory().values())

def word(data,at):return struct.unpack_from('<Q',data,at)[0]
def symbols(aom):
    at,count=word(aom,80),word(aom,88);result={}
    for _ in range(count):
        result[aom[at+8:at+8+word(aom,at)].decode()]=at
        at+=128+8*max(word(aom,at+120),8)
    return result


class EntryChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        logic.NativeLogic.setUpClass()
        cls.addClassCleanup(logic.NativeLogic.doClassCleanups)
        cls.compiler=logic.NativeLogic('test_truth_tables_precedence_and_normalization')
        cls.temp=tempfile.TemporaryDirectory(prefix='anka-tc123-');cls.addClassCleanup(cls.temp.cleanup)
        raw=(ROOT/'userspace/system/compiler/ankald.c').read_text().replace('int main()','int link_main()')
        raw=re.sub(r'\bword\b','encoded_word',raw)
        # Keep guest function names out of the host's dynamic symbol namespace
        # (in particular libc tfind has a different signature).
        names=set(re.findall(r'int (\w+)\([^;{}]*\)\s*\{',raw))-{'link_main'}
        for name in names:raw=re.sub(r'\b'+name+r'\b','anka_link_'+name,raw)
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
static word memory[TC_LINK_WORDS];static word accesses;
word tc_shr(word a,word b){return (word)((uint64_t)a >> (b&63));}
word tc_shl(word a,word b){return (word)((uint64_t)a << (b&63));}
static word *cell(word a){assert(a>=0 && a<=sizeof(memory)-8 && a%8==0);accesses++;return &memory[a/8];}
#define M(a) (*cell(a))
word ankastore32(word a,word v){assert(a>=0 && a%4==0 && a<=sizeof(memory)-4);uint32_t n=(uint32_t)v;memcpy((char*)memory+a,&n,4);return 0;}
word ankaload32(word a){assert(a>=0 && a%4==0 && a<=sizeof(memory)-4);uint32_t n;memcpy(&n,(char*)memory+a,4);return n;}
void reset(void){memset(memory,0,sizeof(memory));accesses=0;}
word memory_accesses(void){return accesses;}
void put(word a,word v){M(a)=v;}
word get(word a){return M(a);}
void load(word a,const char *p,word n){assert(a>=0 && n>=0 && a+n<=sizeof(memory));memcpy((char*)memory+a,p,n);}
void copy(word a,char *p,word n){assert(a>=0 && n>=0 && a+n<=sizeof(memory));memcpy(p,(char*)memory+a,n);}
'''
        pre=pre.replace('TC_LINK_WORDS',str((NATIVE_BYTES+7)//8))
        code=pre+re.sub(r'\bint\b','word',prototypes)+'\n'+bodies
        p=Path(cls.temp.name);(p/'link.c').write_text(code)
        cp=subprocess.run(shlex.split(os.environ.get('CC','cc'))+['-std=c99','-O0','-fwrapv','-shared','-fPIC',str(p/'link.c'),'-o',str(p/'link.so')],capture_output=True,text=True)
        if cp.returncode:raise AssertionError(cp.stderr[-6000:])
        cls.linker=ctypes.CDLL(str(p/'link.so'));w=ctypes.c_int64
        for n,args in [('reset',[]),('put',[w,w]),('get',[w]),('load',[w,ctypes.c_char_p,w]),('copy',[w,ctypes.c_void_p,w]),('link_main',[]),('memory_accesses',[])]:
            f=getattr(cls.linker,n);f.argtypes=args;f.restype=w if n in ('get','link_main','memory_accesses') else None

    def compile(self,source,protected=True):
        error,_=self.compiler.compile(source,protected=protected)
        self.assertEqual(error,0,source)
        n=self.compiler.lib.tc_get(49224);buf=ctypes.create_string_buffer(n);self.compiler.lib.tc_copy(buf,n)
        return buf.raw

    def link(self,modules,profile=0,entry=b'main',capacity=None,type_work=None):
        limit=RUN_POLICY['producer_output_bytes' if profile==2 else
            'large_application_output_bytes' if profile==3 else 'application_output_bytes']
        if capacity is None:capacity=limit
        if capacity<=0:raise ValueError('selected output capacity must be positive')
        if type_work is None:
            type_work=RUN_POLICY['control_work']
        lib=self.linker;lib.reset();d=0x30000;ep=0x31000;at=0x40000
        if len(modules)*16>ep-d:raise ValueError('native module directory overlaps entry buffer')
        out=max(0x400000,at+sum((len(m)+4095)&~4095 for m in modules))
        if out+capacity>NATIVE_BYTES:raise ValueError('native linker input/output exceed selected linker RAM')
        for i,m in enumerate(modules):
            if at+((len(m)+4095)&~4095)>out:raise ValueError('native linker input backing exhausted before copy')
            lib.load(at,m,len(m));lib.put(d+16*i,at);lib.put(d+16*i+8,len(m));at+=(len(m)+4095)&~4095
        lib.load(ep,entry,len(entry))
        for off,v in [(72,len(modules)),(80,d),(88,out),(96,capacity),(104,ep),(112,len(entry)),(160,profile),(168,limit),(176,limit),(184,143),(192,type_work)]:lib.put(131000+off,v)
        self.assertEqual(lib.get(out),0)
        # Independently exercise the current control ABI against the C producer.
        # Reply words and the private remaining-work word are mutable; request
        # fields, the selected budget, and the reserved word must stay exact.
        immutable=list(range(0,48,8))+list(range(88,128,8))+[136]
        request={offset:lib.get(0x20000+offset) for offset in immutable}
        lib.link_main();status=lib.get(131000+120)
        self.assertEqual({offset:lib.get(0x20000+offset) for offset in immutable},request)
        self.assertGreaterEqual(lib.get(0x20000+128),0)
        self.assertLessEqual(lib.get(0x20000+128),type_work)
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

    def test_public_struct_interface_requires_canonical_evidence(self):
        # Exact sources in the P103 guest regression: local ordinal changes are
        # harmless, but a different named type cannot stand in for struct item.
        provider='struct item{int x;};int expose(struct item *p){return 0;}'
        consumer='struct padding{int x;};struct item{int x;};int expose(struct item *p);int use(struct item *p){return expose(p);}int main(){return 0;}'
        wrong_tag='struct other{int x;};int expose(struct other *p);int use(struct other *p){return expose(p);}int main(){return 0;}'
        for protected in (False,True):
            with self.subTest(protected=protected):
                supplied=self.compile(provider,protected)
                caller=self.compile(consumer,protected)
                hostile=self.compile(wrong_tag,protected)
                self.assertEqual(word(supplied,8),6)
                at=word(supplied,96)+word(supplied,104)*48
                self.assertEqual(supplied[at:at+8],b'ANKATY1\0')
                profile=3 if protected else 0
                self.assertEqual(self.link([supplied,caller],profile)[0],0)
                for modules in [[supplied,hostile]]:
                    status,_,_,image=self.link(modules,profile)
                    self.assertNotEqual(status,0);self.assertEqual(image,b'')
                corrupt=bytearray(supplied);corrupt[at]^=1
                stripped=bytearray(supplied[:at]);struct.pack_into('<Q',stripped,24,len(stripped))
                downgraded=bytearray(supplied);struct.pack_into('<Q',downgraded,8,1)
                for malformed in (corrupt,stripped,downgraded):
                    status,_,_,image=self.link([bytes(malformed),caller],profile)
                    self.assertNotEqual(status,0);self.assertEqual(image,b'')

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

    def test_tc135_complete_producer_links_without_repeated_frame_prefix_scans(self):
        # Compile the complete checked-in producer through the existing native
        # Stage-3 harness. This checks real emitter/linker bodies, not VM timing.
        frames=self.compiler.producer_frames()
        n=self.compiler.lib.tc_get(49224)
        data=ctypes.create_string_buffer(n);self.compiler.lib.tc_copy(data,n)
        aom=data.raw
        policy=compiler_policy()
        status,entry,code,image=self.link([aom],profile=2,capacity=int(policy["producer_output_bytes"]))
        self.assertEqual(status,0);self.assertEqual(entry,0)
        self.assertEqual(code,word(aom,40))
        self.assertEqual(image[:code],aom[word(aom,32):word(aom,32)+code])
        self.assertEqual(word(image,((code+7)&~7)+24),len(frames))
        # Deterministic diagnostic cost, not an admission limit. The former
        # nested prefix walks took 13,832,720 accesses for this 914,752-byte AOM;
        # a sequential frame walk takes 2,654,300. Leave room for source growth.
        accesses=self.linker.memory_accesses()
        self.assertLess(accesses,10*len(aom))
        print(f'TC135 native producer link: aom={len(aom)} image={len(image)} frames={len(frames)} memory_accesses={accesses}')

    def test_tc135_frame_walk_scaling(self):
        costs=[]
        for count in (32,64):
            source='int f0(){return 1;}'
            source+=''.join(f'int f{i}(){{return f{i-1}()+f0();}}' for i in range(1,count))
            source+=f'int main(){{return f{count-1}();}}'
            status,_,_,_=self.link([self.compile(source)])
            self.assertEqual(status,0);costs.append(self.linker.memory_accesses())
        # Pairwise overlap/call checks are quadratic. A fresh prefix traversal
        # inside each check adds an unnecessary cubic term.
        self.assertLess(costs[1],5*costs[0],costs)

    def test_tc135_frame_walk_preserves_hostile_call_and_overlap_rejection(self):
        aom=self.compile('int first(){return 1;}int second(){return first();}int main(){return second();}')
        code_start,code_size=word(aom,32),word(aom,40)
        call=next(pc for pc in range(0,code_size,4) if struct.unpack_from('<I',aom,code_start+pc)[0]>>26==50)
        changes=[]
        for target in (8,code_size):
            changed=bytearray(aom)
            encoded=(50<<26)|(((target-call)//4)&((1<<22)-1))
            struct.pack_into('<I',changed,code_start+call,encoded)
            changes.append(changed)
        first=word(aom,56)+32
        second=first+32+word(aom,first+24)*32
        # Extend the first frame into the second and duplicate a frame start.
        for at,value in ((first+8,word(aom,second+8)),(second,word(aom,first))):
            changed=bytearray(aom);struct.pack_into('<Q',changed,at,value);changes.append(changed)
        for changed in changes:
            status,_,_,image=self.link([bytes(changed)])
            self.assertNotEqual(status,0);self.assertEqual(image,b'')
            self.assertEqual(self.linker.get(0x400000),0)

if __name__=='__main__':unittest.main(verbosity=2)
