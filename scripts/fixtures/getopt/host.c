#include <string.h>
#include <getopt.h>
#include <anka/argv.h>
static const char input_image[]="nano\0+12,4\0note\0-vB\0--tabsize\0" "8\0--backupdir=tmp\0-r-3\0--whitespacedisplay\0--modernbindings\0-\0--\0-x";
static int read_bytes(char *out,int n){
    static int used;
    int left=(int)sizeof(input_image)-used;
    if(n>left)n=left;
    if(n>3)n=3;
    memcpy(out,input_image+used,n);
    used+=n;
    return n;
}
#define main probe_main
#include "getopt_probe.c"
#undef main
int main(void){
    int result=probe_main();
    if(result!=42)return result;
    char *vector[4]={0};
    char b[]="n\0\0a";
    if(anka_argv_decode(b,sizeof(b)-1,vector,4)!=-1 || vector[0])return 30;
    if(anka_argv_decode(b,sizeof(b),vector,3)!=-1 || vector[0])return 31;
    if(anka_argv_decode(b,sizeof(b),vector,4)!=3 || *vector[1] || vector[3])return 32;
    int flag=0;
    struct option opts[]={{"level",2,&flag,9},{"left",0,0,'l'},{0,0,0,0}};
    char *args[]={"n","--level=","-xq","-x","--lef","-T",0};
    optind=0;
    if(getopt_long(6,args,":x::T:",opts,0)!=0 || flag!=9 || !optarg || *optarg)return 33;
    if(getopt_long(6,args,":x::T:",opts,0)!='x' || strcmp(optarg,"q"))return 34;
    if(getopt_long(6,args,":x::T:",opts,0)!='x' || optarg)return 35;
    if(getopt_long(6,args,":x::T:",opts,0)!='l')return 36;
    if(getopt_long(6,args,":x::T:",opts,0)!=':' || optopt!='T')return 37;
    return 42;
}
