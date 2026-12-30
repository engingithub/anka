#include <unistd.h>
#include <stdio.h>
#include <errno.h>

int main(void){
    char name[28];
    pid_t first;
    int length;
    int i;
    pid_t value;
    errno=EINVAL;
    first=getpid();
    if(errno!=EINVAL || getpid()!=first)return 91;
    length=sprintf(name,"nano.%u",getpid());
    if(length<6 || length>25 || name[length]!=0)return 92;
    if(name[0]!='n' || name[1]!='a' || name[2]!='n' || name[3]!='o' || name[4]!='.')return 93;
    value=first;
    i=length;
    do {
        i--;
        if(i<5 || name[i]!='0'+value%10)return 94;
        value=value/10;
    } while(value!=0);
    if(i!=5 || getpid()!=first)return 95;
    return 42;
}
