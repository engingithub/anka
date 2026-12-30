#include <getopt.h>
#include <stdio.h>
#include "nano_options.h"
int main(int argc,char **argv){
    const struct option table[]=NANO_LONG;
    int c;
    int index;
#ifdef ORACLE
    opterr=0;
#endif
    for(;;){
        index=-1;
        c=getopt_long(argc,argv,NANO_SHORT,table,&index);
        if(c==-1)break;
        printf("%d %d %d %s\n",c,index,c=='?'?optopt:0,optarg?optarg:"<none>");
    }
    printf("end %d\n",optind);
    while(optind<argc)printf("[%s]\n",argv[optind++]);
    return 0;
}
