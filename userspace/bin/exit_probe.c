#include <stdlib.h>
#include <fcntl.h>
#include <unistd.h>
#include <sys/stat.h>
#include <errno.h>

int main(void){
    int fd=open("note",O_RDONLY);
    char bytes[4];
    FILE *stream;
    if(fd<0){
        if(errno!=ENOENT)return 91;
        fd=open("note",O_CREAT|O_EXCL|O_WRONLY,S_IRUSR|S_IWUSR);
        if(fd<3)return 92;
        stream=fdopen(fd,"wb");
        if(stream==0 || fwrite("end",1,3,stream)!=3)return 93;
        exit(42);
        return 94;
    }
    if(read(fd,bytes,4)!=3 || bytes[0]!='e' || bytes[1]!='n' || bytes[2]!='d')return 95;
    if(close(fd)!=0)return 96;
    exit(EXIT_SUCCESS);
    return 97;
}
