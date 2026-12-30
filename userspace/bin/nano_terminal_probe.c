/* TC193. Executed only by the trusted SA148 terminal fixture. */
#include <anka/nano_signals.h>
static volatile sig_atomic_t interrupted;
static void mark_interrupt(int label){
    if(label==SIGINT)interrupted++;
}
int main(void){
    struct sigaction action;
    struct anka_terminal_result result;
    if(anka_nano_terminal_start(1000UL)!=0)return 1;
    action.sa_handler=SIG_IGN;
    action.sa_mask=0;
    action.sa_flags=0;
    if(sigaction(SIGINT,&action,0)!=0)return 2;
    if(anka_terminal_service()<0)return 3;
    if(anka_nano_interrupt_begin(mark_interrupt)!=0)return 4;
    if(anka_terminal_read(1,&result)!=1)return 5;
    if(result.kind!=ANKA_TERMINAL_INTERRUPTED || interrupted!=1)return 6;
    if(anka_nano_interrupt_end()!=0)return 7;
    if(sigaction(SIGINT,0,&action)!=0 || action.sa_handler!=SIG_IGN)return 8;
    return 42;
}
