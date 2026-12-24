/* TC153 test-only application: all nine public declarations and symbol routes.
 * No real locale catalog is selected by this fixture. */
#include <libintl.h>
#include <locale.h>
#include <libintl.h>
#if LC_MESSAGES != 5
#error TC153 wrong locale category
#endif
int main(){
    unsigned long n=18446744073709551614UL;
    char *r=gettext("m");
    if(r[0]!='A')return 1;
    r=dgettext("d","m");if(r[0]!='B')return 2;
    r=dcgettext("d","m",LC_MESSAGES);if(r[0]!='C')return 3;
    r=ngettext("s","p",n++);if(r[0]!='D'||n!=18446744073709551615UL)return 4;
    r=dngettext("d","s","p",n);if(r[0]!='E')return 5;
    r=dcngettext("d","s","p",n,LC_MESSAGES);if(r[0]!='F')return 6;
    r=textdomain("d");if(r[0]!='G')return 7;
    r=bindtextdomain("d","directory");if(r[0]!='H')return 8;
    r=bind_textdomain_codeset("d","UTF-8");if(r[0]!='I')return 9;
    return 42;
}
