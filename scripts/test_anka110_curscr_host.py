"""TC212 driver and wire checks with host allocation and UTF-8 support."""
import os
from pathlib import Path
import shlex
import shutil
import subprocess
import sys
import tempfile

from test_anka110_curses import host, ROOT, LIB, require

DRIVER = r"""
#include <assert.h>
static int calls, commits, cells, marks;
static int receipt(int number,int op,int a,int b){
    calls++;
    assert(number==44 && TC212_HOST!='L');
    if(op==1){
        assert(a==2 && b==5);
        cells=marks=0;
        return TC212_HOST=='P'?0:-1;
    }
    assert(TC212_HOST=='P' && commits<4);
    if(op==2){
        assert(cells<10);
        if(!cells)assert(a==(commits?'B':'A') && b==8201);
        else if(commits && cells==1)assert(a==30028 && b==8201);
        else if(commits && cells==2)assert(!a && b==8201);
        else assert(a==32);
        cells++;
    }else if(op==3){
        assert(commits && cells==2 && !marks && a==769 && !b);
        marks++;
    }else{
        assert(cells==10 && marks==(commits!=0));
        assert(op==4+commits%2 && !a && b==(commits?3:1));
        commits++;
    }
    return 0;
}
#define syscall receipt
#include "screen_output.c"
#undef syscall
#define main probe
#include "curscr_probe.c"
#undef main
int main(void){
    int code=probe();
    if(code!=42)return code;
    assert(commits==(TC212_HOST=='P'?4:0));
    assert(calls==(TC212_HOST=='P'?51:TC212_HOST=='L'?0:2));
    return code;
}
"""

if __name__ == '__main__':
    host()
    with tempfile.TemporaryDirectory() as d:
        tmp = Path(d)
        (tmp/'anka').mkdir()
        for name in ('curses.h','anka/screen.h'):
            shutil.copyfile(ROOT/'userspace/include'/name,tmp/name)
        opts = ['-DTC212_DARWIN'] if sys.platform=='darwin' else []
        for mode in 'LDGP':
            subprocess.run(shlex.split(os.environ.get('CC','cc')) +
                           ['-std=c11','-D_XOPEN_SOURCE=700','-Wall','-Wextra','-Werror',
                            *opts,'-DTC212_HOST='+str(ord(mode)),'-I'+d,'-I'+str(LIB),
                            '-I'+str(ROOT/'userspace/bin'),str(LIB/'curses.c'),
                            '-x','c','-','-o',str(tmp/'probe')],input=DRIVER.encode(),check=True)
            result = subprocess.run([str(tmp/'probe')],timeout=30)
            require(result.returncode==42,('TC212 host',mode,result.returncode))
            print('TC212 host',mode,'exited 42')
