#include <fcntl.h>
#include <unistd.h>
#include <errno.h>

int main(void){
    int fd;
    char name[]="note";
    char b[2];
    FILE *out;
    if(access(0,F_OK)!=-1 || errno!=EINVAL)return 1;
    if(access("",F_OK)!=-1 || errno!=ENOENT)return 2;
    if(access(".",8)!=-1 || errno!=EINVAL)return 3;
    if(access(".",-1)!=-1 || errno!=EINVAL)return 4;
    if(access("/",F_OK) || access(".",X_OK))return 5;
    if(access("/./",R_OK|W_OK|X_OK))return 6;
    if(access(name,F_OK)!=-1 || errno!=ENOENT)return 7;
    if(access("absent/note",R_OK)!=-1 || errno!=ENOENT)return 8;
    fd=open(name,O_CREAT|O_EXCL|O_WRONLY,384);
    if(fd<3)return 9;
    out=fdopen(fd,"wb");
    if(!out || fwrite("xy",1,2,out)!=2 || fclose(out))return 10;
    errno=EDOM;
    if(access(name,F_OK) || errno!=EDOM)return 11;
    if(access("/note",R_OK) || access("./note",W_OK))return 12;
    if(access("/../note",R_OK|W_OK))return 13;
    if(access(name,X_OK)!=-1 || errno!=EACCES)return 14;
    if(access(name,R_OK|X_OK)!=-1 || errno!=EACCES)return 15;
    if(access("note/",F_OK)!=-1 || errno!=EACCES)return 16;
    fd=open(name,O_RDONLY);
    if(fd<3 || read(fd,b,1)!=1 || b[0]!='x')return 17;
    if(access(name,W_OK) || read(fd,b,1)!=1 || b[0]!='y')return 18;
    if(close(fd) || unlink(name))return 19;
    if(access(name,F_OK)!=-1 || errno!=ENOENT)return 20;
    return 42;
}
