#!/usr/bin/env python3
"""TC122 native diagnostics of actual guest C; not Rust/Fabric execution evidence."""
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
from test_anka110_compiler_comments import function
from test_anka110_bootstrap_tables import native_memory,header,BASE
from anka_compiler_policy import selected as compiler_policy
from anka_regex_audit import selected_policy

ROOT=Path(__file__).resolve().parents[1]
COMPILER=ROOT/'userspace/system/compiler'
# The diagnostic decoder must follow the actual ISA, not a second guessed width.
BRANCH_BITS=int(re.search(r'pub const OFF22_BITS: u32 = (\d+);',
    (ROOT/'src/anka64/isa.rs').read_text()).group(1))
MASK=(1<<64)-1

class ArithmeticFault(Exception):
    pass

def signed(v,bits=64):
    v &= (1<<bits)-1
    return v-(1<<bits) if v>>(bits-1) else v


def native_shifts(text):
    # Guest shifts are logical and masked to 0..63; signed host C differs.
    # Adapt the atomic/grouped operands used by these checked-in sources.
    while True:
        match=re.search(r'<<|>>',text)
        if match is None:return text
        left=match.start()-1
        while text[left].isspace():left-=1
        if text[left]==')':
            depth=1;left-=1
            while depth:
                depth+=(text[left]==')')-(text[left]=='(');left-=1
            while left>=0 and (text[left].isalnum() or text[left]=='_'):left-=1
            left+=1
        else:
            while left>=0 and (text[left].isalnum() or text[left]=='_'):left-=1
            left+=1
        right=match.end()
        while text[right].isspace():right+=1
        if text[right]=='(':
            depth=1;right+=1
            while depth:
                depth+=(text[right]=='(')-(text[right]==')');right+=1
        else:
            while right<len(text) and (text[right].isalnum() or text[right]=='_'):right+=1
        lhs=text[left:match.start()].strip();rhs=text[match.end():right].strip()
        assert lhs and rhs
        call='tc_shl' if match[0]=='<<' else 'tc_shr'
        text=text[:left]+call+'('+lhs+','+rhs+')'+text[right:]


def execute(code,limit=100000,*,entry=0,extra_spans=(),syscall_handler=None):
    """Small diagnostic interpreter for emitted integer probes, not an ISA oracle."""
    reg=[0]*16;reg[15]=0x80000;reg[14]=MASK
    mem={};pc=entry;cmp=0;ucmp=0;steps=0
    spans=((0x70000,0x90000),)+tuple(extra_spans)
    while steps<limit:
        steps+=1
        assert 0<=pc<len(code) and pc%4==0,pc
        w=struct.unpack_from('<I',code,pc)[0];op=w>>26;rd=(w>>22)&15;rs=(w>>18)&15;rt=(w>>14)&15
        imm=signed(w,18);jump=signed(w,BRANCH_BITS)*4;nxt=pc+4
        a=reg[rs];b=reg[rt]
        if op==63:pass
        elif op==22:reg[rd]=imm&MASK
        elif op==10:reg[rd]=a
        elif op==16:reg[rd]=(a+imm)&MASK
        elif op==17:reg[rd]=(a-imm)&MASK
        elif op in (1,2,3,4,5,6,7,8,11):
            values={1:lambda:a+b,2:lambda:a-b,3:lambda:a&b,4:lambda:a|b,5:lambda:a^b,
                    6:lambda:a<<(b&63),7:lambda:a>>(b&63),8:lambda:signed(a)>>(b&63),11:lambda:a*b}
            reg[rd]=values[op]()&MASK
        elif op in (14,15,24,25,26,27,28,29,30):
            x,y=signed(a),signed(b)
            if op in (14,15):
                if b==0:raise ArithmeticFault('zero divisor')
                value=a//b if op==14 else a%b
            elif op in (24,25,26):
                value={24:lambda:x+y,25:lambda:x-y,26:lambda:x*y}[op]()
                if not -(1<<63)<=value<(1<<63):raise ArithmeticFault('signed overflow')
            else:
                if b>=64:raise ArithmeticFault('shift count')
                if op==27:
                    value=x<<b
                    if x<0 or value>=(1<<63):raise ArithmeticFault('signed shift overflow')
                elif op==28:value=a<<b
                elif op==29:value=x>>b
                else:value=a>>b
            reg[rd]=value&MASK
        elif op in (12,13):
            left,right=signed(a),signed(b)
            if right==0 or (left==-(1<<63) and right==-1):
                raise ArithmeticFault('checked CPU division/remainder')
            quotient=abs(left)//abs(right)
            if (left<0)!=(right<0):quotient=-quotient
            reg[rd]=(quotient if op==12 else left-quotient*right)&MASK
        elif op in (9,21):
            right=signed(b) if op==9 else imm
            cmp=(signed(a)>right)-(signed(a)<right)
            ucmp=(a>(right&MASK))-(a<(right&MASK))
        elif op in (23,31,32,33,36,37):
            at=(a+imm)&MASK;size=1 if op in (36,37) else 2 if op in (23,31) else 8
            if at%size or not any(lo<=at and at+size<=hi for lo,hi in spans):raise MemoryError(at)
            if op in (23,32,36):reg[rd]=sum(mem.get(at+i,0)<<(8*i) for i in range(size))
            else:
                for i in range(size):mem[at+i]=(reg[rd]>>(8*i))&255
        elif op==48:
            yes={0:cmp==0,1:cmp!=0,2:cmp<0,3:cmp>=0,4:cmp<=0,5:cmp>0,6:ucmp<0,7:ucmp>=0,8:ucmp<=0,9:ucmp>0,15:True}[rd]
            if yes:nxt=pc+jump
        elif op==50:reg[14]=pc+4;nxt=pc+jump
        elif op==56:
            if reg[14]==MASK:return signed(reg[0])
            nxt=reg[14]
        elif op==57:
            if syscall_handler is not None:
                reg[0]=syscall_handler(tuple(reg[:4]),mem)&MASK
            else:
                assert reg[0]==0,('unsupported diagnostic syscall',reg[0])
                return signed(reg[1])
        else:raise AssertionError(('unsupported diagnostic opcode',op,pc))
        pc=nxt
    raise AssertionError('diagnostic step budget exhausted')


