void native_register(void *p,uint64_t n,int writable){struct native_range *r=malloc(sizeof(*r));*r=(struct native_range){p,n,writable,0,ranges};ranges=r;}
static int native_span(void *p,uint64_t n,int write){
    if(n==0)return 0;if(!p)return -1;
    for(struct native_range *r=ranges;r;r=r->next){uintptr_t off=(uintptr_t)p-(uintptr_t)r->p;
        if(off<=r->n){return n<=r->n-off&&(!write||r->writable)?0:-1;}}
    /* Host stack temporaries created by the C library are test-owned. */
    uintptr_t at=(uintptr_t)&p;uintptr_t distance=(uintptr_t)p>at?(uintptr_t)p-at:at-(uintptr_t)p;
    return distance<1048576?0:-1;
}
static void *tc_malloc(int64_t n){if(n<=0)return 0;void *p=calloc(1,(size_t)n);if(p){native_register(p,n,1);ranges->allocation=1;}return p;}
static void tc_free(void *p){if(!p)return;struct native_range **r=&ranges;while(*r){if((*r)->p==p&&(*r)->allocation){struct native_range *old=*r;*r=old->next;free(old);free(p);return;}r=&(*r)->next;}}
static struct native_ref *native_ref(void *p){for(struct native_ref *r=refs;r;r=r->next)if(r==p)return r;return 0;}
static void *tc_anka_stdio_ref(void *p,void *q,int64_t op,int64_t n){(void)q;
    if(op==1||op==6){if(n<0||(uint64_t)n>limits[7]-used)return 0;
        if((op==1&&stream_count>=limits[0])||(op==6&&lease_count>=limits[10]))return 0;
        struct native_ref *r=malloc(sizeof(*r));*r=(struct native_ref){p,n,op==1,0,refs};refs=r;used+=n;
        if(op==1)stream_count++;else lease_count++;return r;}
    if(op==2){struct native_ref *r=native_ref(p);return r&&r->stream&&!r->closed?r->state:0;}
    if(op==11){struct native_args *a=p;if(!a||n<0||(uint64_t)n>=a->count)return 0;return a->args[n].pointer;}
    return 0;
}
static int64_t tc_anka_stdio_io(void *p,void *q,int64_t op,int64_t n){(void)q;
    if(op==0)return n>=0&&n<13?limits[n]:-1;
    if(op==9||op==12)return native_span(p,(uint64_t)n,op==12);
    if(op==10||op==11){struct native_args *a=p;if(!a||n<0||(uint64_t)n>=a->count)return -1;return op==10?a->args[n].kind:a->args[n].value;}
    if(op==3){struct native_ref *r=native_ref(p);if(!r||r->closed||close_fault)return -1;r->closed=1;return 0;}
    if(op==4||op==6){struct native_ref **r=&refs;while(*r){struct native_ref *v=*r;
        if((op==4&&v->stream&&v->closed&&v->state==p)||(op==6&&!v->stream&&v==p)){
            *r=v->next;used-=v->charge;if(v->stream)stream_count--;else lease_count--;free(v);return 0;}r=&v->next;}return -1;}
    return -1;
}
static int64_t tc_anka_byte_pair(void *a,const void *b,int64_t an,int64_t bn){
    if(!an||!bn)return 0;uintptr_t x=(uintptr_t)a,y=(uintptr_t)b;
    return x+(uint64_t)an<=y||y+(uint64_t)bn<=x?0:x<=y?1:2;
}
static int64_t tc_syscall(int64_t op,int64_t field,int64_t a,int64_t b){(void)a;(void)b;return op==28&&field>=0&&field<6?reply[field]:-1;}
static void *tc_anka_file_ref(int64_t op,void *p){return (op==0||op==40)?&file_open:p;}
static int64_t tc_anka_file_io(int64_t op,void *h,void *buffer,int64_t count){
    memset(reply,0,sizeof(reply));if(h!=&file_open||(!file_open&&op!=7)){reply[0]=1;return -1;}
    if(op==22){uint64_t fields[]={3,file_position,file_length,file_revision,file_window};if(count<0||count>4)return -1;return fields[count];}
    if(op==23){if(count<0||(uint64_t)count>file_length)return -1;file_position=count;return 0;}
    if(op==3){if(file_pending)return -1;file_open=0;return 0;}
    if(op==7){if(!file_pending)return -1;reply[1]=1;reply[2]=file_effect_count;reply[4]=file_revision;reply[5]=file_request;file_pending=0;return reply[2];}
    if(count<0||(uint64_t)count>file_window||file_pending)return -1;
    if(op==4){uint64_t n=file_length-file_position;if(n>(uint64_t)count)n=count;memcpy(buffer,file_bytes+file_position,n);file_position+=n;reply[2]=n;reply[3]=n<(uint64_t)count;reply[4]=file_revision;return n;}
    if(op==5){if(write_fault==1){reply[0]=6;return -1;}uint64_t end=file_position+(uint64_t)count;
        if(end>file_length){file_bytes=realloc(file_bytes,end);file_length=end;}
        memcpy(file_bytes+file_position,buffer,count);file_position=end;file_revision++;file_request++;file_effect_count=count;
        reply[1]=1;reply[2]=count;reply[4]=file_revision;reply[5]=file_request;
        if(write_fault==2){file_pending=1;reply[0]=7;reply[1]=2;reply[2]=0;return -1;}return count;}
    return -1;
}
void native_reset(const uint64_t *selected){
    while(ranges){struct native_range *r=ranges;ranges=r->next;if(r->allocation)free(r->p);free(r);}
    while(refs){struct native_ref *r=refs;refs=r->next;free(r);}
    free(file_bytes);file_bytes=0;file_length=0;file_position=0;file_revision=1;file_request=0;file_open=1;file_pending=0;file_window=4;write_fault=0;close_fault=0;
    memcpy(limits,selected,sizeof(limits));used=0;stream_count=0;lease_count=0;resize_fail=0;native_errno=0;native_utf8=0;
    si_streams=0;tc_stdin=0;tc_stdout=0;tc_stderr=0;
}
void native_limit(int i,uint64_t n){if(i>=0&&i<13)limits[i]=n;}
uint64_t native_used(void){return used;}
void *native_handle(void){return &file_open;}
void *native_open(const char *mode){native_register((void*)mode,strlen(mode)+1,0);return tc_fdopen(&file_open,mode);}
void native_seed(const void *p,uint64_t n){file_bytes=realloc(file_bytes,n?n:1);memcpy(file_bytes,p,n);file_length=n;file_position=0;}
uint64_t native_file_size(void){return file_length;}
int64_t native_file_byte(uint64_t i){return i<file_length?file_bytes[i]:-1;}
void native_write_fault(int fault){write_fault=fault;}
void native_close_fault(int fault){close_fault=fault;}
void *native_standard(int index){return index==0?tc_stdin:index==1?tc_stdout:index==2?tc_stderr:0;}
int64_t native_format(char *out,uint64_t size,const char *format,struct native_arg *args,uint64_t count,int64_t utf8){
    struct native_args ap={args,count};native_utf8=utf8;return tc_sf_format(out,size,format,&ap,0,0);
}
