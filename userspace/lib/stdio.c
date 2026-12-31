/* TC145 guest stream algorithms. File effects use TC139/GF130 exclusively. */
#include <anka/stdio_internal.h>
#include <anka/path.h>
FILE *stdin=0;
FILE *stdout=0;
FILE *stderr=0;
struct si_stream {
    void *handle; void *scope; FILE *token; void *lease;
    char *buffer; char *push; struct si_stream *next;
    size_t capacity; size_t dirty; size_t pushed; size_t window;
    unsigned long request; unsigned long pending; unsigned long revision;
    int read; int write; int phase; int eof; int error;
    int descriptor; int flags; int attached; int append;
    int started; int mode; int external; int closed; int locks;
};
struct si_stream *si_streams=0;
int si_limit(int index){return anka_stdio_io(0,0,0,index);}
int si_fail(int error){errno=error;return -1;}
int si_span(const void *p,size_t n,int write){
    if(n>SI_MAX)return si_fail(ERANGE);
    if(anka_stdio_io(p,0,9+3*write,n)<0)return si_fail(EINVAL);
    return 0;
}
struct si_stream *si_lookup(FILE *file){
    struct si_stream *s=anka_stdio_ref(file,0,2,0);
    if(s==0){errno=EINVAL;return 0;}
    return s;
}
int si_mode(const char *mode,int attaching){
    int i=0;int c=0;int result=0;int plus=0;int binary=0;
    if(si_span(mode,1,0)<0)return 0;
    c=mode[0];if(c=='r')result=1;
    if((c=='w')&&attaching)result=2;
    if(result==0){errno=EINVAL;return 0;}
    i=1;
    while(i<4){if(si_span(mode+i,1,0)<0)return 0;c=mode[i];
        if(c==0)return result;
        if((c=='+')&&!plus){plus=1;result=3;}
        else if((c=='b')&&!binary)binary=1;
        else {errno=EINVAL;return 0;}
        i++;
    }
    errno=EINVAL;return 0;
}
int __anka_stdio_bufsiz(void){return si_limit(SI_BUFFER);}
FILE *fdopen(void *handle,const char *mode){
    int rights=si_mode(mode,1);int actual=0;int window=0;int cap=0;int push=0;
    struct si_stream *s=0;FILE *token=0;void *lease=0;char *buffer=0;char *back=0;
    if(rights==0)return 0;
    actual=anka_file_io(22,handle,0,0);window=anka_file_io(22,handle,0,4);
    if((actual<0)||(window<=0)||((actual&rights)!=rights)){errno=EINVAL;return 0;}
    cap=si_limit(SI_BUFFER);push=si_limit(SI_PUSHBACK);
    if((cap<0)||(push<1)){errno=E2BIG;return 0;}
    if(window>si_limit(SI_TRANSFER))window=si_limit(SI_TRANSFER);
    if((window<1)||(cap>=SI_MAX-push)){errno=E2BIG;return 0;}
    lease=anka_stdio_ref(0,0,6,cap+1+push);if(lease==0){errno=ENOMEM;return 0;}
    s=malloc(sizeof(struct si_stream));buffer=malloc(cap+1);back=malloc(push);
    if((s==0)||(buffer==0)||(back==0)){
        if(s!=0)free(s);if(buffer!=0)free(buffer);if(back!=0)free(back);
        anka_stdio_io(lease,0,6,0);errno=ENOMEM;return 0;
    }
    s->handle=handle;s->scope=anka_file_ref(0,0);s->lease=lease;s->buffer=buffer;s->push=back;
    s->capacity=cap;s->dirty=0;s->pushed=0;s->window=window;s->request=0;s->pending=0;s->revision=0;
    s->read=rights&1;s->write=(rights&2)!=0;s->phase=0;s->eof=0;s->error=0;
    s->descriptor=0;s->flags=0;s->attached=0;s->append=0;
    s->started=0;s->mode=_IOFBF;s->external=0;s->closed=0;s->locks=0;s->next=si_streams;
    token=anka_stdio_ref(s,0,1,sizeof(struct si_stream));
    if(token==0){free(buffer);free(back);free(s);anka_stdio_io(lease,0,6,0);errno=ENOMEM;return 0;}
    s->token=token;si_streams=s;return token;
}
FILE *anka_fopen_at(void *scope,const char *path,const char *mode){
    void *h=0;FILE *s=0;if(si_mode(mode,0)==0)return 0;
    h=anka_path_open(scope,path);if(h==0){errno=EINVAL;return 0;}
    s=fdopen(h,mode);if(s==0)anka_file_io(3,h,0,0);return s;
}
FILE *fopen(const char *path,const char *mode){return anka_fopen_at(anka_file_ref(path && path[0]!='/' ? 40 : 0,0),path,mode);}
int anka_stdio_bind(int number,FILE *stream){
    struct si_stream *s=si_lookup(stream);if(s==0)return -1;
    if((number<0)||(number>2)||((number==0)&&!s->read)||((number!=0)&&!s->write))return si_fail(EINVAL);
    if(number==0)stdin=stream;if(number==1)stdout=stream;if(number==2)stderr=stream;return 0;
}
int si_error(struct si_stream *s,int error){s->error=1;return si_fail(error);}
int si_flush_work(struct si_stream *s,size_t *work){
    size_t n=0;size_t i=0;int result=0;int status=0;int effect=0;int revision=0;char *snapshot=0;void *lease=0;
    if(s->request!=0)return si_error(s,EINVAL);
    while(s->dirty!=0){
        n=s->dirty;if(n>s->window)n=s->window;
        if((s->dirty>*work)||(si_span(s->buffer,s->dirty,1)<0))return si_error(s,E2BIG);*work-=s->dirty;
        /* The pinned extent and the current-head check on publication
           prevent a stale appender from overwriting another writer. */
        if(s->append){
            int end=anka_file_io(22,s->handle,0,2);
            if(end<0 || anka_file_io(23,s->handle,0,end)<0)return si_error(s,EIO);
        }
        revision=anka_file_io(22,s->handle,0,3);if(revision<0)return si_error(s,EINVAL);s->revision=revision;
        snapshot=0;lease=0;
        if(s->external){
            if(s->dirty>*work)return si_error(s,E2BIG);*work-=s->dirty;
            lease=anka_stdio_ref(0,0,6,s->capacity+si_limit(SI_PUSHBACK));if(lease==0)return si_error(s,ENOMEM);
            snapshot=malloc(s->capacity);if(snapshot==0){anka_stdio_io(lease,0,6,0);return si_error(s,ENOMEM);}
            i=0;while(i<s->dirty){snapshot[i]=s->buffer[i];i++;}
        }
        result=anka_file_io(5,s->handle,s->buffer,n);
        status=syscall(28,0,0,0);effect=syscall(28,1,0,0);
        if(effect==2){s->request=syscall(28,5,0,0);s->pending=n;
            if(snapshot!=0){anka_stdio_io(s->lease,0,6,0);s->lease=lease;s->buffer=snapshot;s->external=0;}
            return si_error(s,EINVAL);}
        if(snapshot!=0){free(snapshot);anka_stdio_io(lease,0,6,0);}
        if((status!=0)||(effect!=1)||(result!=n)||(syscall(28,2,0,0)!=n))return si_error(s,EINVAL);
        i=n;while(i<s->dirty){s->buffer[i-n]=s->buffer[i];i++;}
        s->dirty-=n;
    }
    if(s->phase==2)s->phase=0;
    return 0;
}
int si_flush(struct si_stream *s){size_t work=si_limit(SI_WORK);return si_flush_work(s,&work);}
int fflush(FILE *stream){
    struct si_stream *s=0;int result=0;size_t work=si_limit(SI_WORK);
    if(stream!=0){s=si_lookup(stream);if(s==0)return EOF;return si_flush(s);}
    s=si_streams;while(s!=0){if(!s->closed&&s->write){if(si_flush_work(s,&work)<0)result=EOF;}s=s->next;}return result;
}
int si_retire(struct si_stream *s){
    struct si_stream *p=si_streams;struct si_stream *previous=0;
    if(s->request!=0)return -1;
    if(anka_file_io(3,s->handle,0,0)<0)return si_error(s,EINVAL);
    while((p!=0)&&(p!=s)){previous=p;p=p->next;}
    if(p==0)return si_fail(EINVAL);
    if(previous==0)si_streams=s->next;else previous->next=s->next;
    if(!s->external)free(s->buffer);free(s->push);
    anka_stdio_io(s->lease,0,6,0);anka_stdio_io(s,0,4,0);free(s);return 0;
}
static int si_close_work(FILE *stream,size_t *work){
    struct si_stream *s=si_lookup(stream);int result=0;int input=0;int output=0;int error=0;if(s==0)return EOF;
    /* Token comparisons require a live capability. Keep only scalar decisions
       across public retirement; a failed retirement leaves bindings intact. */
    input=stdin==stream;output=stdout==stream;error=stderr==stream;
    if(anka_stdio_io(stream,0,3,0)<0)return si_error(s,EINVAL);
    s->closed=1;if(input)stdin=0;if(output)stdout=0;if(error)stderr=0;
    result=si_flush_work(s,work);
    if(s->request!=0)return EOF;
    s->dirty=0;if(si_retire(s)<0)return EOF;return result;
}
int fclose(FILE *stream){
    size_t work=si_limit(SI_WORK);
    return si_close_work(stream,&work);
}
/* Terminal pass. A pending receipt is never resubmitted or discarded as
   success. Save next before close can retire the current stream. */
