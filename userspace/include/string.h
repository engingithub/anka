#ifndef ANKA_STRING_H
#define ANKA_STRING_H 1
#include <stddef.h>
/* TC191. The returned message is a read-only process literal. */
char *strerror(int errnum);
/* TC159. Protected byte interfaces. Case folding uses the C/POSIX locale. */
size_t strlen(const char *s);
size_t strnlen(const char *s,size_t count);
int strcmp(const char *a,const char *b);
int strncmp(const char *a,const char *b,size_t count);
void *memcpy(void *dst,const void *src,size_t count);
void *memmove(void *dst,const void *src,size_t count);
void *memset(void *dst,int byte,size_t count);
void *memset_explicit(void *dst,int byte,size_t count);
int memcmp(const void *a,const void *b,size_t count);
void *memchr(const void *s,int byte,size_t count);
void *memccpy(void *dst,const void *src,int byte,size_t count);
char *strcpy(char *dst,const char *src);
char *strncpy(char *dst,const char *src,size_t count);
char *strcat(char *dst,const char *src);
char *strncat(char *dst,const char *src,size_t count);
char *strchr(const char *s,int byte);
char *strrchr(const char *s,int byte);
char *strstr(const char *s,const char *needle);
size_t strspn(const char *s,const char *accept);
size_t strcspn(const char *s,const char *reject);
char *strpbrk(const char *s,const char *accept);
char *strtok(char *s,const char *delimiters);
char *strtok_r(char *s,const char *delimiters,char **state);
char *strdup(const char *s);
char *strndup(const char *s,size_t count);

/* C23 call expressions preserve the first pointee qualifier.
 * A parenthesized designator still refers to the declared function. */
#if defined(__ANKA_C23_SEARCH__)
#define memchr(s,c,n) __anka_c23_memchr((s),(c),(n))
#define strchr(s,c) __anka_c23_strchr((s),(c))
#define strrchr(s,c) __anka_c23_strrchr((s),(c))
#define strstr(s,c) __anka_c23_strstr((s),(c))
#define strpbrk(s,c) __anka_c23_strpbrk((s),(c))
#endif
#endif
