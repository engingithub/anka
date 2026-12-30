#ifndef ANKA_UCHAR_H
#define ANKA_UCHAR_H
/* TC154: selected C23 character types and C32 conversions.
 * C8/C16 conversion APIs and complete header-version claims remain separate. */
#include <stddef.h>
#include <anka/locale_types.h>
typedef unsigned char char8_t;
typedef unsigned short char16_t;
size_t mbrtoc32(char32_t *out,const char *src,size_t n,mbstate_t *state);
size_t c32rtomb(char *out,char32_t value,mbstate_t *state);
/* TC163. Selected gnulib callback interface, independent of wctype_t. */
#include <wchar.h>
typedef int (*c32_type_test_t)(wint_t);
int c32isalnum(wint_t wc);
int c32isalpha(wint_t wc);
int c32isblank(wint_t wc);
int c32iscntrl(wint_t wc);
int c32isdigit(wint_t wc);
int c32isgraph(wint_t wc);
int c32islower(wint_t wc);
int c32isprint(wint_t wc);
int c32ispunct(wint_t wc);
int c32isspace(wint_t wc);
int c32isupper(wint_t wc);
int c32isxdigit(wint_t wc);
c32_type_test_t c32_get_type_test(const char *name);
int c32_apply_type_test(wint_t wc,c32_type_test_t property);
wint_t btoc32(int c);
/* TC164. Single-character case conversion in the current LC_CTYPE. */
wint_t c32toupper(wint_t wc);
wint_t c32tolower(wint_t wc);
#endif
