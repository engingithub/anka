/* TC187 nano file descriptors. Only TC145 owns an open file token.
 * Directory operations use the process delegation and exact component bytes. */
#include <fcntl.h>
#include <unistd.h>
#include <anka/fd.h>
#include <anka/stdio_internal.h>
#include <anka/path.h>
#include <limits.h>
#undef fdopen

int si_register_fd(FILE *file,int number,int flags,int append);
int si_flags(int number);
FILE *si_descriptor(int number,int attach);

static int serial=2;
static int tty=-1;
static int busy;
static anka_tty_driver terminal;
static int driver(int op,int n,int arg){
    int result;
    if(busy || terminal==0)return si_fail(ENOTTY);
    busy=1;
    result=terminal(op,n,arg);
    busy=0;
    if(result<0)return si_fail(ENOTTY);
    return result;
}
int anka_fd_terminal(anka_tty_driver fn){
    if(busy || tty>=0 || (terminal!=0 && fn!=0))return si_fail(EAGAIN);
    terminal=fn;
    return 0;
}
static int is_terminal(int n){return n>=0 && (n<=2 || n==tty);}
int isatty(int n){
    if(is_terminal(n) && driver(ANKA_TTY_QUERY,n,0)==1)return 1;
    errno=(is_terminal(n) || si_flags(n)>=0) ? ENOTTY : EBADF;
    return 0;
}
int dup2(int n,int target){
    if(n<0 || n!=tty)return si_fail(EBADF);
    if(n==target)return n;
    if(target!=STDIN_FILENO)return si_fail(ENOTSUP);
    if(driver(ANKA_TTY_RECONNECT,n,0)!=0)return -1;
    return target;
}
int fcntl(int n,int cmd,int arg){
    int flags;
    if(cmd!=F_GETFL && cmd!=F_SETFL)return si_fail(EINVAL);
    if(is_terminal(n)){
        flags=driver(ANKA_TTY_GET,n,0);
        if(flags!=0 && flags!=O_NONBLOCK)return si_fail(ENOTTY);
        if(cmd==F_GETFL)return flags;
        if(arg!=0 && arg!=O_NONBLOCK)return si_fail(ENOTSUP);
        return driver(ANKA_TTY_SET,n,arg);
    }
    flags=si_flags(n);
    if(flags<0)return si_fail(EBADF);
    if(cmd==F_GETFL)return flags;
    return arg==flags ? 0 : si_fail(ENOTSUP);
}
static int file_error(void){
    int status=syscall(28,0,0,0);
    if(status==1)return si_fail(EACCES);
    if(status==2)return si_fail(EINVAL);
    if(status==4)return si_fail(EAGAIN);
    if(status==5)return si_fail(ENOMEM);
    return si_fail(EIO);
}
static int tty_name(const char *path){
    const char *name="/dev/tty";
    int i=0;
    while(name[i]!=0){if(path[i]!=name[i])return 0;i++;}
    return path[i]==0;
}
/* Parent is held across lookup, optional mutation, and acquisition.
 * Recheck the exact create revision before consuming the staged lookup. */
