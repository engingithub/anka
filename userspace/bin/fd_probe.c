#include <fcntl.h>
#include <unistd.h>
#include <anka/fd.h>
#include <errno.h>
#include <sys/stat.h>

static int connected;
static int settings=O_NONBLOCK;
static int session(int op,int n,int arg){
    if(op==ANKA_TTY_OPEN || op==ANKA_TTY_RELEASE)return 0;
    if(op==ANKA_TTY_RECONNECT){connected=1;return 0;}
    if(op==ANKA_TTY_QUERY)return n==0 && connected;
    if(op==ANKA_TTY_GET)return settings;
    if(op==ANKA_TTY_SET){settings=arg;return 0;}
    return -1;
}
int main(void){
    int fd;
    int old;
    FILE *f;
    char data[12];
    char temp[]="fileXXXXXX.c";
    char plain[]="tmpXXXXXX";
    if(open("note",O_RDONLY)>=0 || errno!=ENOENT)return 1;
    if(open("note",O_CREAT|O_WRONLY)>=0 || open("note",O_TRUNC)>=0)return 2;
    fd=open("note",O_CREAT|O_EXCL|O_WRONLY,S_IRUSR|S_IWUSR);
    if(fd<3 || fcntl(fd,F_GETFL,0)!=O_WRONLY || isatty(fd))return 3;
    if(open("note",O_CREAT|O_EXCL|O_WRONLY,384)>=0 || errno!=EEXIST)return 4;
    if(read(fd,data,1)!=-1 || fdopen(fd,"rb")!=0)return 5;
    f=fdopen(fd,"wb");
    if(f==0 || fdopen(fd,"wb")!=0 || close(fd)!=-1)return 6;
    if(fwrite("abcdef",1,6,f)!=6 || fflush(f)!=0)return 7;
    if(futimens(fd,0)!=-1 || errno!=ENOTSUP || fclose(f)!=0)return 8;
    if(close(fd)!=-1 || fcntl(fd,F_GETFL,0)!=-1)return 9;
    old=open("note",O_RDONLY);
    if(old<=fd || read(old,0,0)!=0)return 10;
    fd=open("note",O_WRONLY|O_CREAT|O_TRUNC,384);
    if(fd<0)return 11;
    f=fdopen(fd,"w");
    if(!f || fwrite("xy",1,2,f)!=2 || fclose(f)!=0)return 12;
    if(read(old,data,12)!=6 || data[0]!='a' || data[5]!='f' || read(old,data,1)!=0 || close(old))return 13;
    fd=open("note",O_WRONLY|O_CREAT|O_APPEND,384);
    if(fd<0 || fdopen(fd,"wb")!=0)return 14;
    f=fdopen(fd,"ab");
    if(!f || fseek(f,0,SEEK_SET) || fwrite("z",1,1,f)!=1 || fclose(f))return 15;
    fd=open("/note",O_RDONLY);
    if(fd<0 || read(fd,data,12)!=3 || data[0]!='x' || data[1]!='y' || data[2]!='z' || close(fd))return 16;
    fd=open("note",O_RDONLY);
    f=fdopen(fd,"rb");
    if(!f || fgetc(f)!='x' || fclose(f))return 17;
    if(unlink("note") || unlink("note")!=-1 || errno!=ENOENT)return 18;
    fd=mkstemps(temp,2);
    if(fd<3 || temp[10]!='.' || temp[11]!='c')return 19;
    f=fdopen(fd,"r+b");
    if(!f || fwrite("k",1,1,f)!=1 || fseek(f,0,SEEK_SET) || fgetc(f)!='k')return 20;
    if(fclose(f) || unlink(temp))return 21;
    fd=mkstemp(plain);
    if(fd<0 || close(fd) || unlink(plain) || mkstemp(plain)>=0)return 22;
    if(isatty(0) || open("/dev/tty",O_RDONLY)>=0)return 23;
    if(anka_fd_terminal(session))return 24;
    fd=open("/dev/tty",O_RDONLY);
    if(fd<3 || dup2(fd,1)!=-1 || dup2(fd,0)!=0 || close(fd) || !isatty(0))return 25;
    if(fcntl(0,F_GETFL,0)!=O_NONBLOCK || fcntl(0,F_SETFL,0) || fcntl(0,F_GETFL,0)!=0)return 26;
    if(anka_fd_terminal(0) || isatty(0))return 27;
    fd=open("stale",O_CREAT|O_WRONLY|O_APPEND,384);
    if(fd<0)return 28;
    f=fdopen(fd,"ab");
    if(!f || fwrite("a",1,1,f)!=1)return 29;
    old=open("stale",O_WRONLY|O_TRUNC);
    if(old<0 || close(old))return 30;
    if(fclose(f)!=EOF)return 31;
    fd=open("stale",O_RDONLY);
    if(fd<0 || read(fd,data,1)!=0 || close(fd) || unlink("stale"))return 32;
    if(open("bad",O_CREAT|O_EXCL|O_WRONLY,512)>=0 || errno!=EINVAL)return 33;
    return 42;
}