int si_shutdown(void){
    struct si_stream *s=si_streams;
    struct si_stream *next=0;
    size_t work=si_limit(SI_WORK);
    int result=0;
    while(s!=0){
        next=s->next;
        if(s->closed || s->request!=0)result=EOF;
        else if(si_close_work(s->token,&work)<0)result=EOF;
        s=next;
    }
    return result;
}
int anka_stdio_observe(void){
    struct si_stream *s=si_streams;struct si_stream *next=0;int result=0;int effect=0;int n=0;size_t i=0;size_t work=si_limit(SI_WORK);
    while(s!=0){if(work==0)return si_fail(E2BIG);work--;next=s->next;
        if(s->request!=0){
            if(s->dirty>work)return si_fail(E2BIG);work-=s->dirty;
            if(si_span(s->buffer,s->dirty,1)<0)return si_error(s,EINVAL);
            n=anka_file_io(7,s->scope,0,0);effect=syscall(28,1,0,0);
            if((n<0)||(syscall(28,5,0,0)!=s->request)||(effect==2))result=-1;
            else if(((effect==0)&&(n!=0))||((effect==1)&&((n!=s->pending)||(syscall(28,4,0,0)!=s->revision+1))))result=-1;
            else {if(effect==1){i=s->pending;while(i<s->dirty){s->buffer[i-s->pending]=s->buffer[i];i++;}s->dirty-=s->pending;}
                s->request=0;s->pending=0;}
        }
        if(s->closed&&(s->request==0)){s->dirty=0;if(si_retire(s)<0)result=-1;}
        s=next;
    }
    return result;
}
size_t fread(void *out,size_t size,size_t count,FILE *stream){
    struct si_stream *s=si_lookup(stream);char *bytes=out;size_t total=0;size_t done=0;size_t n=0;int got=0;int work=si_limit(SI_WORK);
    if(s==0)return 0;if((size==0)||(count==0))return 0;
    if((size>SI_MAX/count)||(!s->read)||(s->phase==2)||(s->request!=0)){si_error(s,EINVAL);return 0;}total=size*count;
    if((total>si_limit(SI_OUTPUT))||(total>work)||(si_span(bytes,total,1)<0)){si_error(s,E2BIG);return 0;}
    s->started=1;s->phase=1;
    while((s->pushed!=0)&&(done<total)){s->pushed--;bytes[done]=s->push[s->pushed];done++;}
    while(done<total){n=total-done;if(n>s->window)n=s->window;got=anka_file_io(4,s->handle,bytes+done,n);
        if(got<0){si_error(s,EINVAL);break;}if(got>n){si_error(s,EINVAL);break;}
        done+=got;if(syscall(28,3,0,0)==1){s->eof=1;s->phase=3;break;}
        if(got==0){si_error(s,EINVAL);break;}
    }
    return done/size;
}
size_t fwrite(const void *src,size_t size,size_t count,FILE *stream){
    struct si_stream *s=si_lookup(stream);const char *bytes=src;size_t total=0;size_t done=0;size_t work=si_limit(SI_WORK);int c=0;
    if(s==0)return 0;if((size==0)||(count==0))return 0;
    if((size>SI_MAX/count)||(!s->write)||(s->phase==1)||(s->request!=0)){si_error(s,EINVAL);return 0;}total=size*count;
    if((total>si_limit(SI_OUTPUT))||(total>work)||(si_span(bytes,total,0)<0)||(s->capacity==0)){si_error(s,E2BIG);return 0;}
    if(si_span(s->buffer,s->capacity,1)<0){si_error(s,EINVAL);return 0;}
    if(anka_byte_pair(s->buffer,bytes,s->capacity,total)!=0){si_error(s,EINVAL);return 0;}
    s->started=1;s->phase=2;
    while(done<total){if(work==0){si_error(s,E2BIG);break;}if(s->dirty==s->capacity){if(si_flush_work(s,&work)<0)break;s->phase=2;}
        if(work==0){si_error(s,E2BIG);break;}work--;c=bytes[done];s->buffer[s->dirty]=c;s->dirty++;done++;
        if((s->mode==_IONBF)||((s->mode==_IOLBF)&&(c==10))){if(si_flush_work(s,&work)<0)break;s->phase=2;}
    }
    return done/size;
}
int fgetc(FILE *stream){char b[1];if(fread(b,1,1,stream)!=1)return EOF;return (unsigned char)b[0];}
int getc(FILE *stream){return fgetc(stream);}int getchar(void){return fgetc(stdin);}
int fputc(int c,FILE *stream){char b[1];b[0]=c;if(fwrite(b,1,1,stream)!=1)return EOF;if(ferror(stream))return EOF;return (unsigned char)b[0];}
int putc(int c,FILE *stream){return fputc(c,stream);}int putchar(int c){return fputc(c,stdout);}
/* TC202. The caller owns each published allocation. Never save a stream
 * alias to it. A failed growth leaves the previous pointer and size live. */
