#!/usr/bin/env python3
"""TC146 actual PP136, both C emitters, linker, and emitted arithmetic diagnostics.

The small execution check stops at the protected pwrite. It models the arithmetic
instructions, not pointer authentication, frame lifetime, or the Rust machine.
"""
from __future__ import annotations
import ctypes
import itertools
import random
import struct
import unittest
from pathlib import Path
from anka_preprocessing_native import Engine
from anka_regex_audit import Compilers, limits
import test_anka110_main_entry as entry
from test_anka110_main_entry import word
from test_anka110_short_circuit import MASK, signed, BRANCH_BITS

ROOT=Path(__file__).resolve().parents[1]
HEADER=(ROOT/'userspace/include/stdckdint.h').read_bytes()
LIMITS=(ROOT/'userspace/include/limits.h').read_bytes()
TYPES=(('signed char',8,True),('unsigned char',8,False),
       ('short',16,True),('unsigned short',16,False),
       ('int',64,True),('unsigned int',64,False),
       ('long',64,True),('unsigned long',64,False),
       ('long long',64,True),('unsigned long long',64,False))
OPS={'add':(1,lambda a,b:a+b),'sub':(2,lambda a,b:a-b),'mul':(11,lambda a,b:a*b)}

def bounds(kind):
    _,n,s=kind
    return (-(1<<(n-1)),(1<<(n-1))-1) if s else (0,(1<<n)-1)

