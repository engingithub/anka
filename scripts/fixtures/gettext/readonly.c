#include <libintl.h>
int main(void){
    char key[]="Search";
    if(!setlocale(LC_MESSAGES,"C.UTF-8"))return 1;
    char *p=gettext(key);
    if(p==0||p==key||*p!='A')return 2;
    *p='x';
    return 3;
}
