/* TC142: deterministic byte C profile and pinned Unicode 17.0.0 profile. */
#include <locale.h>
#include <wctype.h>
#include <wchar.h>
#include <ctype.h>
#include <errno.h>
void *__anka_locale_ref(void *handle,const void *argument,int operation);
int __anka_locale_profile(locale_t locale);
int __anka_unicode_alnum(int c);
int __anka_unicode_alpha(int c);
int __anka_unicode_blank(int c);
int __anka_unicode_cntrl(int c);
int __anka_unicode_digit(int c);
int __anka_unicode_graph(int c);
int __anka_unicode_lower(int c);
int __anka_unicode_print(int c);
int __anka_unicode_punct(int c);
int __anka_unicode_space(int c);
int __anka_unicode_upper(int c);
int __anka_unicode_xdigit(int c);
int __anka_unicode_tolower(int c);
int __anka_unicode_toupper(int c);
int __anka_unicode_width(int c);
int __anka_wide_valid(int c){return (0<=c)&&(c<=1114111)&&!((55296<=c)&&(c<=57343));}
int __anka_wide_class(int c,int code,int profile){
 if(!__anka_wide_valid(c)){return 0;}
 if((profile&1)==0){if(127<c){return 0;}
 if(code==1){return isalnum(c);}
 if(code==2){return isalpha(c);}
 if(code==3){return isblank(c);}
 if(code==4){return iscntrl(c);}
 if(code==5){return isdigit(c);}
 if(code==6){return isgraph(c);}
 if(code==7){return islower(c);}
 if(code==8){return isprint(c);}
 if(code==9){return ispunct(c);}
 if(code==10){return isspace(c);}
 if(code==11){return isupper(c);}
 if(code==12){return isxdigit(c);}
 return 0;}
 if(code==1){return __anka_unicode_alnum(c);}
 if(code==2){return __anka_unicode_alpha(c);}
 if(code==3){return __anka_unicode_blank(c);}
 if(code==4){return __anka_unicode_cntrl(c);}
 if(code==5){return (c<=127)&&isdigit(c);}
 if(code==6){return __anka_unicode_graph(c);}
 if(code==7){return __anka_unicode_lower(c);}
 if(code==8){return __anka_unicode_print(c);}
 if(code==9){return __anka_unicode_punct(c);}
 if(code==10){return __anka_unicode_space(c);}
 if(code==11){return __anka_unicode_upper(c);}
 if(code==12){return (c<=127)&&isxdigit(c);}
 return 0;}
