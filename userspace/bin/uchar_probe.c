#include <uchar.h>
#include <wchar.h>
#include <stdint.h>
#include <locale.h>
#include <errno.h>
#include <uchar.h>

static size_t split(const char *a,const char *b,size_t second,char32_t want){
 mbstate_t state={0};char32_t c=777;
 if(mbrtoc32(&c,a,1,&state)!=(size_t)-2||c!=777||mbsinit(&state)){return 1;}
 if(mbrtoc32(&c,b,second,&state)!=second||c!=want||!mbsinit(&state)){return 2;}
 return 0;
}
int main(void){
 mbstate_t state={0};mbstate_t bad={0};wchar_t wc=0;
 char32_t value=777;char8_t c8=255;char16_t c16=65535;char bytes[6];
 uint_least32_t alias=0;size_t n=0;
 if(sizeof(c8)!=1||sizeof(c16)!=2||sizeof(value)!=8||sizeof(state)!=64||sizeof(wc)!=8){return 1;}
 alias=value;if(alias!=777||c8!=255||c16!=65535){return 2;}
 if(mbrtoc32(&value,"A",1,&state)!=1||value!=65||!mbsinit(&state)){return 3;}
 value=777;errno=0;
 if(mbrtoc32(&value,"\x80",1,&state)!=(size_t)-1||errno!=EILSEQ||value!=777||!mbsinit(&state)){return 4;}
 if(setlocale(LC_CTYPE,"C.UTF-8")==0){return 5;}
 if(split("\xc4","\xb0",1,304)||split("\xe2","\x82\xac",2,8364)||split("\xf0","\x9f\x98\x80",3,128512)){return 6;}
 if(mbrtoc32(&value,"\xf4\x8f\xbf\xbf",4,&state)!=4||value!=1114111){return 7;}
 value=777;
 if(mbrtoc32(&value,"\xed\xa0",2,&state)!=(size_t)-1||errno!=EILSEQ||value!=777||!mbsinit(&state)){return 8;}
 if(mbrtoc32(&value,"\xf4\x90",2,&state)!=(size_t)-1||value!=777){return 9;}
 if(mbrtoc32(&value,"\xc2",1,&state)!=(size_t)-2||mbsinit(&state)){return 10;}
 if(mbrtoc32(&value,"",0,&state)!=(size_t)-2||mbsinit(&state)||value!=777){return 11;}
 if(mbrtoc32(&value,0,99,&state)!=(size_t)-1||!mbsinit(&state)||value!=777){return 12;}
 if(mbrtoc32(&value,0,99,&state)!=0||value!=777){return 13;}
 if(mbrtoc32(&value,"",1,&state)!=0||value!=0||!mbsinit(&state)){return 14;}
 if(mbrtoc32(0,"\xc4",1,&state)!=(size_t)-2||mbrtoc32(&value,"\xb0",1,&state)!=1||value!=304){return 15;}
 if(mbrtoc32(&value,"\xc4",1,&state)!=(size_t)-2||setlocale(LC_CTYPE,"C")==0){return 16;}
 if(mbrtoc32(&value,"\xb0",1,&state)!=(size_t)-1||!mbsinit(&state)||value!=304){return 17;}
 if(setlocale(LC_CTYPE,"C.UTF-8")==0){return 18;}
 /* n can exceed source span: only one scalar is examined. */
 if(mbrtoc32(&value,"A",18446744073709551615UL,&state)!=1||value!=65){return 19;}
 bad.format=1;bad.remaining=99;value=777;
 if(mbrtoc32(&value,"A",0,&bad)!=(size_t)-1||!mbsinit(&bad)||value!=777){return 20;}
 if(mbrtoc32(&value,"\xc4",1,0)!=(size_t)-2){return 21;}
 if(mbrtowc(&wc,"A",1,0)!=1||wc!=65||c32rtomb(0,18446744073709551615UL,0)!=1){return 22;}
 if(mbrtoc32(&value,"\xb0",1,0)!=1||value!=304){return 23;}
 bytes[0]=91;bytes[1]=92;bytes[2]=93;bytes[3]=94;bytes[4]=95;bytes[5]=96;
 n=c32rtomb(bytes+1,128512,&state);
 if(n!=4||bytes[0]!=91||bytes[1]!=240||bytes[2]!=159||bytes[3]!=152||bytes[4]!=128||bytes[5]!=96){return 24;}
 errno=0;
 if(c32rtomb(bytes+1,4294967361UL,&state)!=(size_t)-1||errno!=EILSEQ||bytes[1]!=240||!mbsinit(&state)){return 25;}
 if(c32rtomb(bytes+1,55296,&state)!=(size_t)-1||bytes[1]!=240){return 26;}
 if(c32rtomb(bytes+1,18446744073709551615UL,&state)!=(size_t)-1||bytes[1]!=240){return 27;}
 if(c32rtomb(0,18446744073709551615UL,&state)!=1||bytes[1]!=240||!mbsinit(&state)){return 28;}
 if(c32rtomb(bytes+1,0,&state)!=1||bytes[1]!=0||bytes[2]!=159){return 29;}
 if(mbrtoc32(&value,"\xe2",1,&state)!=(size_t)-2||c32rtomb(bytes+1,65,&state)!=(size_t)-1||!mbsinit(&state)||bytes[1]!=0){return 30;}
 if(setlocale(LC_CTYPE,"C")==0||c32rtomb(bytes+1,128,&state)!=(size_t)-1||bytes[1]!=0){return 31;}
 return 42;
}
