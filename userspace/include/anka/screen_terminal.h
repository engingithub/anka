#ifndef ANKA_SCREEN_TERMINAL_H
#define ANKA_SCREEN_TERMINAL_H 1
#include <anka/screen.h>
/* For AS_READ in a real SM149 session after anka_terminal_bind.
 * Only blocking reads use the synchronous SA148 lane. A driver must
 * handle polls, deadlines and richer event payloads separately.
 * Return 1 for a settled result (reply->code is set only for VALUE),
 * 2 on shutdown intent, ERR on refusal. Never restart an interrupted read. */
int anka_screen_terminal_read(int wait_ms,int keypad_mode,int interruptible,
                              struct anka_reply *reply,int *kind);
#endif
