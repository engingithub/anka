#!/usr/bin/env python3
"""BT121 native checks of actual guest initializer/table functions; no Rust build."""
import ctypes
import os
from pathlib import Path
import re
import shlex
import subprocess
import tempfile
import unittest
from test_anka110_compiler_comments import function

ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/'userspace/system/compiler/ankacc2_stage3.c'
MAGIC=0x31325442
BASE=0x100000


def check_seed_literals(source):
    """The shared initializer has no quoted literals; CC_A accepts decimal MOVI-sized tokens."""
    for token in re.findall(r'\w+|\S',source):
        if token[0].isdigit() and (not token.isdecimal() or int(token)>131071):
            raise ValueError('unsupported CC_A numeric token: '+token)


class SeedSourceChecks(unittest.TestCase):
    def test_shared_initializer_fits_seed_numeric_tokens(self):
        check_seed_literals(function(SOURCE.read_text(),'btinit'))

    def test_seed_literal_guard_rejects_original_failure_and_other_wide_constants(self):
        check_seed_literals('int n=(256<<16)-128; int m=(12594<<16)|21570; int hi=131071;')
        for token in ('131072','16777088','825381954','1048576','16777216','0x100000'):
            with self.subTest(token=token),self.assertRaises(ValueError):
                check_seed_literals('int n='+token+';')


def native_memory(source):
    """Adapt Anka raw-word dereference syntax to an aligned bounded host array."""
    tokens=re.findall(r'\d+|[A-Za-z_]\w*|==|!=|<=|>=|<<|>>|[^\s]',source)
    def sequence(ts):
        out=[];i=0
        while i<len(ts):
            t=ts[i]
            if t=='*' and (i==0 or ts[i-1] in ('(','=','return',',',';','{','}','==','!=','<=','<','>=','>','+','-','|','&')):
                i+=1
                if ts[i]=='(':
                    start=i+1;depth=1;i+=1
                    while depth:
                        depth+=(ts[i]=='(')-(ts[i]==')');i+=1
                    expr=sequence(ts[start:i-1])
                else:expr=ts[i];i+=1
                out.append('M('+expr+')')
            else:out.append('word' if t=='int' else t);i+=1
        return ' '.join(out).replace('& &','&&').replace('| |','||')
    return sequence(tokens)


def header(functions=128,fixups=1024,structures=None,counts=(256,2048,1024)):
    cap=(128+functions*144+fixups*32+4095)&~4095
    if structures is not None:
        cap=(128+functions*144+fixups*32+counts[0]*48+counts[1]*40+counts[2]*40+4095)&~4095
    return [MAGIC,2 if structures is not None else 1,cap,functions,fixups,BASE+128,
            BASE+128+functions*80,BASE+128+functions*80+fixups*32]+(list(structures)+list(counts) if structures is not None else [0]*8)


