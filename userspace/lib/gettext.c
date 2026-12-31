/* TC184. Read-only MO resources selected at application link time. Only
 * anka_gettext_catalog.py emits the resource module. No file authority,
 * mutable caller strings, or host locale state are retained. */
#include <libintl.h>
#include <anka/messages.h>
#include <errno.h>

int __anka_mo_count(void);
char *__anka_mo_data(int index);
char *__anka_mo_language(int index);
char *__anka_mo_domain(int index);
int __anka_mo_size(int index);
int __anka_mo_rule(int index);

static int gt_language;
static int gt_domain;

static char *gt_error(int e){errno=e;return 0;}

/* Charge caller scans and comparisons against the selected locale work
 * policy. Each pointer access goes through the protected byte machinery. */
static int gt_valid(const char *s,int *work){
    if(s==0)return 0;
    while(*work>0){
        *work=*work-1;
        if(*s==0)return 1;
        s++;
    }
    return 0;
}
static int gt_compare(const char *a,const char *b,int *work){
    int x=0;int y=0;
    while(*work>0){
        *work=*work-1;
        x=*a&255;y=*b&255;
        if(x!=y)return x-y;
        if(x==0)return 0;
        a++;b++;
    }
    *work=-1;return 1;
}
static char *gt_current(void){
    if(gt_domain==0)return "messages";
    return __anka_mo_domain(gt_domain-1);
}
char *libintl_textdomain(const char *domain){
    int i=0;int work=anka_locale_value(0,4,0);
    if(domain==0)return gt_current();
    if(!gt_valid(domain,&work))return gt_error(E2BIG);
    if(*domain==0||gt_compare(domain,"messages",&work)==0){
        gt_domain=0;return gt_current();
    }
    while(i<__anka_mo_count()&&work>0){
        if(gt_compare(domain,__anka_mo_domain(i),&work)==0){
            gt_domain=i+1;return gt_current();
        }
        i++;
    }
    if(work<=0)return gt_error(E2BIG);
    return gt_error(ENOENT);
}
char *anka_message_language(const char *language){
    int i=0;int work=anka_locale_value(0,4,0);
    if(language==0)return __anka_mo_language(gt_language);
    if(!gt_valid(language,&work))return gt_error(E2BIG);
    if(*language==0){gt_language=0;return __anka_mo_language(0);}
    while(i<__anka_mo_count()&&work>0){
        if(gt_compare(language,__anka_mo_language(i),&work)==0){
            gt_language=i;return __anka_mo_language(i);
        }
        i++;
    }
    if(work<=0)return gt_error(E2BIG);
    return gt_error(ENOENT);
}
char *libintl_bindtextdomain(const char *domain,const char *directory){
    /* TC196. The only root is the immutable linked catalog namespace.
     * No path normalization, caller pointer retention or filesystem lookup. */
    int work=anka_locale_value(0,4,0);
    int i=0;
    char *root="anka:/locale";
    if(domain==0||*domain==0)return gt_error(EINVAL);
    if(!gt_valid(domain,&work))return gt_error(E2BIG);
    if(directory!=0){
        if(!gt_valid(directory,&work))return gt_error(E2BIG);
        if(gt_compare(directory,root,&work)!=0){
            if(work<0)return gt_error(E2BIG);
            return gt_error(ENOTSUP);
        }
    }
    while(i<__anka_mo_count()&&work>0){
        if(gt_compare(domain,__anka_mo_domain(i),&work)==0)return root;
        i++;
    }
    if(work<=0)return gt_error(E2BIG);
    return gt_error(ENOENT);
}
char *libintl_bind_textdomain_codeset(const char *domain,const char *codeset){
    int work=anka_locale_value(0,4,0);int i=0;
    if(domain==0||!gt_valid(domain,&work)||*domain==0)return gt_error(EINVAL);
    if(codeset!=0&&gt_compare(codeset,"UTF-8",&work)!=0)return gt_error(ENOTSUP);
    while(i<__anka_mo_count()&&work>0){
        if(gt_compare(domain,__anka_mo_domain(i),&work)==0)return "UTF-8";
        i++;
    }
    return gt_error(ENOENT);
}

