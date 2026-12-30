#ifndef ANKA_STDIO_INTERNAL_H
#define ANKA_STDIO_INTERNAL_H
#include <stdio.h>
#include <errno.h>
#include <stdlib.h>
#define SI_STREAMS 0
#define SI_BUFFER 1
#define SI_FORMAT 2
#define SI_OUTPUT 3
#define SI_ARGS 4
#define SI_FIELDS 5
#define SI_WORK 6
#define SI_RETAINED 7
#define SI_LOCKS 8
#define SI_PUSHBACK 9
#define SI_TRANSFER 11
#define SI_MAX 9223372036854775807UL
int si_limit(int index);
int si_span(const void *p,size_t n,int write);
int si_fail(int error);
int si_shutdown(void);
#endif
