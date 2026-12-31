"""TC213. Host algorithm checks with a one-shot mock of the scalar transport."""
import os
from pathlib import Path
import shlex
import shutil
import subprocess
import tempfile

from anka_arguments import startup_source

ROOT = Path(__file__).resolve().parents[1]
DRIVER = r"""
#include <assert.h>
#include <stdlib.h>
#include <limits.h>
static const unsigned char full[]="nano\0file\0-T8\0\0\xff";
static int mode, next, reads, calls, allocations, live;
static int receipt(int id,int op,int i,int reserved){
    assert(id==45 && !reserved);
    int size=mode=='X'?2:17;
    if(mode=='D' || next==size+2)return -1;
    if(!next){assert(op==1 && !i);next++;return mode=='X'?1:mode=='C'?6:5;}
    if(next==1){assert(op==2 && !i);next++;return size;}
    assert(op==3 && i==next-2);
    next++;
    if(mode=='F' && i==3)return -1;
    if(mode=='R' && i==4)return 256;
    if(mode=='Z' && i==16)return 1;
    return mode=='X'?"x"[i]:full[i];
}
static int read_bytes(char *p,int n){
    assert(n==1 && mode=='P' && !reads);
    reads++;*p='!';return 1;
}
static void *allocate(size_t n){
    allocations++;
    if((mode=='A' && allocations==1) || (mode=='B' && allocations==2))return NULL;
    live++;return malloc(n);
}
static void release(void *p){assert(p && live);live--;free(p);}
#define syscall receipt
#define malloc allocate
#define free release
#define main startup
#include "arguments.c"
#undef main
#undef malloc
#undef free
#define main user_entry
#include "arguments_probe.c"
#undef main
int anka_application_main(int argc,char **argv){calls++;return user_entry(argc,argv);}
int main(void){
    const char *cases="DXABFRZCP";
    while(*cases){
        mode=*cases++;next=reads=calls=allocations=0;
        assert(startup()==(mode=='P'?42:mode=='X'?37:125));
        assert(!live && reads==(mode=='P') && calls==(mode=='P'||mode=='X'));
    }
    return 0;
}
"""

if __name__=='__main__':
    with tempfile.TemporaryDirectory() as d:
        tmp = Path(d)
        (tmp/'anka').mkdir()
        for name in ('getopt.h','anka/argv.h'):
            shutil.copyfile(ROOT/'userspace/include'/name,tmp/name)
        (tmp/'arguments.c').write_bytes(startup_source())
        shutil.copyfile(ROOT/'userspace/bin/arguments_probe.c',tmp/'arguments_probe.c')
        (tmp/'test.c').write_text(DRIVER)
        subprocess.run(shlex.split(os.environ.get('CC','cc'))+[
            '-std=c11','-Wall','-Wextra','-Werror','-funsigned-char','-I'+d,
            str(tmp/'test.c'),str(ROOT/'userspace/lib/getopt.c'),'-o',str(tmp/'test')],check=True)
        subprocess.run([str(tmp/'test')],check=True,timeout=30)
        print('TC213 host startup passed')