/* Decode four wire octets without casting storage to an integer pointer. */
static unsigned long gt_word(const char *p,int big){
    unsigned long v=0;int i=0;
    while(i<4){
        if(big)v=v*256+(p[i]&255);
        else v=v*256+(p[3-i]&255);
        i++;
    }
    return v;
}
static int gt_form(int rule,unsigned long n){
    int a=n%10;int b=n%100;
    if(rule==0)return 0;
    if(rule==1)return n!=1;
    if(rule==2)return n>1;
    if(rule!=3&&rule!=4)return -1;
    if((rule==3&&a==1&&b!=11)||(rule==4&&n==1))return 0;
    if(a>=2&&a<=4&&(b<12||b>14))return 1;
    return 2;
}
static char *gt_find(int index,const char *id,int plural,unsigned long n,int *work){
    const char *data=__anka_mo_data(index);
    int size=__anka_mo_size(index);
    int big=0;int count=0;int keys=0;int values=0;int lo=0;int hi=0;
    int mid=0;int off=0;int len=0;int cmp=0;int form=0;int end=0;
    if(data==0||size<28)return 0;
    if(gt_word(data,0)!=2500072158UL)big=1;
    if(gt_word(data,big)!=2500072158UL||gt_word(data+4,big)!=0)return 0;
    count=gt_word(data+8,big);keys=gt_word(data+12,big);values=gt_word(data+16,big);
    if(keys>size||values>size||count>(size-keys)/8||count>(size-values)/8)return 0;
    hi=count;
    while(lo<hi&&*work>0){
        *work=*work-1;
        mid=lo+(hi-lo)/2;
        len=gt_word(data+keys+8*mid,big);off=gt_word(data+keys+8*mid+4,big);
        if(off>=size||len>=size-off||data[off+len]!=0)return 0;
        cmp=gt_compare(id,data+off,work);
        if(cmp<0)hi=mid;
        else if(cmp>0)lo=mid+1;
        else{
            len=gt_word(data+values+8*mid,big);off=gt_word(data+values+8*mid+4,big);
            if(off>=size||len>=size-off||data[off+len]!=0)return 0;
            if(plural)form=gt_form(__anka_mo_rule(index),n);
            if(form<0)return 0;
            end=off+len;
            while(form>0){
                if(off>=end||*work<=0)return 0;
                *work=*work-1;
                if(data[off]==0)form--;
                off++;
            }
            if(off>=end||data[off]==0)return 0;
            return (char *)(data+off);
        }
    }
    return 0;
}
static char *gt_lookup(const char *domain,const char *id,const char *other,
                       unsigned long n,int category,int plural){
    int work=anka_locale_value(0,4,0);
    int profile=0;int i=0;char *hit=0;
    const char *language=__anka_mo_language(gt_language);
    if(category!=LC_MESSAGES)return gt_error(ENOTSUP);
    if(id==0||(plural&&other==0))return gt_error(EINVAL);
    if(domain==0)domain=gt_current();
    if(!gt_valid(id,&work)||(plural&&!gt_valid(other,&work))||!gt_valid(domain,&work))
        return gt_error(E2BIG);
    profile=anka_locale_value(0,0,0);
    if(profile>=0&&(profile&LC_MESSAGES_MASK)!=0){
        while(i<__anka_mo_count()&&work>0){
            if(gt_compare(domain,__anka_mo_domain(i),&work)==0&&
               gt_compare(language,__anka_mo_language(i),&work)==0){
                hit=gt_find(i,id,plural,n,&work);
                if(hit!=0)return hit;
                break;
            }
            i++;
        }
    }
    if(plural&&n!=1)return (char *)other;
    return (char *)id;
}
char *libintl_gettext(const char *id){return gt_lookup(0,id,0,1,LC_MESSAGES,0);}
char *libintl_dgettext(const char *d,const char *id){return gt_lookup(d,id,0,1,LC_MESSAGES,0);}
char *libintl_dcgettext(const char *d,const char *id,int c){return gt_lookup(d,id,0,1,c,0);}
char *libintl_ngettext(const char *id,const char *p,unsigned long n){return gt_lookup(0,id,p,n,LC_MESSAGES,1);}
char *libintl_dngettext(const char *d,const char *id,const char *p,unsigned long n){return gt_lookup(d,id,p,n,LC_MESSAGES,1);}
char *libintl_dcngettext(const char *d,const char *id,const char *p,unsigned long n,int c){return gt_lookup(d,id,p,n,c,1);}
