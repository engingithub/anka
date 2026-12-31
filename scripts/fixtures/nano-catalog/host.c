/* Host algorithm check. Only the three locale operations are doubles. */
#include <locale.h>
#include <langinfo.h>
static int mask;
static int budget=1048576;
int anka_locale_value(int handle,int op,int arg){
    if(op==4)return budget;
    if(op==0)return mask;
    return -1;
}
char *setlocale(int category,const char *name){
    if(category==LC_ALL && *name==0)mask=63;
    else if(category==LC_MESSAGES)mask=(mask&31)|(name[1]?32:0);
    else return 0;
    return "ok";
}
char *nl_langinfo(int item){return "UTF-8";}
#include <libintl.h>
#include <errno.h>
int check_budget(void){
    budget=1;
    if(bindtextdomain("nano","anka:/locale")!=0||errno!=E2BIG)return 1;
    budget=1048576;
    return 0;
}
