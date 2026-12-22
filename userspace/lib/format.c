/* TC145 checked formatter. No host printf, raw address, or untyped va_arg. */
#include <anka/stdio_internal.h>
#include <locale.h>
#include <inttypes.h>
int __anka_locale_profile(locale_t locale);
struct sf_mem {void *lease;void *data;struct sf_mem *next;};
struct sf_arg {unsigned long value;void *pointer;int kind;int used;};
struct sf_field {
    size_t start;size_t end;size_t width;size_t precision;size_t length;size_t source_bytes;
    int precise;int flags;int modifier;int code;int arg;int widtharg;int precisionarg;
    int expected;int signed_value;unsigned long number;char *text;const void *source;void *count_target;
};
struct sf_plan {
    struct sf_mem *memory;char *format;struct sf_field *fields;struct sf_arg *args;
    size_t format_bytes;size_t count;size_t maximum;size_t output;size_t work;
    size_t at;size_t next;int style;int utf8;int error;
};
int sf_error(struct sf_plan *p,int e){p->error=e;errno=e;return -1;}
int sf_work(struct sf_plan *p,size_t n){if(n>p->work)return sf_error(p,E2BIG);p->work-=n;return 0;}
void *sf_alloc(struct sf_plan *p,size_t n){
    struct sf_mem *m=0;void *lease=0;void *data=0;
    if((n>SI_MAX-sizeof(struct sf_mem))||(sf_work(p,1)<0)){sf_error(p,E2BIG);return 0;}
    lease=anka_stdio_ref(0,0,6,n+sizeof(struct sf_mem));if(lease==0){sf_error(p,ENOMEM);return 0;}
    m=malloc(sizeof(struct sf_mem));data=malloc(n);
    if((m==0)||(data==0)){if(m!=0)free(m);if(data!=0)free(data);anka_stdio_io(lease,0,6,0);sf_error(p,ENOMEM);return 0;}
    m->lease=lease;m->data=data;m->next=p->memory;p->memory=m;return data;
}
void sf_free(struct sf_plan *p){struct sf_mem *m=p->memory;struct sf_mem *next=0;
    while(m!=0){next=m->next;free(m->data);anka_stdio_io(m->lease,0,6,0);free(m);m=next;}p->memory=0;return;
}
int sf_digit(int c){return (c>='0')&&(c<='9');}
size_t sf_number(struct sf_plan *p){size_t n=0;int c=0;
    while(sf_digit(p->format[p->at])){if(sf_work(p,1)<0)return 0;c=p->format[p->at]-'0';
        if(n>(SI_MAX-c)/10){sf_error(p,ERANGE);return 0;}n=n*10+c;p->at++;}
    return n;
}
int sf_reference(struct sf_plan *p,size_t explicit){size_t n=explicit;
    if(explicit!=0){if(p->style==1)return sf_error(p,EINVAL);p->style=2;}
    else {if(p->style==2)return sf_error(p,EINVAL);p->style=1;n=p->next;p->next++;}
    if((n==0)||(n>si_limit(SI_ARGS)))return sf_error(p,E2BIG);
    if(n>p->maximum)p->maximum=n;return n;
}
int sf_star(struct sf_plan *p){size_t n=0;p->at++;
    if(sf_digit(p->format[p->at])){n=sf_number(p);if((n==0)||(p->format[p->at]!='$'))return sf_error(p,EINVAL);p->at++;}
    return sf_reference(p,n);
}
int sf_parse(struct sf_plan *p){
    struct sf_field *f=0;size_t n=0;size_t saved=0;size_t i=0;int c=0;int flag=0;
    while(p->format[p->at]!=0){if(sf_work(p,1)<0)return -1;
        if(p->format[p->at]!='%'){p->at++;continue;}
        if(p->count>=si_limit(SI_FIELDS))return sf_error(p,E2BIG);
        f=p->fields+p->count;p->count++;
        f->start=p->at;f->end=0;f->width=0;f->precision=0;f->length=0;f->source_bytes=0;
        f->precise=0;f->flags=0;f->modifier=0;f->code=0;f->arg=0;f->widtharg=0;f->precisionarg=0;
        f->expected=0;f->signed_value=0;f->number=0;f->text=0;f->source=0;f->count_target=0;
        p->at++;if(p->format[p->at]=='%'){f->code='%';p->at++;f->end=p->at;continue;}
        saved=p->at;n=sf_number(p);if(p->error)return -1;
        if(p->format[p->at]=='$'){if(n==0)return sf_error(p,EINVAL);f->arg=sf_reference(p,n);p->at++;}else p->at=saved;
        while(1){c=p->format[p->at];flag=0;
            if(c=='-')flag=1;if(c=='+')flag=2;if(c==' ')flag=4;if(c=='#')flag=8;if(c=='0')flag=16;
            if(flag==0)break;if(sf_work(p,1)<0)return -1;f->flags|=flag;p->at++;
        }
        if(p->format[p->at]=='*')f->widtharg=sf_star(p);else f->width=sf_number(p);
        if(p->format[p->at]=='.'){p->at++;f->precise=1;
            if(p->format[p->at]=='*')f->precisionarg=sf_star(p);else f->precision=sf_number(p);
        }
        c=p->format[p->at];
        if(c=='h'){p->at++;f->modifier=1;if(p->format[p->at]=='h'){p->at++;f->modifier=2;}}
        if(c=='l'){p->at++;f->modifier=3;if(p->format[p->at]=='l'){p->at++;f->modifier=4;}}
        if(c=='j'){p->at++;f->modifier=5;}if(c=='z'){p->at++;f->modifier=6;}if(c=='t'){p->at++;f->modifier=7;}
        c=p->format[p->at];f->code=c;
        if((c!='d')&&(c!='i')&&(c!='u')&&(c!='o')&&(c!='x')&&(c!='X')&&(c!='c')&&(c!='s')&&(c!='p')&&(c!='n'))return sf_error(p,EINVAL);
        if((c=='c')||(c=='s')){if((f->modifier!=0)&&(f->modifier!=3))return sf_error(p,EINVAL);if((c=='c')&&f->precise)return sf_error(p,EINVAL);}
        if((c=='p')&&((f->modifier!=0)||f->precise||(f->flags&30)))return sf_error(p,EINVAL);
        if((c=='n')&&(f->flags||f->precise||f->width||f->widtharg))return sf_error(p,EINVAL);
        if(f->arg==0)f->arg=sf_reference(p,0);
        p->at++;f->end=p->at;if(p->error)return -1;
    }
    if(p->maximum>SI_MAX/sizeof(struct sf_arg)-1)return sf_error(p,ERANGE);
    p->args=sf_alloc(p,(p->maximum+1)*sizeof(struct sf_arg));if(p->args==0)return -1;
    if(sf_work(p,p->maximum+1)<0)return -1;
    while(i<=p->maximum){p->args[i].value=0;p->args[i].pointer=0;p->args[i].kind=0;p->args[i].used=0;i++;}
    return 0;
}
int sf_fetch(struct sf_plan *p,va_list ap,int index){
    struct sf_arg *a=0;int k=0;if((index<1)||(index>p->maximum))return sf_error(p,EINVAL);
    a=p->args+index;if(a->kind!=0)return 0;if(sf_work(p,1)<0)return -1;
    k=anka_stdio_io(ap,0,10,index-1);if(k<0)return sf_error(p,EINVAL);a->kind=k;
    if(k<256)a->value=(unsigned long)anka_stdio_io(ap,0,11,index-1);
    else a->pointer=anka_stdio_ref(ap,0,11,index-1);
    return 0;
}
int sf_type(struct sf_plan *p,va_list ap,int index,int expected,int alternate){
    struct sf_arg *a=0;if(sf_fetch(p,ap,index)<0)return -1;a=p->args+index;
    if((a->used!=0)&&(a->used!=expected))return sf_error(p,EINVAL);a->used=expected;
    if(a->kind==expected)return 0;
    /* Reading a const pointee is fine; writing a count through one is not. */
    if(alternate==-1){if((a->kind&1023)==expected)return 0;}
    if((alternate>0)&&(a->kind==alternate)&&(a->value<=SI_MAX))return 0;
    return sf_error(p,EINVAL);
}
int sf_rank(struct sf_field *f){if(f->modifier==4)return 13;if(f->modifier>=3)return 11;return 1;}
int sf_unsigned(int k){if(k==1)return 10;return k+1;}
int sf_encode(struct sf_plan *p,unsigned long c,char *out){
    int n=0;if((c>1114111UL)||((c>=55296)&&(c<=57343))||(!p->utf8&&(c>127)))return sf_error(p,EILSEQ);
    if(c<128){out[0]=c;return 1;}
    if(c<2048){out[0]=192|(c>>6);out[1]=128|(c&63);return 2;}
    if(c<65536){out[0]=224|(c>>12);out[1]=128|((c>>6)&63);out[2]=128|(c&63);return 3;}
    out[0]=240|(c>>18);out[1]=128|((c>>12)&63);out[2]=128|((c>>6)&63);out[3]=128|(c&63);return 4;
}
int sf_string(struct sf_plan *p,struct sf_field *f,void *pointer){
    char *s=pointer;wchar_t *wide=pointer;size_t limit=si_limit(SI_OUTPUT);size_t i=0;size_t n=0;size_t read=0;
    char bytes[4];int k=0;int c=0;unsigned long wc=0;size_t j=0;
    if(f->precise&&f->precision<limit)limit=f->precision;
    /* No read at precision zero, including null and one-past pointers. */
    if((limit==0)&&f->precise){f->text=sf_alloc(p,1);if(f->text==0)return -1;f->text[0]=0;return 0;}
    while((n<limit)||!f->precise){
        if(f->modifier==3){if(sf_work(p,1)<0)return -1;if(si_span(wide+i,8,0)<0)return sf_error(p,EINVAL);
            wc=(unsigned long)wide[i];read=(i+1)*8;if(wc==0)break;k=sf_encode(p,wc,bytes);if(k<0)return -1;
            if((size_t)k>limit-n){if(!f->precise)return sf_error(p,E2BIG);break;}n+=k;i++;
        }else{if(sf_work(p,1)<0)return -1;if(si_span(s+i,1,0)<0)return sf_error(p,EINVAL);
            read=i+1;c=(unsigned char)s[i];if(c==0)break;if(n==limit)return sf_error(p,E2BIG);n++;i++;
        }
    }
    f->text=sf_alloc(p,n+1);if(f->text==0)return -1;f->length=n;f->source=pointer;f->source_bytes=read;
    if(sf_work(p,n)<0)return -1;
    if(f->modifier!=3){j=0;while(j<n){f->text[j]=s[j];j++;}}
    else{n=0;j=0;while(j<i){k=sf_encode(p,(unsigned long)wide[j],bytes);if(k<0)return -1;c=0;while(c<k){f->text[n]=bytes[c];n++;c++;}j++;}}
    f->text[f->length]=0;return 0;
}
/* The 64-byte scratch below is a representation bound: at most 64 binary digits
 * in a target integer, independent of all selected output/work capacities. */
