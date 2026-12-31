/* TC209. Expand one component at a time inside the delegated namespace. */
#include <glob.h>
#include <stdlib.h>
#include <anka/glob_internal.h>
#include <anka/path.h>
#include <unistd.h>
#include <errno.h>

struct paths { char **v; size_t n; size_t capacity; };

static void empty_paths(struct paths *p){
    p->v=0;
    p->n=0;
    p->capacity=0;
}

static void release_paths(char **v,size_t n){
    while(n>0){n--;free(v[n]);}
    if(v)free(v);
}

void globfree(glob_t *result){
    if(!result)return;
    release_paths(result->gl_pathv,result->gl_pathc);
    result->gl_pathv=0;
    result->gl_pathc=0;
}

static int failure(int reason){
    errno=reason;
    if(reason==ENOMEM || reason==EOVERFLOW)return GLOB_NOSPACE;
    return GLOB_ABORTED;
}

/* Every vector slot, including the terminator, is a typed pointer cell. */
static int append_path(struct paths *p,const char *base,const char *name,int slash,int limit){
    size_t cap;
    size_t k;
    char **v;
    char *s;
    int i=0;
    int j=0;
    int n;
    while(base[i])i++;
    while(name[j])j++;
    if(i>=limit-slash-j)return failure(E2BIG);
    n=i+j+slash;
    if(p->n+1>=p->capacity){
        cap=p->capacity*2;
        if(!cap)cap=2;
        if(cap>9223372036854775807UL/sizeof(char *))return failure(EOVERFLOW);
        v=malloc(cap*sizeof(char *));
        if(!v)return failure(ENOMEM);
        for(k=0;k<p->n;k++)v[k]=p->v[k];
        if(p->v)free(p->v);
        p->v=v;
        p->capacity=cap;
    }
    s=malloc(n+1);
    if(!s)return failure(ENOMEM);
    for(j=0;j<i;j++)s[j]=base[j];
    j=0;
    while(name[j]){s[i]=name[j];i++;j++;}
    if(slash)s[i]='/';
    s[n]=0;
    p->v[p->n]=s;
    p->n++;
    p->v[p->n]=0;
    return 0;
}

static int path_order(const void *a,const void *b){
    const char *x=*(const char *const *)a;
    const char *y=*(const char *const *)b;
    int i=0;
    while(x[i] && x[i]==y[i])i++;
    return x[i]-y[i];
}

/* Return the offset after a bracket expression, zero for an ordinary '['. */
static int bracket(const char *p,int c,int escape,int *hit){
    int i=1;
    int invert=p[i]=='!' || p[i]=='^';
    int found=0;
    int lo;
    int hi;
    if(invert)i++;
    if(p[i]==']'){found=c==']';i++;}
    while(p[i] && p[i]!=']'){
        if(escape && p[i]==92 && p[i+1])i++;
        lo=p[i];
        hi=lo;
        i++;
        if(p[i]=='-' && p[i+1] && p[i+1]!=']'){
            i++;
            if(escape && p[i]==92 && p[i+1])i++;
            hi=p[i];
            i++;
        }
        if(lo<=c && c<=hi)found=1;
    }
    if(!p[i])return 0;
    *hit=found!=invert;
    return i+1;
}

/* Only the most recent star needs a retry cursor. */
static int matches(const char *p,const char *s,int flags){
    int i=0;
    int j=0;
    int retry=-1;
    int start=0;
    int escape=!(flags&GLOB_NOESCAPE);
    int hit;
    int len;
    if(s[0]=='.' && !(flags&GLOB_PERIOD) && p[0]!='.' &&
       !(escape && p[0]==92 && p[1]=='.'))return 0;
    while(s[j]){
        if(p[i]=='*'){i++;retry=i;start=j;continue;}
        len=0;
        hit=0;
        if(p[i]=='[')len=bracket(p+i,s[j],escape,&hit);
        if(!len){
            len=1;
            hit=p[i]=='?' || p[i]==s[j];
            if(escape && p[i]==92){hit=p[i+1]==s[j];len=2;}
        }
        if(hit){i+=len;j++;continue;}
        if(retry<0)return 0;
        i=retry;
        start++;
        j=start;
    }
    while(p[i]=='*')i++;
    return p[i]==0;
}

/* Unquote literal components without requiring enumeration authority. */
static int component(const char *p,char *plain,int flags){
    int i=0;
    int j=0;
    int hit=0;
    int escape=!(flags&GLOB_NOESCAPE);
    while(p[i]){
        if(p[i]=='*' || p[i]=='?')return 1;
        if(p[i]=='[' && bracket(p+i,0,escape,&hit))return 1;
        if(p[i]==92 && escape){
            i++;
            if(!p[i])return -1;
        }
        plain[j]=p[i];
        j++;
        i++;
    }
    plain[j]=0;
    return 0;
}

