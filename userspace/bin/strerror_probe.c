#include <errno.h>
#include <string.h>
#include <stdio.h>

static int same(const char *a,const char *b){
    int i=0;
    if(!a || !b)return 0;
    while(a[i] && a[i]==b[i])i++;
    return a[i]==b[i];
}

int main(void){
    char mode[1];
    char line[64];
    char *saved;
    char *unknown;
    int errnumber;
    int n;
    if(read_bytes(mode,1)!=1)return 1;
    errno=ENOENT;
    errnumber=errno;
    errno=EACCES;
    saved=strerror(errnumber);
    unknown=strerror(-1);
    if(errno!=EACCES || !same(saved,"No such file or directory"))return 2;
    if(!same(unknown,"Unknown error") || !same(strerror(0),"Success"))return 3;
    if(!same(strerror(errno),"Permission denied") || errno!=EACCES)return 4;
    if(!same(strerror(EINTR),"Interrupted system call"))return 5;
    if(!same(strerror(ENOSPC),"No space left on device"))return 6;
    if(!same(strerror(4294967303UL),unknown) || errno!=EACCES)return 7;
    n=snprintf(line,sizeof(line),"Failed to open stdin: %s",strerror(errnumber));
    if(n!=47 || !same(line,"Failed to open stdin: No such file or directory"))return 8;
    if(!same(saved,"No such file or directory") || !same(unknown,"Unknown error"))return 9;
    if(mode[0]=='W')saved[0]='X';
    if(mode[0]=='U')unknown[0]='X';
    if(mode[0]!='R')return 10;
    return 42;
}
