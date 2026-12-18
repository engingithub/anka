#ifndef ANKA_CTYPE_H
#define ANKA_CTYPE_H
#include <anka/locale_types.h>
/* EOF=-1 or unsigned-byte values. Invalid arguments are refused before lookup.
 * Functions evaluate their argument once and preserve errno on success. */
int isalnum(int c); int isalpha(int c); int isblank(int c); int iscntrl(int c);
int isdigit(int c); int isgraph(int c); int islower(int c); int isprint(int c);
int ispunct(int c); int isspace(int c); int isupper(int c); int isxdigit(int c);
int tolower(int c); int toupper(int c);
int isalnum_l(int c,locale_t locale);
int isalpha_l(int c,locale_t locale);
int isblank_l(int c,locale_t locale);
int iscntrl_l(int c,locale_t locale);
int isdigit_l(int c,locale_t locale);
int isgraph_l(int c,locale_t locale);
int islower_l(int c,locale_t locale);
int isprint_l(int c,locale_t locale);
int ispunct_l(int c,locale_t locale);
int isspace_l(int c,locale_t locale);
int isupper_l(int c,locale_t locale);
int isxdigit_l(int c,locale_t locale);
int tolower_l(int c,locale_t locale);
int toupper_l(int c,locale_t locale);
#endif
