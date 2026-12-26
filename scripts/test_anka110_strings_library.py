#!/usr/bin/env python3
"""Run the actual guest algorithms natively with a bounded diagnostic service.

This checks byte semantics and read/write horizons. Native addresses cannot prove
Anka pointer kinds, generation checks, event ownership or Fabric custody; those
have separate Rust/guest acceptance cases.
"""
import ctypes as C
import os
from pathlib import Path
import re
import shlex
import subprocess
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
PRE=r'''
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <setjmp.h>
typedef int64_t W;
typedef struct {unsigned char *p;W n,r,w,live,owned,tag,tag_n;} Region;
static Region regions[128];static W used,failed,reads,writes,quota;static char *cursor;
static jmp_buf escape;
static char *native_state[2];
static W fault(void){failed=1;longjmp(escape,1);}
W register_region(void *p,W n,W r,W w){
    if(used==128)abort();regions[used]=(Region){p,n,r,w,1,0,0,0};return used++;
}
void mark(W index,W offset,W n){regions[index].tag=offset;regions[index].tag_n=n;}
void retire(W index){regions[index].live=0;}
void limit(W n){quota=n;}
static Region *span(const void *p,W n,W write,W plain){
    if(!p || n<0)return (fault(),(Region*)0);
    uintptr_t at=(uintptr_t)p;
    for(W i=0;i<used;i++){
        Region *r=&regions[i];uintptr_t begin=(uintptr_t)r->p;
        if(r->live && at>=begin && at-begin<=(uintptr_t)r->n){
            W offset=(W)(at-begin);
            if(n>r->n-offset)return (fault(),(Region*)0);
            if(n && ((write && !r->w)||(!write && !r->r)))return (fault(),(Region*)0);
            if(n && plain && r->tag_n && offset<r->tag+r->tag_n && r->tag<offset+n)
                return (fault(),(Region*)0);
            return r;
        }
    }
    return (fault(),(Region*)0);
}
/* Native pointers occupy eight bytes and native locals have no Anka frame
 * registry. Supply a registered sixteen-byte temporary for strtok's local
 * save pointer; this adapter is deliberately not evidence about guest frames. */
static char **native_state_cell(void){
    for(W i=0;i<used;i++)if(regions[i].p==(unsigned char*)native_state)return native_state;
    register_region(native_state,16,1,1);return native_state;
}
W anka_byte_check(const void *p,W n,W mode){
    if(mode==4){if(n!=16)return fault();span(p,16,0,0);span(p,16,1,0);return 0;}
    if(mode==2){if(n!=1)return fault();span(p,1,0,1);reads++;return *(unsigned char*)p;}
    if(mode==3){if(n<0||n>255)return fault();span(p,1,1,1);writes++;*(unsigned char*)p=(unsigned char)n;return 0;}
    if(mode!=0 && mode!=1)return fault();span(p,n,mode,1);return 0;
}
W anka_byte_pair(void *d,const void *s,W dn,W sn){
    Region *dst=span(d,dn,1,1);Region *src=span(s,sn,0,1);
    uintptr_t a=(uintptr_t)d,b=(uintptr_t)s;
    if(!dn||!sn||dst!=src||a+dn<=b||b+sn<=a)return 0;
    return a<=b?1:2;
}
char *anka_string_state(char *p,W op){
    if(op==0){if(p)return (fault(),(char*)0);p=cursor;}
    else if(op!=1)return (fault(),(char*)0);
    if(p)span(p,0,0,1);if(op==1)cursor=p;return p;
}
void *tc_malloc(W n){
    if(n<=0 || n>quota)return 0;void *p=calloc(1,(size_t)n);if(!p)return 0;
    W index=register_region(p,n,1,1);regions[index].owned=1;quota-=n;return p;
}
void tc_free(void *p){Region *r=span(p,0,0,0);if(!r->owned||p!=r->p){fault();return;}r->live=0;quota+=r->n;}
void reset(void){for(W i=0;i<used;i++)if(regions[i].owned)free(regions[i].p);
    used=0;failed=0;reads=0;writes=0;quota=1048576;cursor=0;}
W faults(void){return failed;}
W read_count(void){return reads;}
W write_count(void){return writes;}
'''
CALLS=['tc_strlen(s)','tc_strnlen(s,n)','tc_strcmp(d,s)','tc_strncmp(d,s,n)',
       'tc_strcasecmp(d,s)','tc_strncasecmp(d,s,n)','tc_memcpy(d,s,n)',
       'tc_memmove(d,s,n)','tc_memset(d,c,n)','tc_memset_explicit(d,c,n)',
       'tc_memcmp(d,s,n)','tc_memchr(s,c,n)','tc_memccpy(d,s,c,n)',
       'tc_strcpy(d,s)','tc_strncpy(d,s,n)','tc_strcat(d,s)','tc_strncat(d,s,n)',
       'tc_strchr(s,c)','tc_strrchr(s,c)','tc_strstr(d,s)','tc_strcasestr(d,s)',
       'tc_strspn(d,s)','tc_strcspn(d,s)','tc_strpbrk(d,s)','tc_strtok(s,d)',
       'tc_strtok_r(s,d,extra)','tc_strdup(s)','tc_strndup(s,n)']
