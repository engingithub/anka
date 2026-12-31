#include <libintl.h>
#include <anka/messages.h>
#include <errno.h>
#include <langinfo.h>
#define _(s) gettext(s)
#define P_(s,p,n) ngettext(s,p,n)
static int same(const char *a,const char *b){
    if(!a||!b)return 0;
    while(*a && *a==*b){a++;b++;}
    return *a==*b;
}
int main(void){
    char mode[1];
    char domain[] = PACKAGE;
    char directory[] = LOCALEDIR;
    char key[]="Search";
    char missing[]="TC196 absent";
    char bad[1];
    char *root=0;
    char *hit=0;
    mode[0]='R';
#ifdef TC196_DRIVER
    if(read_bytes(mode,1)!=1)return 1;
#endif
    if(!same(textdomain(0),"messages")||gettext(key)!=key)return 2;
    if(!setlocale(LC_ALL,"")||!same(nl_langinfo(CODESET),"UTF-8"))return 3;
    root=bindtextdomain(domain,directory);
    if(!same(root,LOCALEDIR)||root==directory)return 4;
    if(!same(textdomain(domain),PACKAGE))return 5;
    directory[0]='x';domain[0]='x';
    if(!same(bindtextdomain(PACKAGE,0),LOCALEDIR)||!same(textdomain(0),PACKAGE))return 6;
    if(bindtextdomain(PACKAGE,"/usr/share/locale")||errno!=ENOTSUP)return 7;
    if(bindtextdomain(PACKAGE,"anka:/locale/../locale")||errno!=ENOTSUP)return 8;
    if(bindtextdomain(PACKAGE,"anka:/locale/")||errno!=ENOTSUP)return 9;
    if(bindtextdomain("other",LOCALEDIR)||errno!=ENOENT)return 10;
    if(bindtextdomain("",LOCALEDIR)||errno!=EINVAL)return 11;
    if(bindtextdomain(0,0)||errno!=EINVAL)return 12;
    if(!same(anka_message_language(0),"tr"))return 13;
    if(anka_message_language("fr")||errno!=ENOENT)return 14;
    hit=_(key);
    if(hit==key||!same(hit,"Ara"))return 15;
    if(!same(_("Exit"),"\303\207\304\261k"))return 16;
    if(!same(P_("word","words",1),"kelime"))return 17;
    if(!same(P_("word","words",2),"kelimeler"))return 18;
    if(_(missing)!=missing||dgettext("other",key)!=key)return 19;
    if(!setlocale(LC_MESSAGES,"C")||_(key)!=key||!same(hit,"Ara"))return 20;
    if(!setlocale(LC_MESSAGES,"C.UTF-8")||!same(_(key),"Ara"))return 21;
    if(mode[0]=='W')hit[0]='x';
    if(mode[0]=='D')root[0]='x';
    if(mode[0]=='U'){bad[0]='a';bindtextdomain(PACKAGE,bad);}
    if(mode[0]!='R')return 22;
    return 42;
}
