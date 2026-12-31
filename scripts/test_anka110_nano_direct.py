"""TC214 host behavior checks on the actual ported function bodies."""
import os
from pathlib import Path
import shlex
import subprocess
import tempfile

from anka_nano_catalog import sources
from anka_nano_editor import editor_sources
from anka_nano_inventory import ROOT, require

PRELUDE = r'''
#include <assert.h>
#include <stdio.h>
#include <stdbool.h>
#include <string.h>
#include <stdlib.h>
#undef P_tmpdir
#undef SYSCONFDIR
#include <anka/nano_paths.h>
#define TRUE true
#define FALSE false
static size_t tabsize = 4;
static size_t step_left(const char *s, size_t n) {
    assert(n); do { --n; } while(n && (s[n]&0xc0)==0x80); return n;
}
static char *mbstrchr(const char *s,const char *p) { return strchr(s,*p); }
typedef struct { const char *data; } linestruct;
static size_t get_softwrap_breakpoint(const char *s, size_t start, bool *kick, bool *end) {
    *kick=false; *end=start+3>=strlen(s); return start+3;
}
static int capacity, samples, allocations, released, closes, flushes, fail;
static int sample(void) { samples++; return capacity; }
static void *reserve(size_t n) {
    assert(n==(size_t)capacity); allocations++; return fail==1 ? NULL : malloc(n);
}
static void release(void *p) { assert(p); released++; free(p); }
static int close_stream(FILE *f) { closes++; return fclose(f); }
static int flush_stream(FILE *f) { flushes++; return fflush(f); }
static size_t read_part(void *p,size_t a,size_t n,FILE *f) {
    assert(a==1 && n==(size_t)capacity);
    return fail==2 ? 0 : fread(p,a,n,f);
}
static size_t write_part(const void *p,size_t a,size_t n,FILE *f) {
    return fail==3 ? 0 : fwrite(p,a,n,f);
}
#undef BUFSIZ
#define BUFSIZ sample()
#define malloc reserve
#define free release
#define fclose close_stream
#define fflush flush_stream
#define fread read_part
#define fwrite write_part
#undef ferror
#define ferror(f) (fail==2)
'''
CHECKS = r'''
#undef malloc
#undef free
#undef fclose
#undef fflush
#undef fread
#undef fwrite
static void copy_case(int size, int failure, bool close_out) {
    FILE *input=tmpfile(), *output=tmpfile();
    assert(input && output);
    for(int i=0;i<8195;i++)assert(fputc(i%251,input)!=EOF);
    rewind(input);
    fail=failure; capacity=size;
    samples=allocations=released=closes=flushes=0;
    int result=copy_file(input,output,close_out);
    assert(result==(fail==3 ? 2 : fail || size<=0 ? -1 : 0));
    assert(samples==1 && allocations==(size>0) && released==(size>0 && fail!=1));
    assert(closes==1+close_out && flushes==!close_out);
    if(!close_out) {
        rewind(output);
        if(!result)for(int i=0;i<8195;i++)assert(fgetc(output)==i%251);
        assert(fgetc(output)==EOF);
        fclose(output);
    }
}
int main(void) {
    const char s[]="ax\xc3\xa9z";
    assert(mbrevstrpbrk(s,"x",s+5)==s+1);
    assert(mbrevstrpbrk(s,"a",s+1)==s);
    assert(!mbrevstrpbrk(s,"q",s+5));
    assert(length_of_white("")==0 && length_of_white("  a")==2);
    assert(length_of_white("  \t")==3 && length_of_white("      ")==4);
    linestruct line={"abcdefgh"};
    size_t edge=99;
    assert(get_chunk_and_edge(2,&line,&edge)==0 && edge==0);
    assert(get_chunk_and_edge(3,&line,&edge)==1 && edge==3);
    assert(get_chunk_and_edge(30,&line,&edge)==2 && edge==6);
    assert(get_chunk_and_edge(3,&line,NULL)==1);
    assert(!strcmp(SYSCONFDIR,"/etc") && !strcmp(P_tmpdir,"/tmp"));
    copy_case(1,0,false); copy_case(4097,0,false); copy_case(65536,0,false);
    copy_case(11,0,true); copy_case(0,0,false);
    copy_case(8,1,true); copy_case(8,2,false); copy_case(8,3,false);
    return 0;
}
'''


def main():
    _,files = sources()
    policy = Path(os.environ.get('ANKA_NANO_SIGNALS_CONFIG',ROOT/'config/nano-signals.conf'))
    attempts, = [int(line.split('=')[1]) for line in policy.read_text().splitlines()
                 if line.startswith('work_attempts=')]
    src = editor_sources(files,attempts)
    def body(unit, signature):
        code = src['src/'+unit+'.c'].decode()
        require(code.count(signature)==1,signature)
        start = code.index(signature)
        return code[start:code.index('\n}',start)+2]+'\n'
    code = PRELUDE + body('chars','char *mbrevstrpbrk(') + body('text','size_t length_of_white(')
    code += body('winio','size_t get_chunk_and_edge(') + body('files','int copy_file(') + CHECKS
    with tempfile.TemporaryDirectory() as tmp:
        inc = Path(tmp)/'anka'
        inc.mkdir()
        header = 'nano_paths.h'
        (inc/header).write_bytes((ROOT/'userspace/include/anka'/header).read_bytes())
        exe = Path(tmp)/'host'
        subprocess.run(shlex.split(os.environ.get('CC','cc'))+
                       ['-std=c11','-Wall','-Wextra','-Werror','-I'+tmp,'-x','c','-','-o',str(exe)],
                       input=code.encode(),check=True)
        subprocess.run([str(exe)],check=True,timeout=30)
    print('TC214 host source checks passed')


if __name__=='__main__':
    main()