size_t sf_digits(unsigned long value,int base){size_t n=1;while(value>=(unsigned long)base){value/=(unsigned long)base;n++;}return n;}
int sf_prepare(struct sf_plan *p,va_list ap){
    size_t i=0;size_t literals=0;size_t previous=0;size_t n=0;size_t digits=0;size_t prefix=0;
    struct sf_field *f=0;struct sf_arg *a=0;int expected=0;int alt=0;int base=10;long signed_width=0;unsigned long v=0;
    char bytes[4];int k=0;int j=0;
    while(i<p->count){f=p->fields+i;if(sf_work(p,1)<0)return -1;
        literals=f->start-previous;previous=f->end;
        if(literals>si_limit(SI_OUTPUT)-p->output)return sf_error(p,E2BIG);p->output+=literals;
        if(f->widtharg){if(sf_type(p,ap,f->widtharg,1,0)<0)return -1;signed_width=(long)p->args[f->widtharg].value;
            if(signed_width<0){f->flags|=1;f->width=0UL-(unsigned long)signed_width;}else f->width=signed_width;}
        if(f->precisionarg){if(sf_type(p,ap,f->precisionarg,1,0)<0)return -1;signed_width=(long)p->args[f->precisionarg].value;
            if(signed_width<0)f->precise=0;else f->precision=signed_width;}
        if((f->width>si_limit(SI_OUTPUT))||(f->precise&&(f->precision>si_limit(SI_OUTPUT))))return sf_error(p,E2BIG);
        if(f->code=='%'){if(p->output>=si_limit(SI_OUTPUT))return sf_error(p,E2BIG);f->length=1;i++;p->output++;continue;}
        expected=sf_rank(f);alt=0;
        if((f->code=='d')||(f->code=='i')){alt=sf_unsigned(expected);f->signed_value=1;}
        if((f->code=='u')||(f->code=='o')||(f->code=='x')||(f->code=='X')){
            if((f->modifier==1)||(f->modifier==2)){expected=1;alt=10;}else{alt=expected;expected=sf_unsigned(expected);}}
        if(f->code=='c'){expected=1;alt=0;}
        if(f->code=='s'){expected=258;if(f->modifier==3)expected=257;alt=-1;}
        if(f->code=='p'){expected=259;alt=0;}
        if(f->code=='n'){expected=256+sf_rank(f);if(f->modifier==1)expected=264;if(f->modifier==2)expected=262;alt=0;}
        f->expected=expected;
        if(sf_type(p,ap,f->arg,expected,alt)<0)return -1;a=p->args+f->arg;
        if(f->code=='n'){
            f->count_target=a->pointer;f->number=p->output;n=8;if(f->modifier==1)n=2;if(f->modifier==2)n=1;
            if(((n==1)&&(p->output>127))||((n==2)&&(p->output>32767))||(si_span(a->pointer,n,1)<0))return sf_error(p,ERANGE);
            f->source_bytes=n;i++;continue;
        }
        if(f->code=='s'){if(sf_string(p,f,a->pointer)<0)return -1;}
        else if(f->code=='p'){f->text="<protected>";f->length=11;if(a->pointer==0){f->text="(nil)";f->length=5;}}
        else if(f->code=='c'){
            f->text=sf_alloc(p,4);if(f->text==0)return -1;
            if(f->modifier==3){k=sf_encode(p,a->value,bytes);if(k<0)return -1;j=0;while(j<k){f->text[j]=bytes[j];j++;}f->length=k;}
            else{f->text[0]=a->value;f->length=1;}
        }else{
            v=a->value;
            if(f->modifier==1){v&=65535;if(f->signed_value&&(v&32768))v|=0xffffffffffff0000UL;}
            if(f->modifier==2){v&=255;if(f->signed_value&&(v&128))v|=0xffffffffffffff00UL;}
            f->number=v;prefix=0;
            if(f->signed_value){if((long)v<0){prefix=1;v=0UL-v;}else if(f->flags&6)prefix=1;}
            base=10;if(f->code=='o')base=8;if((f->code=='x')||(f->code=='X'))base=16;
            digits=sf_digits(v,base);if(f->precise&&(f->precision==0)&&(v==0))digits=0;
            if(f->precise&&(f->precision>digits))digits=f->precision;
            if((f->flags&8)&&(base==8)&&((v!=0)||(digits==0))){
                n=sf_digits(v,base);if(digits<=n)digits=n+1;if((v==0)&&(f->precise)&&(f->precision==0))digits=1;
            }
            if((f->flags&8)&&(base==16)&&(v!=0))prefix+=2;
            if((prefix>si_limit(SI_OUTPUT))||(digits>si_limit(SI_OUTPUT)-prefix))return sf_error(p,E2BIG);f->length=digits+prefix;
        }
        n=f->length;if(f->width>n)n=f->width;
        if(n>si_limit(SI_OUTPUT)-p->output)return sf_error(p,E2BIG);p->output+=n;i++;
    }
    literals=p->format_bytes-1-previous;if(literals>si_limit(SI_OUTPUT)-p->output)return sf_error(p,E2BIG);p->output+=literals;
    if(p->output>SI_MAX)return sf_error(p,ERANGE);
    i=1;while(i<=p->maximum){if(p->args[i].used==0)return sf_error(p,EINVAL);i++;}
    return sf_work(p,p->output);
}
int sf_disjoint(void *dst,size_t dn,const void *src,size_t sn){
    if((dn==0)||(sn==0))return 0;
    return anka_byte_pair(dst,src,dn,sn)==0?0:-1;
}
int sf_preflight(struct sf_plan *p,char *out,size_t size,const char *original){
    size_t i=0;size_t j=0;struct sf_field *f=0;struct sf_field *g=0;
    if((si_span(out,size,1)<0))return sf_error(p,EINVAL);
    if(sf_disjoint(out,size,original,p->format_bytes)<0)return sf_error(p,EINVAL);
    while(i<p->count){f=p->fields+i;
        if(f->source!=0){if(sf_disjoint(out,size,f->source,f->source_bytes)<0)return sf_error(p,EINVAL);}
        if(f->code=='n'){
            if(sf_disjoint(f->count_target,f->source_bytes,original,p->format_bytes)<0)return sf_error(p,EINVAL);
            if(sf_disjoint(f->count_target,f->source_bytes,out,size)<0)return sf_error(p,EINVAL);
            j=0;while(j<p->count){if(sf_work(p,1)<0)return -1;g=p->fields+j;
                if((g->source!=0)&&(sf_disjoint(f->count_target,f->source_bytes,g->source,g->source_bytes)<0))return sf_error(p,EINVAL);
                if((j!=i)&&(g->code=='n')&&(sf_disjoint(f->count_target,f->source_bytes,g->count_target,g->source_bytes)<0))return sf_error(p,EINVAL);j++;
            }
        }i++;
    }return 0;
}
size_t sf_render_number(char *out,struct sf_field *f){
    char digits[64];char prefix[3];size_t at=0;size_t n=0;size_t pre=0;size_t zero=0;size_t padding=0;
    unsigned long v=f->number;int base=10;int d=0;
    if(f->signed_value){if((long)v<0){prefix[pre]='-';pre++;v=0UL-v;}
        else if(f->flags&2){prefix[pre]='+';pre++;}else if(f->flags&4){prefix[pre]=' ';pre++;}}
    if(f->code=='o')base=8;if((f->code=='x')||(f->code=='X'))base=16;
    if((f->flags&8)&&(base==16)&&(v!=0)){prefix[pre]='0';pre++;prefix[pre]=f->code;pre++;}
    if(!(f->precise&&(f->precision==0)&&(v==0))){
        while(1){d=v%(unsigned long)base;digits[n]=d<10?'0'+d:(f->code=='X'?'A':'a')+d-10;n++;v/=(unsigned long)base;if(v==0)break;}
    }
    zero=f->length-pre-n;if(f->width>f->length)padding=f->width-f->length;
    if(!(f->flags&1)&&(f->flags&16)&&!f->precise){zero+=padding;padding=0;}
    if(!(f->flags&1)){while(padding!=0){out[at]=' ';at++;padding--;}}
    d=0;while(d<pre){out[at]=prefix[d];at++;d++;}
    while(zero!=0){out[at]='0';at++;zero--;}
    while(n!=0){n--;out[at]=digits[n];at++;}
    while(padding!=0){out[at]=' ';at++;padding--;}
    return at;
}
char *sf_render(struct sf_plan *p){
    char *out=sf_alloc(p,p->output+1);size_t at=0;size_t i=0;size_t source=0;size_t j=0;size_t pad=0;struct sf_field *f=0;
    if(out==0)return 0;
    while(i<p->count){f=p->fields+i;
        while(source<f->start){out[at]=p->format[source];at++;source++;}source=f->end;
        if(f->code=='%'){out[at]='%';at++;}
        else if(f->code!='n'){
            if(f->text!=0){pad=0;if(f->width>f->length)pad=f->width-f->length;
                if(!(f->flags&1)){while(pad!=0){out[at]=' ';at++;pad--;}}
                j=0;while(j<f->length){out[at]=f->text[j];at++;j++;}
                while(pad!=0){out[at]=' ';at++;pad--;}
            }else at+=sf_render_number(out+at,f);
        }i++;
    }
    while(source<p->format_bytes-1){out[at]=p->format[source];at++;source++;}
    if(at!=p->output){sf_error(p,EINVAL);return 0;}out[at]=0;return out;
}
void sf_counts(struct sf_plan *p){size_t i=0;struct sf_field *f=0;signed char *b=0;short *s=0;int *n=0;long *l=0;long long *ll=0;
    while(i<p->count){f=p->fields+i;if(f->code=='n'){
        if(f->modifier==2){b=f->count_target;*b=f->number;}
        else if(f->modifier==1){s=f->count_target;*s=f->number;}
        else if(f->modifier==4){ll=f->count_target;*ll=f->number;}
        else if(f->modifier>=3){l=f->count_target;*l=f->number;}
        else{n=f->count_target;*n=f->number;}
    }i++;}return;
}
int sf_format(char *out,size_t size,const char *format,va_list ap,FILE *stream,int unbounded){
    struct sf_plan p;size_t n=0;size_t fields=0;size_t i=0;char *rendered=0;int result=-1;int c=0;int percent=0;
    p.memory=0;p.format=0;p.fields=0;p.args=0;p.format_bytes=0;p.count=0;p.maximum=0;p.output=0;
    p.work=si_limit(SI_WORK);p.at=0;p.next=1;p.style=0;p.utf8=__anka_locale_profile(0)&1;p.error=0;
    while(n<si_limit(SI_FORMAT)){
        if((sf_work(&p,1)<0)||(si_span(format+n,1,0)<0)){p.error=EINVAL;break;}
        c=(unsigned char)format[n];n++;if(c==0)break;
        if(c=='%'){if(!percent)fields++;percent=!percent;}else percent=0;
    }
    if((p.error!=0)||(n==0)||(c!=0)){sf_free(&p);return si_fail(E2BIG);}
    if(fields>si_limit(SI_FIELDS))return si_fail(E2BIG);
    p.format_bytes=n;p.format=sf_alloc(&p,n);
    if(fields>SI_MAX/sizeof(struct sf_field)-1){sf_free(&p);return si_fail(ERANGE);}
    p.fields=sf_alloc(&p,(fields+1)*sizeof(struct sf_field));
    if((p.format==0)||(p.fields==0)){sf_free(&p);return -1;}
    if(sf_work(&p,n)<0){sf_free(&p);return -1;}
    while(i<n){p.format[i]=format[i];i++;}
    if((sf_parse(&p)<0)||(sf_prepare(&p,ap)<0)){sf_free(&p);return -1;}
    if(unbounded)size=p.output+1;
    if(stream!=0){out=0;size=0;}
    if(sf_preflight(&p,out,size,format)<0){sf_free(&p);return -1;}
    rendered=sf_render(&p);if(rendered==0){sf_free(&p);return -1;}
    if(stream!=0){if((fwrite(rendered,1,p.output,stream)!=p.output)||ferror(stream)){sf_free(&p);return -1;}}
    else if(size!=0){n=p.output;if(n>=size)n=size-1;i=0;while(i<n){out[i]=rendered[i];i++;}out[n]=0;}
    sf_counts(&p);result=p.output;sf_free(&p);return result;
}
int vsnprintf(char *out,size_t size,const char *format,va_list args){return sf_format(out,size,format,args,0,0);}
int vsprintf(char *out,const char *format,va_list args){return sf_format(out,0,format,args,0,1);}
int vfprintf(FILE *stream,const char *format,va_list args){if(stream==0)return si_fail(EINVAL);return sf_format(0,0,format,args,stream,0);}
int vprintf(const char *format,va_list args){return vfprintf(stdout,format,args);}
int snprintf(char *out,size_t size,const char *format,...){va_list args;int result=0;va_start(args,format);result=vsnprintf(out,size,format,args);va_end(args);return result;}
int sprintf(char *out,const char *format,...){va_list args;int result=0;va_start(args,format);result=vsprintf(out,format,args);va_end(args);return result;}
int fprintf(FILE *stream,const char *format,...){va_list args;int result=0;va_start(args,format);result=vfprintf(stream,format,args);va_end(args);return result;}
int printf(const char *format,...){va_list args;int result=0;va_start(args,format);result=vprintf(format,args);va_end(args);return result;}
