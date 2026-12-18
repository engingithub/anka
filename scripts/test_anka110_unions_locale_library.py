#!/usr/bin/env python3
"""Native algorithm checks for TC142. Protected runtime checks are separate."""
from __future__ import annotations
import ctypes as C
import json,os,re,shlex,subprocess,tempfile,unittest
from pathlib import Path
from anka_unions_locale_native import ROOT,preprocess
from anka_preprocessing_native import Engine
class State(C.Structure):
    _fields_=[('format',C.c_uint64),('prefix',C.c_uint64),('remaining',C.c_uint64),('bounds',C.c_uint64),('profile',C.c_uint64*4)]
class Algorithms(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp=tempfile.TemporaryDirectory(prefix='anka-tc142-algorithms-');cls.addClassCleanup(cls.temp.cleanup)
        directory=Path(cls.temp.name);engine=Engine();files=[]
        try:
            for name in ['ctype','wctype','multibyte']:
                source=preprocess(engine,(ROOT/f'userspace/lib/{name}.c').read_bytes()).decode()
                source=re.sub(r'\bunsigned int\b','uint64_t',source);source=re.sub(r'\bint\b','int64_t',source)
                source=re.sub(r'(?<!unsigned )\bchar\b','unsigned char',source)
                pre='#include <stdint.h>\nint64_t anka_byte_check(const void *,int64_t,int64_t);\nint64_t anka_locale_value(void *,int64_t,int64_t);\n'
                path=directory/(name+'.c');path.write_text(pre+source);files.append(path)
            for source in sorted((ROOT/'userspace/lib/unicode').glob('*.c')):
                data=source.read_text();data=re.sub(r'\bunsigned int\b','uint64_t',data);data=re.sub(r'\bint\b','int64_t',data)
                path=directory/source.name;path.write_text('#include <stdint.h>\n'+data);files.append(path)
        finally:engine.close()
        # Compare every Unicode scalar with the upstream 32-bit packed lookup.
        # The guest port uses typed components and 64-bit int, independently of
        # this diagnostic-only pointer-punning oracle.
        checks=[]
        for index,name in enumerate('alnum alpha blank cntrl digit graph lower print punct space upper xdigit width2'.split()):
            source=(ROOT/('userspace/lib/unicode/'+name+'.c')).read_text().split('/* Anka port revision')[0]
            variable=re.search(r'\n(u_\w+)\s*=\s*\{',source)[1]
            body="""
#include <stdint.h>
int64_t __anka_unicode_NAME(int64_t);
int64_t compare_NAME(void){
 for(unsigned c=0;c<=0x10ffff;c++){
  int expected=0;const int *table=(const int *)&VAR;
  unsigned a=c>>16;
  if(a<(unsigned)table[0]){int b=table[a+1];if(b>=0){
   int d=((const short *)table)[b+((c>>9)&127)];
   if(d>=0)expected=(((const unsigned *)table)[d+((c>>5)&15)]>>(c&31))&1;}}
  if(c>=0xd800&&c<=0xdfff)expected=0;
  if(__anka_unicode_NAME(c)!=expected)return c;
 }return -1;
}
""".replace('NAME',name).replace('VAR',variable)
            path=directory/('oracle_'+name+'.c');path.write_text(source+body);files.append(path)
        cls.oracle_names='alnum alpha blank cntrl digit graph lower print punct space upper xdigit width2'.split()
        harness=directory/'harness.c';harness.write_text('''#include <stdint.h>
#include <stdlib.h>
static int64_t profile=0,error=0,budget=1048576;
void select_profile(int64_t p){profile=p;error=0;budget=1048576;}
void select_budget(int64_t n){budget=n;}
int64_t __anka_locale_profile(void *p){(void)p;return profile;}
int64_t __anka_locale_explicit(void *p){(void)p;return profile;}
int64_t *__anka_errno_location(void){return &error;}
int64_t test_error(void){return error;}
int64_t anka_locale_value(void *p,int64_t op,int64_t value){(void)p;(void)value;if(op==4)return budget;if(op>=8&&op<=11)return 42+op+profile*100;abort();}
void *__anka_locale_ref(void *p,const void *s,int64_t op){(void)p;(void)s;(void)op;abort();}
int64_t anka_byte_check(const void *p,int64_t n,int64_t mode){(void)mode;if(!p&&n)abort();return 0;}
''');files.append(harness)
        result=subprocess.run(shlex.split(os.environ.get('CC','cc'))+['-std=c99','-O2','-fno-builtin','-fPIC','-shared']+
            (['-Wl,-Bsymbolic'] if os.uname().sysname!='Darwin' else [])+[str(p) for p in files]+['-o',str(directory/'algorithms.so')],capture_output=True,text=True)
        if result.returncode:raise AssertionError(result.stderr[-8000:])
        cls.lib=C.CDLL(str(directory/'algorithms.so'))
        for name in ['select_profile','test_error','isalpha','tolower','toupper','iswalpha','iswdigit','iswxdigit','towlower','towupper','wcwidth','mbsinit']:
            getattr(cls.lib,name).restype=C.c_int64
        for name in ['mbrtowc','mbrlen','wcrtomb']:getattr(cls.lib,name).restype=C.c_uint64
        cls.lib.mbrtowc.argtypes=[C.POINTER(C.c_int64),C.c_char_p,C.c_uint64,C.POINTER(State)]
        cls.lib.wcrtomb.argtypes=[C.c_void_p,C.c_int64,C.POINTER(State)]
        cls.lib.mbsinit.argtypes=[C.POINTER(State)]
        for name in ['mbsrtowcs','wcsrtombs']:
            getattr(cls.lib,name).restype=C.c_uint64
            getattr(cls.lib,name).argtypes=[C.c_void_p,C.POINTER(C.c_void_p),C.c_uint64,C.POINTER(State)]
    def test_all_pinned_bitmaps_match_upstream_word_geometry(self):
        for name in self.oracle_names:
            function=getattr(self.lib,'compare_'+name);function.restype=C.c_int64
            self.assertEqual(function(),-1,name)
    def setUp(self):self.lib.select_profile(1)
    def decode(self,data,state=None,n=None):
        out=C.c_int64(0x1234);state=State() if state is None else state
        result=self.lib.mbrtowc(C.byref(out),data,len(data) if n is None else n,C.byref(state));return result,out.value,state
    def test_split_utf8_counts_only_current_fragment_and_profile_changes_reject(self):
        for data,want in [(b'\xc4\xb0',0x130),(b'\xe2\x82\xac',0x20ac),(b'\xf0\x9f\x98\x80',0x1f600)]:
            for split in range(1,len(data)):
                n,c,s=self.decode(data[:split]);self.assertEqual((n,c),((1<<64)-2,0x1234))
                n,c,s=self.decode(data[split:],s);self.assertEqual((n,c),(len(data)-split,want));self.assertEqual(bytes(s),bytes(64))
        _,_,s=self.decode(b'\xc4');self.lib.select_profile(0);n,c,s=self.decode(b'\xb0',s)
        self.assertEqual((n,c),((1<<64)-1,0x1234));self.assertEqual(bytes(s),bytes(64));self.assertEqual(self.lib.test_error(),2)
    def test_invalid_sequences_and_forged_states_reset_without_output(self):
        for data in [b'\x80',b'\xc0\x80',b'\xe0\x80\x80',b'\xed\xa0\x80',b'\xf4\x90\x80\x80',b'\xf5\x80\x80\x80',b'\xc2A']:
            n,c,s=self.decode(data);self.assertEqual((n,c),((1<<64)-1,0x1234),data);self.assertEqual(bytes(s),bytes(64))
        for remaining,prefix,low,high in [(3,5,128,191),(2,0,128,191),(1,864,128,191),(1,2,127,191)]:
            _,_,s=self.decode(b'\xf0');s.remaining=remaining;s.prefix=prefix;s.bounds=low+(high<<8)
            n,c,s=self.decode(b'\x80',s);self.assertEqual((n,c),((1<<64)-1,0x1234));self.assertEqual(bytes(s),bytes(64))
    def test_c_profile_eof_and_unicode_semantics(self):
        self.lib.select_profile(0)
        for c in range(128,256):self.assertEqual(self.lib.isalpha(c),0)
        self.assertEqual(self.lib.tolower(-1),-1);self.assertEqual(self.lib.isalpha(-1),0)
        self.assertEqual(self.lib.iswalpha(0x130),0);self.assertEqual(self.decode(b'\xc4')[0],(1<<64)-1)
        self.lib.select_profile(1);self.assertNotEqual(self.lib.iswalpha(0x130),0)
        self.assertEqual(self.lib.towlower(0x130),105);self.assertEqual(self.lib.towupper(0x131),73)
        self.assertEqual(self.lib.iswdigit(0x661),0);self.assertEqual(self.lib.iswxdigit(0xff21),0)
        for c,w in [(0,0),(65,1),(0x301,0),(0x4e00,2),(7,-1),(0xd800,-1),(0x110000,-1)]:self.assertEqual(self.lib.wcwidth(c),w,c)
    def test_roundtrip_scalars_edges_and_no_lookahead(self):
        for c in [0,1,127,128,2047,2048,0xd7ff,0xe000,0xffff,0x10000,0x10ffff,0x130,0x20ac]:
            s=State();out=C.create_string_buffer(4);n=self.lib.wcrtomb(out,c,C.byref(s));self.assertEqual(out.raw[:n],chr(c).encode())
            used,value,_=self.decode(out.raw[:n]+b'\xff');self.assertEqual(value,c);self.assertEqual(used,n if c else 0)
        _,_,s=self.decode(b'\xc4');before=bytes(s);n,c,s=self.decode(b'',s,0)
        self.assertEqual((n,c,bytes(s)),((1<<64)-2,0x1234,before))
        n,c,s=self.decode(b'A',State(),0);self.assertEqual((n,c,bytes(s)),((1<<64)-2,0x1234,bytes(64)))
    def test_bulk_conversion_counting_resume_errors_and_work_refusal(self):
        source=C.create_string_buffer(b'A\xc4\xb0');base=C.addressof(source)
        p=C.c_void_p(base);state=State();out=(C.c_int64*4)()
        self.assertEqual(self.lib.mbsrtowcs(None,C.byref(p),0,C.byref(state)),2)
        self.assertEqual((p.value,bytes(state)),(base,bytes(64)))
        self.assertEqual(self.lib.mbsrtowcs(out,C.byref(p),1,C.byref(state)),1)
        self.assertEqual((out[0],p.value),(65,base+1))
        self.assertEqual(self.lib.mbsrtowcs(out,C.byref(p),4,C.byref(state)),1)
        self.assertEqual((list(out)[:2],p.value),([304,0],None))
        bad=C.create_string_buffer(b'A\xe2A');p=C.c_void_p(C.addressof(bad));state=State()
        self.assertEqual(self.lib.mbsrtowcs(out,C.byref(p),4,C.byref(state)),(1<<64)-1)
        self.assertEqual((p.value,bytes(state)),(C.addressof(bad)+1,bytes(64)))
        p=C.c_void_p(base+1);state=State();self.lib.select_budget(1)
        self.assertEqual(self.lib.mbsrtowcs(out,C.byref(p),4,C.byref(state)),(1<<64)-1)
        self.assertEqual((p.value,bytes(state)),(base+1,bytes(64)))
        self.lib.select_budget(1048576)
        wide=(C.c_int64*3)(65,304,0);p=C.c_void_p(C.addressof(wide));out=C.create_string_buffer(4)
        self.assertEqual(self.lib.wcsrtombs(None,C.byref(p),0,C.byref(state)),3)
        self.assertEqual(p.value,C.addressof(wide))
        self.assertEqual(self.lib.wcsrtombs(out,C.byref(p),2,C.byref(state)),1)
        self.assertEqual((out.raw[0],p.value),(65,C.addressof(wide)+8))
        self.assertEqual(self.lib.wcsrtombs(out,C.byref(p),3,C.byref(state)),2)
        self.assertEqual((out.raw[:3],p.value),(b'\xc4\xb0\0',None))
if __name__=='__main__':unittest.main(verbosity=2)
