#include <libintl.h>
int main(void){
    char id[]="Search";
    locale_t l=newlocale(LC_MESSAGES_MASK,"C.UTF-8",0);
    if(!l)return 1;
    locale_t old=uselocale(l);
    if(!old)return 2;
    char *p=gettext(id);
    if(!p||p==id||*p!='A')return 3;
    if(!uselocale(old))return 4;
    freelocale(l);
    if(gettext(id)!=id||*p!='A')return 5;
    return 42;
}
