#!/usr/bin/env python3
"""TC124 actual guest compiler diagnostics; native adapters are not Fabric evidence."""
import ast
import ctypes
import os
from pathlib import Path
import re
import shlex
import struct
import subprocess
import tempfile
import unittest
from anka_preprocessing_native import Engine
import test_anka110_short_circuit as logic
from test_anka110_bootstrap_tables import header, BASE
from anka_compiler_policy import selected as compiler_policy

ROOT=Path(__file__).resolve().parents[1]

class AbiCompiler:
    """Run the actual ABI-2 C parser/emitter using native pointers for its workspace."""
    def __init__(self):
        self.temp=tempfile.TemporaryDirectory(prefix='anka-tc124-abi-')
        raw=(ROOT/'userspace/system/compiler/ankacc2_abi2.c').read_text()
        raw=raw.replace('int main(', 'int abi_main(').replace('syscall(', 'tc_syscall(')
        raw=re.sub(r'\bword\b','encoded_word',raw)
        # Parenthesize dereferenced function results before adapting guest shifts.
        starts=[m.start() for m in re.finditer(r'\*qptr\(',raw)]
        for start in reversed(starts):
            end=raw.index('(',start)+1;depth=1
            while depth:
                depth+=(raw[end]=='(')-(raw[end]==')');end+=1
            raw=raw[:start]+'('+raw[start:end]+')'+raw[end:]
        raw=logic.native_shifts(raw)
        raw=re.sub(r'\bint\b','word',raw)
        raw=re.sub(r'\b(\d+)\b',r'\1ULL',raw)
        # Use signed 64-bit literal values, as the guest compiler does.
        raw=re.sub(r'\b(\d+)ULL\b',r'((word)\1ULL)',raw)
        pre=r'''
#include <stdint.h>
#include <string.h>
#include <assert.h>
#include <stdlib.h>
typedef int64_t word;
word tc_shr(word a,word b){return (word)((uint64_t)a >> (b&63));}
word tc_shl(word a,word b){return (word)((uint64_t)a << (b&63));}
word tc_syscall(word a,word b,word c,word d){(void)a;(void)b;(void)c;(void)d;return 0;}
static word *input,*workspace,*output;static word output_capacity;static word header[152],reply[16];
static word source_policy[6]={137,1,262144,262144,1048576,4194304};
void set_source_policy(word b,word p,word a,word s){source_policy[2]=b;source_policy[3]=p;source_policy[4]=a;source_policy[5]=s;}
static word controls[5];
static word call_policy[4];
void set_calls(word a,word b,word c,word d){call_policy[0]=a;call_policy[1]=b;call_policy[2]=c;call_policy[3]=d;}
static word workspace_limit=1048576;
static word workspace_count=0;
static word workspace_counts[7],workspace_explicit=0;
void set_workspace_count(word count){workspace_count=count;workspace_explicit=0;}
void set_workspace_counts(const word *counts){for(int i=0;i<7;i++)workspace_counts[i]=counts[i];workspace_explicit=1;}
void set_workspace_limit(word limit){workspace_limit=limit;}
void set_controls(word a,word b,word c,word d,word e){controls[0]=a;controls[1]=b;controls[2]=c;controls[3]=d;controls[4]=e;}
static word *context[35];
static word structure_policy[5]={1048576,131056,4095,2048,64};
static word request_profile=5;
void set_request_profile(word profile){request_profile=profile;}
void set_structures(word a,word b,word c,word d,word e){structure_policy[0]=a;structure_policy[1]=b;structure_policy[2]=c;structure_policy[3]=d;structure_policy[4]=e;}
'''
        post=r'''
word compile(const char *source,word n,word capacity){
    assert(n>=0 && capacity>=4096 && capacity%4096==0);
    free(input);input=calloc((n+15)/8,8);assert(input);
    /* The final 64 bytes are a test-only guard, never advertised to the compiler. */
    assert(capacity<=INT64_MAX-64);
    free(output);output=calloc(capacity+64,1);assert(output);output_capacity=capacity;
    memset(header,0,sizeof(header));memset(reply,0,sizeof(reply));
    memcpy(input,source,n);memset(context,0,sizeof(context));
    context[10]=input;context[26]=output;context[34]=header;
    header[0]=1094930994;header[1]=2;header[2]=128;header[11]=5;
    header[12]=128;header[14]=128;header[15]=request_profile;header[13]=request_profile==0?768:request_profile==1?1024:request_profile==2?1088:request_profile==3?1152:1216;header[70]=header[13];
    header[16]=1;header[17]=1;header[32]=2;header[33]=3;
    header[48]=3;header[49]=3;header[64]=15;header[65]=1;header[80]=16;header[81]=3;
    word strides[8]={80,16,40,24,48,40,24,64};
    word counts[8]={128,128,256,128,128,256,1024,128};word extent=24576;
    if(workspace_count){for(int i=0;i<8;i++){counts[i]=workspace_count;}}
    if(workspace_explicit){for(int i=0;i<7;i++){counts[i]=workspace_counts[i];}counts[7]=counts[0];}
    for(int i=0;i<8;i++){header[96+i*4]=extent;header[97+i*4]=counts[i];
      header[98+i*4]=strides[i];extent+=counts[i]*strides[i];}
    free(workspace);word backing=extent>workspace_limit?extent:workspace_limit;
    assert(backing>=24576 && backing<=INT64_MAX-4095);backing=(backing+4095)&~4095;
    workspace=calloc(backing,1);assert(workspace);context[18]=workspace;
    header[127]=workspace_limit;header[151]=workspace_limit;
    header[38]=(extent+4095)&~4095;header[23]=n;header[22]=(n+15)&~7;
    header[54]=capacity;header[86]=128;
    for(int i=0;i<5;i++){header[128+i]=structure_policy[i];}
    for(int i=0;i<6;i++){header[136+i]=source_policy[i];}
    header[133]=144;header[134]=call_policy[0];header[135]=call_policy[1];header[142]=call_policy[2];header[143]=call_policy[3];
    header[144]=138;header[145]=1;for(int i=0;i<5;i++)header[146+i]=controls[i];
    word result=abi_main(context,reply);return result?result:reply[9]?reply[9]:reply[4];
}
word length(void){return reply[7];}
word position(void){return workspace[0];}
word diagnostic(word index){return workspace[index];}
word reply_word(word index){assert(index>=0 && index<16);return reply[index];}
void copy(char *p,word n){assert(n>=0 && n<=output_capacity+64);memcpy(p,output,n);}
'''
        p=Path(self.temp.name);(p/'abi.c').write_text(pre+raw+post)
        result=subprocess.run(shlex.split(os.environ.get('CC','cc'))+['-std=c99','-O0','-fwrapv','-shared','-fPIC',str(p/'abi.c'),'-o',str(p/'abi.so')],capture_output=True,text=True)
        if result.returncode:raise AssertionError("\n".join(line for line in result.stderr.splitlines() if "error:" in line or "warning:" in line) or result.stderr[-8000:])
        self.lib=ctypes.CDLL(str(p/'abi.so'))
        self.configure_library()

    def configure_library(self):
        """Bind and initialize every newly loaded adapter, including traced builds."""
        w=ctypes.c_int64
        for name,args in [('compile',[ctypes.c_char_p,w,w]),('length',[]),('position',[]),('diagnostic',[w]),('reply_word',[w]),('copy',[ctypes.c_void_p,w]),('set_structures',[w,w,w,w,w]),('set_request_profile',[w]),('set_source_policy',[w,w,w,w]),('set_controls',[w,w,w,w,w]),('set_calls',[w,w,w,w]),('set_workspace_limit',[w]),('set_workspace_count',[w])]:
            f=getattr(self.lib,name);f.argtypes=args;f.restype=w if name!='copy' else None
        self.lib.set_workspace_counts.argtypes=[ctypes.POINTER(w)]
        self.lib.set_workspace_counts.restype=None

        policy=compiler_policy()
        self.lib.set_source_policy(*(policy[key] for key in ('bootstrap_source_bytes','producer_source_bytes','application_source_bytes','service_source_bytes')))
        self.lib.set_workspace_limit(policy['workspace_bytes'])
        self.lib.set_calls(*(int(policy[key]) for key in ("call_arguments","call_packet_bytes","call_signature_bytes","call_validation_steps")))
        self.lib.set_controls(*(int(policy[key]) for key in ("control_depth","expression_depth","case_labels","control_fixups","control_work")))

    def compile(self,source,capacity=1048576):
        data=source.encode() if isinstance(source,str) else source;error=self.lib.compile(data,len(data),capacity)
        n=self.lib.length()
        if error:
            assert n==0
            return error,b''
        assert n>112
        buf=ctypes.create_string_buffer(n);self.lib.copy(buf,n)
        return 0,buf.raw

    def close(self):self.temp.cleanup()


