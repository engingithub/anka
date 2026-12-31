"""TC207 algorithm oracle with synthetic file receipts. No host path queries."""
import ctypes as c
import itertools
import os
from pathlib import Path
import re
import shlex
import subprocess
import tempfile

src = Path('userspace/lib/fd.c').read_text()
# Compile the exact query, error mapping and normalization functions with
# target-width integers. The native pair gate separately compiles all of fd.c.
body = (src[src.index('static int file_error'):src.index('static int tty_name')] +
        src[src.index('static int path_query'):])
adapter = r"""
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include "userspace/include/errno.h"
#define F_OK 0
#define X_OK 1
#define W_OK 2
#define R_OK 4
#define chdir probe_chdir
#define access probe_access
#define realpath probe_realpath
#define syscall probe_syscall
static int error;
int *__anka_errno_location(void){return &error;}
static int64_t si_fail(int64_t v){error=v;return -1;}
static int64_t cap,output,receipt,missing,allocations,seen,deny,oom;
static const char *original;
static const char *current;
static int changing;
static void *anka_file_ref(int64_t op,void *p){if(deny)return NULL;
    if(op==40 && current)return &current;
    return &cap;}
static int64_t anka_path_limit(void *root){return cap;}
static int64_t si_span(const void *p,int64_t n,int64_t write){
    return write && n>output ? si_fail(EINVAL) : 0;
}
static int64_t anka_file_io(int64_t op,void *root,char *p,int64_t n){
    if(op==41){
        if(!current || root!=&current)abort();
        int64_t size=strlen(current)+1;
        if(n){
            if(n!=size || !p)abort();
            memcpy(p,current,size);
        }
        return size;
    }
    void *expected=current && original[0]!='/'?(void *)&current:(void *)&cap;
    if(op!=(changing?40:32) || root!=expected || n!=(int64_t)strlen(original)+1 ||
       n>cap || p==original || memcmp(original,p,n) || ++seen!=1)abort();
    return receipt ? -1 : 0;
}
static int64_t probe_syscall(int64_t id,int64_t f,int64_t a,int64_t b){
    if(id!=28 || (f!=0 && f!=3))abort();
    return f==3?missing:receipt;
}
static void *reserve(int64_t n){
    if(oom)return NULL;
    allocations++;
    return malloc(n);
}
static void release(void *p){allocations--;free(p);}
#define malloc reserve
#define free release
"""
driver = r"""
int check_change(const char *p,int status,int expected){
    cap=256; original=p; seen=0; error=EDOM; changing=1;
    missing=status==-1; deny=0; oom=0; receipt=status>0?status:0;
    int result=probe_chdir(p);
    changing=0;
    return result!=(status?-1:0) || seen!=1 || error!=expected || allocations;
}
void select_cwd(void){current="/work/inner";}
int check(const char *p,const char *want,int limit,int space,int status,int expected,int calls){
    cap=limit; output=space; original=p; seen=0; error=EDOM;
    missing=status==-1; deny=status==-2; oom=status==-3; receipt=status>0?status:0;
    char buf[128]; memset(buf,77,sizeof(buf));
    char *out=space<0?NULL:buf;
    char *got=probe_realpath(p,out);
    if(error!=expected || seen!=calls)return 1;
    if(want){
        if(!got || (out && got!=buf) || strcmp(got,want))return 2;
        if(!out)release(got);
    }else if(got)return 3;
    for(size_t i=want && out?strlen(want)+1:0;i<sizeof(buf);i++)
        if(buf[i]!=77)return 4;
    return allocations?5:0;
}
"""
with tempfile.TemporaryDirectory() as tmp:
    lib = Path(tmp)/'realpath.so'
    code = adapter+re.sub(r'\bint\b','int64_t',body)+driver
    subprocess.run(shlex.split(os.getenv('CC','cc'))+
                   ['-std=c11','-fPIC','-shared','-O2','-fno-builtin','-I.',
                    '-x','c','-','-o',str(lib)],input=code.encode(),check=True)
    module = c.CDLL(str(lib))
    check = module.check
    check.argtypes = [c.c_char_p,c.c_char_p]+[c.c_int]*5
    count = 0
    def case(*args):
        global count
        result = check(*args)
        assert result==0,(args,result)
        count += 1
    for depth in range(1,6):
        for parts in itertools.product([b'',b'.',b'..',b'a',b'... ',b'\xff'],repeat=depth):
            path = b'/'.join(parts)
            if not path:
                continue
            stack = []
            for part in parts:
                if part==b'..':
                    if stack:
                        stack.pop()
                elif part not in (b'',b'.'):
                    stack.append(part)
            want = b'/'+b'/'.join(stack)
            case(path,want,128,-1,0,1,1)
            case(path,want,128,len(want)+1,0,1,1)
            case(path,None,128,len(want),0,4,1)
    for status,err in [(-1,7),(1,8),(2,4),(4,11),(5,5),(7,10)]:
        case(b'missing/../note',None,128,30,status,err,1)
    case(None,None,20,10,0,4,0)
    case(b'',None,20,10,0,7,0)
    case(b'.',None,20,10,-2,8,0)
    case(b'.',None,20,10,-3,5,0)
    case(b'note',None,4,10,0,4,0)
    case(b'note',None,5,10,0,3,1)
    case(b'note',b'/note',6,10,0,1,1)
    case(b'/'*8191,b'/',8192,-1,0,1,1)
    print('TC207 host passed',count,'checks')

    module.select_cwd.restype = None
    module.select_cwd()
    change = module.check_change
    change.argtypes = [c.c_char_p,c.c_int,c.c_int]
    for path in [b'.',b'./here',b'..',b'/work/',b'/']:
        for status,error in [(0,1),(-1,7),(1,8),(4,11),(5,5),(7,10)]:
            assert change(path,status,error)==0
    for parts in itertools.product([b'.',b'..',b'here',b'',b'..x'],repeat=4):
        path = b'/'.join(parts)
        components = [] if path.startswith(b'/') else [b'work',b'inner']
        for item in parts:
            if item==b'..':
                if components:
                    components.pop()
            elif item not in (b'',b'.'):
                components.append(item)
        want = b'/'+b'/'.join(components)
        case(path,want,128,-1,0,1,1)
        case(path,want,128,len(want)+1,0,1,1)
        case(path,None,128,len(want),0,4,1)
    print('TC208 host passed 30 change receipts and 1875 path checks')
