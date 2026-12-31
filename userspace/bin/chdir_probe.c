#include <stdlib.h>
#include <fcntl.h>
#include <unistd.h>
#include <errno.h>
#include <dirent.h>
#include <sys/stat.h>

static int same(const char *a,const char *b){
    int i=0;
    if(!a)return 0;
    while(a[i] && a[i]==b[i])i++;
    return a[i]==b[i];
}
static int canonical(const char *path,const char *want){
    char *p=realpath(path,0);
    int result=same(p,want);
    if(p)free(p);
    return result;
}
int main(void){
    int fd;
    char data[2];
    char relative[]="work/";
    struct stat st;
    FILE *out;
    FILE *in;
    DIR *dir;
    DIR *explicit_root;
    struct dirent *entry;
    void *root=anka_file_ref(0,0);
    if(!canonical(".","/"))return 1;
    if(chdir(0)!=-1 || errno!=EINVAL)return 2;
    if(chdir("")!=-1 || errno!=ENOENT)return 3;
    if(mkdir("work",448))return 4;
    errno=EDOM;
    if(chdir(relative) || errno!=EDOM)return 5;
    relative[0]='x';
    if(!canonical(".","/work") || !canonical("..","/"))return 6;
    if(chdir("absent/..")!=-1 || errno!=ENOENT || !canonical(".","/work"))return 7;
    fd=open("note",O_CREAT|O_EXCL|O_WRONLY,384);
    if(fd<3)return 8;
    out=fdopen(fd,"wb");
    if(!out || fwrite("xy",1,2,out)!=2 || fclose(out))return 9;
    if(access("/note",F_OK)!=-1 || errno!=ENOENT)return 10;
    if(access("/work/note",R_OK) || !canonical("note","/work/note"))return 11;
    if(chdir("note")!=-1 || errno!=EACCES || !canonical(".","/work"))return 12;
    if(stat("./note",&st) || !S_ISREG(st.st_mode) || st.st_size!=2)return 13;
    in=fopen("note","rb");
    if(!in)return 14;
    dir=opendir(".");
    if(!dir)return 15;
    if(chdir("/"))return 16;
    entry=readdir(dir);
    if(!entry || !same(entry->d_name,"note") || closedir(dir))return 17;
    if(fread(data,1,2,in)!=2 || data[0]!='x' || data[1]!='y' || fclose(in))return 18;
    if(chdir("//work/./") || mkdir("inner",448))return 19;
    if(chdir("inner") || !canonical(".","/work/inner"))return 20;
    if(!canonical("../note","/work/note") || !canonical("/","/"))return 21;
    explicit_root=anka_opendir_at(root,".");
    if(!explicit_root)return 22;
    entry=readdir(explicit_root);
    if(!entry || !same(entry->d_name,"work") || closedir(explicit_root))return 23;
    if(chdir("../../../..") || !canonical(".","/"))return 24;
    if(chdir("work/inner/..") || unlink("note"))return 25;
    if(access("/work/note",F_OK)!=-1 || errno!=ENOENT)return 26;
    if(!canonical(".","/work"))return 27;
    return 42;
}