def arithmetic_region(aom,op):
    at,n=word(aom,32),word(aom,40)
    code=struct.unpack_from('<'+'I'*(n//4),aom,at)
    marker=(op<<26)|(2<<22)|(6<<18)|(4<<14)
    starts=[i for i,w in enumerate(code) if w==marker]
    assert len(starts)==1, starts
    start=starts[0]
    ends=[i for i in range(start,len(code)) if code[i]>>26==43 and
          (code[i]>>22)&15==2 and (code[i]>>18)&15==6]
    assert len(ends)==1, ends
    return code[start:ends[0]+1]

def execute_region(code,a,b):
    r=[0]*16;r[6]=a&MASK;r[4]=b&MASK
    pc=0;ucmp=0
    # Strictly local, finite straight-line/forward-branch region. Only the two
    # final protected pointer reload instructions may follow arithmetic.
    for _ in range(len(code)):
        assert 0<=pc<len(code)
        w=code[pc];op=w>>26;dest=(w>>22)&15;rs=(w>>18)&15;rt=(w>>14)&15
        x,y=r[rs],r[rt];imm=signed(w,18);nxt=pc+1
        if op==22:r[dest]=imm&MASK
        elif op==10:r[dest]=x
        elif op==17:r[dest]=(x-imm)&MASK
        elif op==20:r[dest]=(x^imm)&MASK
        elif op==1:r[dest]=(x+y)&MASK
        elif op==2:r[dest]=(x-y)&MASK
        elif op==3:r[dest]=x&y
        elif op==5:r[dest]=x^y
        elif op==6:r[dest]=(x<<(y&63))&MASK
        elif op==7:r[dest]=x>>(y&63)
        elif op==11:r[dest]=(x*y)&MASK
        elif op==14:
            assert y!=0,'unsigned division by zero'
            r[dest]=x//y
        elif op in (9,21):
            y=y if op==9 else imm&MASK
            ucmp=(x>y)-(x<y)
        elif op==48:
            take={0:ucmp==0,6:ucmp<0,9:ucmp>0,15:True}[dest]
            if take:
                nxt=pc+signed(w,BRANCH_BITS)
                assert pc<nxt<len(code)
        elif op==45:
            assert pc==len(code)-3 and dest==8
        elif op==40:
            assert pc==len(code)-2 and dest==6 and rs==8
        elif op==43:
            assert pc==len(code)-1 and dest==2 and rs==6
            width={0:8,1:16,3:64}[w&3]
            assert r[4] in (0,1)
            return r[2]&((1<<width)-1),r[4],width
        else:raise AssertionError(('unexpected arithmetic-region opcode',op,pc))
        pc=nxt
    raise AssertionError('checked arithmetic did not reach its one writeback')

class CheckedCompiler(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cc=Compilers(limits());cls.addClassCleanup(cls.cc.close)
        cls.pp=Engine();cls.addClassCleanup(cls.pp.close)
        entry.EntryChecks.setUpClass();cls.addClassCleanup(entry.EntryChecks.doClassCleanups)
        cls.linker=entry.EntryChecks('test_tc135_frame_walk_preserves_hostile_call_and_overlap_rejection')
    def prep(self,source,with_limits=False):
        if isinstance(source,str):source=source.encode()
        if not source.endswith(b"\n"):source+=b"\n"
        members=[('stdckdint.h',HEADER)]
        edges=[('/main.c',60,'stdckdint.h','stdckdint.h')]
        if with_limits:
            members.append(('limits.h',LIMITS));edges.append(('/main.c',60,'limits.h','limits.h'))
        result=self.pp.run(source,members,bindings=edges)
        self.assertEqual(result.status,0,(result.status,result.offset))
        return result.output
    def images(self,source,*,reject=False,link=False,with_limits=False):
        data=self.prep(source,with_limits)
        rows=self.cc.compile(data)
        if reject:
            for route,row in rows.items():
                self.assertNotEqual(row['status'],0,(route,source,row))
                self.assertFalse(row['emitted'],(route,source,row))
            return ()
        self.assertEqual([r['status'] for r in rows.values()],[0,0],(source,rows))
        n=rows['stage3']['artifact_bytes'];buf=ctypes.create_string_buffer(n)
        self.cc.stage.lib.tc_copy(buf,n)
        status,image=self.cc.abi.compile(data,self.cc.selected['compiler_output_bytes'])
        self.assertEqual(status,0)
        self.assertEqual(buf.raw,image,source)
        if link:self.assertEqual(self.linker.link([image],3)[0],0,source)
        return buf.raw,image
    def test_emitted_arithmetic_against_exact_oracle(self):
        # All ten standard kinds independently in each operand and destination;
        # each combination uses range edges and a reproducible randomized sample.
        rng=random.Random(146);checks=0
        values={}
        for t in TYPES:
            lo,hi=bounds(t)
            values[t]=sorted({v for v in (lo,lo+1,hi-1,hi,-2,-1,0,1,2,127,128,255,256,32767,32768,65535,1<<32) if lo<=v<=hi})
        for name,(op,math) in OPS.items():
            for d,a,b in itertools.product(TYPES,repeat=3):
                source=f'#include <stdckdint.h>\n_Bool probe({d[0]} *r,{a[0]} a,{b[0]} b){{return ckd_{name}(r,a,b);}} int main(){{return 0;}}'
                stage,abi=self.images(source)
                code=arithmetic_region(stage,op)
                self.assertEqual(code,arithmetic_region(abi,op))
                lo,hi=bounds(d);al,ah=bounds(a);bl,bh=bounds(b)
                pairs=list(itertools.product(values[a],values[b]))
                pairs.extend((rng.randint(al,ah),rng.randint(bl,bh)) for _ in range(4))
                for x,y in pairs:
                    z=math(x,y)
                    want=(z&((1<<d[1])-1),int(not lo<=z<=hi),d[1])
                    self.assertEqual(execute_region(code,x,y),want,(name,d,a,b,x,y))
                    checks+=1
        print(f'TC146: 3000 identical emitted type/operator combinations; {checks} exact arithmetic cases',flush=True)
    def test_header_guest_probe_and_link(self):
        source=(ROOT/'userspace/bin/checked_integer_probe.c').read_bytes()
        self.images(source,link=True,with_limits=True)
    def test_invalid_types_arity_and_conflicting_effects(self):
        for body in ('char r;return ckd_add(&r,1,2);','_Bool r;return ckd_sub(&r,1,2);',
                     'enum E{A};enum E r;return ckd_mul(&r,1,2);',
                     'const int r=0;return ckd_add(&r,1,2);',
                     'int r;char a=1;return ckd_add(&r,a,2);',
                     'int r;_Bool a=1;return ckd_sub(&r,1,a);',
                     'int r;enum E{A};enum E a=A;return ckd_mul(&r,a,2);',
                     'int r;int *p=&r;return ckd_add(&r,p,2);',
                     'int r;void *p=&r;return ckd_add(p,1,2);',
                     'int r;return ckd_sub(r,1,2);',
                     'int *r;return ckd_add(&r,1,2);',
                     'struct X{int x;};struct X r;return ckd_add(&r,1,2);',
                     'int r;struct X{int x;};struct X a={1};return ckd_mul(&r,a,2);',
                     'int r;int a=1;return ckd_add(&r,a++,a++);',
                     'int r;return __anka_ckd_add(&r,1);',
                     'int r;return __anka_ckd_mul(&r,1,2,3);'):
            with self.subTest(body=body):
                self.images('#include <stdckdint.h>\nint main(){'+body+'}',reject=True)
    def test_null_destination_is_typed_but_not_authorized(self):
        # Actual pointer failure is exclusively the guest test's responsibility.
        for body in ('int main(){int *r=0;return ckd_mul(r,0,0);}',
                     'int main(){int a[2];return ckd_sub(&a[2],0,1);}',
                     'int retire(int *p){free(p);return 1;}int main(){int *p=malloc(8);return ckd_add(p,retire(p),1);}'):
            self.images('#include <stdckdint.h>\n'+body,link=True)
    def test_selected_fixup_ceiling_refuses(self):
        old=self.cc.controls[3]
        if old<=1:self.skipTest('selected control policy already at minimum')
        self.cc.controls[3]=1;self.cc.abi.lib.set_controls(*self.cc.controls)
        try:
            data=self.prep('#include <stdckdint.h>\nint main(){int r;return ckd_mul(&r,1,2);}')
            rows=self.cc.compile(data)
            for route,row in rows.items():
                self.assertEqual(row['status'],34,(route,row))
                self.assertFalse(row['emitted'])
        finally:
            self.cc.controls[3]=old;self.cc.abi.lib.set_controls(*self.cc.controls)

    def test_selected_output_ceiling_refuses_then_restores(self):
        old=self.cc.selected['compiler_output_bytes']
        if old<=4096:self.skipTest('selected diagnostic output already one page')
        source='#include <stdckdint.h>\nint main(){int r;'+('ckd_mul(&r,6,7);'*16)+'return r;}'
        data=self.prep(source)
        self.cc.selected['compiler_output_bytes']=4096
        try:
            rows=self.cc.compile(data)
            for route,row in rows.items():
                self.assertNotEqual(row['status'],0,(route,row))
                self.assertFalse(row['emitted'])
                self.assertEqual(row['artifact_bytes'],0)
        finally:self.cc.selected['compiler_output_bytes']=old
        self.images(source,link=True)

if __name__=='__main__':unittest.main(verbosity=2)
