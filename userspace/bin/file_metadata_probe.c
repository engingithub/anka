#include <sys/stat.h>
#include <anka/metadata.h>
#include <anka/path.h>
#include <errno.h>
#include "../lib/dirent.c"
#include "../lib/errno.c"
#include "../lib/stat.c"
int main(){
    void *root=anka_file_ref(0,0);
    char path[2]="f";
    char observed[ANKA_METADATA_BYTES];
    char retained[ANKA_METADATA_BYTES];
    struct stat a;
    struct stat b;
    if(sizeof(struct stat)!=64||sizeof(time_t)!=8||sizeof(off_t)!=8)return 1;
    if(mkdir("/d",448)!=0)return 2;
    if(stat("/d",&a)!=0||!S_ISDIR(a.st_mode)||a.st_size!=0)return 3;
    if(lstat("/d/.",&b)!=0||a.st_ino!=b.st_ino||a.st_dev!=b.st_dev)return 4;
    if(anka_file_io(19,root,0,0)!=0||anka_file_io(12,root,path,1)!=0)return 5;
    if(anka_metadata_path_at(root,"/f",observed)!=0)return 6;
    void *first=anka_path_open(root,"/f");
    void *second=anka_path_open(root,"/f");
    if(first==0||second==0)return 7;
    if(anka_fstat(first,&a)!=0||!S_ISREG(a.st_mode)||a.st_size!=0||a.st_atime!=0||a.st_mtime!=0)return 8;
    if(anka_metadata_expect(first,observed)!=0)return 9;
    char data[1]="x";
    if(anka_file_io(5,first,data,1)!=1)return 10;
    if(anka_metadata_handle(second,retained)!=0)return 11;
    if(anka_metadata_word(retained,7)!=anka_metadata_word(observed,7)||anka_metadata_word(retained,9)!=0)return 12;
    if(stat("/f",&b)!=0||b.st_size!=1||a.st_ino!=b.st_ino||a.st_dev!=b.st_dev)return 13;
    if(anka_metadata_expect(second,observed)!=0||anka_file_io(5,second,data,1)>=0)return 14;
    if(anka_metadata_expect(first,observed)!=0||anka_file_io(5,first,data,1)>=0)return 15;
    if(chmod("/f",511)!=-1||errno!=ENOTSUP)return 16;
    if(stat("/missing",&b)!=-1||errno!=ENOENT||b.st_size!=1)return 17;
    if(anka_file_io(3,first,0,0)!=0||anka_file_io(3,second,0,0)!=0)return 18;
    return 42;
}
