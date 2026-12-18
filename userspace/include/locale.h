#ifndef ANKA_LOCALE_H
#define ANKA_LOCALE_H
#include <anka/locale_types.h>
#define LC_CTYPE 0
#define LC_COLLATE 1
#define LC_NUMERIC 2
#define LC_MONETARY 3
#define LC_TIME 4
#define LC_MESSAGES 5
#define LC_ALL 6
#define LC_CTYPE_MASK 1
#define LC_COLLATE_MASK 2
#define LC_NUMERIC_MASK 4
#define LC_MONETARY_MASK 8
#define LC_TIME_MASK 16
#define LC_MESSAGES_MASK 32
#define LC_ALL_MASK 63
#define LC_GLOBAL_LOCALE (__anka_locale_global())
struct lconv {char *decimal_point;char *thousands_sep;char *grouping;
 char *int_curr_symbol;char *currency_symbol;char *mon_decimal_point;
 char *mon_thousands_sep;char *mon_grouping;char *positive_sign;char *negative_sign;
 char int_frac_digits;char frac_digits;char p_cs_precedes;char p_sep_by_space;
 char n_cs_precedes;char n_sep_by_space;char p_sign_posn;char n_sign_posn;
 char int_p_cs_precedes;char int_p_sep_by_space;char int_n_cs_precedes;
 char int_n_sep_by_space;char int_p_sign_posn;char int_n_sign_posn;};
char *setlocale(int category,const char *name);
struct lconv *localeconv(void);
locale_t __anka_locale_global(void);
locale_t newlocale(int mask,const char *name,locale_t base);
locale_t duplocale(locale_t source);
locale_t uselocale(locale_t locale);
void freelocale(locale_t locale);
int __anka_mb_cur_max(void);
#define MB_CUR_MAX (__anka_mb_cur_max())
#endif
