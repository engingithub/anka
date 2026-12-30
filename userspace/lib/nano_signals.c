/* TC193. Single-context temporary Ctrl-C disposition, scoped to one read.
 * The saved action is a protected aggregate, never a byte serialization. */
#include <anka/nano_signals.h>
#include <errno.h>
static struct sigaction saved_interrupt;
static int installed;
static int invalid_scope(void){errno=EINVAL;return -1;}

int anka_nano_interrupt_begin(anka_sighandler_t handler){
    struct sigaction action;
    if(installed || handler==0 || handler==SIG_DFL || handler==SIG_IGN)
        return invalid_scope();
    action.sa_handler=handler;
    action.sa_flags=0;
    action.sa_mask=0;
    if(sigaction(SIGINT,&action,&saved_interrupt)<0)return -1;
    installed=1;
    return 0;
}
int anka_nano_interrupt_end(void){
    if(!installed)return invalid_scope();
    if(sigaction(SIGINT,&saved_interrupt,0)<0)return -1;
    installed=0;
    return 0;
}
int anka_nano_resize_block(int block){
    sigset_t winch;
    if(sigemptyset(&winch)<0 || sigaddset(&winch,SIGWINCH)<0)return -1;
    return sigprocmask(block ? SIG_BLOCK : SIG_UNBLOCK,&winch,0);
}
