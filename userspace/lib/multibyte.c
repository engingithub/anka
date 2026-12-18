/* TC142 mbstate is data, never authority. All partial states are validated
 * against the reachable decoder ranges and the selected 256-bit profile. */
#include <wchar.h>
#include <locale.h>
#include <errno.h>
static mbstate_t anka_decode_state;
static mbstate_t anka_encode_state;
int __anka_locale_profile(locale_t locale);
void anka_mb_reset(mbstate_t *s){s->format=0;s->prefix=0;s->remaining=0;s->bounds=0;
 s->profile[0]=0;s->profile[1]=0;s->profile[2]=0;s->profile[3]=0;}
int mbsinit(const mbstate_t *s){if(s==0){return 1;}
 return (s->format==0)&&(s->prefix==0)&&(s->remaining==0)&&(s->bounds==0)&&
 (s->profile[0]==0)&&(s->profile[1]==0)&&(s->profile[2]==0)&&(s->profile[3]==0);
}
int anka_mb_valid(mbstate_t *s){unsigned int c=s->prefix;unsigned int low=s->bounds&255;unsigned int high=s->bounds>>8;int i=0;
 if(mbsinit(s)){return 1;}if((s->format!=1)||(s->remaining<1)||(3<s->remaining)){return 0;}
 if((__anka_locale_profile(0)&1)==0){return 0;}
 while(i<4){if(s->profile[i]!=(unsigned int)anka_locale_value(0,8+i,0)){return 0;}i=i+1;}
 if(s->remaining==3){return ((c==0)&&(low==144)&&(high==191))||
  ((1<=c)&&(c<=3)&&(low==128)&&(high==191))||((c==4)&&(low==128)&&(high==143));}
 if(s->remaining==2){return ((c==0)&&(low==160)&&(high==191))||
  ((c==13)&&(low==128)&&(high==159))||((1<=c)&&(c<=271)&&(c!=13)&&(low==128)&&(high==191));}
 return (((2<=c)&&(c<=863))||((896<=c)&&(c<=17407)))&&(low==128)&&(high==191);
}
size_t anka_mb_error(mbstate_t *s){anka_mb_reset(s);errno=EILSEQ;return (size_t)-1;}
size_t mbrtowc(wchar_t *out,const char *src,size_t n,mbstate_t *state){
 mbstate_t next;size_t used=0;int c=0;int i=0;int profile=__anka_locale_profile(0);
 if(state==0){state=&anka_decode_state;}anka_byte_check(state,64,1);next=*state;
 if(!anka_mb_valid(&next)){return anka_mb_error(state);}
 if(src==0){if(!mbsinit(&next)){return anka_mb_error(state);}anka_mb_reset(state);return 0;}
 if(n==0){return (size_t)-2;}
 while(used<n){c=src[used];used=used+1;
  if(next.remaining==0){
   if(c<128){next.prefix=c;}else{
    if((profile&1)==0){return anka_mb_error(state);}
    next.bounds=128+(191<<8);
    if((194<=c)&&(c<=223)){next.prefix=c&31;next.remaining=1;}
    else if((224<=c)&&(c<=239)){next.prefix=c&15;next.remaining=2;
     if(c==224){next.bounds=160+(191<<8);}if(c==237){next.bounds=128+(159<<8);}}
    else if((240<=c)&&(c<=244)){next.prefix=c&7;next.remaining=3;
     if(c==240){next.bounds=144+(191<<8);}if(c==244){next.bounds=128+(143<<8);}}
    else{return anka_mb_error(state);}
    next.format=1;i=0;while(i<4){next.profile[i]=(unsigned int)anka_locale_value(0,8+i,0);i=i+1;}
   }
  }else{
   if((c<(next.bounds&255))||((next.bounds>>8)<c)){return anka_mb_error(state);}
   next.prefix=(next.prefix<<6)|(c&63);next.remaining=next.remaining-1;next.bounds=128+(191<<8);
  }
  if(next.remaining==0){if(out!=0){anka_byte_check(out,8,1);*out=next.prefix;}
   c=next.prefix;anka_mb_reset(state);if(c==0){return 0;}return used;}
 }
 *state=next;return (size_t)-2;
}
size_t mbrlen(const char *src,size_t n,mbstate_t *state){return mbrtowc(0,src,n,state);}
size_t wcrtomb(char *out,wchar_t value,mbstate_t *state){char bytes[4];int count=1;int i=0;int profile=__anka_locale_profile(0);
 if(state==0){state=&anka_encode_state;}anka_byte_check(state,64,1);
 if(!mbsinit(state)){return anka_mb_error(state);}
 if(out==0){anka_mb_reset(state);return 1;}
 if((value<0)||(1114111<value)||((55296<=value)&&(value<=57343))||(((profile&1)==0)&&(127<value))){return anka_mb_error(state);}
 if(value<128){bytes[0]=value;}else if(value<2048){count=2;bytes[0]=192|(value>>6);bytes[1]=128|(value&63);}
 else if(value<65536){count=3;bytes[0]=224|(value>>12);bytes[1]=128|((value>>6)&63);bytes[2]=128|(value&63);}
 else{count=4;bytes[0]=240|(value>>18);bytes[1]=128|((value>>12)&63);bytes[2]=128|((value>>6)&63);bytes[3]=128|(value&63);}
 anka_byte_check(out,count,1);while(i<count){out[i]=bytes[i];i=i+1;}anka_mb_reset(state);return count;
}
size_t mbsrtowcs(wchar_t *out,const char **src,size_t n,mbstate_t *state){
 mbstate_t copy;mbstate_t initial;const char *p=*src;const char *start=p;size_t count=0;size_t used=0;wchar_t c=0;int budget=anka_locale_value(0,4,0);
 if(state==0){state=&anka_decode_state;}copy=*state;
 if(out==0){state=&copy;}initial=*state;
 while((out==0)||(count<n)){
  if(budget<=0){if(out!=0){*src=start;*state=initial;}errno=E2BIG;return (size_t)-1;}budget=budget-1;
  used=mbrtowc(&c,p,1,state);
  if(used==(size_t)-1){if(out!=0){*src=start;}return used;}
  if(used==(size_t)-2){p=p+1;continue;}
  if(out!=0){out[count]=c;}
  if(c==0){if(out!=0){*src=0;}return count;}
  p=p+1;start=p;initial=*state;count=count+1;
 }
 *src=p;return count;
}
size_t wcsrtombs(char *out,const wchar_t **src,size_t n,mbstate_t *state){
 mbstate_t copy;const wchar_t *p=*src;size_t count=0;size_t used=0;size_t i=0;char bytes[4];int budget=anka_locale_value(0,4,0);
 if(state==0){state=&anka_encode_state;}copy=*state;if(out==0){state=&copy;}
 while(1){if((out!=0)&&(count==n)){*src=p;return count;}
  if(budget<=0){if(out!=0){*src=p;}errno=E2BIG;return (size_t)-1;}budget=budget-1;
  used=wcrtomb(bytes,*p,state);if(used==(size_t)-1){if(out!=0){*src=p;}return used;}
  if((out!=0)&&(n-count<used)){*src=p;return count;}
  if(out!=0){anka_byte_check(out+count,used,1);i=0;while(i<used){out[count+i]=bytes[i];i=i+1;}}
  if(*p==0){if(out!=0){*src=0;}return count;}
  if((size_t)-1-used<count){errno=ERANGE;return (size_t)-1;}count=count+used;p=p+1;
 }
 return count;
}
