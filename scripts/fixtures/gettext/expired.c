#include <libintl.h>
int main(void){
    char *key=0;
    {char tmp[]="Search";key=tmp;}
    gettext(key);
    return 1;
}
