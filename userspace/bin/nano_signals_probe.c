/* TC193. Local observations exercise dispatch only. No terminal authority. */
#include <anka/signal_internal.h>
#include <anka/nano_signals.h>
#include <errno.h>
#include <stdlib.h>
static volatile sig_atomic_t order;
static int nested;
static void note(int label){
    order=order*10+label;
    nested=anka_signal_dispatch(SIGINT);
}
int main(void){
    char mode[1];
    char *literal="protected";
    struct sigaction action;
    struct sigaction old;

    unsigned long value=0;
    if(read_bytes(mode,1)!=1)return 1;
    if(anka_signal_dispatch(SIGINT)!=-1 || errno!=EINVAL)return 2;
    if(anka_signal_configure(24)!=0)return 3;
    if(anka_signal_dispatch(SIGINT)!=0 || order!=0)return 4;
    action.sa_handler=SIG_IGN;action.sa_flags=0;action.sa_mask=0;
    if(sigaction(SIGINT,&action,0)!=0)return 5;
    action.sa_handler=note;
    if(anka_nano_interrupt_end()!=-1 || anka_nano_interrupt_begin(SIG_IGN)!=-1)return 6;
    if(anka_nano_interrupt_begin(note)!=0 || anka_nano_interrupt_begin(note)!=-1)return 23;
    if(sigaction(SIGTERM,&action,0)!=0 || sigaction(SIGWINCH,&action,0)!=0)return 7;
    if(mode[0]=='A')abort();
    if(mode[0]=='F')literal[0]='X';
    if(mode[0]!='R')return 8;
    if(anka_nano_resize_block(1)!=0)return 9;
    __anka_sa_observe_resize(80);
    __anka_sa_observe_resize(120);
    __anka_sa_observe_attention();
    if(__anka_sa_observe_shutdown()!=1)return 11;
    if(anka_signal_dispatch(SIGWINCH)!=0 || anka_signal_dispatch(SIGTERM)!=1)return 10;
    if(anka_signal_dispatch(SIGINT)!=ANKA_SIGNAL_CONSUMED || order!=31 || nested!=-1)return 12;
    if(__anka_sa_observe_shutdown()!=0 || anka_signal_dispatch(SIGTERM)!=0)return 13;
    if(anka_signal_geometry(&value)!=1 || value!=120)return 14;
    if(anka_nano_interrupt_end()!=0 || sigaction(SIGINT,0,&old)!=0 || old.sa_handler!=SIG_IGN)return 15;
    __anka_sa_observe_attention();
    if(anka_nano_resize_block(0)!=0)return 16;
    if(anka_signal_dispatch(SIGINT)!=1 || anka_signal_dispatch(SIGWINCH)!=1 || order!=312)return 17;
    action.sa_handler=SIG_DFL;
    if(sigaction(SIGINT,&action,0)!=0)return 18;
    __anka_sa_observe_attention();
    __anka_sa_observe_resize(160);
    if(anka_signal_dispatch(SIGINT)!=ANKA_SIGNAL_ORDERLY_EXIT || order!=312)return 19;
    if(anka_signal_dispatch(SIGWINCH)!=ANKA_SIGNAL_CONSUMED || order!=3122)return 20;
    if(anka_signal_dispatch(SIGINT)!=0)return 21;
    __anka_sa_observe_attention();
    if(anka_signal_dispatch(SIGINT)!=-1 || errno!=E2BIG || order!=3122)return 22;
    return 42;
}
