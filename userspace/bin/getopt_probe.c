/* TC188. nano_options.h is generated from the pinned inventory. */
#include <getopt.h>
#include <anka/argv.h>
#include "nano_options.h"

static int same(const char *a,const char *b){
    int i=0;
    if(!a || !b)return 0;
    while(a[i] && a[i]==b[i])i++;
    return a[i]==b[i];
}
static int parse(int argc,char **argv){
    const struct option long_options[]=NANO_LONG;
    int code;
    int index=-1;
    char *bad[]={"nano","--tab","--help=no","-!","-T",0};
    if(argc!=13 || argv[argc]!=0 || !same(argv[0],"nano"))return 3;
    if(getopt_long(argc,argv,NANO_SHORT,long_options,0)!='v' || optarg!=0)return 4;
    if(getopt_long(argc,argv,NANO_SHORT,long_options,0)!='B')return 5;
    code=getopt_long(argc,argv,NANO_SHORT,long_options,&index);
    if(code!='T' || index<0 || !same(long_options[index].name,"tabsize") || !same(optarg,"8"))return 6;
    if(getopt_long(argc,argv,NANO_SHORT,long_options,0)!='C' || !same(optarg,"tmp"))return 7;
    if(getopt_long(argc,argv,NANO_SHORT,long_options,0)!='r' || !same(optarg,"-3"))return 8;
    if(getopt_long(argc,argv,NANO_SHORT,long_options,0)!=204 || optarg!=0)return 9;
    if(getopt_long(argc,argv,NANO_SHORT,long_options,0)!='/')return 10;
    if(getopt_long(argc,argv,NANO_SHORT,long_options,0)!=-1 || optind!=9)return 11;
    if(!same(argv[9],"+12,4") || !same(argv[10],"note") || !same(argv[11],"-") || !same(argv[12],"-x"))return 12;
    optind=0;
    if(getopt_long(5,bad,NANO_SHORT,long_options,0)!='?' || optopt!=0)return 13;
    if(getopt_long(5,bad,NANO_SHORT,long_options,0)!='?' || optopt!='h')return 14;
    if(getopt_long(5,bad,NANO_SHORT,long_options,0)!='!')return 15;
    if(getopt_long(5,bad,NANO_SHORT,long_options,0)!='?' || optopt!='T')return 16;
    if(getopt_long(5,bad,NANO_SHORT,long_options,0)!=-1 || optind!=5)return 17;
    return 42;
}
int main(void){
    char input[256];
    char *argv[14];
    int used=0;
    int n;
    while(used<256){
        n=read_bytes(input+used,256-used);
        if(n<0 || n>256-used)return 1;
        if(!n)break;
        used+=n;
    }
    if(used==256)return 1;
    argv[0]=0;
    if(anka_argv_decode(input,used,argv,13)!=-1 || argv[0]!=0)return 18;
    n=anka_argv_decode(input,used,argv,14);
    if(n<0)return 2;
    return parse(n,argv);
}
