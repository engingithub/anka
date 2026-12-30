#ifndef ANKA_FD_H
#define ANKA_FD_H 1
/* Session driver confirms actual terminal membership, blocking state,
 * reattachment and release. STDIN/OUT/ERR are never implicitly terminals.
 * OPEN requests a single private input endpoint. RECONNECT must bind
 * stdin independently of that endpoint before returning success. */
#define ANKA_TTY_QUERY 1
#define ANKA_TTY_OPEN 2
#define ANKA_TTY_RECONNECT 3
#define ANKA_TTY_RELEASE 4
#define ANKA_TTY_GET 5
#define ANKA_TTY_SET 6
typedef int (*anka_tty_driver)(int op,int number,int arg);
int anka_fd_terminal(anka_tty_driver driver);
#endif
