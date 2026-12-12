#!/usr/bin/env python3
"""TC135: actual generated CC_B symbol algorithms and admitted table geometry.

Only raw memory transport and source-name equality are adapted. This is native
boundary evidence; the Rust tc135_ccb_named_locals test runs the actual bootstrap.
"""
import ctypes
import os
from pathlib import Path
import re
import shlex
import subprocess
import tempfile
import unittest
from test_anka110_bootstrap_comparisons import body, constant, fragments, string
from test_anka110_bootstrap_tables import BASE, SOURCE, header, native_memory, check_seed_literals
from test_anka110_compiler_comments import function

POLICY=(1048576,131056,4095,2048,64)


def generated_symbols():
    source=fragments('canonical_addsymbol')[0]+fragments('canonical_lookupsymbol')[0]
    # Apply the two literal transformations in the actual Rust generator.
    transform=body('extended_symbol_source')
    edits=re.findall(r'\.replace\(([^\n]+)\)',transform)
    assert len(edits)==2,transform
    for edit in edits:
        if edit.startswith('&format!'):
            match=re.fullmatch(r'&format!\(("(?:[^"\\]|\\.)*"),\s*(\w+)\),\s*("(?:[^"\\]|\\.)*")',edit)
            assert match,edit
            old=string(match[1]).format(constant(match[2]));new=string(match[3])
        else:
            match=re.fullmatch(r'("(?:[^"\\]|\\.)*"),\s*("(?:[^"\\]|\\.)*")',edit)
            assert match,edit
            old=string(match[1]);new=string(match[2])
        assert old in source,(old,source)
        source=source.replace(old,new)
    return source


class BootstrapSymbols(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp=tempfile.TemporaryDirectory(prefix='anka-tc135-symbols-')
        cls.addClassCleanup(cls.temp.cleanup)
        source=function(SOURCE.read_text(),'btinit')+'\n'+generated_symbols()
        check_seed_literals(source)
        adapted=re.sub(r'\b(\d+)\b',r'\1LL',native_memory(source))
        pre='''#include <stdint.h>
#include <string.h>
#include <assert.h>
typedef int64_t word;
static word memory[262144];
static word *cell(word a){assert(a>=0 && a<2097152 && a%8==0);return &memory[a/8];}
#define M(a) (*cell(a))
word nameseq(word a,word n,word b,word m){return a==b && n==m;}
void reset(void){memset(memory,0,sizeof(memory));M(73216)=1048576;}
void put(word a,word v){M(a)=v;}
word get(word a){return M(a);}
'''
        path=Path(cls.temp.name);(path/'symbols.c').write_text(pre+adapted)
        result=subprocess.run(shlex.split(os.environ.get('CC','cc'))+['-std=c99','-O0','-fwrapv','-shared','-fPIC',str(path/'symbols.c'),'-o',str(path/'symbols.so')],capture_output=True,text=True)
        if result.returncode:raise AssertionError(result.stderr)
        cls.lib=ctypes.CDLL(str(path/'symbols.so'));word=ctypes.c_int64
        for name,args in [('reset',[]),('put',[word,word]),('get',[word]),('btinit',[]),('addsymbol',[word,word]),('lookupsymbol',[word,word])]:
            f=getattr(cls.lib,name);f.argtypes=args;f.restype=None if name in ('reset','put') else word

    def load(self,words):
        self.lib.reset()
        for i,value in enumerate(words):self.lib.put(BASE+8*i,value)
        self.assertEqual(self.lib.btinit(),1)

    def test_exact_selected_capacity_lookup_and_first_overflow(self):
        for count in (1,32,33,64,1024,4096):
            words=header(structures=POLICY,counts=(256,2048,count));self.load(words)
            start=words[7]+words[3]*64+words[13]*48+words[14]*40
            self.assertEqual((self.lib.get(73264),self.lib.get(73272)),(start,count))
            # Preserve both adjacent storage and reserved but unused tail.
            self.lib.put(start-8,771);self.lib.put(start+24*count,772)
            self.lib.put(49256,773) # old fixed table must remain untouched
            for i in range(count):self.assertEqual(self.lib.addsymbol(i+1,1),-8*(i+1))
            for i in (0,count//2,count-1):self.assertEqual(self.lib.lookupsymbol(i+1,1),-8*(i+1))
            before=[self.lib.get(start+8*i) for i in range(count*3)]
            self.assertEqual(self.lib.addsymbol(count+1,1),0)
            self.assertEqual(self.lib.get(49176),1)
            self.assertEqual(self.lib.get(49216),count)
            self.assertEqual(before,[self.lib.get(start+8*i) for i in range(count*3)])
            self.assertEqual([self.lib.get(a) for a in (start-8,start+24*count,49256)],[771,772,773])

    def test_legacy_profile_preserves_32_slot_storage(self):
        self.load(header());self.assertEqual((self.lib.get(73264),self.lib.get(73272)),(49256,32))
        for i in range(32):self.assertEqual(self.lib.addsymbol(i+1,1),-8*(i+1))
        self.lib.put(49256+32*24,999)
        self.lib.addsymbol(33,1)
        self.assertEqual(self.lib.get(49176),1);self.assertEqual(self.lib.get(49256+32*24),999)

    def test_duplicate_keeps_record_and_count(self):
        self.load(header(structures=POLICY,counts=(1,1,33)))
        self.assertEqual(self.lib.addsymbol(7,2),-8)
        self.assertEqual(self.lib.addsymbol(7,2),0)
        self.assertEqual(self.lib.get(49216),1)
        self.assertEqual(self.lib.lookupsymbol(7,2),-8)


if __name__=='__main__':unittest.main(verbosity=2)
