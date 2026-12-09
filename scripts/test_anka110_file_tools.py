#!/usr/bin/env python3
"""Execute the exact C helpers with deterministic native I/O doubles.
These tests cover client behavior, not Fabric or authority enforcement.
"""
import ctypes
import os
from pathlib import Path
import re
import shlex
import subprocess
import tempfile
import unittest
ROOT = Path(__file__).resolve().parents[1]

class FileTools(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory(prefix='anka-ft131-native-')
        cls.addClassCleanup(cls.tmp.cleanup)
        helper = (ROOT/'userspace/include/anka/file_tools.h').read_text()
        helper = re.sub(r'^#include.*$', '', helper, flags=re.M)
        helper = re.sub(r'\bmalloc\(', 'test_malloc(', helper)
        helper = re.sub(r'\bfree\(', 'test_free(', helper)
        pre = r'''
#include <stdlib.h>
#include <string.h>
#include <assert.h>
static unsigned char input[10000], output[10000];
static int length, position, output_length, chunk, capacity, fault, reads, closes, frees;
static int reply_count, reply_eof, reply_status, token, live, allocations;
void *anka_file_scope(void){return fault==1 ? 0 : &token;}
void *anka_file_open(void *s){assert(s==&token);if(fault==2)return 0;live=1;return &live;}
void *test_malloc(int n){assert(n==256);if(fault==3)return 0;allocations++;return malloc(n);}
void test_free(void *p){unsigned char *b=p;for(int i=0;i<256;i++)assert(b[i]==0);frees++;free(p);}
int anka_file_io(int op,void *h,char *b,int n){
    assert(op==4 && h==&live && live && n==256);reads++;
    reply_status=0;reply_eof=0;reply_count=0;
    if((fault==4 && reads==2)||(fault==11 && reads==1)){reply_status=1;return -1;}
    if(fault==10){b[0]='x';reply_count=1;return 1;}
    int take=length-position;if(take>chunk)take=chunk;if(take>n)take=n;
    memcpy(b,input+position,take);position+=take;reply_count=take;reply_eof=take==0;
    if(fault==5)reply_eof=0;
    if(fault==6)reply_count++;
    if(fault==7)reply_eof=1;
    return take;
}
int anka_file_result(int field){
    if(field==0)return reply_status;if(field==2)return reply_count;if(field==3)return reply_eof;return 0;
}
int anka_file_close(void *h){assert(h==&live && live);closes++;live=0;return fault==8 ? -1 : 0;}
int write_bytes(char *b,int n){
    assert(n>0 && n<=256);if(output_length+n>capacity)return -1;
    memcpy(output+output_length,b,n);output_length+=n;return n;
}
'''
        entries = ''
        for tool in ('cat', 'wc'):
            source = (ROOT/f'userspace/bin/{tool}.c').read_text()
            entries += re.sub(r'^#include.*$', '', source, flags=re.M).replace('int main()', f'int {tool}_main()')
        post = r'''
int run(int wc,const char *data,int len,int short_read,int cap,int failure){
    assert(len<=10000 && cap<=10000 && short_read>0);
    memcpy(input,data,len);length=len;position=0;output_length=0;chunk=short_read;
    capacity=cap;fault=failure;reads=closes=frees=live=allocations=0;
    return wc ? wc_main() : cat_main();
}
int size(void){return output_length;}
void copy(char *p){memcpy(p,output,output_length);}
int observed(int what){return what==0 ? reads : what==1 ? closes : what==2 ? frees : allocations;}
'''
        p = Path(cls.tmp.name); (p/'tools.c').write_text(pre+helper+entries+post)
        subprocess.run(shlex.split(os.environ.get('CC','cc')) + ['-std=c99','-Wall','-Wextra','-Werror','-Wno-misleading-indentation','-shared','-fPIC',str(p/'tools.c'),'-o',str(p/'tools.so')], check=True, capture_output=True)
        cls.lib = ctypes.CDLL(str(p/'tools.so'))
        cls.lib.run.argtypes = [ctypes.c_int,ctypes.c_char_p,*([ctypes.c_int]*4)]
        cls.lib.run.restype = ctypes.c_int
        cls.lib.copy.argtypes = [ctypes.c_void_p]
        cls.lib.anka_file_tool_decimal.argtypes = [ctypes.c_void_p,ctypes.c_int]

    def run_tool(self, wc, data=b'', chunk=256, capacity=10000, fault=0):
        result = self.lib.run(wc,data,len(data),chunk,capacity,fault)
        output = ctypes.create_string_buffer(10000); self.lib.copy(output)
        return result,output.raw[:self.lib.size()]

    def test_exact_binary_multichunk_and_newline_counts(self):
        for data in (b'',b'a',b'\n',b'\r\n\r',b'\0\xff\n\xc3\xa9',bytes(range(256))*3+b'last'):
            for chunk in (1,7,256):
                with self.subTest(length=len(data),chunk=chunk):
                    self.assertEqual(self.run_tool(0,data,chunk),(0,data))
                    self.assertEqual(self.lib.observed(0),(len(data)+chunk-1)//chunk+1)
                    self.assertEqual(self.run_tool(1,data,chunk),(0,f'{data.count(bytes([10]))} {len(data)}\n'.encode()))
                    self.assertEqual((self.lib.observed(1),self.lib.observed(2)),(1,1))

    def test_scope_open_allocation_failures(self):
        for fault,code,closed in ((1,1,0),(2,1,0),(3,2,1)):
            self.assertEqual(self.run_tool(0,b'data',fault=fault),(code,b''))
            self.assertEqual(self.lib.observed(1),closed)
            self.assertEqual(self.lib.observed(2),0)

    def test_read_revocation_keeps_only_cat_prefix(self):
        data=b'abcdefgh'
        self.assertEqual(self.run_tool(0,data,chunk=4,fault=4),(3,b'abcd'))
        self.assertEqual(self.run_tool(1,data,chunk=4,fault=4),(3,b''))
        self.assertEqual((self.lib.observed(1),self.lib.observed(2)),(1,1))

    def test_missing_eof_and_inconsistent_completions_fail(self):
        for fault in (5,6,7,11):
            self.assertEqual(self.run_tool(1,b'data',fault=fault),(3,b''))
            self.assertEqual((self.lib.observed(1),self.lib.observed(2)),(1,1))

    def test_output_exhaustion_stops_without_retry(self):
        self.assertEqual(self.run_tool(0,b'abcdefgh',chunk=4,capacity=4),(4,b'abcd'))
        self.assertEqual(self.lib.observed(0),2)
        self.assertEqual(self.run_tool(1,b'abc',capacity=3),(4,b''))
        self.assertEqual((self.lib.observed(1),self.lib.observed(2)),(1,1))

    def test_close_error_is_not_success(self):
        self.assertEqual(self.run_tool(0,b'abc',fault=8),(5,b'abc'))
        self.assertEqual((self.lib.observed(1),self.lib.observed(2)),(1,1))

    def test_finite_read_work_and_cleanup(self):
        self.assertEqual(self.run_tool(1,fault=10),(6,b''))
        self.assertEqual(self.lib.observed(0),8192)
        self.assertEqual((self.lib.observed(1),self.lib.observed(2)),(1,1))

    def test_decimal_boundaries(self):
        for n in (0,1,9,10,99,100,65536,1048576,2147483647):
            b=ctypes.create_string_buffer(24)
            size=self.lib.anka_file_tool_decimal(b,n)
            self.assertEqual(b.raw[:size],str(n).encode())

if __name__=='__main__': unittest.main(verbosity=2)
