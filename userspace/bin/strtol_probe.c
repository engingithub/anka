#include <stdlib.h>
#include <limits.h>
#include <errno.h>

static int check(const char *s,int base,long want,int used,int error){
    char *end=0;
    long result;
    errno=ENOENT;
    result=strtol(s,&end,base);
    if(result!=want || errno!=error || end!=s+used)return 0;
    return *end==s[used];
}

int main(void){
    char mode[1];
    char short_input[1];
    char local[4];
    char *slots[1];
    char *end=0;
    if(read_bytes(mode,1)!=1)return 1;
    if(!check("  -42!",10,-42,5,ENOENT))return 2;
    if(!check(" +x",10,0,0,ENOENT))return 3;
    if(!check("",10,0,0,ENOENT))return 4;
    if(!check("0X2a?",0,42,4,ENOENT))return 5;
    if(!check("0x",16,0,1,ENOENT))return 6;
    if(!check("0b101010",2,42,8,ENOENT))return 7;
    if(!check("0528",0,42,3,ENOENT))return 8;
    if(!check("16",36,42,2,ENOENT))return 9;
    if(!check("9223372036854775807",10,LONG_MAX,19,ENOENT))return 10;
    if(!check("-9223372036854775808",10,LONG_MIN,20,ENOENT))return 11;
    if(!check("922337203685477580800!",10,LONG_MAX,21,ERANGE))return 12;
    if(!check("-9223372036854775809?",10,LONG_MIN,20,ERANGE))return 13;
    if(!check("42",37,0,0,EINVAL))return 14;
    if(atoi("-042end")!=-42 || atoi("0x2a")!=0)return 15;
    errno=0;
    if(atoi("9223372036854775808")!=INT_MAX || errno!=ERANGE)return 16;
    local[0]='F';local[1]='2';local[2]='4';local[3]=0;
    if(atoi(&local[1])!=24 || strtol(local+1,&end,10)!=24)return 17;
    *end='!';
    if(local[3]!='!')return 18;
    if(mode[0]=='U'){
        short_input[0]='9';
        return atoi(short_input);
    }
    if(mode[0]=='D'){
        strtol("42",slots+1,10);
        return 21;
    }
    if(mode[0]=='W'){
        if(strtol("42!",&end,10)!=42)return 19;
        *end='?';
        return 20;
    }
    return 42;
}
