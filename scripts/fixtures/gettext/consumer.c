#include <libintl.h>
#include <anka/messages.h>
#include <errno.h>

static int same(const char *a,const char *b){
    if(a==0||b==0)return 0;
    while(*a!=0&&*a==*b){a++;b++;}
    return *a==*b;
}
int main(void){
    char search[]="Search";
    char single[]="missing";
    char many[]="missing plural";
    char lang[]="fr";
    char domain[]="editor";
    char *old=0;
    if(gettext(search)!=search)return 1;
    if(!setlocale(LC_CTYPE,"C.UTF-8"))return 2;
    if(gettext(search)!=search)return 3;
    if(!setlocale(LC_MESSAGES,"C.UTF-8"))return 4;
    if(!same(textdomain(0),"messages"))return 5;
    if(!same(gettext(search),"Ara"))return 6;
    if(!same(dgettext("messages","Exit"),"\303\207\304\261k"))return 7;
    if(!same(dcgettext("messages","menu\004Open",LC_MESSAGES),"Ac"))return 8;
    if(!same(gettext("Open"),"Basla"))return 9;
    if(!same(ngettext("file","files",1),"dosya"))return 10;
    if(!same(dngettext("messages","file","files",0),"dosyalar"))return 11;
    if(!same(dcngettext("messages","file","files",18446744073709551615UL,LC_MESSAGES),"dosyalar"))return 12;
    if(ngettext(single,many,1)!=single||ngettext(single,many,2)!=many)return 13;
    if(dgettext("missing",search)!=search)return 14;
    old=gettext(search);
    if(!same(anka_message_language(lang),"fr"))return 15;
    lang[0]='x';
    if(!same(gettext(search),"Chercher"))return 16;
    if(!same(ngettext("file","files",0),"fichier"))return 17;
    if(!same(ngettext("file","files",2),"fichiers"))return 18;
    if(!same(old,"Ara"))return 19;
    if(anka_message_language("xx")!=0||errno!=ENOENT)return 20;
    if(!same(anka_message_language(0),"fr"))return 21;
    if(!same(textdomain(domain),"editor"))return 22;
    domain[0]='x';
    if(!same(gettext(search),"Rechercher"))return 23;
    if(textdomain("unknown")!=0||!same(textdomain(0),"editor"))return 24;
    if(!same(textdomain(""),"messages"))return 25;
    if(!same(anka_message_language(""),"tr"))return 26;
    if(dcgettext("messages",search,LC_TIME)!=0||errno!=ENOTSUP)return 27;
    if(bindtextdomain("messages","/tmp")!=0||errno!=ENOTSUP)return 28;
    if(!same(bind_textdomain_codeset("messages",0),"UTF-8"))return 29;
    if(bind_textdomain_codeset("messages","ASCII")!=0||errno!=ENOTSUP)return 30;
    if(ngettext(search,0,1)!=0||errno!=EINVAL)return 31;
    if(!setlocale(LC_MESSAGES,"C"))return 32;
    if(gettext(search)!=search||!same(old,"Ara"))return 33;
    return 42;
}