int iswalnum(wint_t c){return __anka_wide_class(c,1,__anka_locale_profile(0));}
int iswalpha(wint_t c){return __anka_wide_class(c,2,__anka_locale_profile(0));}
int iswblank(wint_t c){return __anka_wide_class(c,3,__anka_locale_profile(0));}
int iswcntrl(wint_t c){return __anka_wide_class(c,4,__anka_locale_profile(0));}
int iswdigit(wint_t c){return __anka_wide_class(c,5,__anka_locale_profile(0));}
int iswgraph(wint_t c){return __anka_wide_class(c,6,__anka_locale_profile(0));}
int iswlower(wint_t c){return __anka_wide_class(c,7,__anka_locale_profile(0));}
int iswprint(wint_t c){return __anka_wide_class(c,8,__anka_locale_profile(0));}
int iswpunct(wint_t c){return __anka_wide_class(c,9,__anka_locale_profile(0));}
int iswspace(wint_t c){return __anka_wide_class(c,10,__anka_locale_profile(0));}
int iswupper(wint_t c){return __anka_wide_class(c,11,__anka_locale_profile(0));}
int iswxdigit(wint_t c){return __anka_wide_class(c,12,__anka_locale_profile(0));}
int __anka_wide_case(int c,int operation,int profile){
 if(!__anka_wide_valid(c)){return c;}
 if((profile&1)==0){if(127<c){return c;}if(operation==1){return tolower(c);}return toupper(c);}
 if(operation==1){return __anka_unicode_tolower(c);}return __anka_unicode_toupper(c);
}
wint_t towlower(wint_t c){return __anka_wide_case(c,1,__anka_locale_profile(0));}
wint_t towupper(wint_t c){return __anka_wide_case(c,2,__anka_locale_profile(0));}
wctype_t wctype(const char *name){return __anka_locale_ref(0,name,5);}
wctype_t wctype_l(const char *name,locale_t locale){if(locale==0){errno=EINVAL;return 0;}return __anka_locale_ref(locale,name,5);}
wctrans_t wctrans(const char *name){return __anka_locale_ref(0,name,6);}
wctrans_t wctrans_l(const char *name,locale_t locale){if(locale==0){errno=EINVAL;return 0;}return __anka_locale_ref(locale,name,6);}
int __anka_iswctype(wint_t c,wctype_t desc,locale_t locale){
 int profile=__anka_locale_profile(locale);int code=anka_locale_value(desc,2,profile);
 if(code<0){anka_byte_check(0,1,0);}return __anka_wide_class(c,code,profile);
}
int iswctype(wint_t c,wctype_t desc){return __anka_iswctype(c,desc,0);}
wint_t __anka_towctrans(wint_t c,wctrans_t desc,locale_t locale){
 int profile=__anka_locale_profile(locale);int code=anka_locale_value(desc,3,profile);
 if(code<0){anka_byte_check(0,1,0);}return __anka_wide_case(c,code,profile);
}
wint_t towctrans(wint_t c,wctrans_t desc){return __anka_towctrans(c,desc,0);}
int wcwidth(wchar_t c){int profile=__anka_locale_profile(0);
 if(c==0){return 0;}if(!__anka_wide_class(c,8,profile)){return -1;}
 if((profile&1)==0){return 1;}return __anka_unicode_width(c);
}
int wcswidth(const wchar_t *s,size_t n){size_t i=0;int total=0;int width=0;
 int budget=anka_locale_value(0,4,0);
 while(i<n){if(budget<=0){errno=E2BIG;return -1;}budget=budget-1;
  if(s[i]==0){return total;}width=wcwidth(s[i]);if(width<0){return -1;}
  if(9223372036854775807-width<total){errno=ERANGE;return -1;}total=total+width;i=i+1;
 }return total;
}

int __anka_locale_explicit(locale_t locale);
int iswctype_l(wint_t c,wctype_t desc,locale_t locale){__anka_locale_explicit(locale);return __anka_iswctype(c,desc,locale);}
wint_t towctrans_l(wint_t c,wctrans_t desc,locale_t locale){__anka_locale_explicit(locale);return __anka_towctrans(c,desc,locale);}
int iswalnum_l(wint_t c,locale_t locale){return __anka_wide_class(c,1,__anka_locale_explicit(locale));}
int iswalpha_l(wint_t c,locale_t locale){return __anka_wide_class(c,2,__anka_locale_explicit(locale));}
int iswblank_l(wint_t c,locale_t locale){return __anka_wide_class(c,3,__anka_locale_explicit(locale));}
int iswcntrl_l(wint_t c,locale_t locale){return __anka_wide_class(c,4,__anka_locale_explicit(locale));}
int iswdigit_l(wint_t c,locale_t locale){return __anka_wide_class(c,5,__anka_locale_explicit(locale));}
int iswgraph_l(wint_t c,locale_t locale){return __anka_wide_class(c,6,__anka_locale_explicit(locale));}
int iswlower_l(wint_t c,locale_t locale){return __anka_wide_class(c,7,__anka_locale_explicit(locale));}
int iswprint_l(wint_t c,locale_t locale){return __anka_wide_class(c,8,__anka_locale_explicit(locale));}
int iswpunct_l(wint_t c,locale_t locale){return __anka_wide_class(c,9,__anka_locale_explicit(locale));}
int iswspace_l(wint_t c,locale_t locale){return __anka_wide_class(c,10,__anka_locale_explicit(locale));}
int iswupper_l(wint_t c,locale_t locale){return __anka_wide_class(c,11,__anka_locale_explicit(locale));}
int iswxdigit_l(wint_t c,locale_t locale){return __anka_wide_class(c,12,__anka_locale_explicit(locale));}
wint_t towlower_l(wint_t c,locale_t locale){return __anka_wide_case(c,1,__anka_locale_explicit(locale));}
wint_t towupper_l(wint_t c,locale_t locale){return __anka_wide_case(c,2,__anka_locale_explicit(locale));}
