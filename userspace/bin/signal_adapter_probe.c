#include <signal.h>
#include <anka/signal_adapter.h>
#include <anka/signal_internal.h>
#include <errno.h>
static volatile sig_atomic_t calls;
static int nested;
static void note(int label){
    calls=calls+label;
    nested=anka_signal_dispatch(label);
}
int main(){
    struct sigaction action;
    struct sigaction old;
    sigset_t set;
    sigset_t prev;
    unsigned long value=0;
    if(anka_signal_configure(18)!=0)return 1;
    if(anka_signal_configure(18)==0)return 2;
    if(sigemptyset(&set)!=0 || sigaddset(&set,SIGWINCH)!=0 || set!=2)return 3;
    if(sigaddset(&set,99)==0 || set!=2)return 4;
    if(sigfillset(&prev)!=0 || prev!=7)return 5;
    action.sa_handler=note;action.sa_mask=0;action.sa_flags=0;
    if(sigaction(SIGWINCH,&action,&old)!=0 || old.sa_handler!=SIG_DFL)return 6;
    if(sigaction(SIGWINCH,0,&old)!=0 || old.sa_handler!=note)return 7;
    action.sa_flags=1;
    if(sigaction(SIGWINCH,&action,&old)==0 || old.sa_handler!=note)return 8;
    action.sa_flags=0;
    if(sigprocmask(SIG_BLOCK,&set,&prev)!=0 || prev!=0)return 9;
    __anka_sa_observe_resize(80);__anka_sa_observe_resize(120);
    if(anka_signal_dispatch(SIGWINCH)!=0 || calls!=0)return 10;
    if(sigprocmask(SIG_UNBLOCK,&set,&prev)!=0 || prev!=2)return 11;
    if(anka_signal_geometry(&value)!=1 || value!=120)return 12;
    if(anka_signal_dispatch(SIGWINCH)!=1 || calls!=SIGWINCH || nested!=-1)return 13;
    if(anka_signal_dispatch(SIGWINCH)!=0)return 14;
    if(sigaction(SIGWINCH,&action,&action)!=0 || action.sa_handler!=note)return 15;
    action.sa_handler=SIG_IGN;
    if(sigaction(SIGINT,&action,0)!=0)return 16;
    __anka_sa_observe_attention();
    if(anka_signal_dispatch(SIGINT)!=1 || calls!=SIGWINCH)return 17;
    __anka_sa_observe_shutdown();
    if(anka_signal_dispatch(SIGTERM)!=2)return 18;
    __anka_sa_observe_shutdown();
    if(anka_signal_dispatch(SIGTERM)!=0)return 19;
    /* 18 attempted operations consumed; recursion did not consume another
       token. A refused operation leaves its output unchanged. */
    prev=77;
    if(sigemptyset(&prev)!=-1 || errno!=E2BIG || prev!=77)return 20;
    return 42;
}
