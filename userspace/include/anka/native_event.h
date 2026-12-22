#ifndef ANKA_NATIVE_EVENT_H
#define ANKA_NATIVE_EVENT_H 1
/* Neutral NE147 syscall 38 / six scalar result lanes. AnkaCC intrinsic:
 * int anka_native_event_io(int op,unsigned long a,unsigned long b,
 *     unsigned long c,unsigned long d,unsigned long *reply);
 * No C prototype: this reserved intrinsic is lowered by both C producers.
 * reply must be a writable six-word scalar span, no protected pointer cells.
 * R0 is also returned. The native registry resolves actual grants.
 * Restricted application/compiler dispatch still denies syscall 38. */
#define ANKA_NATIVE_CREATE 0
#define ANKA_NATIVE_POST 1
#define ANKA_NATIVE_PEEK 2
#define ANKA_NATIVE_TAKE 3
#define ANKA_NATIVE_WAIT 4
#define ANKA_NATIVE_DELEGATE 5
#define ANKA_NATIVE_DROP 6
#define ANKA_NATIVE_CLOSE 7
#define ANKA_NATIVE_CONTROL 8
#define ANKA_NATIVE_SHUTDOWN_QUERY 9
#define ANKA_NATIVE_CANCEL 10
#define ANKA_NATIVE_RESULT 11
#define ANKA_NATIVE_COLLECT 12
#define ANKA_NATIVE_OK 0
#define ANKA_NATIVE_STALE 4
#define ANKA_NATIVE_EMPTY 5
#endif