class NativeLogic(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp=tempfile.TemporaryDirectory(prefix='anka-tc122-');cls.addClassCleanup(cls.temp.cleanup)
        raw=(COMPILER/'ankacc2_stage3.c').read_text().replace('int main()','int tc_main()').replace('syscall(','tc_syscall(')
        # Avoid a variable named word colliding with the native typedef.
        raw=re.sub(r'/\*.*?\*/',' ',raw,flags=re.S)
        raw=re.sub(r'\bword\b','encoded_word',raw)
        prototypes='\n'.join(m[0].rsplit('{',1)[0]+';' for m in re.finditer(r'int \w+\([^;{}]*\)\s*\{',raw))
        bodies=native_memory(native_shifts(raw))
        # Anka integers are 64 bits, including constants used in instruction assembly.
        bodies=re.sub(r'\b(\d+)\b',r'\1LL',bodies).replace(';',';\n')
        abi=(COMPILER/'ankacc2_abi2.c').read_text()
        # Adapt the dependency closure of the actual ABI-2 lowering helpers.
        # This tracks new canonical type helpers without duplicating their semantics.
        available=set(re.findall(r'int (\w+)\([^;{}]*\)\s*\{',abi))
        selected=set();pending=['qbinary','qboolpatch','qbooltruth','qcfpatch','qpatch','qipatch','q36']
        while pending:
            name=pending.pop()
            if name in selected or name in ('qptr','qdir','q3'):continue
            selected.add(name)
            pending.extend(n for n in re.findall(r'\b(q\w+)\s*\(',function(abi,name))
                           if n in available and n not in selected)
        abodies='\n'.join(function(abi,n) for n in sorted(selected))
        abodies=abodies.replace('void *raw=*(cx+26);','void *raw=(char*)memory+73728;')
        aprotos='\n'.join(m[0].rsplit('{',1)[0]+';' for m in re.finditer(r'int \w+\([^;{}]*\)\s*\{',abodies))
        abodies=re.sub(r'\bint\b','word',native_shifts(aprotos+'\n'+abodies))
        abodies=re.sub(r'\b(\d+)\b',r'\1LL',abodies)
        for n in selected|{'q3'}:abodies=re.sub(r'\b'+n+r'\b','abi_'+n,abodies)
        pre=r'''
#include <stdint.h>
#include <string.h>
#include <assert.h>
typedef int64_t word;
static word memory[TC_NATIVE_WORDS];static word sealed;
word tc_shr(word a,word b){return (word)((uint64_t)a >> (b&63));}
word tc_shl(word a,word b){return (word)((uint64_t)a << (b&63));}
typedef struct __attribute__((packed)) { word value; } Cell;
static Cell *cell(word a){assert(a>=0 && a<=sizeof(memory)-8);return (Cell*)((char*)memory+a);}
#define M(a) (cell(a)->value)
word ankastore32(word a,word v){assert(a>=0 && a%4==0 && a<=sizeof(memory)-4);uint32_t n=(uint32_t)v;memcpy((char*)memory+a,&n,4);return 0;}
word ankaload32(word a){assert(a>=0 && a%4==0 && a<=sizeof(memory)-4);uint32_t n;memcpy(&n,(char*)memory+a,4);return n;}
word tc_syscall(word a,word b,word c,word d){(void)b;(void)c;(void)d;assert(a==5);sealed=1;return 0;}
void tc_put(word a,word v){M(a)=v;}
word tc_get(word a){return M(a);}
void tc_copy(char *out,word n){assert(n>=0 && n<=sizeof(memory)-73728);memcpy(out,(char*)memory+73728,n);}
void tc_reset(void){memset(memory,0,sizeof(memory));sealed=0;M(73216)=1048576;M(68472)=262144;M(68456)=262144;}
word *qptr(word **cx,word at){(void)cx;assert(at>=0 && at<=sizeof(memory)-8 && at%8==0);return &memory[at/8];}
word qdir(word **cx,word at){(void)cx;assert(at==32);return 73728;}
word abi_q3(word **cx,word e){(void)cx;if(!M(49176))M(49176)=e;return 0;}
#ifdef __clang__
#pragma clang diagnostic push
#if __has_warning("-Wbitwise-instead-of-logical")
#pragma clang diagnostic ignored "-Wbitwise-instead-of-logical"
#endif
#endif
'''
        post=r'''
#ifdef __clang__
#pragma clang diagnostic pop
#endif
word tc_compile(const char *s,word n){word at=M(68488)?M(68488):28672;word cap=M(68496)?M(68496):20472;assert(n>=0 && n<=cap && at>=0 && at+8+n<=sizeof(memory));M(at)=n;memcpy((char*)memory+at+8,s,n);return tc_main();}
word tc_sealed(void){return sealed;}
'''
        policy=compiler_policy()
        maximum_output=max(policy[k] for k in ('bootstrap_output_bytes','producer_output_bytes','application_output_bytes','large_application_output_bytes'))
        maximum_source=max(policy[k] for k in ('bootstrap_source_bytes','producer_source_bytes','application_source_bytes','service_source_bytes'))
        cls.backing_bytes=max(16*BASE,(73728+maximum_output+policy['bootstrap_table_bytes']+maximum_source+8191)&~4095)
        pre=pre.replace('TC_NATIVE_WORDS',str(cls.backing_bytes//8))
        # Existing full compiler contains unused locals, unlike the small strict harnesses.
        # Keep the guest functions intact and compile this diagnostic with the host C compiler.
        code=pre+re.sub(r'\bint\b','word',prototypes)+'\n'+bodies+'\n'+abodies+post
        p=Path(cls.temp.name);(p/'checks.c').write_text(code)
        cp=subprocess.run(shlex.split(os.environ.get('CC','cc'))+['-std=c99','-O0','-fwrapv','-shared','-fPIC',str(p/'checks.c'),'-o',str(p/'checks.so')],capture_output=True,text=True)
        if cp.returncode:raise AssertionError(cp.stderr[-6000:])
        cls.lib=ctypes.CDLL(str(p/'checks.so'));w=ctypes.c_int64
        for n,args in [('tc_reset',[]),('tc_put',[w,w]),('tc_get',[w]),('tc_copy',[ctypes.c_void_p,w]),('tc_compile',[ctypes.c_char_p,w]),('tc_sealed',[]),('qbooltruth',[w]),('qboolpatch',[w,w,w]),('qcfpatch',[w,w]),('abi_qbooltruth',[ctypes.c_void_p,w]),('abi_qboolpatch',[ctypes.c_void_p,w,w]),('abi_qcfpatch',[ctypes.c_void_p,w,w]),('abi_qbinary',[ctypes.c_void_p,w,w])]:
            f=getattr(cls.lib,n);f.argtypes=args;f.restype=w if n not in ('tc_reset','tc_put','tc_copy') else None

    def reset(self):
        self.lib.tc_reset()
        policy=compiler_policy()
        for i,key in enumerate(("call_arguments","call_packet_bytes","call_signature_bytes","call_validation_steps")):
            self.lib.tc_put(69800+8*i,int(policy[key]))
        for i,key in enumerate(("control_depth","expression_depth","case_labels","control_fixups","control_work")):
            self.lib.tc_put(69600+8*i,getattr(self,"control_limits",None)[i] if getattr(self,"control_limits",None) is not None else int(policy[key]))
        for i,v in enumerate(header()):self.lib.tc_put(BASE+8*i,v)

    def compile(self,s,capacity=262144,protected=False,structures=None,counts=(256,2048,1024),source_limit=None):
        self.reset();s=s.encode() if isinstance(s,str) else s;self.lib.tc_put(68472,capacity)
        # Output is based at 73728. A 1-MiB output arena crosses the original
        # BT121 table base; backwards frame/literal records use its far end.
        # Keep these independent regions disjoint just as the real loader does.
        structures=structures or (1048576,131056,65536,2048,64)
        policy=compiler_policy()
        words=header(policy['bootstrap_functions'],policy['bootstrap_fixups'],structures=structures,counts=counts)
        tables_at=max(BASE,(73728+capacity+4095)&~4095)
        for i in (5,6,7):words[i]+=tables_at-BASE
        self.lib.tc_put(73216,tables_at)
        for i,v in enumerate(words):self.lib.tc_put(tables_at+8*i,v)
        self.lib.tc_put(68480,2 if protected else 0)
        selected=int(policy["application_source_bytes"]) if source_limit is None else source_limit
        source_at=max(8*BASE,(tables_at+max(words[2],int(policy["bootstrap_table_bytes"]))+4095)&~4095)
        if selected<=0 or len(s)>selected or source_at+8+selected>self.backing_bytes:
            raise ValueError("native source policy or backing capacity refused before copy")
        self.lib.tc_put(68488,source_at);self.lib.tc_put(68496,selected)
        self.lib.tc_compile(s,len(s));error=self.lib.tc_get(49176)
        if error:
            self.assertEqual(self.lib.tc_sealed(),0);return error,b''
        self.assertEqual(self.lib.tc_sealed(),1)
        n=self.lib.tc_get(49224);buf=ctypes.create_string_buffer(n);self.lib.tc_copy(buf,n)
        image=buf.raw;off,size=struct.unpack_from('<QQ',image,32)
        return 0,image[off:off+size]

    def producer_frames(self):
        """Native Stage-3 emits the actual ABI-2 source and its frame manifest.

        Keep source, output and BT121 tables in distinct bounded regions.
        This diagnoses static frame pressure; real VM acceptance is separate.
        """
        self.reset()
        policy=compiler_policy()
        shapes=selected_policy('ANKA_STRUCTURES_CONFIG','structures.conf')
        words=header(policy['bootstrap_functions'],policy['bootstrap_fixups'],
            structures=tuple(shapes[k] for k in ('object_bytes','frame_bytes','array_elements','shape_records','nesting')),
            counts=tuple(policy[k] for k in ('bootstrap_aliases','bootstrap_locals','bootstrap_enums')))
        table=(73728+policy['producer_output_bytes']+4095)&~4095
        source_at=(table+max(words[2],policy['bootstrap_table_bytes'])+4095)&~4095
        if source_at+policy['producer_source_bytes']>self.backing_bytes:raise ValueError('native producer backing selection')
        for i in (5,6,7):words[i]+=table-BASE
        self.lib.tc_put(73216,table)
        for i,v in enumerate(words):self.lib.tc_put(table+8*i,v)
        for at,v in [(68480,3),(68472,policy['producer_output_bytes']),(68488,source_at),(68496,policy['producer_source_bytes']-8)]:
            self.lib.tc_put(at,v)
        source=(COMPILER/'ankacc2_abi2.c').read_bytes()
        self.lib.tc_compile(source,len(source))
        self.assertEqual(self.lib.tc_get(49176),0)
        self.assertEqual(self.lib.tc_sealed(),1)
        n=self.lib.tc_get(49224)
        data=ctypes.create_string_buffer(n);self.lib.tc_copy(data,n)
        data=data.raw
        offset,length=struct.unpack_from('<QQ',data,56)
        magic,version,code_size,count=struct.unpack_from('<QQQQ',data,offset)
        self.assertEqual((magic,version),(1345400887,7))
        cursor=offset+32;by_entry={}
        for _ in range(count):
            entry,end,size,locals_count=struct.unpack_from('<QQQQ',data,cursor)
            by_entry[entry]=locals_count;cursor+=32+locals_count*32
        self.assertLess(cursor+24,offset+length)
        self.assertEqual(data[cursor:cursor+24],bytes(24))
        self.assertEqual(struct.unpack_from("<QQ",data,cursor+24),(144,1))
        table=self.lib.tc_get(73224);names={}
        for i in range(self.lib.tc_get(49240)):
            base=table+i*80
            start,length,entry,defined=[self.lib.tc_get(base+j*8) for j in range(4)]
            if defined==1:names[source[start:start+length].decode()]=by_entry[entry-112]
        # The frame manifest includes generated temporaries. The named-local
        # directory is a separate parser resource.
        self.assertEqual(len(names), count)
        self.assertLessEqual(len(names), policy['bootstrap_functions'])
        self.assertLessEqual(max(names.values()), shapes['compiler_live_locals'])
        return names

    def test_recursive_parser_frame_stays_small(self):
        frames=self.producer_frames()
        # The first laptop failure used 419 locals in every active q47 frame.
        # Eager lowering has no recursive parse call and need not stay live.
        self.assertLessEqual(frames['q47'],compiler_policy()['bootstrap_locals'])
        self.assertLessEqual(frames['qfile'],128)

    def test_eager_binary_helper_keeps_scalar_ops_and_type_rejections(self):
        for op,want in [(11,21),(21,10),(22,4),(31,56),(32,0),(12,3),(33,7),
                        (27,0),(28,0),(29,0),(30,1)]:
            self.reset()
            self.assertEqual(self.lib.abi_qbinary(None,1|(op<<32),1),1)
            self.assertEqual(self.lib.tc_get(49176),0)
            n=self.lib.tc_get(49224);out=ctypes.create_string_buffer(n);self.lib.tc_copy(out,n)
            prefix=struct.pack('<II',(22<<26)|(6<<22)|7,(22<<26)|(4<<22)|3)
            suffix=struct.pack('<II',(10<<26)|(4<<18),56<<26)
            self.assertEqual(execute(prefix+out.raw+suffix),want,op)
        for typ in (0,3,100):
            self.reset()
            self.assertEqual(self.lib.abi_qbinary(None,typ|(21<<32),1),0)
            self.assertEqual(self.lib.tc_get(49176),9)
        # Packed null-literal flags survive the helper boundary. Nonliteral
        # integer zero is not silently accepted as a typed null operand.
        for lhs,rhs,lz,rz,valid in [(65537,1,0,1,True),(1,65537,1,0,True),
                                  (65537,1,0,0,False),(1,65537,0,0,False)]:
            self.reset();self.lib.tc_put(49368,rz)
            result=self.lib.abi_qbinary(None,lhs|(29<<32)|(lz<<40),rhs|(rz<<32))
            self.assertEqual(result,1 if valid else 0)
            self.assertEqual(self.lib.tc_get(49176),0 if valid else 9)

    def test_standalone_rust_probes_exit_instead_of_returning_from_entry(self):
        producer=(ROOT/'src/anka64/os/compiler_retry/producer_tests.rs').read_text()
        rebuild=(ROOT/'src/anka64/userspace_rebuild/short_circuit_tests.rs').read_text()
        sources=[(re.search(r'let logical = br#"(.*?)"#;',producer,re.S)[1],(False,True)),
                 (re.search(r'let source=br#"(.*?)"#;',rebuild,re.S)[1],(False,True)),
                 (ast.literal_eval('b"'+re.search(r'let mut nulls=.*?b"(.*?)"',rebuild,re.S)[1]+'"').decode(),(True,))]
        # The null-truth fixture is launched only as a protected application.
        # Replay its actual profile; the other probes still cover both routes.
        for source,profiles in sources:
            main=function(source,'main')
            returns=re.findall(r'\breturn\s+([^;]+);',main)
            self.assertTrue(returns)
            self.assertTrue(all(r.startswith('syscall(0,') for r in returns))
            self.assertIn('return syscall(0,42,0,0);',main)
            if 'int bump(int *p){' in source:
                self.assertIn('return *p;',function(source,'bump'))
            for protected in profiles:
                error,code=self.compile(source,protected=protected)
                self.assertEqual(error,0,(protected,source))
                self.assertIn(57,[word[0]>>26 for word in struct.iter_unpack('<I',code)])

    def test_truth_tables_precedence_and_normalization(self):
        for expr,want in [('0&&9',0),('7&&9',1),('0||9',1),('7||0',1),
                          ('1||0&&0',1),('(1||0)&&0',0),('2|0&&4',1),('1&&2|4',1),
                          ('0||1&0',0),('0||2==2',1),('1+2&&4*5',1),
                          ('0||0||7',1),('7&&3&&9',1),('18446744073709551615U&&1',1)]:
            with self.subTest(expr=expr):
                err,code=self.compile('int main(){return '+expr+';}');self.assertEqual(err,0);self.assertEqual(execute(code),want)

    def test_short_circuit_skips_fault_but_selected_and_bitwise_do_not(self):
        for expr in ('0&&*p','1||*p','1||(0&&*p)','0&&(1||*p)'):
            err,code=self.compile('int main(){int *p;return '+expr+';}');self.assertEqual(err,0);self.assertIn(execute(code),(0,1))
        for expr in ('1&&*p','0||*p','0&*p','1|*p'):
            err,code=self.compile('int main(){int *p;return '+expr+';}');self.assertEqual(err,0)
            with self.assertRaises(MemoryError):execute(code)

    def test_left_to_right_effects_and_calls_execute_once(self):
        prefix='int bump(int *p);int main(){int x=0;int a='
        suffix=';return x*10+a;}int bump(int *p){*p=*p+1;return *p;}'
        for expr,want in [('0&&bump(&x)',0),('1||bump(&x)',1),('1&&bump(&x)',11),
                          ('0||bump(&x)',11),('bump(&x)&&bump(&x)',21),('bump(&x)||bump(&x)',11),
                          ('bump(&x)&&(x==1)',11),('bump(&x)||(x==0)',11),
                          ('0|bump(&x)',11),('0&bump(&x)',10)]:
            err,code=self.compile(prefix+expr+suffix);self.assertEqual(err,0,expr);self.assertEqual(execute(code),want,expr)

    def test_skipped_rhs_still_requires_syntax_and_types(self):
        for s in ['int main(){return 0&&;}','int main(){return 1||missing();}',
                  'void nothing();int main(){return 0&&nothing();}void nothing(){return;}',
                  'void nothing();int main(){return nothing()||1;}void nothing(){return;}']:
            self.assertNotEqual(self.compile(s)[0],0,s)

    def test_comments_cannot_join_logical_tokens(self):
        self.assertEqual(self.compile('int main(){return 1/**/&&/**/2;}')[0],0)
        self.assertNotEqual(self.compile('int main(){return 1&/**/&2;}')[0],0)
        self.assertNotEqual(self.compile('int main(){return 1| |2;}')[0],0)

    def test_output_exhaustion_never_seals(self):
        self.assertNotEqual(self.compile('int main(){return 1&&2||3;}',capacity=152)[0],0)

    def test_both_boolean_emitters_match_and_pointer_truth_uses_both_lanes(self):
        for protected in (False,True):
            for typ in (1,2,65537):
                self.reset();self.lib.tc_put(68480,2 if protected else 0)
                self.assertEqual(self.lib.qbooltruth(typ),1)
                n=self.lib.tc_get(49224);b=ctypes.create_string_buffer(n);self.lib.tc_copy(b,n);first=b.raw
                if protected or typ<65536:
                    self.reset();self.assertEqual(self.lib.abi_qbooltruth(None,65537 if typ==65537 else typ),1)
                    n=self.lib.tc_get(49224);b=ctypes.create_string_buffer(n);self.lib.tc_copy(b,n);self.assertEqual(b.raw,first)
                if typ==65537 and protected:
                    word=struct.unpack_from('<I',first)[0]
                    self.assertEqual((word>>26,(word>>18)&15,(word>>14)&15),(4,4,5))
        for typ in (0,3,100):
            for abi in (False,True):
                self.reset();got=self.lib.abi_qbooltruth(None,typ) if abi else self.lib.qbooltruth(typ)
                self.assertEqual(got,0);self.assertEqual(self.lib.tc_get(49176),9);self.assertEqual(self.lib.tc_get(49224),0)

    def test_control_patch_matches_b_format_and_refuses_out_of_range(self):
        # Independent ISA contract: opcode[31:26], condition[25:22],
        # signed displacement[21:0], in words relative to the branch PC.
        # In particular -2 words is 0x3ffffe, never the 20-bit 0x0ffffe.
        cases = [(120,112,128,True), (112,120,128,True),
                 (112,112+8388604,112+8388604,True),
                 (112+8388608,112,120+8388608,True),
                 (112,112+8388608,112+8388608,False),
                 (120+8388608,112,128+8388608,False),
                 (112,114,128,False), (113,120,128,False),
                 (128,112,128,False), (112,136,128,False)]
        for abi in (False,True):
            for cond in (0,1,2,3,4,5,15):
                for at,target,end,valid in cases:
                    with self.subTest(abi=abi,cond=cond,at=at,target=target):
                        self.reset()
                        arena=(end+4095)&~4095
                        self.lib.tc_put(68456,arena);self.lib.tc_put(68472,arena)
                        self.lib.tc_put(49224,end)
                        before=(63<<58)|(48<<26)|(cond<<22)
                        self.lib.tc_put(73728+at,signed(before))
                        got=self.lib.abi_qcfpatch(None,at,target) if abi else self.lib.qcfpatch(at,target)
                        after=self.lib.tc_get(73728+at)&MASK
                        self.assertEqual(got,int(valid))
                        if not valid:
                            self.assertEqual(after,before)
                            self.assertEqual(self.lib.tc_get(49176),35)
                        else:
                            self.assertEqual(after>>32,63<<26)
                            self.assertEqual((after>>26)&63,48)
                            self.assertEqual((after>>22)&15,cond)
                            self.assertEqual(at+signed(after,22)*4,target)
                            if at==120 and target==112:
                                self.assertEqual(after&0x3fffff,0x3ffffe)

    def test_patch_checks_unemitted_misaligned_and_overflow_slots(self):
        for abi in (False,True):
            for c,cond,target,end,valid in [(112,0,144,144,True),(112,1,144,144,True),
                (144,0,152,144,False),(113,0,144,144,False),(112,0,104,144,False),
                (112,0,152,144,False),(112,15,144,144,False),
                (0,0,2097144,2097144,True),(0,0,2097152,2097152,True),
                (0,0,8388600,8388600,True),(0,0,8388608,8388608,False)]:
                self.reset();self.lib.tc_put(49224,end);self.lib.tc_put(73728+(c&~7),777)
                # This boundary fixture declares the arena holding its claimed
                # emitted extent; a large branch cannot fit a 256-KiB arena.
                arena=max(262144,(end+4095)&~4095)
                self.lib.tc_put(68456,arena);self.lib.tc_put(68472,arena)
                got=self.lib.abi_qboolpatch(None,c|(cond<<32),target) if abi else self.lib.qboolpatch(c,cond,target)
                self.assertEqual(got,int(valid))
                if not valid:self.assertEqual(self.lib.tc_get(73728+(c&~7)),777)
                else:self.assertEqual(self.lib.tc_get(73728+c)&0xffffffff,(48<<26)|(cond<<22)|((target-c)//4))

if __name__=='__main__':unittest.main(verbosity=2)
