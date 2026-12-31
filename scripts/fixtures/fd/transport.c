/* Host-only, one file at a time. Each open pins independent bytes.
 * Deliberately tiny windows exercise multi-transfer reads and flushes. */
static int root,scope,exists;
static char name[129];
static uint64_t revision=1;
struct pin { char data[32]; int pos,len,version; };
static struct pin head;
static void *tc_anka_file_ref(int64_t op,void *p){
    if(op==0||op==40)return &root;
    if(op==10 && p==&root)return &scope;
    if(op!=2 || p!=&scope)return 0;
    struct pin *h=malloc(sizeof(*h));
    *h=head;h->pos=0;
    return h;
}
static int64_t tc_anka_file_io(int64_t op,void *p,void *b,int64_t n){
    memset(reply,0,sizeof(reply));
    if(p==&root){
        if(op==21)return 256;
        if(op==19){reply[4]=revision;return 0;}
        if(n<1 || n>128)return -1;
        if(op==10){reply[4]=revision;reply[3]=!exists||strlen(name)!=(size_t)n||memcmp(name,b,n);return 0;}
        if(op==12 && !exists){
            memcpy(name,b,n);name[n]=0;exists=1;memset(&head,0,sizeof(head));
            reply[4]=++revision;reply[1]=1;return 0;
        }
        if(op==13 && exists){exists=0;revision++;reply[1]=1;return 0;}
        return -1;
    }
    if(op==3){if(p!=&scope)free(p);return 0;}
    struct pin *h=p;
    if(op==22){int v[]={3,h->pos,h->len,h->version,2};return n>=0&&n<=4?v[n]:-1;}
    if(op==23 && n>=0 && n<=h->len){h->pos=n;return 0;}
    if(op==4 && n>=0 && n<=2){
        if(n>h->len-h->pos)n=h->len-h->pos;
        memcpy(b,h->data+h->pos,n);h->pos+=n;reply[3]=n==0;reply[2]=n;return n;
    }
    if(h->version!=head.version)return -1;
    if(op==27){h->pos=0;h->len=0;}
    else if(op==5 && n>0 && n<=2 && h->pos+n<=32){
        memcpy(h->data+h->pos,b,n);h->pos+=n;if(h->pos>h->len)h->len=h->pos;
    }else return -1;
    h->version++;head=*h;reply[1]=1;reply[2]=n;return n;
}
int64_t tc_anka_path_limit(void *r){return r==&root?256:-1;}
void *tc_anka_path_resolve(void *r,const char *path){return r==&root&&!strcmp(path,"/")?r:0;}
int main(void){
    uint64_t selected[]={2,8,1024,2048,10,10,8192,4096,10,2,4,2,1};
    memcpy(limits,selected,sizeof(selected));
    int result=tc_main();
    if(result==42 && (refs || used || exists || ranges))return 99;
    return result;
}
