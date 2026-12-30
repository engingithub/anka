#include <stdint.h>
#include <stdlib.h>
#include <string.h>
static char *image;
static int fail, allocations;
static void *tc_malloc(int64_t n){
    if(fail)return NULL;
    allocations++;
    return malloc(n);
}
static void tc_free(void *p){(void)p;abort();}
static char *anka_string_state(char *p,int64_t op){
    if(p || op!=2)abort();
    return image;
}
/* Only the diagnostic's TERM=bad entry is stack-backed. The protected
   run checks actual provenance, independent of the string contents. */
static int64_t anka_byte_check(char *s,int64_t n,int64_t mode){
    if(n || mode!=5)abort();
    return strcmp(s,"TERM=bad")!=0;
}
static int64_t read_bytes(char *p,int64_t n){
    if(n!=1)abort();
    p[0]='!';
    return 1;
}
/* GUEST */
int main(int argc,char **argv){
    if(argc!=2)return 1;
    if(strcmp(argv[1],"empty")==0)return tc_main()==42 && allocations==1 ? 0 : 2;
    image="HOME=/guest\0MODE=R\0NANO_NOCATCH=1\0NO_COLOR=\0SPELL=a=b\0TERM=ansi\0TMPDIR=/tmp\0XDG_CONFIG_HOME=/cfg\0XDG_DATA_HOME=/data\0";
    if(strcmp(argv[1],"loaded")==0)return tc_main()==42 && allocations==1 ? 0 : 3;
    fail=1;
    if(tc_putenv("TERM=failure")!=-1 || *tc___anka_errno_location()!=5 || !same(tc_getenv("TERM"),"ansi"))return 4;
    fail=0;
    if(tc_putenv("A=") || !same(tc_getenv("A"),""))return 5;
    fail=1;
    if(tc_putenv("A=b=c") || !same(tc_getenv("A"),"b=c"))return 6;
    if(tc_putenv("AB=c")!=-1 || tc_getenv("AB") || !same(tc_getenv("A"),"b=c"))return 7;
    return allocations!=1;
}
