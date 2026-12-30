#ifndef ANKA_SYS_TYPES_H
#define ANKA_SYS_TYPES_H 1
#include <stddef.h>
/* Partial Anka target profile. No host uid, time, thread or pointer-integer ABI. */
typedef long ssize_t;
/* Full Anka64 process number, matching the unsigned int format rank. */
typedef unsigned int pid_t;
typedef long off_t;
typedef unsigned long ino_t;
#endif
