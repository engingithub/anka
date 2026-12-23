/* Host-only projection diagnostic. This deliberately mocks protected traps,
 * not storage or authority. Guest execution is separate on the laptop. */
#define stat fm_host_stat
#define lstat fm_host_lstat
#define mkdir fm_host_mkdir
#define chmod fm_host_chmod
#define syscall fm_mock_result
int anka_file_io(int,void *,char *,int);
void *anka_file_ref(int,void *);
long fm_mock_result(int,int,int,int);
#include "../userspace/lib/stat.c"
static int error_value;
int *__anka_errno_location(void){return &error_value;}
static int root;
int anka_file_io(int op,void *scope,char *b,int count){return -1;}
void *anka_file_ref(int op,void *scope){return &root;}
long fm_mock_result(int a,int b,int c,int d){return 1;}
int anka_path_limit(void *scope){return 64;}
void *anka_path_resolve(void *scope,const char *path){return 0;}
static void word(char *record,int offset,unsigned long value){
    int i=0;
    while(i<8){record[offset*8+i]=(char)(value>>(8*i));i++;}
}
int main(){
    char bytes[ANKA_METADATA_BYTES]={0};
    struct stat out={0};
    word(bytes,1,7);word(bytes,2,8);word(bytes,3,9);word(bytes,4,10);
    word(bytes,5,1);word(bytes,6,3);word(bytes,7,5);word(bytes,8,1);
    word(bytes,9,42);word(bytes,10,13);word(bytes,11,1);word(bytes,13,999999999);
    word(bytes,14,1);word(bytes,15,23);word(bytes,16,7);
    if(fm_project(bytes,&out)!=0 || !S_ISREG(out.st_mode) || out.st_size!=42 ||
       out.st_dev!=9||out.st_ino!=10||out.st_atime!=0||out.st_mtime!=23||
       out.st_atim.tv_nsec!=999999999||out.st_mtim.tv_nsec!=7)return 1;
    word(bytes,11,0);word(bytes,9,1);
    if(fm_project(bytes,&out)!=-1||errno!=ENOTSUP||out.st_size!=42)return 2;
    word(bytes,11,1);word(bytes,9,9223372036854775808UL);
    if(fm_project(bytes,&out)!=-1||errno!=EOVERFLOW||out.st_size!=42)return 3;
    word(bytes,9,1);word(bytes,16,1000000000);
    if(fm_project(bytes,&out)!=-1||errno!=EOVERFLOW||out.st_size!=42)return 4;
    word(bytes,0,1);word(bytes,8,0);word(bytes,9,0);word(bytes,16,0);
    if(fm_project(bytes,&out)!=0||!S_ISDIR(out.st_mode)||out.st_size!=0)return 5;
    if(chmod("/test",511)!=-1||errno!=ENOTSUP)return 6;
    return 0;
}
