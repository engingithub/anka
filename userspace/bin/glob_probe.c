#include <glob.h>
#include <fcntl.h>
#include <unistd.h>
#include <sys/stat.h>
#include <errno.h>

static int create_file(const char *name){
    int fd=open(name,O_CREAT|O_EXCL|O_WRONLY,384);
    if(fd<3)return 1;
    return close(fd);
}
static int same(const char *a,const char *b){
    int i=0;
    if(!a)return 0;
    while(a[i] && a[i]==b[i])i++;
    return a[i]==b[i];
}
static int calls;
static int stop(const char *path,int reason){
    if(path[0] && reason)calls++;
    return 1;
}
int main(void){
    glob_t files;
    glob_t other;
    char pat[]="*.rc";
    if(mkdir("conf",448) || chdir("conf"))return 1;
    if(create_file("z.rc") || create_file("a.rc") || create_file(".private.rc"))return 2;
    errno=EDOM;
    if(glob(pat,GLOB_ERR|GLOB_NOCHECK,0,&files))return 3;
    if(errno!=EDOM || files.gl_pathc!=2 || files.gl_pathv[2])return 4;
    if(!same(files.gl_pathv[0],"a.rc") || !same(files.gl_pathv[1],"z.rc"))return 5;
    files.gl_pathv[0][0]='x';
    if(glob("/c*/[!z]?.rc",0,0,&other)!=GLOB_NOMATCH)return 6;
    if(other.gl_pathc || other.gl_pathv)return 7;
    globfree(&other);
    if(glob("/c*/[a-y].rc",GLOB_ERR,0,&other))return 8;
    if(other.gl_pathc!=1 || !same(other.gl_pathv[0],"/conf/a.rc"))return 9;
    globfree(&other);
    if(!same(files.gl_pathv[0],"x.rc"))return 10;
    globfree(&files);
    globfree(&files);
    if(files.gl_pathc || files.gl_pathv)return 11;
    if(glob("?.rc",0,0,&files) || files.gl_pathc!=2)return 12;
    globfree(&files);
    if(glob(".*",0,0,&files) || files.gl_pathc!=1)return 13;
    if(!same(files.gl_pathv[0],".private.rc"))return 14;
    globfree(&files);
    pat[0]='b';
    if(glob(pat,GLOB_ERR|GLOB_NOCHECK,0,&files))return 15;
    pat[0]='z';
    if(files.gl_pathc!=1 || !same(files.gl_pathv[0],"b.rc") || files.gl_pathv[1])return 16;
    globfree(&files);
    if(glob("z.rc",GLOB_ERR,0,&files) || !same(files.gl_pathv[0],"z.rc"))return 17;
    globfree(&files);
    if(glob("missing/*",GLOB_ERR|GLOB_NOCHECK,0,&files)!=GLOB_ABORTED)return 18;
    if(files.gl_pathc || files.gl_pathv)return 19;
    globfree(&files);
    if(glob("missing/*",0,stop,&files)!=GLOB_ABORTED || calls!=1)return 20;
    globfree(&files);
    if(glob("x",-1,0,&files)!=GLOB_ABORTED || errno!=EINVAL)return 21;
    globfree(&files);
    if(chdir("/"))return 22;
    if(glob("c*",GLOB_MARK,0,&files) || !same(files.gl_pathv[0],"conf/"))return 23;
    globfree(&files);
    return 42;
}