POINTER_OPS=set(range(6,10))|{11,12,13,14,15,16,17,18,19,20,23,24,25,26,27}

class StringLibraryChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp=tempfile.TemporaryDirectory(prefix='anka-tc134-library-');cls.addClassCleanup(cls.temp.cleanup)
        source=(ROOT/'userspace/lib/string.c').read_text()
        start=source.index('char *strtok(char *s,');end=source.index('char *strndup(',start)
        body=source[start:end].replace('char *state=0;', 'char **native_slot=native_state_cell();*native_slot=0;')
        body=re.sub(r'\bstate\b','(*native_slot)',body)
        source=source[:start]+body+source[end:]
        names=set(re.findall(r'\b(?:unsigned long|int|void|char)\s*\*?\s*(\w+)\([^;{}]*\)\s*[{;]',source))
        source=re.sub(r'\b('+'|'.join(sorted(names,key=len,reverse=True))+r')\b',lambda m:'tc_'+m[0],source)
        source=re.sub(r'\bint\b','W',source)
        cases='\n'.join(f'case {i}:return '+('(W)(uintptr_t)' if i in POINTER_OPS else '')+expr+';' for i,expr in enumerate(CALLS))
        post='\nW invoke(W op,void *d,void *s,W n,W c,void *extra){failed=0;reads=0;writes=0;if(setjmp(escape))return -1;switch(op){'+cases+'case 28:tc_free(s);return 0;default:return fault();}}\n'
        p=Path(cls.temp.name);(p/'library.c').write_text(PRE+source+post)
        run=subprocess.run(shlex.split(os.environ.get('CC','cc'))+['-std=c99','-O2','-funsigned-char','-fwrapv','-fno-builtin','-shared','-fPIC',str(p/'library.c'),'-o',str(p/'library.so')],capture_output=True,text=True)
        if run.returncode:raise AssertionError(run.stderr[-8000:])
        cls.lib=C.CDLL(str(p/'library.so'));w=C.c_int64;p=C.c_void_p
        for name,args in [('reset',[]),('register_region',[p,w,w,w]),('mark',[w,w,w]),('retire',[w]),('limit',[w]),
                          ('invoke',[w,p,p,w,w,p]),('faults',[]),('read_count',[]),('write_count',[])]:
            f=getattr(cls.lib,name);f.argtypes=args;f.restype=w

    def setUp(self):self.lib.reset();self.buffers=[]
    def buffer(self,data=b'',size=None,read=True,write=True):
        size=len(data) if size is None else size
        b=C.create_string_buffer(max(size,1));C.memmove(b,data,len(data));self.buffers.append(b)
        ptr=C.addressof(b);index=self.lib.register_region(ptr,size,read,write)
        return ptr,index
    def call(self,op,d=0,s=0,n=0,c=0,state=0,fault=False):
        v=self.lib.invoke(op,d,s,n,c,state);self.assertEqual(bool(self.lib.faults()),fault,(op,v));return v
    def bytes(self,p,n):return C.string_at(p,n)

    def test_scanning_comparison_unsigned_bytes_and_case(self):
        a,_=self.buffer(b'A\xff\0');b,_=self.buffer(b'a\xfe\0')
        self.assertEqual(self.call(0,s=a),2);self.assertEqual(self.call(1,s=a,n=1),1)
        self.assertEqual(self.call(2,d=a,s=b),-1);self.assertEqual(self.call(3,d=a,s=b,n=0),0)
        self.assertEqual(self.call(4,d=a,s=b),1);self.assertEqual(self.call(5,d=a,s=b,n=1),0)
        self.assertEqual(self.call(10,d=a+1,s=b+1,n=1),1)
        utf,_=self.buffer('İzmir\0'.encode());self.assertEqual(self.call(0,s=utf),6)

    def test_memmove_overlap_exhaustive_small_ranges(self):
        p,_=self.buffer(bytes(range(16)))
        for n in range(17):
            for a in range(17-n):
                for b in range(17-n):
                    original=bytes(range(16));C.memmove(p,original,16)
                    expected=bytearray(original);expected[a:a+n]=original[b:b+n]
                    self.assertEqual(self.call(7,d=p+a,s=p+b,n=n),p+a)
                    self.assertEqual(self.bytes(p,16),expected)

    def test_large_probe_requires_more_than_ten_thousand_service_calls(self):
        # Actual guest C algorithms, with the same 5,000-byte acceptance input.
        # Every byte read/write is a separate trap in the protected compiler.
        p,_=self.buffer(size=5000)
        self.assertEqual(self.call(8,d=p,c=65,n=5000),p)
        fill=self.lib.read_count()+self.lib.write_count()+1  # span check
        self.assertEqual(fill,5001)
        self.assertEqual(self.call(7,d=p+1,s=p,n=4999),p+1)
        move=self.lib.read_count()+self.lib.write_count()+1  # pair check
        self.assertEqual(move,9999)
        self.assertEqual(self.bytes(p,5000),b'A'*5000)
        self.assertEqual(fill+move,15000)

    def test_copy_set_padding_termination_and_overlap_fault(self):
        s,_=self.buffer(b'abc\0');d,_=self.buffer(b'?'*12)
        self.assertEqual(self.call(6,d=d,s=s,n=4),d);self.assertEqual(self.bytes(d,5),b'abc\0?')
        self.assertEqual(self.call(8,d=d,c=511,n=4),d);self.assertEqual(self.bytes(d,5),b'\xff'*4+b'?')
        self.call(9,d=d,c=0,n=12);self.assertEqual(self.lib.write_count(),12)
        self.call(13,d=d,s=s);self.call(15,d=d,s=s);self.assertEqual(self.bytes(d,7),b'abcabc\0')
        self.call(8,d=d,c=63,n=12);self.call(14,d=d,s=s,n=6);self.assertEqual(self.bytes(d,7),b'abc\0\0\0?')
        self.call(8,d=d,c=63,n=12);self.call(14,d=d,s=s,n=2);self.assertEqual(self.bytes(d,3),b'ab?')
        self.call(13,d=d,s=s);self.call(16,d=d,s=s,n=2);self.assertEqual(self.bytes(d,6),b'abcab\0')
        before=self.bytes(d,12);self.call(6,d=d+1,s=d,n=4,fault=True);self.assertEqual(self.bytes(d,12),before)
        self.call(13,d=d+1,s=d,fault=True);self.assertEqual(self.bytes(d,12),before)

    def test_tc159_unsigned_horizons_and_dynamic_copy(self):
        src,_=self.buffer(b'AbC\0',write=False)
        dst,_=self.buffer(b'!????!')
        for bound in (-1,-(1<<63)):
            self.assertEqual(self.call(1,s=src,n=bound),3)
            self.assertEqual(self.lib.read_count(),4)
            self.assertEqual(self.call(3,d=src,s=src,n=bound),0)
            for op in (6,7,8,9,10,14):
                self.call(op,d=dst+1,s=src,n=bound,fault=True)
                self.assertEqual(self.lib.write_count(),0)
        for count in (0,2,4):
            self.assertEqual(self.call(6,d=dst+1,s=src,n=count),dst+1)
            self.assertEqual(self.lib.write_count(),count)
            self.assertEqual(self.bytes(dst,6),b'!'+b'AbC\0'[:count]+b'?'*(4-count)+b'!')
        for d,s in ((dst+1,src+1),(dst+3,src)):
            self.call(6,d=d,s=s,n=4,fault=True)
            self.assertEqual(self.lib.write_count(),0)
            self.assertEqual(self.bytes(dst,6),b'!AbC\0!')

    def test_search_and_read_horizons(self):
        s,_=self.buffer(b'ababa\0');needle,_=self.buffer(b'ba\0');upper,_=self.buffer(b'BA\0');empty,_=self.buffer(b'\0')
        self.assertEqual(self.call(17,s=s,c=98),s+1);self.assertEqual(self.lib.read_count(),2)
        self.assertEqual(self.call(18,s=s,c=98),s+3)
        self.assertEqual(self.call(17,s=s,c=0),s+5);self.assertEqual(self.call(18,s=s,c=0),s+5)
        self.assertEqual(self.call(19,d=s,s=needle),s+1);self.assertEqual(self.call(20,d=s,s=upper),s+1)
        self.assertEqual(self.call(19,d=s+6,s=empty),s+6);self.assertEqual(self.lib.read_count(),1)
        self.assertEqual(self.call(21,d=s,s=needle),5);self.assertEqual(self.call(22,d=s,s=upper),5)
        self.assertEqual(self.call(23,d=s,s=needle),s)
        early,_=self.buffer(b'x');self.assertEqual(self.call(11,s=early,c=120,n=100),early)
        self.assertEqual(self.lib.read_count(),1)
        bad_needle,_=self.buffer(b'x');self.call(19,d=empty,s=bad_needle,fault=True)
        d,_=self.buffer(b'??');self.assertEqual(self.call(12,d=d,s=early,c=120,n=100),d+1)
        self.assertEqual(self.bytes(d,2),b'x?')

    def test_zero_ranges_bounds_rights_tags_and_stale_buffers(self):
        r,index=self.buffer(b'abc\0',read=False,write=False);self.lib.mark(index,0,4)
        self.assertEqual(self.call(7,d=r+4,s=r+4,n=0),r+4)
        self.call(7,d=0,s=r,n=0,fault=True);self.call(1,s=r,n=-1,fault=True)
        self.call(0,s=r,fault=True)
        s,_=self.buffer(b'abcd');d,tagged=self.buffer(b'????',read=False)
        self.call(6,d=d,s=s,n=4);self.assertEqual(self.bytes(d,4),b'abcd')
        self.lib.mark(tagged,2,1);before=self.bytes(d,4)
        self.call(8,d=d,c=0,n=4,fault=True);self.assertEqual(self.bytes(d,4),before)
        self.call(6,d=d,s=s,n=5,fault=True);self.assertEqual(self.bytes(d,4),before)
        self.lib.retire(index);self.call(7,d=r,s=s,n=0,fault=True)

    def test_tokenization_changed_delimiters_exhaustion_and_state(self):
        s,_=self.buffer(b',,a;b,,c\0');comma,_=self.buffer(b',\0');both,_=self.buffer(b',;\0');state,_=self.buffer(b'\0'*16)
        self.assertEqual(self.call(25,d=both,s=s,state=state),s+2)
        self.assertEqual(self.call(25,d=comma,state=state),s+4)
        self.assertEqual(self.call(25,d=comma,state=state),s+7)
        self.assertEqual(self.call(25,d=0,state=state),0);self.assertEqual(self.lib.read_count(),0)
        self.assertEqual(self.bytes(s,9),b',,a\0b\0,c\0')
        other,idx=self.buffer(b'x,y\0');self.assertEqual(self.call(24,d=comma,s=other),other)
        self.lib.retire(idx);self.call(24,d=comma,fault=True)
        fresh,_=self.buffer(b'z\0',write=False);self.assertEqual(self.call(24,d=comma,s=fresh),fresh)
        self.assertEqual(self.call(24,d=0),0)
        # No speculative scan beyond the ending separator.
        early,_=self.buffer(b'a,');self.assertEqual(self.call(24,d=comma,s=early),early)
        overlap,_=self.buffer(b'a,b,\0');before=self.bytes(overlap,5)
        self.call(25,d=overlap+1,s=overlap,state=state,fault=True);self.assertEqual(self.bytes(overlap,5),before)

    def test_owned_duplicates_and_capacity_failure(self):
        s,_=self.buffer(b'hello\0');p=self.call(26,s=s);self.assertNotEqual(p,s);self.assertEqual(self.bytes(p,6),b'hello\0')
        C.memmove(s,b'H',1);self.assertEqual(self.bytes(p,6),b'hello\0')
        q=self.call(27,s=s,n=2);self.assertEqual(self.bytes(q,3),b'He\0')
        self.call(28,s=p);self.call(0,s=p,fault=True)
        self.lib.limit(0);self.assertEqual(self.call(26,s=s),0)

if __name__=='__main__':unittest.main(verbosity=2)
