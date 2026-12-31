#include <stdlib.h>
#include <dirent.h>
#include <anka/path.h>

struct anka_dir { void *handle; struct dirent *entry; int error; };

int anka_path_limit(void *scope) {
    int n=anka_file_io(21,scope,0,0);
    if(n<1)return -1;
    return n;
}
static void *resolve_checked(void *cwd,const char *path,int *error) {
    int limit=anka_path_limit(cwd);
    int n=0;
    int i=0;
    int status=0;
    char *copy=0;
    if(limit<1){*error=syscall(28,0,0,0);return 0;}
    while(n<limit) {
        if(path[n]==0) {
            copy=malloc(n+1);
            if(copy==0){*error=5;return 0;}
            while(i<=n){copy[i]=path[i];i++;}
            status=anka_file_io(20,cwd,copy,n+1);
            free(copy);
            if(status<0){*error=syscall(28,0,0,0);return 0;}
            void *scope=anka_file_ref(20,cwd);
            if(!scope)*error=syscall(28,0,0,0);
            return scope;
        }
        n++;
    }
    *error=2;
    return 0;
}
void *anka_path_resolve(void *cwd,const char *path) {
    int error=0;
    return resolve_checked(cwd,path,&error);
}
void *anka_path_open(void *cwd,const char *path) {
    void *scope=anka_path_resolve(cwd,path);
    void *file=0;
    if(scope==0)return 0;
    file=anka_file_ref(2,scope);
    anka_file_io(3,scope,0,0);
    return file;
}
static DIR *open_checked(void *cwd,const char *path,int *error) {
    void *scope=resolve_checked(cwd,path,error);
    void *handle=0;
    DIR *stream=0;
    if(scope==0)return 0;
    handle=anka_file_ref(12,scope);
    if(!handle)*error=syscall(28,0,0,0);
    anka_file_io(3,scope,0,0);
    if(handle==0)return 0;
    stream=malloc(sizeof(struct anka_dir));
    if(stream==0){*error=5;anka_file_io(3,handle,0,0);return 0;}
    stream->handle=handle;stream->entry=0;stream->error=0;
    return stream;
}
DIR *anka_opendir_at(void *cwd,const char *path) {
    int error=0;
    return open_checked(cwd,path,&error);
}
/* Preserve the original DR132 status across temporary scope cleanup. */
DIR *anka_opendir_checked(const char *path,int *error) {
    void *cwd=anka_file_ref(path[0]=='/' ? 0 : 40,0);
    if(!cwd){*error=syscall(28,0,0,0);return 0;}
    *error=0;
    return open_checked(cwd,path,error);
}
DIR *opendir(const char *path) {return anka_opendir_at(anka_file_ref(path && path[0]!='/' ? 40 : 0,0),path);}

/* Decode the established DR132 wire bytes; never cast bytes to a pointer. */
unsigned long anka_dir_word(char *bytes,int offset) {
    unsigned long value=0;
    int i=0;
    while(i<8){value=value|((unsigned long)bytes[offset+i]<<(i*8));i++;}
    return value;
}
struct dirent *readdir(DIR *stream) {
    char record[168];
    struct dirent *entry=0;
    int n=0;
    int result=0;
    int i=0;
    if(stream->entry!=0){free(stream->entry);stream->entry=0;}
    /* Reserve the result before advancing the cursor. */
    entry=malloc(sizeof(struct dirent));
    if(entry==0){stream->error=5;return 0;}
    result=anka_file_io(18,stream->handle,record,168);
    if(result<0){stream->error=syscall(28,0,0,0);free(entry);return 0;}
    if(result==0){
        if(syscall(28,3,0,0)!=1)stream->error=6;
        free(entry);return 0;
    }
    n=anka_dir_word(record,32);
    if((result!=168)||(n<1)||(n>128)){stream->error=6;free(entry);return 0;}
    entry->d_ino=anka_dir_word(record,0);
    entry->d_type=anka_dir_word(record,24);
    while(i<n){entry->d_name[i]=record[40+i];i++;}
    entry->d_name[n]=0;stream->entry=entry;return entry;
}
void rewinddir(DIR *stream) {
    if(stream->entry!=0){free(stream->entry);stream->entry=0;}
    if(anka_file_io(17,stream->handle,0,0)<0)stream->error=syscall(28,0,0,0);
    return;
}
int closedir(DIR *stream) {
    int result=anka_file_io(3,stream->handle,0,0);
    if(result<0){stream->error=syscall(28,0,0,0);return -1;}
    if(stream->entry!=0)free(stream->entry);
    free(stream);return 0;
}
int anka_dir_error(DIR *stream){return stream->error;}
void anka_dir_clear_error(DIR *stream){stream->error=0;return;}
