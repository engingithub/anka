#!/usr/bin/env python3
"""Host algorithm diagnostics from real PP136 output; not Fabric acceptance."""
import ctypes as C
import os,random,re,shlex,subprocess,tempfile,unittest
from pathlib import Path
from anka_uchar_native import ROOT,pp_run,PROBE
from anka_preprocessing_native import Engine
class State(C.Structure):
    _fields_=[('words',C.c_uint64*8)]
MAX=(1<<64)-1
class UCharLibrary(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp=tempfile.TemporaryDirectory(prefix='anka-tc154-');cls.addClassCleanup(cls.temp.cleanup)
        directory=Path(cls.temp.name)
        engine=Engine();files=[]
        try:
            for name in ('userspace/lib/multibyte.c','userspace/lib/uchar.c',PROBE):
                r=pp_run(engine,(ROOT/name).read_bytes())
                if r.status:raise AssertionError(r.status)
                source=r.output.decode()
                # Normalize only target scalar representation and avoid host libc symbols.
                source=re.sub(r'\bunsigned int\b','uint64_t',source);source=re.sub(r'\bint\b','int64_t',source)
                source=re.sub(r'(?<!unsigned )\bchar\b','unsigned char',source)
                for symbol in ('mbrtoc32','c32rtomb','mbrtowc','wcrtomb','mbrlen','mbsinit','mbsrtowcs','wcsrtombs','setlocale','main'):
                    source=re.sub(r'\b'+symbol+r'\b','tc154_'+symbol,source)
                # The probe includes target stdint, whose definitions can conflict with
                # host stdint; substitute canonical host names for those typedefs only.
                source=re.sub(r'(?m)^typedef [^;\n]+ (?:u?int(?:_least|_fast)?(?:8|16|32|64)_t|u?intptr_t|u?intmax_t);\s*$', '',source)
                path=directory/Path(name).name
                path.write_text('#include <stdint.h>\nint64_t anka_byte_check(const void *,int64_t,int64_t);\nint64_t anka_byte_pair(void *,const void *,int64_t,int64_t);\nint64_t anka_locale_value(void *,int64_t,int64_t);\n'+source);files.append(path)
        finally:engine.close()
        harness=directory/'harness.c';harness.write_text('''#include <stdint.h>
#include <stdlib.h>
#include <string.h>
static int64_t profile=0,error=0;
static uint64_t reads=0,writes=0;
void select_profile(int64_t p){profile=p;error=0;reads=0;writes=0;}
uint64_t test_reads(void){return reads;}
uint64_t test_writes(void){return writes;}
int64_t test_error(void){return error;}
int64_t __anka_locale_profile(void *p){(void)p;return profile;}
int64_t *__anka_errno_location(void){return &error;}
unsigned char *tc154_setlocale(int64_t cat,const unsigned char *p){(void)cat;profile=strcmp((const char *)p,"C.UTF-8")==0;return (unsigned char *)p;}
int64_t anka_locale_value(void *p,int64_t op,int64_t value){(void)p;(void)value;if(op>=8&&op<=11)return 42+op+profile*100;if(op==4)return 0;abort();}
int64_t anka_byte_check(const void *p,int64_t n,int64_t mode){
 if(!p&&n)abort();
 if(mode==2){reads++;return *(const unsigned char *)p;}
 if(mode==3){writes++;*(unsigned char *)p=n;return 0;}
 if(mode==0||mode==1)return 0;
 abort();
}
int64_t anka_byte_pair(void *d,const void *s,int64_t n,int64_t m){
 uintptr_t a=(uintptr_t)d,b=(uintptr_t)s;
 return a<=b?b-a<(uint64_t)n:a-b<(uint64_t)m;
}
''');files.append(harness)
        result=subprocess.run(shlex.split(os.environ.get('CC','cc'))+['-std=c99','-O2','-fno-builtin','-fPIC','-shared']+
           [str(p) for p in files]+['-o',str(directory/'algorithms.so')],capture_output=True,text=True)
        if result.returncode:raise AssertionError(result.stderr[-10000:])
        cls.lib=C.CDLL(str(directory/'algorithms.so'))
        cls.decode=cls.lib.tc154_mbrtoc32;cls.decode.restype=C.c_uint64
        cls.decode.argtypes=[C.c_void_p,C.c_char_p,C.c_uint64,C.c_void_p]
        cls.encode=cls.lib.tc154_c32rtomb;cls.encode.restype=C.c_uint64
        cls.encode.argtypes=[C.c_void_p,C.c_uint64,C.c_void_p]
        for name in ('test_reads','test_writes','test_error','tc154_main'):
            getattr(cls.lib,name).restype=C.c_uint64
    def setUp(self):self.lib.select_profile(1)
    def test_actual_probe_under_host_adapter(self):
        self.lib.select_profile(0)
        self.assertEqual(self.lib.tc154_main(),42)
    def test_scalar_roundtrips_and_all_fragment_boundaries(self):
        rng=random.Random(154)
        values=[0,1,127,128,2047,2048,0xd7ff,0xe000,0xffff,0x10000,0x10ffff]
        values += [rng.randrange(0x110000) for _ in range(5000)]
        for v in values:
            if 0xd800<=v<=0xdfff:continue
            b=chr(v).encode();s=State();out=C.create_string_buffer(b'123456',6)
            self.assertEqual(self.encode(out,v,C.byref(s)),len(b))
            self.assertEqual(out.raw,b+b'123456'[len(b):])
            for split in range(len(b)):
                result=C.c_uint64(999);s=State()
                if split:
                    self.assertEqual(self.decode(C.byref(result),b[:split],split,C.byref(s)),MAX-1)
                    self.assertEqual(result.value,999)
                self.lib.select_profile(1)
                self.assertEqual(self.decode(C.byref(result),b[split:]+b'\xff',MAX,C.byref(s)),len(b)-split if v else 0)
                self.assertEqual((result.value,bytes(s),self.lib.test_reads()),(v,bytes(64),len(b)-split))
    def test_invalid_input_stops_and_preserves_output(self):
        for data,count in [(b'\x80A',1),(b'\xc0A',1),(b'\xed\xa0A',2),(b'\xf4\x90A',2),(b'\xe2\x82A',3)]:
            self.lib.select_profile(1);s=State();out=C.c_uint64(777)
            self.assertEqual(self.decode(C.byref(out),data,MAX,C.byref(s)),MAX)
            self.assertEqual((out.value,bytes(s),self.lib.test_error(),self.lib.test_reads()),(777,bytes(64),2,count))
        for v in (0xd800,0xdfff,0x110000,0x100000041,MAX):
            s=State();out=C.create_string_buffer(b'1234',4);self.lib.select_profile(1)
            self.assertEqual(self.encode(out,v,C.byref(s)),MAX)
            self.assertEqual((out.raw,bytes(s),self.lib.test_writes()),(b'1234',bytes(64),0))
    def test_no_input_and_profile_transition(self):
        s=State();out=C.c_uint64(777)
        self.assertEqual(self.decode(C.byref(out),b'\xc4',1,C.byref(s)),MAX-1)
        before=bytes(s);self.lib.select_profile(1)
        self.assertEqual(self.decode(C.byref(out),b'A',0,C.byref(s)),MAX-1)
        self.assertEqual((bytes(s),out.value,self.lib.test_reads()),(before,777,0))
        self.lib.select_profile(0)
        self.assertEqual(self.decode(C.byref(out),b'\xb0',1,C.byref(s)),MAX)
        self.assertEqual((bytes(s),out.value,self.lib.test_reads()),(bytes(64),777,0))
if __name__=='__main__':unittest.main(verbosity=2)
