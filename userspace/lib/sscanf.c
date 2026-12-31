/* TC210. Bounded byte scanner with TC145 call-scoped destination inspection. */
#include <anka/stdio_internal.h>
#include <limits.h>

struct scan_state {
    const char *input;
    size_t pos;
    size_t work;
    int error;
};

static int scan_space(int c){
    return c==' ' || (c>=9 && c<=13);
}

static int scan_digit(int c){
    if(c>='0' && c<='9')return c-'0';
    if(c>='A' && c<='F')return c-'A'+10;
    if(c>='a' && c<='f')return c-'a'+10;
    return 16;
}

/* Read only bytes the current conversion actually examines. */
static int scan_peek(struct scan_state *s){
    if(s->error)return 0;
    if(!s->work){s->error=E2BIG;return 0;}
    s->work--;
    if(si_span(s->input+s->pos,1,0)<0){s->error=EINVAL;return 0;}
    return s->input[s->pos];
}

/* TC144 canonical pointee tags. Qualifiers and extra indirection cannot
 * match these unqualified scalar pointer kinds. */
static int scan_tag(int code,int length){
    int u=code!='d' && code!='i';
    if(code=='c' || code=='s'){
        if(length)return 0;
        return 2;
    }
    if(u && code!='x' && code!='X' && code!='o' && code!='u')return 0;
    if(length==1)return 8+u;
    if(length==2)return 6+u;
    if(length==3)return 11+u;
    if(length==4)return 13+u;
    if(u)return 10;
    return 1;
}

static int scan_store(void *out,int tag,unsigned long value){
    int bytes=8;
    if(tag==6 || tag==7)bytes=1;
    if(tag==8 || tag==9)bytes=2;
    if(si_span(out,bytes,1)<0)return EINVAL;
    if(tag==6)*(signed char *)out=value;
    else if(tag==7)*(unsigned char *)out=value;
    else if(tag==8)*(short *)out=value;
    else if(tag==9)*(unsigned short *)out=value;
    else if(tag==10)*(unsigned int *)out=value;
    else if(tag==11)*(long *)out=value;
    else if(tag==12)*(unsigned long *)out=value;
    else if(tag==13)*(long long *)out=value;
    else if(tag==14)*(unsigned long long *)out=value;
    else *(int *)out=value;
    return 0;
}

/* The sign and any 0x prefix consume field width. Accumulate unsigned
 * magnitude, including the extra negative endpoint of each signed rank. */
static int scan_number(struct scan_state *s,int code,int tag,size_t width,void *out){
    int c=scan_peek(s);
    int negative=c=='-';
    int base=10;
    int digits=0;
    int d;
    unsigned long value=0;
    unsigned long limit=ULONG_MAX;
    if(c=='+' || negative){s->pos++;width--;}
    if(!width)return 0;
    if(tag==6)limit=127+negative;
    if(tag==7)limit=255;
    if(tag==8)limit=32767+negative;
    if(tag==9)limit=65535;
    if(tag==1 || tag==11 || tag==13)limit=SI_MAX+negative;
    if(code=='o')base=8;
    if(code=='x' || code=='X')base=16;
    if((base==16 || code=='i') && scan_peek(s)=='0'){
        digits=1;
        s->pos++;
        width--;
        if(code=='i')base=8;
        if(width){
            c=scan_peek(s);
            if(c=='x' || c=='X'){
                base=16;
                digits=0;
                s->pos++;
                width--;
            }
        }
    }
    while(width){
        d=scan_digit(scan_peek(s));
        if(d>=base)break;
        if(out){
            if(value>(limit-d)/base){s->error=ERANGE;return 0;}
            value=value*base+d;
        }
        digits=1;
        s->pos++;
        width--;
    }
    if(!digits || s->error)return 0;
    if(negative)value=0UL-value;
    if(out)s->error=scan_store(out,tag,value);
    return !s->error;
}

