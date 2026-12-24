/* Test-only linker/ABI fixture. NOT gettext, not installed or linked by
 * production packages. Return distinct sentinels for exact argument routes. */
#include <locale.h>
#include <libintl.h>
char *libintl_gettext(const char *m){
    if(m[0]=='m')return "A";return "!";
}
char *libintl_dgettext(const char *d,const char *m){
    if(d[0]=='d'&&m[0]=='m')return "B";return "!";
}
char *libintl_dcgettext(const char *d,const char *m,int c){
    if(d[0]=='d'&&m[0]=='m'&&c==LC_MESSAGES)return "C";return "!";
}
char *libintl_ngettext(const char *s,const char *p,unsigned long n){
    if(s[0]=='s'&&p[0]=='p'&&n==18446744073709551614UL)return "D";return "!";
}
char *libintl_dngettext(const char *d,const char *s,const char *p,unsigned long n){
    if(d[0]=='d'&&s[0]=='s'&&p[0]=='p'&&n==18446744073709551615UL)return "E";return "!";
}
char *libintl_dcngettext(const char *d,const char *s,const char *p,unsigned long n,int c){
    if(d[0]=='d'&&s[0]=='s'&&p[0]=='p'&&n==18446744073709551615UL&&c==LC_MESSAGES)return "F";return "!";
}
char *libintl_textdomain(const char *d){
    if(d[0]=='d')return "G";return "!";
}
char *libintl_bindtextdomain(const char *d,const char *dir){
    if(d[0]=='d'&&dir[0]=='d'&&dir[1]=='i')return "H";return "!";
}
char *libintl_bind_textdomain_codeset(const char *d,const char *c){
    if(d[0]=='d'&&c[0]=='U'&&c[4]=='8')return "I";return "!";
}
