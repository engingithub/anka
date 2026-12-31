#include <time.h>
#include <errno.h>
#include <limits.h>

int main(void){
    char mode[1];
    time_t saved=77;
    time_t first;
    time_t second;
    if(read_bytes(mode,1)!=1)return 1;
    if(sizeof(time_t)!=8)return 2;
    if(mode[0]=='M'){
        syscall(43,1,0,0);
        return 3;
    }
    errno=EDOM;
    first=time(&saved);
    if(mode[0]=='D'){
        if(first!=-1 || errno!=EACCES || saved!=77)return 4;
        if(time(NULL)!=-1 || errno!=EACCES)return 5;
        return 42;
    }
    if(mode[0]=='O'){
        if(first!=-1 || errno!=EOVERFLOW || saved!=77)return 6;
        return 42;
    }
    if(first<0 || first!=saved || errno!=EDOM)return 7;
    second=time(NULL);
    if(second<0 || errno!=EDOM)return 8;
    if(mode[0]=='Z'){
        if(first!=0 || second!=0)return 9;
    }else if(mode[0]=='V'){
        if(first<=2147483648L || second<=first)return 10;
        if(write_bytes((char *)&first,sizeof(time_t))!=8)return 11;
        if(write_bytes((char *)&second,sizeof(time_t))!=8)return 12;
    }else if(mode[0]=='H'){
        if(first==0)return 13;
    }else return 14;
    if(time((time_t *)"readonly")!=-1 || errno!=EINVAL)return 15;
    return 42;
}
