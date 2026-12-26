#ifndef ANKA_STRINGS_H
#define ANKA_STRINGS_H 1
#include <stddef.h>
/* TC159. Protected byte interfaces. Case folding uses the C/POSIX locale. */
int strcasecmp(const char *a,const char *b);
int strncasecmp(const char *a,const char *b,size_t count);
char *strcasestr(const char *s,const char *needle);
#endif
