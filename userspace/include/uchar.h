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
#endif
