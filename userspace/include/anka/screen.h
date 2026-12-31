#ifndef ANKA_SCREEN_H
#define ANKA_SCREEN_H 1
#include <curses.h>
/* Synchronous, process-local driver. No wire pointers or implicit terminal
 * grants. Return OK only for a completed operation. READ returns ERR on
 * timeout. GEOMETRY supplies y=rows, x=columns. READ supplies a byte/key
 * or KEY_MOUSE with coordinates and buttons. Reads use milliseconds
 * (-1 waits, 0 polls), flags bit zero requests keypad decoding.
 * PRESENT receives cursor y,x and can query the staged screen below.
 * Every PRESENT carries a complete frame. On forced presentation the
 * driver must invalidate any cached display before rendering.
 * The driver must not retain reply or reenter mutating curses calls. */
#define AS_GEOMETRY 1
#define AS_PRESENT 2
#define AS_READ 3
#define AS_CURSOR 4
#define AS_BEEP 5
#define AS_SLEEP 6
#define AS_END 7
#define AS_MOUSE 8
#define AS_RESUME 9
struct anka_reply { int y; int x; int code; mmask_t buttons; };
typedef int (*anka_driver)(int op,int arg,int flags,struct anka_reply *reply);
/* words includes window and staging cell planes. pairs includes pair zero.
 * marks is the number of combining scalars permitted per display cell. */
int anka_screen_attach(anka_driver driver,int words,int pairs,int marks);
int anka_screen_close(void);
/* During AS_PRESENT only, return 1 for forced redraw, 0 for normal, else ERR. */
int anka_screen_forced(void);
/* Optional output adapter for an explicitly granted terminal screen. */
int anka_screen_publish(int y,int x);
/* Field 0 scalar (zero for continuation), 1 attributes, 2.. combining
 * scalars (zero terminator when space remains). No raw window exports. */
int anka_screen_field(int y,int x,int field);
int anka_screen_pair(int pair,int background);
#endif
