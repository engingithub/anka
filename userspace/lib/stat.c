#include <sys/stat.h>
#include <anka/metadata.h>
#include <anka/path.h>
#include <stdlib.h>
#include <errno.h>
#include <limits.h>

unsigned long anka_metadata_word(const char *record,int word) {
    unsigned long value=0;
    int i=0;
    while(i<8){value=value|((unsigned long)record[word*8+i]<<(i*8));i++;}
    return value;
}
static int fm_error(int status) {
    if(status==1)errno=EACCES;
    else if(status==2)errno=EINVAL;
    else if(status==4)errno=EAGAIN;
    else if(status==5)errno=ENOMEM;
    else errno=EIO;
    return -1;
}
int anka_metadata_path_at(void *scope,const char *path,char *record) {
    if(scope==0||path==0||record==0){errno=EINVAL;return -1;}
    int limit=anka_path_limit(scope);
    int n=0;
    if(limit<1)return fm_error(syscall(28,0,0,0));
    while(n<limit&&path[n]!=0)n++;
    if(n==0||n==limit){errno=EINVAL;return -1;}
    int capacity=n+1;
    if(capacity<ANKA_METADATA_BYTES)capacity=ANKA_METADATA_BYTES;
    char *copy=malloc(capacity);
    if(copy==0){errno=ENOMEM;return -1;}
    int i=0;
    while(i<=n){copy[i]=path[i];i++;}
    int result=anka_file_io(24,scope,copy,n+1);
    int status=syscall(28,0,0,0);
    int missing=syscall(28,3,0,0);
    if(result==ANKA_METADATA_BYTES&&status==0){
        i=0;
        while(i<ANKA_METADATA_BYTES){record[i]=copy[i];i++;}
        free(copy);return 0;
    }
    free(copy);
    if(result==0&&status==0&&missing==1){errno=ENOENT;return -1;}
    return fm_error(status);
}
int anka_metadata_handle(void *handle,char *record) {
    if(handle==0||record==0){errno=EINVAL;return -1;}
    int result=anka_file_io(25,handle,record,ANKA_METADATA_BYTES);
    if(result==ANKA_METADATA_BYTES)return 0;
    return fm_error(syscall(28,0,0,0));
}
int anka_metadata_expect(void *handle,char *record) {
    if(handle==0||record==0){errno=EINVAL;return -1;}
    if(anka_file_io(26,handle,record,ANKA_METADATA_BYTES)==0)return 0;
    return fm_error(syscall(28,0,0,0));
}
/* Validate everything before changing the destination. Native metadata may
 * legitimately lack either clock; never fabricate a time or use revision. */
static int fm_project(char *r,struct stat *out) {
    unsigned long kind=anka_metadata_word(r,0);
    unsigned long realm=anka_metadata_word(r,3);
    unsigned long object=anka_metadata_word(r,4);
    unsigned long extent=anka_metadata_word(r,8);
    unsigned long size=anka_metadata_word(r,9);
    if(out==0){errno=EINVAL;return -1;}
    if(kind>1||realm==0||object==0||anka_metadata_word(r,1)==0||
        anka_metadata_word(r,2)==0||anka_metadata_word(r,5)!=1||
        anka_metadata_word(r,6)==0||anka_metadata_word(r,7)==0||
        anka_metadata_word(r,10)==0){errno=EIO;return -1;}
    if((kind==0&&extent!=1)||(kind==1&&(extent!=0||size!=0))){errno=EIO;return -1;}
    if(size>(unsigned long)LONG_MAX){errno=EOVERFLOW;return -1;}
    if(anka_metadata_word(r,11)!=1||anka_metadata_word(r,14)!=1){errno=ENOTSUP;return -1;}
    unsigned long at=anka_metadata_word(r,12);
    unsigned long an=anka_metadata_word(r,13);
    unsigned long mt=anka_metadata_word(r,15);
    unsigned long mn=anka_metadata_word(r,16);
    if(at>(unsigned long)LONG_MAX||mt>(unsigned long)LONG_MAX||an>=1000000000||mn>=1000000000){errno=EOVERFLOW;return -1;}
    /* The globally unique provisioned realm and monotone DR132 object id
     * are an injective pair for generation 1; no lossy hashing/registry.
     * Mode reports only kind; there is no verified rw hint in this profile.
     */
    out->st_mode=S_IFREG;
    if(kind==1)out->st_mode=S_IFDIR;
    out->st_size=(off_t)size;out->st_dev=realm;out->st_ino=object;
    out->st_atim.tv_sec=(time_t)at;out->st_atim.tv_nsec=(long)an;
    out->st_mtim.tv_sec=(time_t)mt;out->st_mtim.tv_nsec=(long)mn;
    return 0;
}
int anka_stat_at(void *scope,const char *path,struct stat *out) {
    char record[ANKA_METADATA_BYTES];
    if(out==0){errno=EINVAL;return -1;}
    if(anka_metadata_path_at(scope,path,record)!=0)return -1;
    return fm_project(record,out);
}
int stat(const char *path,struct stat *out){return anka_stat_at(anka_file_ref(path && path[0]!='/' ? 40 : 0,0),path,out);}
int lstat(const char *path,struct stat *out){return stat(path,out);}
int anka_fstat(void *handle,struct stat *out) {
    char record[ANKA_METADATA_BYTES];
    if(out==0){errno=EINVAL;return -1;}
    if(anka_metadata_handle(handle,record)!=0)return -1;
    return fm_project(record,out);
}
int chmod(const char *path,mode_t mode){errno=ENOTSUP;return -1;}
/* DR132 mkdir uses delegated scoped mutation; mode is only a request for
 * permission hints, not authority. Reject special/set-id requests rather
 * than apply them. Ordinary search/execute bits are ignored as compatibility
 * hints only; no execute permission is created.
 */
int mkdir(const char *path,mode_t mode) {
    if(path==0||mode>511){errno=ENOTSUP;return -1;}
    void *root=anka_file_ref(path[0]=='/' ? 0 : 40,0);
    if(!root){errno=EACCES;return -1;}
    int limit=anka_path_limit(root);
    if(limit<1)return fm_error(syscall(28,0,0,0));
    int n=0;
    while(n<limit&&path[n]!=0)n++;
    if(n==0||n==limit){errno=EINVAL;return -1;}
    while(n>0&&path[n-1]=='/')n--;
    if(n==0){errno=EINVAL;return -1;}
    int split=n;
    while(split>0&&path[split-1]!='/')split--;
    if(split==n){errno=EINVAL;return -1;}
    char *copy=malloc(n+1);
    if(copy==0){errno=ENOMEM;return -1;}
    int i=0;
    while(i<n){copy[i]=path[i];i++;}
    copy[n]=0;
    void *parent=root;
    if(split!=0){
        char first=copy[split];
        copy[split]=0;
        parent=anka_path_resolve(root,copy);
        copy[split]=first;
    }
    if(parent==0){free(copy);errno=EACCES;return -1;}
    int result=anka_file_io(19,parent,0,0);
    if(result==0)result=anka_file_io(11,parent,copy+split,n-split);
    int status=syscall(28,0,0,0);
    if(split!=0)anka_file_io(3,parent,0,0);
    free(copy);
    if(result!=0)return fm_error(status);
    return 0;
}