def code_of(image):
    off,size=struct.unpack_from('<QQ',image,32)
    return image[off:off+size]

class SubscriptChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        logic.NativeLogic.setUpClass();cls.addClassCleanup(logic.NativeLogic.doClassCleanups)
        cls.stage=logic.NativeLogic('test_truth_tables_precedence_and_normalization')
        cls.abi=AbiCompiler();cls.addClassCleanup(cls.abi.close)
        cls.preprocessor=Engine();cls.addClassCleanup(cls.preprocessor.close)

    def compile(self,source,profile,capacity=1048576):
        if profile=='abi2':
            error,image=self.abi.compile(source,capacity)
            return error,code_of(image) if not error else b''
        return self.stage.compile(source,capacity,protected=profile=='protected')

    def check_ok(self,source,profiles=('raw','protected','abi2')):
        result=[]
        for profile in profiles:
            error,code=self.compile(source,profile)
            self.assertEqual(error,0,(profile,source));result.append(code)
        return result

    def test_reads_writes_pointer_elements_and_single_element_arrays(self):
        for source in [
            'int main(){int a[3];a[0]=17;a[1]=25;return a[0]+a[1];}',
            'int main(){char a[3];a[0]=17;a[1]=25;return a[0]+a[1];}',
            'int main(){int a[1];a[0]=42;return a[0];}',
            'int main(){int x=42;int *a[1];a[0]=&x;return a[0][0];}',
            'int main(){int x=42;int *a[1];a[0]=&x;return *a[0];}',
            'int main(){int a[2];int *p=&a[1];p[0]=42;return a[1];}',
            'int main(){int a[2];1[a]=42;return 1[a];}',
            'int main(){int a[2];(a)[1]=42;return (a)[1];}',
            'int main(){int a[2];a[0]=20;a[1]=22;return a[0]+a[1]*2;}',
        ]:self.check_ok(source)

    def test_parenthesized_pointer_arithmetic_and_calls(self):
        self.check_ok('int main(){int a[3];int *p=a+1;(p+1)[0]=42;return p[1];}',('protected','abi2'))
        self.check_ok('int *base(int *p){return p;}int main(){int a[2];base(a)[1]=42;return base(a)[1];}')
        self.check_ok('int main(){int a[2];int *p=a;int **q=&p;(*q)[1]=42;return (*q)[1];}')

    def test_address_only_and_short_circuit_still_typecheck(self):
        self.check_ok('int main(){char a[1];char *end=&a[1];return end!=0;}',('protected','abi2'))
        self.check_ok('int main(){int *p=0;return 1||p[100];}',('protected','abi2'))
        for source in ['int main(){int a[2];return 1||a[];}',
                       'int main(){int a[2];return 1||a[a];}']:
            for profile in ('raw','protected','abi2'):
                self.assertNotEqual(self.compile(source,profile)[0],0,(profile,source))

    def test_malformed_types_non_lvalues_and_unsupported_declarations(self):
        for source in [
            'int main(){int a[2];return a[];}',
            'int main(){int a[2];return a[0;}',
            'int main(){int a[2];return a[a];}',
            'int main(){int a=2;return a[0];}',
            'int main(){void *p=0;return p[0];}',
            'int main(){int a[2];a=0;return 0;}',
            'int main(){int a[1];a=0;return 0;}',
            'int main(){int a[2];(a+1)=0;return 0;}',
            'int main(){int a[2];a[0]=a;return 0;}',
            'int main(){int a[2];return a[0][0];}',
            'int main(){int n=2;int a[n];return 0;}',
        ]:
            for profile in ('raw','protected','abi2'):
                error,code=self.compile(source,profile)
                self.assertNotEqual(error,0,(profile,source));self.assertEqual(code,b'')

    def test_pointer_load_store_and_scalar_width_opcodes(self):
        for profile in ('protected','abi2'):
            for typ,load,store in [('char',42,43),('int',42,43),('int *',40,41)]:
                source=f'int main(){{{typ} a[1];{typ} x; a[0]=x; x=a[0];return 0;}}'
                error,code=self.compile(source,profile);self.assertEqual(error,0)
                ops=[w[0]>>26 for w in struct.iter_unpack('<I',code)]
                self.assertIn(39,ops);self.assertIn(load,ops);self.assertIn(store,ops)

    def test_byte_probe_checks_target_width_not_pointer_local_load(self):
        source=(ROOT/'userspace/bin/byte_pointer_probe.c').read_text()
        code=self.check_ok(source)[0]
        self.assertEqual(logic.execute(code),365)
        words=[w[0] for w in struct.iter_unpack('<I',code)]
        # Check access widths and behavior, not an incidental choice of scratch
        # registers. Raw pointer locals legitimately use word loads/stores.
        # Mutating byte accesses to word accesses must fail the behavioral probe.
        # Accept only its explicit wrong result or the diagnostic alignment fault.
        for byte_op,word_op in [(36,32),(37,33)]:
            self.assertTrue(any(w>>26==byte_op for w in words))
            mutant=b''.join(struct.pack('<I',(w&((1<<26)-1))|(word_op<<26)
                if w>>26==byte_op else w) for w in words)
            try:result=logic.execute(mutant)
            except MemoryError:continue
            self.assertNotEqual(result,365,('wrong-width mutant passed',byte_op))

    def test_abi2_struct_field_chains(self):
        for source in [
            'struct S{int x;};int read(struct S *p){p[1].x=42;return p[1].x;}',
            'struct S{int *p;};int read(struct S *s){s->p[1]=42;return s->p[1];}',
            'struct S{int a[2];};int read(struct S *s){s->a[1]=42;return s->a[1];}',
            'struct S{int a[1];};int read(struct S *s){s->a[0]=42;return s->a[0];}',
        ]:self.check_ok(source,('abi2',))

    def test_capacity_failure_never_reports_an_image(self):
        source='int main(){int a[2];'+('a[0]=a[1];'*40)+'return a[0];}'
        for profile in ('raw','protected','abi2'):
            error,code=self.compile(source,profile,4096)
            self.assertNotEqual(error,0,profile);self.assertEqual(code,b'')

    def test_raw_emitted_execution_scaling_precedence_and_effects(self):
        cases=[
            ('int main(){int a[3];a[0]=20;a[1]=11;a[2]=77;return a[0]+a[1]*2;}',42),
            ('int main(){int a[2][2];a[0][1]=20;a[1][0]=22;return a[0][1]+a[1][0];}',42),
            ('int main(){char a[3];a[0]=20;a[1]=22;a[2]=77;return a[0]+a[1];}',42),
            ('int main(){int a[1];int *p=&a[0];p[0]=42;return a[0];}',42),
            ('int main(){int x=42;int *a[1];a[0]=&x;return a[0][0];}',42),
            ('int main(){int a[2];1[a]=42;return 1[a];}',42),
            ('int main(){int a[2];int *p=a;int **q=&p;(*q)[1]=42;return (*q)[1];}',42),
            ('int idx(int *n){*n=*n+1;return 1;}int *base(int *p,int *n){*n=*n+10;return p;}int main(){int a[2];int n=0;base(a,&n)[idx(&n)]=31;return a[1]+n;}',42),
            ('int main(){char a[1];a[0]=255;return a[0];}',255),
        ]
        # Put main first for this minimal RET-based diagnostic interpreter.
        # Calls still resolve from the actual compiler; real entry selection is
        # separately exercised by TC123 and the laptop VM tests.
        for source,want in cases:
            defs=re.findall(r'int \*?\w+\([^{}]*\)\{[^{}]*\}',source)
            if len(defs)>1:
                declarations=''.join(d[:d.index('{')]+';' for d in defs)
                source=declarations+''.join(sorted(defs,key=lambda d:' main(' not in d))
            error,code=self.compile(source,'raw');self.assertEqual(error,0,source)
            self.assertEqual(logic.execute(code),want,source)

    def test_exact_laptop_fixtures_compile_in_both_compilers(self):
        text=(ROOT/'src/anka64/userspace_rebuild/subscript_tests.rs').read_text()
        probe=re.search(r'const PROBE:.*?br#"(.*?)"#;',text,re.S).group(1)
        effective=self.preprocessor.run(probe.encode(),root='/subscript.c')
        self.assertEqual(effective.status,0,effective)
        self.check_ok(effective.output)
        cases=text.split('const PROTECTED_CASES:',1)[1].split('fn bundle',1)[0]
        for source in re.findall(r'\(b"([^"]+)"',cases):
            self.check_ok(ast.literal_eval('b"'+source+'"'),('protected','abi2'))

    def test_p107_all_remaining_invalid_lists_reach_compiler_rejection(self):
        # Read the actual shared Rust lists, including every case after the
        # first failure. Parser-only hand-copied examples missed TC139's newly
        # valid multidimensional declaration in TC124's old INVALID list.
        literal=r'b"(?:[^"\\]|\\.)*"'
        checked=0
        for filename in ('subscript','unary_minus','comparison','division_remainder'):
            text=(ROOT/('src/anka64/userspace_rebuild/'+filename+'_tests.rs')).read_text()
            block=re.search(r'const INVALID:.*?= &\[(.*?)\n\];',text,re.S)[1]
            sources=[ast.literal_eval(s) for s in re.findall(literal,block)]
            self.assertTrue(sources,filename)
            root=re.search(r'SourceBundle::new\("([^"]+)"',text)[1]
            for source in sources:
                with self.subTest(fixture=filename,source=source):
                    effective=self.preprocessor.run(source,root=root)
                    self.assertEqual(effective.status,0,effective)
                    for profile in ('raw','protected','abi2'):
                        with self.subTest(profile=profile):
                            error,image=self.compile(effective.output,profile)
                            self.assertNotEqual(error,0,(filename,profile,source))
                            self.assertEqual(image,b'')
                            if profile=='abi2':
                                self.assertIn(self.abi.lib.reply_word(4),(2,3),
                                    'a retry reply is not a source/type rejection')
                    checked+=1
        self.assertEqual(checked,54,'all four actual Rust INVALID lists must be audited')
        # Positive control for the exact source that the old list rejected.
        effective=self.preprocessor.run(b'int main(){int a[2][2];return 0;}\n')
        self.assertEqual(effective.status,0)
        self.check_ok(effective.output)

    def test_p107_later_pointer_and_typed_io_rejections(self):
        text=(ROOT/'src/anka64/userspace_rebuild.rs').read_text()
        text=text.split('fn p107_concrete_cc2_rebuild_runs_typed_pointer_and_rejects_raw_address()',1)[1]
        literal=r'b"(?:[^"\\]|\\.)*"'
        sources=[]
        for match in re.finditer(r'bundle\(('+literal+r')\)',text):
            assertion=text[text.rfind('assert!',0,match.start()):match.start()]
            tail=text[match.end():].split('\n',1)[0]
            diagnostic=re.search(r'CompilerRejected\((\d+)\)',tail)
            self.assertIsNotNone(diagnostic,tail)
            profiles=('protected','abi2') if 'rebuild_protected_application' in assertion else ('raw','protected','abi2')
            sources.append((ast.literal_eval(match[1]),int(diagnostic[1]),profiles))
        for match in re.finditer(r'for source in \[(.*?)\]\s*\{(.*?)(?=\n        \})',text,re.S):
            if 'CompilerRejected(9)' in match[2]:
                sources.extend((ast.literal_eval(s),9,('protected','abi2')) for s in re.findall(literal,match[1]))
        self.assertEqual(len(sources),11,'five direct cases and six typed I/O cases')
        for source,diagnostic,profiles in sources:
            with self.subTest(source=source):
                effective=self.preprocessor.run(source,root='/bin/pointer_probe.c')
                self.assertEqual(effective.status,0,effective)
                for profile in profiles:
                    error,image=self.compile(effective.output,profile)
                    self.assertEqual((error,image),(diagnostic,b''),(profile,source))

    def test_tc135_pointer_arrays_are_typed_aggregate_storage(self):
        for profile in ('protected','abi2'):
            self.assertEqual(self.compile('int main(){int *a[2];return 0;}',profile)[0],0)

    def test_stage3_self_source_and_bootstrap_named_locals(self):
        # Exact-source bootstrap must resolve declarations/calls in Stage-3's
        # self-compilation using the active configured named-local reservation.
        policy=compiler_policy()
        self.stage.reset()
        words=header(policy['bootstrap_functions'],policy['bootstrap_fixups'],
                     structures=(1048576,131056,4095,2048,64),
                     counts=tuple(policy[k] for k in ('bootstrap_aliases','bootstrap_locals','bootstrap_enums')))
        capacity=int(policy['bootstrap_output_bytes'])
        source=(ROOT/'userspace/system/compiler/ankacc2_stage3.c').read_bytes()
        source_at=73728+capacity;tables_at=(source_at+len(source)+8+4095)&~4095
        for i in (5,6,7):words[i]+=tables_at-BASE
        self.stage.lib.tc_put(73216,tables_at)
        for i,value in enumerate(words):self.stage.lib.tc_put(tables_at+8*i,value)
        for at,value in [(68480,1),(68472,capacity),(68488,source_at),(68496,int(policy['bootstrap_source_bytes'])-8)]:
            self.stage.lib.tc_put(at,value)
        self.stage.lib.tc_compile(source,len(source))
        self.assertEqual(self.stage.lib.tc_get(49176),0)
        self.assertEqual(self.stage.lib.tc_sealed(),1)
        self.assertEqual(self.stage.lib.tc_get(49152),len(source))

    def test_recursive_frame_and_bootstrap_profile_stay_bounded(self):
        frames=self.stage.producer_frames()
        self.assertLessEqual(frames['q47'],logic.compiler_policy()['bootstrap_locals'])
        self.assertIn('qindex',frames);self.assertIn('qvalue',frames)

if __name__=='__main__':unittest.main(verbosity=2)
