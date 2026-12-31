"""TC211. Exercise the real C provider with counted, scalar test receipts."""
import ctypes as c
from pathlib import Path
import subprocess
import tempfile

source = r"""
#include <errno.h>
#include "errno.c"
#define time tc_time
static long sample;
static int calls, checks, writable;
static long syscall(int id,int a,int b,int d){
    if(id!=43 || a || b || d)__builtin_trap();
    calls++;
    return sample;
}
static int anka_stdio_io(void *p,void *q,int op,unsigned long n){
    if(!p || q || op!=12 || n!=8)__builtin_trap();
    checks++;
    return writable?0:-1;
}
#include "time.c"
int check(long value,int output,int allow,int expected_error){
    time_t cell=71;
    sample=value;
    writable=allow;
    calls=checks=0;
    errno=EDOM;
    int invalid=output && !allow;
    time_t got=tc_time(output?&cell:0);
    if(got!=(invalid || value<0 ? -1 : value))return 1;
    if(cell!=((output && allow && value>=0)?value:71))return 2;
    if(errno!=expected_error)return 3;
    if(checks!=output || calls!=!invalid)return 4;
    return 0;
}
"""
with tempfile.TemporaryDirectory() as tmp:
    lib=Path(tmp)/'clock.so'
    subprocess.run(['cc','-std=c11','-O2','-fno-builtin','-fPIC','-shared','-nostdinc',
                    '-Iuserspace/include','-Iuserspace/lib','-x','c','-','-o',str(lib)],
                   input=source.encode(),check=True)
    api=c.CDLL(str(lib))
    api.check.argtypes=[c.c_int64,c.c_int,c.c_int,c.c_int]
    n=0
    for value in [-2**63,-4,-3,-2,-1,0,1,2**31-1,2**31,2**32,2**53+1,2**63-1]:
        for output,allow in [(0,0),(1,0),(1,1)]:
            err=4 if output and not allow else {-1:8,-2:12}.get(value,10 if value<0 else 1)
            result=api.check(value,output,allow,err)
            assert result==0,(value,output,allow,result)
            n+=1
    print('TC211 host passed',n,'scalar and destination checks')