static int acquire(void *parent,char *name,int n,int flags,void **out){
    int revision;
    void *scope;
    void *handle;
    if(anka_file_io(19,parent,0,0)<0)return file_error();
    revision=syscall(28,4,0,0);
    if(anka_file_io(10,parent,name,n)<0)return file_error();
    if(syscall(28,4,0,0)!=revision)return si_fail(EAGAIN);
    if(syscall(28,3,0,0)){
        if(flags<0 || !(flags&O_CREAT))return si_fail(ENOENT);
        if(anka_file_io(12,parent,name,n)<0)return file_error();
        revision=syscall(28,4,0,0);
        if(anka_file_io(10,parent,name,n)<0)return file_error();
        if(syscall(28,3,0,0) || syscall(28,4,0,0)!=revision)return si_fail(EAGAIN);
    }else{
        if(flags>=0 && (flags&O_EXCL))return si_fail(EEXIST);
        if(flags<0){
            if(anka_file_io(13,parent,name,n)<0)return file_error();
            return 0;
        }
    }
    scope=anka_file_ref(10,parent);
    if(scope==0)return file_error();
    handle=anka_file_ref(2,scope);
    if(handle==0)file_error();
    anka_file_io(3,scope,0,0);
    if(handle==0)return -1;
    *out=handle;
    return 0;
}
static int path_op(const char *path,int flags,void **out){
    void *root=anka_file_ref(0,0);
    void *parent=root;
    int limit=anka_path_limit(root);
    int n=0;
    int split=0;
    int result;
    char *copy;
    if(path==0 || limit<1)return si_fail(EINVAL);
    while(n<limit){
        if(si_span(path+n,1,0)<0)return -1;
        if(!path[n])break;
        if(path[n]=='/')split=n+1;
        n++;
    }
    if(n==limit || n==split || n-split>128)return si_fail(EINVAL);
    if(path[split]=='.' && (n==split+1 || (n==split+2 && path[split+1]=='.')))return si_fail(EINVAL);
    copy=malloc(n+1);
    if(copy==0)return si_fail(ENOMEM);
    int i=0;
    while(i<=n){copy[i]=path[i];i++;}
    if(split){
        char first=copy[split];
        copy[split]=0;
        parent=anka_path_resolve(root,copy);
        copy[split]=first;
        if(parent==0){free(copy);return file_error();}
    }
    result=acquire(parent,copy+split,n-split,flags,out);
    if(split)anka_file_io(3,parent,0,0);
    free(copy);
    return result;
}
int unlink(const char *path){return path_op(path,-1,0);}
int anka_open3(const char *path,int flags,unsigned long mode){
    int access=flags&3;
    void *h=0;
    FILE *stream;
    if(busy)return si_fail(EAGAIN);
    if(path==0 || (flags&~63) || access==3 || mode>511 ||
       ((flags&O_EXCL) && !(flags&O_CREAT)) ||
       ((flags&O_TRUNC) && (flags&O_APPEND)) ||
       (access==O_RDONLY && (flags&(O_CREAT|O_TRUNC|O_APPEND))))return si_fail(EINVAL);
    if(serial==INT_MAX)return si_fail(EOVERFLOW);
    if(tty_name(path)){
        if(flags!=O_RDONLY)return si_fail(ENOTSUP);
        if(tty>=0)return si_fail(EAGAIN);
        if(driver(ANKA_TTY_OPEN,serial+1,0)!=0)return -1;
        serial++;tty=serial;return tty;
    }
    if(path_op(path,flags,&h)<0)return -1;
    if(access==O_RDONLY)stream=fdopen(h,"rb");
    else if(access==O_WRONLY)stream=fdopen(h,"wb");
    else stream=fdopen(h,"r+b");
    if(stream==0){anka_file_io(3,h,0,0);return -1;}
    if(si_register_fd(stream,serial+1,flags&(3|O_APPEND),(flags&O_APPEND)!=0)<0){
        fclose(stream);return -1;
    }
    if((flags&O_TRUNC) && anka_file_io(27,h,0,0)<0){
        file_error();fclose(stream);return -1;
    }
    if((flags&O_APPEND) && fseek(stream,0,SEEK_END)<0){fclose(stream);return -1;}
    serial++;
    return serial;
}
int anka_open2(const char *path,int flags){
    if(flags&O_CREAT)return si_fail(EINVAL);
    return anka_open3(path,flags,0);
}
FILE *anka_fdopen(int fd,const char *mode){
    int flags=si_flags(fd);
    int i=1;
    int binary=0;
    int plus=0;
    int access;
    if(flags<0){errno=EBADF;return 0;}
    if(mode==0 || (mode[0]!='r' && mode[0]!='w' && mode[0]!='a')){errno=EINVAL;return 0;}
    while(mode[i]){
        if(mode[i]=='+' && !plus)plus=1;
        else if(mode[i]=='b' && !binary)binary=1;
        else {errno=EINVAL;return 0;}
        i++;
    }
    access=plus ? O_RDWR : (mode[0]=='r' ? O_RDONLY : O_WRONLY);
    if(access!=(flags&3) || ((mode[0]=='a')!=((flags&O_APPEND)!=0))){errno=EACCES;return 0;}
    return si_descriptor(fd,1);
}
int close(int fd){
    FILE *f;
    if(fd>=0 && fd==tty){
        if(driver(ANKA_TTY_RELEASE,fd,0)!=0)return -1;
        tty=-1;return 0;
    }
    f=si_descriptor(fd,0);
    if(f==0)return si_fail(EBADF);
    return fclose(f);
}
ssize_t read(int fd,void *dest,size_t bytes){
    FILE *f=si_descriptor(fd,0);
    size_t got;
    if(f==0 || (si_flags(fd)&3)==O_WRONLY)return si_fail(EBADF);
    if(!bytes)return 0;
    if(bytes>SI_MAX || si_span(dest,bytes,1)<0)return si_fail(EINVAL);
    got=fread(dest,1,bytes,f);
    if(!got && ferror(f))return -1;
    return got;
}
int futimens(int fd,const struct timespec *times){
    /* FM150 has no trusted timestamp mutation operation. */
    if(si_flags(fd)<0)return si_fail(EBADF);
    return si_fail(ENOTSUP);
}
static unsigned long sequence;
int mkstemps(char *path,int suffix){
    const char *digits="0123456789abcdefghijklmnopqrstuvwxyz";
    int n=0;
    int i;
    int fd;
    int limit=anka_path_limit(anka_file_ref(0,0));
    if(!path || suffix<0)return si_fail(EINVAL);
    while(n<limit && path[n])n++;
    if(n>=limit || suffix>n-6)return si_fail(EINVAL);
    i=n-suffix;
    while(i<n){if(path[i]=='/')return si_fail(EINVAL);i++;}
    n-=suffix;
    i=n-6;
    while(i<n){if(path[i]!='X')return si_fail(EINVAL);i++;}
    if(si_span(path+n-6,6,1)<0)return -1;
    /* Only exclusive creation grants the name. Predictability confers no
       rights. Only a confirmed collision allows another candidate. */
    int work=si_limit(SI_WORK);
    while(work>0){
        if(sequence>=2176782336UL)return si_fail(EOVERFLOW);
        unsigned long value=sequence;
        sequence++;
        while(i>n-6){i--;path[i]=digits[value%36];value/=36;}
        fd=anka_open3(path,O_CREAT|O_EXCL|O_RDWR,384);
        if(fd>=0)return fd;
        while(i<n){path[i]='X';i++;}
        if(errno!=EEXIST)return -1;
        work--;
    }
    return si_fail(EAGAIN);
}
int mkstemp(char *path){return mkstemps(path,0);}

/* TC203. File I/O operations 32..39 carry the three access bits. Copy
 * literals and caller bytes into a bounded, plain guest transfer buffer. */
int access(const char *path,int mode){
    void *root;
    int limit;
    int n=0;
    int i=0;
    int result;
    char *copy;
    if(!path || mode<0 || mode>(R_OK|W_OK|X_OK))return si_fail(EINVAL);
    root=anka_file_ref(0,0);
    if(!root)return si_fail(EACCES);
    limit=anka_path_limit(root);
    if(limit<1)return file_error();
    while(n<limit){
        if(si_span(path+n,1,0)<0)return -1;
        if(!path[n])break;
        n++;
    }
    if(!n)return si_fail(ENOENT);
    if(n==limit)return si_fail(EINVAL);
    copy=malloc(n+1);
    if(!copy)return si_fail(ENOMEM);
    while(i<=n){copy[i]=path[i];i++;}
    result=anka_file_io(32+mode,root,copy,n+1);
    if(result<0)result=file_error();
    else if(syscall(28,3,0,0))result=si_fail(ENOENT);
    else if(result!=0)result=si_fail(EIO);
    free(copy);
    return result;
}
