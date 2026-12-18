/* TC142 handles and snapshots are supplied by the protected locale service. */
#include <locale.h>
#include <errno.h>
#include <langinfo.h>
void *__anka_locale_ref(void *handle,const void *argument,int operation){
 void *result=anka_locale_ref(handle,argument,operation);
 int error=anka_locale_value(0,1,0);if(error!=0){errno=error;}return result;
}
int __anka_locale_profile(locale_t locale){int result=anka_locale_value(locale,0,0);
 if(result<0){anka_byte_check(0,1,0);}return result;
}
locale_t __anka_locale_global(void){return __anka_locale_ref(0,0,0);}
locale_t newlocale(int mask,const char *name,locale_t base){
 if((mask<0)||(63<mask)){errno=EINVAL;return 0;}
 return __anka_locale_ref(base,name,1+(mask<<8));
}
locale_t duplocale(locale_t source){return __anka_locale_ref(source,0,2);}
locale_t uselocale(locale_t locale){return __anka_locale_ref(locale,0,3);}
void freelocale(locale_t locale){__anka_locale_ref(locale,0,4);}
char *setlocale(int category,const char *name){
 if((category<0)||(6<category)){errno=EINVAL;return 0;}
 return __anka_locale_ref(0,name,7+(category<<8));
}
struct lconv *localeconv(void){return __anka_locale_ref(0,0,8);}
char *nl_langinfo(int item){if((item<0)||(10<item)){errno=EINVAL;return 0;}return __anka_locale_ref(0,0,9+(item<<8));}
char *nl_langinfo_l(int item,locale_t locale){if((item<0)||(10<item)||(locale==0)){errno=EINVAL;return 0;}return __anka_locale_ref(locale,0,9+(item<<8));}
int __anka_mb_cur_max(void){if((__anka_locale_profile(0)&1)!=0){return 4;}return 1;}

int __anka_locale_explicit(locale_t locale){int result=anka_locale_value(locale,13,0);if(result<0){anka_byte_check(0,1,0);}return result;}
