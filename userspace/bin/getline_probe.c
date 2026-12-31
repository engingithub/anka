#include <fcntl.h>
#include <unistd.h>
#include <stdlib.h>
#include <errno.h>

int main(void){
    int fd;
    FILE *stream;
    char *line=0;
    char *saved=0;
    size_t cap=0;
    size_t size=0;
    char data[15];
    int i=0;
    data[0]='a';
    data[1]=0;
    data[2]='b';
    data[3]=10;
    data[4]=10;
    while(i<8){data[5+i]='0'+i;i++;}
    data[13]=13;
    data[14]=10;
    fd=open("note",O_CREAT|O_EXCL|O_WRONLY,384);
    if(fd<3)return 1;
    stream=fdopen(fd,"wb");
    if(!stream)return 2;
    if(getline(&line,&cap,stream)!=-1 || !ferror(stream) || line!=0)return 3;
    clearerr(stream);
    if(fwrite(data,1,15,stream)!=15 || fwrite("tail",1,4,stream)!=4)return 4;
    if(fclose(stream))return 5;
    fd=open("note",O_RDONLY);
    if(fd<3)return 6;
    stream=fdopen(fd,"rb");
    if(!stream)return 7;
    if(getline(0,&cap,stream)!=-1 || errno!=EINVAL || !ferror(stream))return 8;
    clearerr(stream);
    if(getline(&line,&cap,stream)!=4 || cap<5)return 9;
    if(line[0]!='a' || line[1]!=0 || line[2]!='b' || line[3]!=10 || line[4]!=0)return 10;
    saved=line;
    size=cap;
    if(getline(&line,&cap,stream)!=1 || line!=saved || size!=cap)return 11;
    if(line[0]!=10 || line[1]!=0)return 12;
    saved=0;
    if(getline(&line,&cap,stream)!=10 || cap<11)return 13;
    i=0;
    while(i<10){if(line[i]!=data[5+i])return 14;i++;}
    if(line[10]!=0)return 15;
    if(getline(&line,&cap,stream)!=4 || line[0]!='t' || line[3]!='l' || line[4]!=0)return 16;
    if(getline(&line,&cap,stream)!=-1 || !feof(stream) || ferror(stream))return 17;
    if(fclose(stream))return 18;
    line[0]='X';
    free(line);
    if(unlink("note"))return 19;
    return 42;
}
