#include <anka/file.h>
#include <anka/directory.h>
#include <anka/path.h>
#include <dirent.h>
#include <stdlib.h>
#include "../lib/dirent.c"

int main(){
    void *root=anka_file_scope();
    void *path=0;
    DIR *a=0;
    DIR *b=0;
    struct dirent *first=0;
    struct dirent *other=0;
    typedef int Row[3];
    Row values[2]={{1,2,3},{4,5,42}};
    Row *p=&values[1];
    if(sizeof(values)!=48 || (*p)[2]!=42)return 1;
    if(anka_directory_refresh(root)!=0)return 2;
    if(anka_directory_mkdir(root,"left")!=0)return 3;
    if(anka_directory_refresh(root)!=0)return 4;
    if(anka_directory_mkdir(root,"right")!=0)return 5;
    path=anka_path_resolve(root,"///left/../right/./");
    if(path==0)return 6;
    if(anka_file_close(path)!=0)return 7;
    a=opendir("/");b=opendir(".");
    if(a==0 || b==0)return 8;
    first=readdir(a);other=readdir(b);
    if(first==0 || other==0)return 9;
    if(first->d_ino!=other->d_ino)return 10;
    if(first->d_name[0]!='l' || first->d_name[4]!=0)return 11;
    other=readdir(b);
    if(other==0 || first->d_name[0]!='l')return 12;
    first=readdir(a);
    if(first==0 || first->d_ino!=other->d_ino)return 13;
    if(readdir(a)!=0 || anka_dir_error(a)!=0)return 14;
    rewinddir(a);
    if(anka_dir_error(a)!=0 || readdir(a)==0)return 15;
    if(closedir(a)!=0 || closedir(b)!=0)return 16;
    return 42;
}