static int scan_text(struct scan_state *s,int code,size_t width,char *out){
    size_t start=s->pos;
    size_t n=0;
    size_t i;
    int c;
    while(n<width){
        c=scan_peek(s);
        if(!c || (code=='s' && scan_space(c)))break;
        s->pos++;
        n++;
    }
    if(s->error || !n || (code=='c' && n!=width))return 0;
    if(!out)return 1;
    if(n>s->work){s->error=E2BIG;return 0;}
    s->work-=n;
    if(si_span(out,n+(code=='s'),1)<0){s->error=EINVAL;return 0;}
    for(i=0;i<n;i++)out[i]=s->input[start+i];
    if(code=='s')out[n]=0;
    return 1;
}

static int scan_run(const char *input,const char *fmt,va_list ap){
    struct scan_state s;
    size_t n=0;
    size_t i=0;
    size_t width;
    int fields=0;
    int assigned=0;
    int completed=0;
    int formats=si_limit(SI_FORMAT);
    int args=si_limit(SI_ARGS);
    int maximum=si_limit(SI_FIELDS);
    int work=si_limit(SI_WORK);
    int code;
    int c;
    int length;
    int skip;
    int tag;
    int ok;
    void *out;
    if(!input || !fmt)return si_fail(EINVAL);
    if(formats<1 || args<1 || maximum<1 || work<1)return si_fail(E2BIG);
    s.work=work;
    s.input=input;
    s.pos=0;
    s.error=0;
    while(1){
        if(n>=formats || !s.work)return si_fail(E2BIG);
        s.work--;
        if(si_span(fmt+n,1,0)<0)return si_fail(EINVAL);
        if(!fmt[n])break;
        n++;
    }
    while(i<n){
        code=fmt[i];
        i++;
        if(scan_space(code)){
            while(scan_space(scan_peek(&s)))s.pos++;
            if(s.error)break;
            continue;
        }
        if(code!='%' || fmt[i]=='%'){
            if(code=='%')i++;
            c=scan_peek(&s);
            if(s.error)break;
            if(!c && !completed)return EOF;
            if(c!=code)return assigned;
            s.pos++;
            continue;
        }
        if(fields>=maximum){s.error=E2BIG;break;}
        fields++;
        skip=fmt[i]=='*';
        if(skip)i++;
        width=0;
        if(fmt[i]=='0'){s.error=EINVAL;break;}
        while(fmt[i]>='0' && fmt[i]<='9'){
            c=fmt[i]-'0';
            if(width>(SI_MAX-c)/10){s.error=E2BIG;break;}
            width=width*10+c;
            i++;
        }
        if(s.error)break;
        length=0;
        if(fmt[i]=='h'){
            length=1;i++;
            if(fmt[i]=='h'){length=2;i++;}
        }else if(fmt[i]=='l'){
            length=3;i++;
            if(fmt[i]=='l'){length=4;i++;}
        }
        code=fmt[i];
        i++;
        tag=scan_tag(code,length);
        if(!tag){s.error=EINVAL;break;}
        if(!width)width=code=='c' ? 1 : SI_MAX;
        if(code!='c')while(scan_space(scan_peek(&s)))s.pos++;
        c=scan_peek(&s);
        if(s.error)break;
        if(!c){
            if(!completed)return EOF;
            return assigned;
        }
        out=0;
        if(!skip){
            if(assigned>=args){s.error=E2BIG;break;}
            if(anka_stdio_io(ap,0,10,assigned)!=256+tag){s.error=EINVAL;break;}
            out=anka_stdio_ref(ap,0,11,assigned);
            if(!out){s.error=EINVAL;break;}
        }
        if(tag==2)ok=scan_text(&s,code,width,out);
        else ok=scan_number(&s,code,tag,width,out);
        if(s.error)break;
        if(!ok){
            if(code=='c' && !completed)return EOF;
            return assigned;
        }
        completed=1;
        if(!skip)assigned++;
    }
    if(s.error){
        errno=s.error;
        if(!completed)return EOF;
    }
    return assigned;
}

int sscanf(const char *input,const char *format,...){
    va_list ap;
    int result;
    va_start(ap,format);
    result=scan_run(input,format,ap);
    va_end(ap);
    return result;
}
