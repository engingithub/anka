#ifndef ANKA_SIGNAL_H
#define ANKA_SIGNAL_H 1
/* SA148 cooperative, single-context subset. These are Anka C labels, not
 * host/POSIX numbers and not native event/control identifiers. */
typedef int sig_atomic_t;
typedef unsigned long sigset_t;
typedef void (*anka_sighandler_t)(int);
#define SIGINT 1
#define SIGWINCH 2
#define SIGTERM 3
#define SIG_BLOCK 1
#define SIG_UNBLOCK 2
#define SIG_SETMASK 3
void __anka_sig_default(int label);
void __anka_sig_ignore(int label);
#define SIG_DFL __anka_sig_default
#define SIG_IGN __anka_sig_ignore
struct sigaction {
    anka_sighandler_t sa_handler;
    sigset_t sa_mask;
    int sa_flags;
};
int sigemptyset(sigset_t *set);
int sigfillset(sigset_t *set);
int sigaddset(sigset_t *set,int label);
int sigaction(int label,const struct sigaction *act,struct sigaction *oldact);
int sigprocmask(int how,const sigset_t *set,sigset_t *oldset);
#endif