ssize_t getline(char **lineptr,size_t *capacity,FILE *stream){
    struct si_stream *s=si_lookup(stream);
    char *line=0;
    char *grown=0;
    size_t cap=0;
    size_t used=0;
    size_t next=0;
    size_t limit=si_limit(SI_OUTPUT);
    size_t work=si_limit(SI_WORK);
    int c=0;
    if(s==0)return -1;
    if(!lineptr || !capacity || !s->read || s->phase==2 || s->request!=0)
        return si_error(s,EINVAL);
    if(s->error || s->eof)return -1;
    line=*lineptr;
    if(line!=0){
        cap=*capacity;
        if(cap>SI_MAX || (cap!=0 && si_span(line,cap,1)<0))return si_error(s,EINVAL);
    }
    if(work<limit)limit=work;
    if(limit>=SI_MAX)limit=SI_MAX-1;
    while(1){
        c=fgetc(stream);
        if(c==EOF){
            if(s->error || used==0)return -1;
            return (ssize_t)used;
        }
        /* fgetc has freed at least one pushback slot. Keep the first byte
         * that cannot be returned available after clearerr and retry. */
        if(used>=limit){
            ungetc(c,stream);
            return si_error(s,E2BIG);
        }
        if(cap<used+2){
            next=limit+1;
            if(cap<=next/2)next=cap*2;
            if(next<used+2)next=used+2;
            grown=realloc(line,next);
            if(!grown){
                ungetc(c,stream);
                return si_error(s,ENOMEM);
            }
            line=grown;
            cap=next;
            *lineptr=line;
            *capacity=cap;
        }
        line[used]=c;
        used++;
        line[used]=0;
        if(c==10)return (ssize_t)used;
    }
    return -1;
}
char *fgets(char *out,int n,FILE *stream){
    struct si_stream *s=si_lookup(stream);int i=0;int c=0;if(s==0)return 0;
    if((n<1)||(n>si_limit(SI_OUTPUT))||(n>si_limit(SI_WORK))||(si_span(out,n,1)<0)){si_error(s,EINVAL);return 0;}
    if(n==1){out[0]=0;return out;}
    while(i<n-1){c=fgetc(stream);if(c==EOF)break;out[i]=c;i++;if(c==10)break;}
    if(s->error)return 0;if((i==0)&&s->eof)return 0;out[i]=0;return out;
}
int fputs(const char *src,FILE *stream){size_t n=0;size_t limit=si_limit(SI_OUTPUT);size_t work=si_limit(SI_WORK);
    while(work!=0){work--;if(si_span(src+n,1,0)<0)return EOF;if(src[n]==0){if(fwrite(src,1,n,stream)!=n)return EOF;return ferror(stream)?EOF:0;}if(n==limit)break;n++;}
    return si_fail(E2BIG);
}
int puts(const char *src){if(fputs(src,stdout)<0)return EOF;return fputc(10,stdout);}
int ungetc(int c,FILE *stream){struct si_stream *s=si_lookup(stream);if(s==0)return EOF;
    if((c==EOF)||!s->read||(s->phase==2)||(s->pushed>=si_limit(SI_PUSHBACK)))return EOF;
    s->push[s->pushed]=c;s->pushed++;s->eof=0;s->phase=1;return (unsigned char)c;
}
int feof(FILE *stream){struct si_stream *s=si_lookup(stream);if(s==0)return 0;return s->eof;}
int ferror(FILE *stream){struct si_stream *s=si_lookup(stream);if(s==0)return 1;return s->error;}
void clearerr(FILE *stream){struct si_stream *s=si_lookup(stream);if(s!=0){s->error=0;s->eof=0;}return;}
long ftell(FILE *stream){struct si_stream *s=si_lookup(stream);long p=0;if(s==0)return -1;
    p=anka_file_io(22,s->handle,0,1);if((p<0)||(s->pushed>p)||(s->dirty>SI_MAX-p))return si_error(s,ERANGE);
    return p-s->pushed+s->dirty;
}
int fseek(FILE *stream,long offset,int whence){
    struct si_stream *s=si_lookup(stream);long base=0;unsigned long magnitude=0;unsigned long target=0;long extent=0;long logical=0;if(s==0)return -1;
    if((whence<0)||(whence>2))return si_error(s,EINVAL);
    if(whence==1)base=ftell(stream);if(whence==2)base=anka_file_io(22,s->handle,0,2);
    if(base<0)return si_error(s,EINVAL);
    if(offset<0){magnitude=0UL-(unsigned long)offset;if(magnitude>(unsigned long)base)return si_error(s,ERANGE);target=(unsigned long)base-magnitude;}
    else {if((unsigned long)offset>SI_MAX-(unsigned long)base)return si_error(s,ERANGE);target=base+offset;}
    extent=anka_file_io(22,s->handle,0,2);logical=ftell(stream);if((extent<0)||(logical<0))return si_error(s,EINVAL);
    if((s->dirty!=0)&&(logical>extent))extent=logical;if(target>(unsigned long)extent)return si_error(s,EINVAL);
    if(si_flush(s)<0)return -1;if(anka_file_io(23,s->handle,0,target)<0)return si_error(s,EINVAL);
    s->pushed=0;s->eof=0;s->phase=0;return 0;
}
int fgetpos(FILE *stream,fpos_t *out){long p=ftell(stream);if((p<0)||(si_span(out,sizeof(fpos_t),1)<0))return -1;*out=p;return 0;}
int fsetpos(FILE *stream,const fpos_t *pos){if(si_span(pos,sizeof(fpos_t),0)<0)return -1;return fseek(stream,*pos,SEEK_SET);}
void rewind(FILE *stream){if(fseek(stream,0,SEEK_SET)==0)clearerr(stream);return;}
int setvbuf(FILE *stream,char *buffer,int mode,size_t size){
    struct si_stream *s=si_lookup(stream);void *lease=0;char *fresh=buffer;if(s==0)return -1;
    if(s->started||s->closed||(mode<0)||(mode>2)||(size>si_limit(SI_BUFFER)))return si_error(s,EINVAL);
    if(mode==_IONBF)size=1;if((size==0)||(size>si_limit(SI_BUFFER))||(size>SI_MAX-si_limit(SI_PUSHBACK)))return si_error(s,EINVAL);
    if((buffer!=0)&&(si_span(buffer,size,1)<0))return si_error(s,EINVAL);
    lease=anka_stdio_ref(0,0,6,size+si_limit(SI_PUSHBACK));if(lease==0)return si_error(s,ENOMEM);
    if(buffer==0){fresh=malloc(size);if(fresh==0){anka_stdio_io(lease,0,6,0);return si_error(s,ENOMEM);}}
    if(!s->external)free(s->buffer);anka_stdio_io(s->lease,0,6,0);
    s->lease=lease;s->buffer=fresh;s->capacity=size;s->external=buffer!=0;s->mode=mode;return 0;
}
void setbuf(FILE *s,char *b){setvbuf(s,b,b==0?_IONBF:_IOFBF,b==0?1:BUFSIZ);return;}
int ftrylockfile(FILE *stream){struct si_stream *s=si_lookup(stream);if(s==0)return -1;
    if(s->locks>=si_limit(SI_LOCKS))return si_error(s,E2BIG);s->locks++;return 0;}
void flockfile(FILE *stream){ftrylockfile(stream);return;}
void funlockfile(FILE *stream){struct si_stream *s=si_lookup(stream);if(s==0)return;if(s->locks==0){si_error(s,EINVAL);return;}s->locks--;return;}

// TC187. Descriptor state shares the stream lifetime. A closed token
// disappears even if an unresolved publication still retains its lease.
static struct si_stream *si_number(int number){
    struct si_stream *s=si_streams;
    if(number<3)return 0;
    while(s!=0){
        if(!s->closed && s->descriptor==number)return s;
        s=s->next;
    }
    return 0;
}
int si_register_fd(FILE *file,int number,int flags,int append){
    struct si_stream *s=si_lookup(file);
    if(s==0 || number<3 || s->descriptor!=0 || si_number(number)!=0)return si_fail(EINVAL);
    s->descriptor=number;s->flags=flags;s->append=append;
    return 0;
}
int si_flags(int number){
    struct si_stream *s=si_number(number);
    if(s==0)return si_fail(EINVAL);
    return s->flags;
}
FILE *si_descriptor(int number,int attach){
    struct si_stream *s=si_number(number);
    if(s==0 || s->attached){errno=EINVAL;return 0;}
    if(attach)s->attached=1;
    return s->token;
}
