#include <ctype.h>
#include <errno.h>
#include <locale.h>
#include <langinfo.h>
#include <wchar.h>
#include <wctype.h>
union Cell { int number; int *pointer; };
union Cell saved={.number=42};
int *saved_alias=&saved.number;
int visits;
int main(void){
 union Cell a={.number=42};union Cell b={.pointer=0};
 int answer=42;int *captured=0;mbstate_t state={0};wchar_t wc=17;char out[4];
 locale_t locale=0;locale_t clone=0;wctype_t letters=0;wctrans_t lower=0;
 visits++;if(visits!=1){return 1;}
 if((sizeof(union Cell)!=16)||(sizeof(mbstate_t)!=64)||(sizeof(wchar_t)!=8)){return 2;}
 b=a;if((b.number!=42)||(*saved_alias!=42)){return 3;}
 a.pointer=&answer;captured=a.pointer;a.number=7;if(*captured!=42){return 4;}
 errno=ENOMEM;if(!isalpha(65)||isdigit(65)||isalpha(196)||tolower(-1)!=-1||errno!=ENOMEM){return 5;}
 if(MB_CUR_MAX!=1||setlocale(LC_ALL,"C.UTF-8")==0||MB_CUR_MAX!=4){return 6;}
 if(!iswalpha(304)||towlower(304)!=105||towupper(305)!=73||iswdigit(1633)||wcwidth(19968)!=2||wcwidth(769)!=0){return 7;}
 letters=wctype("alpha");lower=wctrans("tolower");if(!iswctype(304,letters)||towctrans(304,lower)!=105){return 8;}
 if(mbrtowc(&wc,"\xc4",1,&state)!=-2||mbsinit(&state)){return 9;}
 if(mbrtowc(&wc,"\xb0",1,&state)!=1||wc!=304||!mbsinit(&state)){return 10;}
 if(wcrtomb(out,wc,&state)!=2||out[0]!=196||out[1]!=176){return 11;}
 wc=42;errno=0;if(mbrtowc(&wc,"\xc0\xaf",2,&state)!=-1||errno!=EILSEQ||wc!=42||!mbsinit(&state)){return 12;}
 locale=newlocale(LC_ALL_MASK,"C",0);if(locale==0){return 13;}
 clone=duplocale(locale);if(clone==0){return 14;}
 if(iswalpha_l(304,clone)||!isalpha_l(65,clone)||tolower_l(65,clone)!=97){return 17;}
 uselocale(clone);if(MB_CUR_MAX!=1||iswalpha(304)){return 15;}
 uselocale(LC_GLOBAL_LOCALE);freelocale(clone);freelocale(locale);
 if(MB_CUR_MAX!=4||nl_langinfo(CODESET)[0]!=85||localeconv()->decimal_point[0]!=46){return 16;}
 return 42;
}