class NativeTables(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp=tempfile.TemporaryDirectory(prefix='anka-bt121-')
        cls.addClassCleanup(cls.temp.cleanup)
        source=SOURCE.read_text()
        bodies='\n'.join(native_memory(function(source,n)) for n in ('btinit','qtnode','qtbare','q38','q39','q40','q41'))
        bodies=re.sub(r'\b(\d+)\b',r'\1LL',bodies)
        code=r'''
#include <stdint.h>
#include <string.h>
#include <assert.h>
typedef int64_t word;
static word memory[262144];
static word *cell(word address){assert(address>=0 && address<2097152 && address%8==0);return &memory[address/8];}
#define M(a) (*cell(a))
word q3(word e){if(!M(49176))M(49176)=e;return 0;}
word q15(word g,word m,word a,word n){return g==a && m==n;}
void reset(void){memset(memory,0,sizeof(memory));M(73216)=1048576;M(49344)=1;}
void put(word a,word v){M(a)=v;}
word get(word a){return M(a);}
/* The guest C subset uses eager bitwise operations on 0/1 predicates.
 * Keep that code unchanged; suppress only Clang's logical-operator advice
 * around the extracted bodies. All other warnings remain errors. */
#ifdef __clang__
#pragma clang diagnostic push
#if __has_warning("-Wbitwise-instead-of-logical")
#pragma clang diagnostic ignored "-Wbitwise-instead-of-logical"
#endif
#endif
'''+bodies+r'''
#ifdef __clang__
#pragma clang diagnostic pop
#endif
'''
        p=Path(cls.temp.name);(p/'checks.c').write_text(code)
        subprocess.run(shlex.split(os.environ.get('CC','cc'))+['-std=c99','-O2','-Wall','-Wextra','-Werror','-shared','-fPIC',str(p/'checks.c'),'-o',str(p/'checks.so')],check=True)
        cls.lib=ctypes.CDLL(str(p/'checks.so'))
        word=ctypes.c_int64
        for n,args in [('reset',[]),('put',[word,word]),('get',[word]),('btinit',[]),('q40',[word]*4),('q41',[word]*2)]:
            f=getattr(cls.lib,n);f.argtypes=args;f.restype=None if n in ('reset','put') else word

    def load(self,words=None):
        self.lib.reset()
        for i,v in enumerate(words or header()):self.lib.put(BASE+8*i,v)

    def test_selected_boundaries_and_frame_geometry(self):
        for count in (1,63,64,65,127,128,129,4096):
            w=header(count);self.load(w)
            self.assertEqual(self.lib.btinit(),1)
            self.assertEqual([self.lib.get(a) for a in (73224,73232,73240,73248,73256)],
                             [w[5],count,w[6],1024,w[7]])
            self.assertLessEqual(w[7]+64*count,BASE+w[2])

    def test_old_or_missing_descriptor_never_selects_64_slots(self):
        self.load();self.lib.put(73216,0)
        self.assertEqual(self.lib.btinit(),0);self.assertEqual(self.lib.get(49176),29)
        w=header();w[1]=0;self.load(w)
        self.assertEqual(self.lib.btinit(),0);self.assertEqual(self.lib.get(49176),29)

    def test_malformed_header_has_no_partial_directory_install(self):
        for i,v in [(0,0),(1,2),(2,0),(2,4096),(2,1048577),(2,-1),
                    (3,0),(3,4097),(3,-1),(4,0),(4,4097),(4,-1),
                    (5,BASE),(6,BASE+128),(7,BASE+128),*[(i,1) for i in range(8,16)]]:
            w=header();w[i]=v;self.load(w)
            for a in (73224,73232,73240,73248,73256,73264,73272):self.lib.put(a,777)
            self.assertEqual(self.lib.btinit(),0,(i,v))
            self.assertEqual(self.lib.get(49176),29)
            self.assertEqual([self.lib.get(a) for a in (73224,73232,73240,73248,73256,73264,73272)],[777]*7)

    def test_65_functions_fit_and_configured_exhaustion_is_atomic(self):
        for count in (63,64,65,128,129):
            w=header(count,2);self.load(w);self.assertEqual(self.lib.btinit(),1)
            self.lib.put(w[6],777)
            for i in range(count):self.assertEqual(self.lib.q40(i+1,1,1,i*8),i)
            self.assertEqual(self.lib.get(49240),count)
            self.lib.q40(count+1,1,1,0)
            self.assertEqual(self.lib.get(49176),28)
            self.assertEqual(self.lib.get(49240),count)
            self.assertEqual(self.lib.get(w[6]),777,'function overflow reached fixup table')

    def test_repeated_declaration_is_stable_duplicate_definition_rejects(self):
        self.load();self.lib.btinit()
        self.assertEqual(self.lib.q40(7,1,0,0),0)
        self.assertEqual(self.lib.q40(7,1,0,0),0)
        self.assertEqual(self.lib.get(49240),1)
        self.assertEqual(self.lib.q40(7,1,1,8),0)
        self.assertEqual(self.lib.get(49240),1)
        self.lib.q40(7,1,1,16)
        self.assertEqual(self.lib.get(49176),5)
        self.assertEqual(self.lib.get(header()[5]+16),8)

    def test_signature_mismatch_precedes_existing_record_mutation(self):
        self.load();self.lib.btinit();self.lib.q40(7,1,0,0)
        self.lib.put(49344,2);self.lib.q40(7,1,1,8)
        self.assertEqual(self.lib.get(49176),11)
        self.assertEqual(self.lib.get(header()[5]+24),0)

    def test_deferred_calls_keep_indices_and_cannot_overrun_frames(self):
        w=header(65,2);self.load(w);self.lib.btinit()
        self.lib.q40(7,1,0,0)
        self.lib.put(w[7],777)
        self.lib.q41(112,0);self.lib.q41(120,0)
        self.assertEqual(self.lib.get(49248),2)
        self.assertEqual([self.lib.get(w[6]+i) for i in (0,8,32,40)],[112,0,120,0])
        self.lib.q41(128,0)
        self.assertEqual(self.lib.get(49176),28)
        self.assertEqual(self.lib.get(49248),2)
        self.assertEqual(self.lib.get(w[7]),777)

    def test_capacity_initializer_and_both_compiler_sources_are_integrated(self):
        s=SOURCE.read_text();self.assertGreater(len(re.findall(r'^int\s+\**\w+\([^;{}]*\)\s*\{',s,re.M)),64)
        self.assertNotIn('61936',s);self.assertNotIn('52584',s);self.assertNotIn('68528',s)
        self.assertIn('if(btinit()==0)',function(s,'main'))
        generator=(ROOT/'src/anka64/guest_compiler/canonical_source.rs').read_text()
        self.assertIn('bootstrap_table_source()',generator)
        self.assertIn('if (btinit() == 0)',generator)
        self.assertIn('bootstrap_functions as u64',(ROOT/'src/anka64/dev_compiler/bootstrap_tables.rs').read_text())
        # These are source-wiring checks, not guest execution evidence.


if __name__=='__main__':unittest.main(verbosity=2)
