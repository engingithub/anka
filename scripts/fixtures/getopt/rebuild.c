#include <getopt.h>
#include <anka/argv.h>
int main(void){
    const struct option choices[]={
        {"tabsize",required_argument,0,'T'},
        {"tabstospaces",no_argument,0,'E'},
        {"whitespacedisplay",no_argument,0,0xCC},
        {0,0,0,0}
    };
    char *args[]={"nano","note","--tabsize=8","-vE","--whitespacedisplay","--","-T",0};
    if(getopt_long(7,args,"T:vE",choices,0)!='T' || optarg[0]!='8')return 1;
    if(getopt_long(7,args,"T:vE",choices,0)!='v')return 2;
    if(getopt_long(7,args,"T:vE",choices,0)!='E')return 3;
    if(getopt_long(7,args,"T:vE",choices,0)!=0xCC)return 4;
    if(getopt_long(7,args,"T:vE",choices,0)!=-1 || optind!=5)return 5;
    if(args[5][0]!='n' || args[6][0]!='-' || args[6][1]!='T')return 6;
    return 42;
}
