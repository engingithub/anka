#ifndef ANKA_WCHAR_H
#define ANKA_WCHAR_H
#include <stddef.h>
#include <anka/locale_types.h>
wint_t btowc(int c);
int mbsinit(const mbstate_t *state);
size_t mbrtowc(wchar_t *out,const char *src,size_t n,mbstate_t *state);
size_t mbrlen(const char *src,size_t n,mbstate_t *state);
size_t wcrtomb(char *out,wchar_t value,mbstate_t *state);
size_t mbsrtowcs(wchar_t *out,const char **src,size_t n,mbstate_t *state);
size_t wcsrtombs(char *out,const wchar_t **src,size_t n,mbstate_t *state);
int wcwidth(wchar_t c);
int wcswidth(const wchar_t *s,size_t n);
#endif
