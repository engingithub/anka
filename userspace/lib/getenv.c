/* TC192. Launch data is a private read-only sequence of NAME=VALUE
   strings followed by an empty string. No dependency on stdin or host libc. */
#include <stdlib.h>
#include <errno.h>

struct env_entry {
    char *assignment;
    struct env_entry *next;
};
static struct env_entry *overrides=0;

static int name_length(const char *s){
    int n=0;
    while(s[n]!=0 && s[n]!='=')n++;
    return n;
}
static int matches(const char *entry,const char *name,int n){
    int i=0;
    while(i<n){
        if(entry[i]!=name[i])return 0;
        i++;
    }
    return entry[n]=='=';
}
char *getenv(const char *name){
    int n;
    char *p;
    struct env_entry *e=overrides;
    if(name==0)return 0;
    n=name_length(name);
    if(n==0 || name[n]!=0)return 0;
    while(e!=0){
        p=e->assignment;
        if(matches(p,name,n))return p+n+1;
        e=e->next;
    }
    p=anka_string_state(0,2);
    if(p==0)return 0;
    while(*p!=0){
        if(matches(p,name,n))return p+n+1;
        while(*p!=0)p++;
        p++;
    }
    return 0;
}

int putenv(char *assignment){
    int n;
    struct env_entry *e=overrides;
    if(assignment==0){errno=EINVAL;return -1;}
    /* Retaining writable or stack-backed strings would break the lifetime
       and immutability contract. Require the start of a process literal. */
    if(anka_byte_check(assignment,0,5)!=1){errno=EINVAL;return -1;}
    n=name_length(assignment);
    if(n==0 || assignment[n]!='='){errno=EINVAL;return -1;}
    while(e!=0){
        if(matches(e->assignment,assignment,n)){
            e->assignment=assignment;
            return 0;
        }
        e=e->next;
    }
    e=malloc(sizeof(struct env_entry));
    if(e==0){errno=ENOMEM;return -1;}
    e->assignment=assignment;
    e->next=overrides;
    overrides=e;
    return 0;
}
