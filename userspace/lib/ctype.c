#include <ctype.h>
/* TC142 C/POSIX byte classes, including in C.UTF-8. No Unicode byte guessing. */
int __anka_ctype_input(int c){if((c<-1)||(255<c)){return anka_byte_check(0,1,0);}return c;}
int isupper(int c){c=__anka_ctype_input(c);return (65<=c)&&(c<=90);}
int islower(int c){c=__anka_ctype_input(c);return (97<=c)&&(c<=122);}
int isalpha(int c){return isupper(c)||islower(c);}
int isdigit(int c){c=__anka_ctype_input(c);return (48<=c)&&(c<=57);}
int isalnum(int c){return isalpha(c)||isdigit(c);}
int isblank(int c){c=__anka_ctype_input(c);return (c==9)||(c==32);}
int iscntrl(int c){c=__anka_ctype_input(c);return ((0<=c)&&(c<32))||(c==127);}
int isgraph(int c){c=__anka_ctype_input(c);return (33<=c)&&(c<=126);}
int isprint(int c){c=__anka_ctype_input(c);return (32<=c)&&(c<=126);}
int ispunct(int c){return isgraph(c)&&!isalnum(c);}
int isspace(int c){c=__anka_ctype_input(c);return (c==32)||((9<=c)&&(c<=13));}
int isxdigit(int c){c=__anka_ctype_input(c);return isdigit(c)||((65<=c)&&(c<=70))||((97<=c)&&(c<=102));}
int tolower(int c){c=__anka_ctype_input(c);if(isupper(c)){return c+32;}return c;}
int toupper(int c){c=__anka_ctype_input(c);if(islower(c)){return c-32;}return c;}

int __anka_locale_explicit(locale_t locale);
int isalnum_l(int c,locale_t locale){__anka_locale_explicit(locale);return isalnum(c);}
int isalpha_l(int c,locale_t locale){__anka_locale_explicit(locale);return isalpha(c);}
int isblank_l(int c,locale_t locale){__anka_locale_explicit(locale);return isblank(c);}
int iscntrl_l(int c,locale_t locale){__anka_locale_explicit(locale);return iscntrl(c);}
int isdigit_l(int c,locale_t locale){__anka_locale_explicit(locale);return isdigit(c);}
int isgraph_l(int c,locale_t locale){__anka_locale_explicit(locale);return isgraph(c);}
int islower_l(int c,locale_t locale){__anka_locale_explicit(locale);return islower(c);}
int isprint_l(int c,locale_t locale){__anka_locale_explicit(locale);return isprint(c);}
int ispunct_l(int c,locale_t locale){__anka_locale_explicit(locale);return ispunct(c);}
int isspace_l(int c,locale_t locale){__anka_locale_explicit(locale);return isspace(c);}
int isupper_l(int c,locale_t locale){__anka_locale_explicit(locale);return isupper(c);}
int isxdigit_l(int c,locale_t locale){__anka_locale_explicit(locale);return isxdigit(c);}
int tolower_l(int c,locale_t locale){__anka_locale_explicit(locale);return tolower(c);}
int toupper_l(int c,locale_t locale){__anka_locale_explicit(locale);return toupper(c);}
