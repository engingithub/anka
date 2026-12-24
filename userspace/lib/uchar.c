/* TC154: use the existing TC142 codec on staged ordinary data, not
 * pointer reinterpretation between signed wchar_t and unsigned char32_t. */
#include <uchar.h>
#include <wchar.h>

/* Private C32 defaults are distinct from each other and TC142 wide defaults. */
static mbstate_t anka_c32_decode_state;
static mbstate_t anka_c32_encode_state;

size_t mbrtoc32(char32_t *out,const char *src,size_t n,mbstate_t *state){
 mbstate_t next;
 wchar_t scalar=0;
 char byte=0;
 size_t used=0;
 size_t result=0;
 if(state==0){state=&anka_c32_decode_state;}
 anka_byte_check(state,sizeof(mbstate_t),0);
 anka_byte_check(state,sizeof(mbstate_t),1);
 next=*state;
 /* Validate the serialized state even when no user input is read.
  * The local byte supplies a nonnull source with length zero. */
 result=mbrtowc(0,&byte,0,&next);
 if(result==(size_t)-1){
  anka_byte_check(state,sizeof(mbstate_t),1);*state=next;return result;
 }
 if(src==0){
  result=mbrtowc(0,0,0,&next);
  anka_byte_check(state,sizeof(mbstate_t),1);*state=next;return result;
 }
 if(n==0){return (size_t)-2;}
 while(used<n){
  /* TC134/BA155 validates the current one-byte access, not all n bytes. */
  byte=anka_byte_check(src+used,1,2);
  used=used+1;
  result=mbrtowc(&scalar,&byte,1,&next);
  if(result==(size_t)-1){
   anka_byte_check(state,sizeof(mbstate_t),1);*state=next;return result;
  }
  if(result!=(size_t)-2){
   if(out!=0){
    /* Both complete spans and physical non-overlap before publication. */
    anka_byte_check(state,sizeof(mbstate_t),1);
    if(anka_byte_pair(out,state,sizeof(char32_t),sizeof(mbstate_t))!=0){
     anka_byte_check(0,1,0);return 0;
    }
    *out=(char32_t)scalar;
   }
   anka_byte_check(state,sizeof(mbstate_t),1);*state=next;
   if(result==0){return 0;}return used;
  }
 }
 anka_byte_check(state,sizeof(mbstate_t),1);*state=next;
 return (size_t)-2;
}

size_t c32rtomb(char *out,char32_t value,mbstate_t *state){
 mbstate_t next;
 char bytes[4];
 size_t result=0;
 size_t i=0;
 if(state==0){state=&anka_c32_encode_state;}
 anka_byte_check(state,sizeof(mbstate_t),0);
 anka_byte_check(state,sizeof(mbstate_t),1);
 next=*state;
 /* Validate the complete unsigned carrier before converting to wchar_t.
  * TC142 performs the encoding/error reset on the local state. */
 if(out==0){result=wcrtomb(0,0,&next);}
 else if((1114111<value)||((55296<=value)&&(value<=57343))){
  result=wcrtomb(bytes,-1,&next);
 }else{result=wcrtomb(bytes,(wchar_t)value,&next);}
 if((out!=0)&&(result!=(size_t)-1)){
  anka_byte_check(state,sizeof(mbstate_t),1);
  if(anka_byte_pair(out,state,result,sizeof(mbstate_t))!=0){
   anka_byte_check(0,1,0);return 0;
  }
  while(i<result){
   anka_byte_check(out+i,bytes[i],3);
   i=i+1;
  }
 }
 anka_byte_check(state,sizeof(mbstate_t),1);*state=next;
 return result;
}
