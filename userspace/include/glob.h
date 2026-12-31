#ifndef ANKA_GLOB_H
#define ANKA_GLOB_H 1
#include <stddef.h>

typedef struct anka_glob {
    size_t gl_pathc;
    char **gl_pathv;
} glob_t;

#define GLOB_ERR 1
#define GLOB_NOCHECK 2
#define GLOB_NOSORT 4
#define GLOB_NOESCAPE 8
#define GLOB_PERIOD 16
#define GLOB_MARK 32
#define GLOB_NOSPACE 1
#define GLOB_ABORTED 2
#define GLOB_NOMATCH 3

int glob(const char *pattern, int flags, int (*errfunc)(const char *,int), glob_t *result);
void globfree(glob_t *result);
#endif
