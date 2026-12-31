#include <stdlib.h>
#include <fcntl.h>
#include <unistd.h>
#include <errno.h>

static int same(const char *a,const char *b){
    int i=0;
    if(!a)return 0;
    while(a[i] && a[i]==b[i])i++;
    return a[i]==b[i];
}

int main(void){
    char out[12];
    char shortbuf[5]="KEEP";
    char dir[]="sub";
    char input[]="./sub/../note";
    void *root;
    char *a;
    char *b;
    int fd;
    if(realpath(0,0) || errno!=EINVAL)return 1;
    if(realpath("",0) || errno!=ENOENT)return 2;
    errno=EDOM;
    a=realpath(".",0);
    if(!same(a,"/") || errno!=EDOM)return 3;
    b=realpath("/../.././//",0);
    if(!same(b,"/") || a==b)return 4;
    a[0]='x';
    if(!same(b,"/"))return 5;
    free(a);
    free(b);
    root=anka_file_ref(0,0);
    if(!root || anka_file_io(19,root,0,0)!=0)return 6;
    if(anka_file_io(11,root,dir,3)!=0)return 7;
    if(realpath("sub//./",out)!=out || !same(out,"/sub"))return 8;
    if(realpath("missing/../sub",out) || errno!=ENOENT || !same(out,"/sub"))return 9;
    fd=open("note",O_CREAT|O_EXCL|O_WRONLY,384);
    if(fd<3 || close(fd))return 10;
    a=realpath(input,0);
    if(!same(a,"/note") || !same(input,"./sub/../note"))return 11;
    b=realpath("note",0);
    if(!same(b,a) || b==a)return 12;
    free(b);
    a=realloc(a,12);
    if(!a || !same(a,"/note"))return 13;
    free(a);
    out[6]=88;
    if(realpath("///note",out)!=out || !same(out,"/note") || out[6]!=88)return 14;
    if(realpath("note/",out) || errno!=EACCES || !same(out,"/note"))return 15;
    if(realpath("note/..",0) || errno!=EACCES)return 16;
    if(realpath("note",shortbuf) || errno!=EINVAL || !same(shortbuf,"KEEP"))return 17;
    if(realpath("note","readonly") || errno!=EINVAL)return 18;
    if(unlink("note"))return 19;
    if(realpath("note",0) || errno!=ENOENT)return 20;
    if(anka_file_io(19,root,0,0)!=0 || anka_file_io(14,root,dir,3)!=0)return 21;
    return 42;
}
