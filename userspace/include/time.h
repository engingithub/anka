#ifndef ANKA_TIME_H
#define ANKA_TIME_H 1
#include <stddef.h>
#ifndef ANKA_WALL_TIME_TYPES
#define ANKA_WALL_TIME_TYPES 1
typedef long time_t;
struct timespec { time_t tv_sec; long tv_nsec; };
#endif
/* TC211. Signed 64-bit Unix seconds. The caller needs a clock grant. */
time_t time(time_t *out);
#endif