static int enumerate(struct paths *out,const char *base,const char *part,
                     int slash,int flags,int limit,int (*report)(const char *,int)){
    const char *path=base;
    int status=0;
    int rc=0;
    int reason=EIO;
    int stop=0;
    int opened=0;
    DIR *dir;
    struct dirent *entry;
    if(!base[0])path=".";
    dir=anka_opendir_checked(path,&status);
    if(dir){
        opened=1;
        while((entry=readdir(dir))!=0){
            if(slash && entry->d_type!=1)continue;
            if(!matches(part,entry->d_name,flags))continue;
            rc=append_path(out,base,entry->d_name,
                           slash || ((flags&GLOB_MARK) && entry->d_type==1),limit);
            if(rc)break;
        }
        status=anka_dir_error(dir);
        if(closedir(dir))return failure(EIO);
        if(rc || !status)return rc;
    }
    if(status==1)reason=EACCES;
    if(status==2)reason=EINVAL;
    if(status==4){
        reason=EAGAIN;
        if(!opened && access(path,F_OK))reason=errno;
    }
    if(status==5)return failure(ENOMEM);
    if(report)stop=report(path,reason);
    if(stop || (flags&GLOB_ERR) || reason==EIO || reason==EAGAIN || reason==ENOMEM)return failure(reason);
    return 0;
}

static int literal(struct paths *out,const char *base,const char *name,
                   int slash,int last,int flags,int limit){
    int rc=append_path(out,base,name,slash,limit);
    char *s;
    if(rc || !last)return rc;
    s=out->v[out->n-1];
    if(access(s,F_OK)){
        if(errno!=ENOENT)return failure(errno);
        out->n--;
        free(s);
        out->v[out->n]=0;
    }else if(!slash && (flags&GLOB_MARK)){
        if(access(s,X_OK)){
            if(errno==EACCES)return 0;
            return failure(errno);
        }
        out->n--;
        free(s);
        out->v[out->n]=0;
        return append_path(out,base,name,1,limit);
    }
    return 0;
}

static int expand(char *pattern,int flags,int (*report)(const char *,int),
                  struct paths *out,int limit,int length){
    struct paths scratch;
    struct paths *from=out;
    struct paths *to=&scratch;
    struct paths *swap;
    char *plain=malloc(length+1);
    int i=0;
    int start;
    int slash;
    int kind;
    int next;
    int rc=0;
    size_t k;
    if(!plain)return failure(ENOMEM);
    empty_paths(to);
    while(pattern[i]=='/')i++;
    if(length && i==length && access("/",F_OK)){free(plain);return failure(errno);}
    if(length)rc=append_path(from,"","",i!=0,limit);
    while(!rc && pattern[i] && from->n){
        start=i;
        while(pattern[i] && pattern[i]!='/')i++;
        slash=pattern[i]=='/';
        next=i;
        while(pattern[next]=='/')next++;
        pattern[i]=0;
        kind=component(pattern+start,plain,flags);
        for(k=0;k<from->n && !rc;k++){
            if(kind==1)rc=enumerate(to,from->v[k],pattern+start,slash,flags,limit,report);
            if(!kind)rc=literal(to,from->v[k],plain,slash,next==length,flags,limit);
        }
        if(slash)pattern[i]='/';
        i=next;
        release_paths(from->v,from->n);
        empty_paths(from);
        swap=from;
        from=to;
        to=swap;
    }
    free(plain);
    if(from!=out){
        out->v=from->v;
        out->n=from->n;
        out->capacity=from->capacity;
    }
    if(!rc && !out->n){
        if(flags&GLOB_NOCHECK)return append_path(out,"",pattern,0,limit);
        return GLOB_NOMATCH;
    }
    return rc;
}

int glob(const char *pattern,int flags,int (*errfunc)(const char *,int),glob_t *result){
    struct paths out;
    int saved=errno;
    int limit;
    int length=0;
    int rc;
    char *copy;
    if(!result)return failure(EINVAL);
    result->gl_pathc=0;
    result->gl_pathv=0;
    if(!pattern || (flags & ~(GLOB_ERR|GLOB_NOCHECK|GLOB_NOSORT|GLOB_NOESCAPE|GLOB_PERIOD|GLOB_MARK)))
        return failure(EINVAL);
    limit=anka_path_limit(anka_file_ref(0,0));
    if(limit<1)return failure(EACCES);
    while(length<limit && anka_byte_check(pattern+length,1,2))length++;
    if(length==limit)return failure(E2BIG);
    copy=malloc(length+1);
    if(!copy)return failure(ENOMEM);
    for(rc=0;rc<=length;rc++)copy[rc]=pattern[rc];
    empty_paths(&out);
    rc=expand(copy,flags,errfunc,&out,limit,length);
    free(copy);
    if(rc){
        release_paths(out.v,out.n);
        if(rc==GLOB_NOMATCH)errno=saved;
        return rc;
    }
    if(!(flags&GLOB_NOSORT) && out.n>1)qsort(out.v,out.n,sizeof(char *),path_order);
    result->gl_pathv=out.v;
    result->gl_pathc=out.n;
    errno=saved;
    return 0;
}
