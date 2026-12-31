"""TC209 host diagnostics. A synthetic directory and allocation fault injection."""
import ctypes as c
from fnmatch import fnmatchcase
from itertools import product
from pathlib import Path
import subprocess
import tempfile

adapter = r"""
#define glob tc_glob
#define globfree tc_globfree
#define access tc_access
#define readdir tc_readdir
#define closedir tc_closedir
#define qsort tc_sort
#include <stdlib.h>
#include <errno.h>
#include <dirent.h>
#include <unistd.h>
#include "errno.c"
static int live, attempt, fail, opened, read_error, bound;
static void *reserve(int n){
    if(++attempt==fail)return 0;
    void *p=malloc(n);
    if(p)live++;
    return p;
}
static void drop(void *p){if(p)live--;free(p);}
static int equal(const char *a,const char *b){
    while(*a && *a==*b){a++;b++;}
    return *a==*b;
}
static int anka_byte_check(const void *p,int n,int mode){
    if(mode==6)return 1;
    if(mode!=2 || n!=1)__builtin_trap();
    return *(const unsigned char *)p;
}
static void *anka_file_ref(int op,void *p){return &bound;}
int anka_path_limit(void *p){return bound;}
struct anka_dir { int cursor; int nested; struct dirent entry; };
static DIR stream;
static const char *names[]={"z.rc","conf","a.rc",".x","a","ab","abc","b","*","]","[",0};
int access(const char *p,int mode){
    int dir=equal(p,"conf") || equal(p,"conf/") || equal(p,"/");
    if(dir)return 0;
    for(int i=0;names[i];i++){
        if(equal(p,names[i])){
            if(mode){errno=EACCES;return -1;}
            return 0;
        }
    }
    if(equal(p,"conf/z.rc"))return 0;
    errno=ENOENT;
    return -1;
}
DIR *anka_opendir_checked(const char *p,int *status){
    if(opened)__builtin_trap();
    stream.nested=equal(p,"conf/") || equal(p,"/conf/");
    if(!stream.nested && !equal(p,".") && !equal(p,"/")){
        *status=equal(p,"deny/")?1:4;
        return 0;
    }
    opened++;
    stream.cursor=0;
    *status=0;
    return &stream;
}
struct dirent *readdir(DIR *d){
    int i=d->cursor++;
    if((d->nested && i>0) || !names[i] || (read_error && i==2))return 0;
    d->entry.d_type=!d->nested && i==1;
    int j=0;
    do {d->entry.d_name[j]=names[i][j];}while(names[i][j++]);
    return &d->entry;
}
int anka_dir_error(DIR *d){return read_error;}
int closedir(DIR *d){opened--;return 0;}
#define malloc reserve
#define free drop
#include "qsort.c"
#include "glob.c"
static glob_t result;
int run(const char *pat,int flags,int inject,int status,int limit){
    attempt=0;fail=inject;read_error=status;bound=limit;errno=EDOM;
    return glob(pat,flags,0,&result);
}
int error_number(void){return errno;}
int count(void){return result.gl_pathc;}
const char *item(int i){return result.gl_pathv[i];}
int finish(void){
    if(!result.gl_pathc && result.gl_pathv)return -1;
    globfree(&result);
    globfree(&result);
    if(opened || live || result.gl_pathv || result.gl_pathc)return -1;
    return attempt;
}
"""
with tempfile.TemporaryDirectory() as tmp:
    lib = Path(tmp)/'glob.so'
    subprocess.run(['cc','-std=c11','-O2','-fno-builtin','-funsigned-char','-fPIC','-shared',
                    '-nostdinc','-Iuserspace/include','-Iuserspace/lib',
                    '-x','c','-','-o',str(lib)],input=adapter.encode(),check=True)
    api = c.CDLL(str(lib))
    api.item.restype = c.c_char_p
    cases = 0

    def check(pat, flags, want, rc=0, err=1, inject=0, status=0, limit=4096):
        global cases
        code = api.run(pat.encode(),flags,inject,status,limit)
        assert (code,api.error_number()) == (rc,err), (pat,code,api.error_number(),rc,err)
        got = [api.item(i).decode() for i in range(api.count())]
        assert got == want, (pat,got,want)
        if want:
            assert api.item(len(want)) is None
        n = api.finish()
        assert n >= 0, (pat,inject)
        cases += 1
        return n

    names = 'z.rc conf a.rc .x a ab abc b * ] ['.split()
    for size in range(1,5):
        for parts in product(['*','?','a','b','[a-c]','[!b]'],repeat=size):
            pat = ''.join(parts)
            want = sorted(x for x in names if x[0]!='.' and fnmatchcase(x,pat))
            check(pat,0,want,0 if want else 3)
    check('*',4|16,names)
    check('.*',0,['.x'])
    check(r'\*',0,['*'])
    check(r'\*',8,[],3)
    check('[',0,['['])
    check('[]]',0,[']'])
    check('conf',32,['conf/'])
    check('c*',32,['conf/'])
    check('*/',0,['conf/'])
    check('*/z.rc',0,['conf/z.rc'])
    check('/c*/*.rc',1,['/conf/z.rc'])
    check('missing/*',2,['missing/*'])
    check('deny/*',3,[],2,8)
    check('a*',3,[],2,10,status=6)
    check('*',3,[],1,5,status=5)
    check('*.rc',0,[],2,6,limit=4)
    check('*',0,[],2,6,limit=4)
    check('z.rc',0,['z.rc'],limit=5)
    check('missing',0,[],3)
    check('x',64,[],2,4)
    for pat,flags,want in [('*',0,sorted(x for x in names if x[0]!='.')),
                           ('*/z*',1,['conf/z.rc']),('ab*/z*',2,['ab*/z*']),
                           ('conf',32,['conf/'])]:
        for i in range(1,check(pat,flags,want)+1):
            check(pat,flags,[],1,5,inject=i)
    print('TC209 host passed',cases,'checks')
