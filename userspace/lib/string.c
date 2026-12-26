/* TC159. This standalone provider spells size_t as the target unsigned long.
 * TC134 algorithms execute in guest C. The three protected compiler
 * intrinsics authenticate spans, compare backing identity, and retain one
 * tokenizer cursor per execution context. No scalar is converted to a pointer.
 * anka_byte_check(p,n,mode): 0 read-span, 1 write-span, 2 read one byte (n=1),
 * 3 write one byte (n=byte). Modes 2/3 check and access in one Fabric borrow.
 * anka_byte_pair(dst,src,dn,sn): 0 disjoint, 1 overlap dst<=src, 2 dst>src.
 * anka_string_state(p,op): 0 get (p=NULL), 1 replace (NULL clears).
 */
void *malloc(int bytes);
void free(void *pointer);

int anka_sfail(){return anka_byte_check(0,1,0);}
/* Only complete physical spans cross the signed service boundary.
 * An upper bound on a search is not an observed span. */
int anka_scount(unsigned long n){
    if(n>9223372036854775807){return anka_sfail();}
    return n;
}
int anka_sadd(int a,int b){
    if((a<0)||(b<0)||(9223372036854775807-a<b)){return anka_sfail();}
    return a+b;
}
int anka_sread(const char *p){return anka_byte_check(p,1,2);}
void anka_swrite(char *p,int byte){anka_byte_check(p,byte&255,3);return;}
int anka_sfold(int byte){if((65<=byte)&&(byte<=90)){return byte+32;}return byte;}
int anka_sorder(int a,int b){if(a<b){return -1;}if(a>b){return 1;}return 0;}
unsigned long strlen(const char *s){
    int i=0;anka_byte_check(s,0,0);
    while(anka_sread(s+i)!=0){i=anka_sadd(i,1);}return i;
}
unsigned long strnlen(const char *s,unsigned long n){
    int i=0;anka_byte_check(s,0,0);
    while(i<n){if(anka_sread(s+i)==0){return i;}i=anka_sadd(i,1);}return i;
}
int anka_scompare(const char *a,const char *b,unsigned long n,int fold){
    int i=0;int x=0;int y=0;
    anka_byte_check(a,0,0);anka_byte_check(b,0,0);
    while(i<n){
        x=anka_sread(a+i);y=anka_sread(b+i);
        if((fold&1)!=0){x=anka_sfold(x);y=anka_sfold(y);}
        if(x!=y){return anka_sorder(x,y);}if(x==0){return 0;}i=anka_sadd(i,1);
    }if((fold&2)!=0){anka_sfail();}return 0;
}
int strcmp(const char *a,const char *b){return anka_scompare(a,b,9223372036854775807,2);}
int strncmp(const char *a,const char *b,unsigned long n){return anka_scompare(a,b,n,0);}
int strcasecmp(const char *a,const char *b){return anka_scompare(a,b,9223372036854775807,3);}
int strncasecmp(const char *a,const char *b,unsigned long n){return anka_scompare(a,b,n,1);}
void *memmove(void *dst,const void *src,unsigned long n){
    anka_scount(n);
    char *d=dst;const char *s=src;int i=0;int direction=anka_byte_pair(dst,src,n,n);
    if(direction==2){i=n;while(0<i){i=i-1;anka_swrite(d+i,anka_sread(s+i));}}
    else{while(i<n){anka_swrite(d+i,anka_sread(s+i));i=i+1;}}
    return dst;
}
void *memcpy(void *dst,const void *src,unsigned long n){
    anka_scount(n);
    if(anka_byte_pair(dst,src,n,n)!=0){anka_sfail();}
    return memmove(dst,src,n);
}
void *memset(void *dst,int byte,unsigned long n){
    anka_scount(n);
    char *d=dst;int i=0;anka_byte_check(dst,n,1);
    while(i<n){anka_swrite(d+i,byte);i=i+1;}return dst;
}
void *memset_explicit(void *dst,int byte,unsigned long n){
    /* Observable, ordered byte-store traps cannot be eliminated as dead stores. */
    return memset(dst,byte,n);
}
int memcmp(const void *a,const void *b,unsigned long n){
    anka_scount(n);
    const char *x=a;const char *y=b;int i=0;int c=0;int d=0;
    anka_byte_check(a,n,0);anka_byte_check(b,n,0);
    while(i<n){c=anka_sread(x+i);d=anka_sread(y+i);if(c!=d){return anka_sorder(c,d);}i=i+1;}
    return 0;
}
void *memchr(const void *s,int byte,unsigned long n){
    const char *p=s;int i=0;anka_scount(n);byte=byte&255;anka_byte_check(s,0,0);
    while(i<n){if(anka_sread(p+i)==byte){return (char *)(p+i);}i=anka_sadd(i,1);}return 0;
}
void *memccpy(void *dst,const void *src,int byte,unsigned long n){
    const char *s=src;char *d=dst;int used=0;int i=0;int found=0;
    anka_scount(n);anka_byte_check(src,0,0);byte=byte&255;
    while((used<n)&&(found==0)){found=anka_sread(s+used)==byte;used=anka_sadd(used,1);}
    if(anka_byte_pair(dst,src,used,used)!=0){anka_sfail();}
    while(i<used){anka_swrite(d+i,anka_sread(s+i));i=i+1;}
    if(found!=0){return d+used;}return 0;
}
char *strcpy(char *dst,const char *src){
    int n=anka_sadd(strlen(src),1);memcpy(dst,src,n);return dst;
}
char *strncpy(char *dst,const char *src,unsigned long n){
    anka_scount(n);
    int len=strnlen(src,n);int read=len;int i=0;
    if(len<n){read=anka_sadd(len,1);}
    if(anka_byte_pair(dst,src,n,read)!=0){anka_sfail();}
    while(i<len){anka_swrite(dst+i,anka_sread(src+i));i=i+1;}
    while(i<n){anka_swrite(dst+i,0);i=i+1;}return dst;
}
char *strncat(char *dst,const char *src,unsigned long n){
    int old=strlen(dst);int len=strnlen(src,n);int read=len;int i=0;
    int total=anka_sadd(anka_sadd(old,len),1);
    if(len<n){read=anka_sadd(len,1);}
    if(anka_byte_pair(dst,src,total,read)!=0){anka_sfail();}
    while(i<len){anka_swrite(dst+old+i,anka_sread(src+i));i=i+1;}
    anka_swrite(dst+old+len,0);return dst;
}
char *strcat(char *dst,const char *src){return strncat(dst,src,9223372036854775807);}
char *strchr(const char *s,int byte){
    int i=0;int c=0;byte=byte&255;
    while(1){c=anka_sread(s+i);if(c==byte){return (char *)(s+i);}if(c==0){return 0;}i=anka_sadd(i,1);}
    return 0;
}
char *strrchr(const char *s,int byte){
    int i=0;int c=0;const char *last=0;byte=byte&255;
    while(1){c=anka_sread(s+i);if(c==byte){last=s+i;}if(c==0){return (char *)last;}i=anka_sadd(i,1);}
    return 0;
}
const char *anka_sfind(const char *s,const char *needle,int fold){
    int i=0;int j=0;int x=0;int y=0;int nl=0;
    anka_byte_check(s,0,0);nl=strlen(needle);if(nl==0){return s;}
    while(1){
        j=0;
        while(0<=j){
            y=anka_sread(needle+j);if(y==0){return s+i;}
            x=anka_sread(s+anka_sadd(i,j));if(x==0){return 0;}
            if((fold&1)!=0){x=anka_sfold(x);y=anka_sfold(y);}
            if(x!=y){j=-1;}else{j=anka_sadd(j,1);}
        }
        i=anka_sadd(i,1);
    }return 0;
}
char *strstr(const char *s,const char *needle){return (char *)anka_sfind(s,needle,0);}
char *strcasestr(const char *s,const char *needle){return (char *)anka_sfind(s,needle,1);}
int anka_smember(const char *set,int n,int c){
    int i=0;while(i<n){if(anka_sread(set+i)==c){return 1;}i=i+1;}return 0;
}
int anka_sspan(const char *s,const char *set,int accept){
    int length=strlen(s);int n=strlen(set);int i=0;int member=0;
    while(i<length){member=anka_smember(set,n,anka_sread(s+i));if(member!=accept){return i;}i=i+1;}
    return i;
}
unsigned long strspn(const char *s,const char *accept){return anka_sspan(s,accept,1);}
unsigned long strcspn(const char *s,const char *reject){return anka_sspan(s,reject,0);}
char *strpbrk(const char *s,const char *accept){
    int i=strcspn(s,accept);if(anka_sread(s+i)==0){return 0;}return (char *)(s+i);
}
char *strtok_r(char *s,const char *delimiters,char **state){
    int n=0;int start=0;int end=0;int c=0;int stop=0;char *result=0;
    anka_byte_check(state,16,4);
    if(s==0){s=*state;}if(s==0){*state=0;return 0;}
    n=strlen(delimiters);
    while(stop==0){
        c=anka_sread(s+start);if(c==0){*state=0;return 0;}
        if(anka_smember(delimiters,n,c)==0){stop=1;}else{start=anka_sadd(start,1);}
    }
    result=s+start;end=anka_sadd(start,1);stop=0;
    while(stop==0){
        c=anka_sread(s+end);
        if((c==0)||(anka_smember(delimiters,n,c)!=0)){stop=1;}else{end=anka_sadd(end,1);}
    }
    if(c==0){*state=0;}else{
        if(anka_byte_pair(s,delimiters,anka_sadd(end,1),anka_sadd(n,1))!=0){anka_sfail();}
        anka_swrite(s+end,0);*state=s+end+1;
    }
    return result;
}
char *strtok(char *s,const char *delimiters){
    char *state=0;char *result=0;
    if(s==0){state=anka_string_state(0,0);}
    result=strtok_r(s,delimiters,&state);
    anka_string_state(state,1);return result;
}
char *strndup(const char *s,unsigned long n){
    int len=strnlen(s,n);int size=anka_sadd(len,1);int i=0;char *dst=malloc(size);
    if(dst==0){return 0;}
    while(i<len){anka_swrite(dst+i,anka_sread(s+i));i=i+1;}anka_swrite(dst+len,0);return dst;
}
char *strdup(const char *s){return strndup(s,9223372036854775807);}
