/* SA148 process-local ordinary adapter. No POSIX kernel operations. */
#include <anka/signal_internal.h>
#include <errno.h>
static anka_sighandler_t sa_handlers[3];
static sigset_t sa_action_masks[3];
static sigset_t sa_mask;
static unsigned long sa_remaining;
static int sa_configured;
static int sa_active;
static int sa_attention;
static int sa_resize_pending;
static int sa_geometry_valid;
static unsigned long sa_geometry;
static int sa_shutdown;
static int sa_shutdown_seen;
static int sa_fail(int error){errno=error;return -1;}
static int sa_label(int label){return label>=SIGINT && label<=SIGTERM;}
static sigset_t sa_bit(int label){return 1UL<<(label-1);}
static int sa_set_ok(sigset_t set){return (set&(~7UL))==0;}
int anka_signal_configure(unsigned long work_attempts){
    if(sa_configured || sa_active || work_attempts==0)return sa_fail(EINVAL);
    sa_remaining=work_attempts;sa_configured=1;return 0;
}
int __anka_sa_charge(void){
    if(!sa_configured || sa_active)return sa_fail(EINVAL);
    if(sa_remaining==0)return sa_fail(E2BIG);
    sa_remaining--;return 0;
}
/* Real typed identities, never invoked by the dispatcher as handlers. */
void __anka_sig_default(int label){errno=EINVAL;}
void __anka_sig_ignore(int label){errno=EINVAL;}
static int sa_span(sigset_t *out){
    if(out==0)return sa_fail(EINVAL);
    /* Native protection faults on an invalid nonnull pointer are not C
       errno returns. Validate an entire scalar word before publication. */
    anka_byte_check(out,sizeof(sigset_t),1);return 0;
}
int sigemptyset(sigset_t *set){
    if(__anka_sa_charge()<0 || sa_span(set)<0)return -1;
    *set=0;return 0;
}
int sigfillset(sigset_t *set){
    if(__anka_sa_charge()<0 || sa_span(set)<0)return -1;
    *set=7;return 0;
}
int sigaddset(sigset_t *set,int label){
    sigset_t old;
    if(__anka_sa_charge()<0)return -1;
    if(!sa_label(label))return sa_fail(EINVAL);
    if(sa_span(set)<0)return -1;
    old=*set;
    if(!sa_set_ok(old))return sa_fail(EINVAL);
    *set=old|sa_bit(label);return 0;
}
static void sa_read_action(int label,struct sigaction *out){
    out->sa_handler=sa_handlers[label-1];
    if(out->sa_handler==0)out->sa_handler=SIG_DFL;
    out->sa_mask=sa_action_masks[label-1];out->sa_flags=0;
}
/* TC144 validates nonnull callable arguments against the private live
   entry map and exact signature at an ordinary typed call boundary. This
   deliberately does not invoke the proposed handler. */
static int sa_validate_handler(anka_sighandler_t handler){return handler!=0;}
int sigaction(int label,const struct sigaction *act,struct sigaction *oldact){
    struct sigaction previous;
    struct sigaction proposed;
    anka_sighandler_t *target;
    sigset_t *target_mask;
    anka_sighandler_t handler;
    sigset_t handler_mask;
    if(__anka_sa_charge()<0)return -1;
    if(!sa_label(label))return sa_fail(EINVAL);
    /* Typed aggregate snapshots preserve callable private kind. The TC140/
       TC144 aggregate path checks the full source/target layout; raw byte
       span APIs would reject callable cells. Snapshot input before output. */
    sa_read_action(label,&previous);
    if(act!=0){
        proposed=*act;
        if(proposed.sa_handler==0 || proposed.sa_flags!=0 || !sa_set_ok(proposed.sa_mask))
            return sa_fail(EINVAL);
        if(!sa_validate_handler(proposed.sa_handler))return sa_fail(EINVAL);
        /* Resolve owned static lvalues and snapshot all proposed values
           before the checked output aggregate copy. After publication of
           oldact only ordinary stores to pre-resolved private cells remain. */
        target=&sa_handlers[label-1];target_mask=&sa_action_masks[label-1];
        handler=proposed.sa_handler;handler_mask=proposed.sa_mask;
    }
    if(oldact!=0)*oldact=previous;
    if(act!=0){*target=handler;*target_mask=handler_mask;}
    return 0;
}
int sigprocmask(int how,const sigset_t *set,sigset_t *oldset){
    sigset_t previous;
    sigset_t next;
    sigset_t requested;
    if(__anka_sa_charge()<0)return -1;
    previous=sa_mask;next=previous;
    if(set!=0){
        requested=*set;
        if(!sa_set_ok(requested))return sa_fail(EINVAL);
        if(how==SIG_BLOCK)next=previous|requested;
        else if(how==SIG_UNBLOCK)next=previous&(~requested);
        else if(how==SIG_SETMASK)next=requested;
        else return sa_fail(EINVAL);
    }
    if(oldset!=0){if(sa_span(oldset)<0)return -1;*oldset=previous;}
    sa_mask=next;return 0;
}
int __anka_sa_attention_pending(void){return sa_attention;}
void __anka_sa_observe_attention(void){sa_attention=1;}
void __anka_sa_observe_resize(unsigned long geometry){
    sa_geometry=geometry;sa_geometry_valid=1;sa_resize_pending=1;
}
void __anka_sa_reset_resize(void){
    sa_geometry_valid=0;sa_resize_pending=0;sa_attention=0;
}
int __anka_sa_observe_shutdown(void){
    if(sa_shutdown_seen || sa_shutdown)return 0;
    sa_shutdown=1;return 1;
}
int anka_signal_geometry(unsigned long *value){
    if(__anka_sa_charge()<0)return -1;
    if(!sa_geometry_valid)return 0;
    if(sa_span(value)<0)return -1;
    *value=sa_geometry;return 1;
}
static int sa_pending(int label){
    if(label==SIGINT)return sa_attention;
    if(label==SIGWINCH)return sa_resize_pending;
    return sa_shutdown;
}
static void sa_consume(int label){
    if(label==SIGINT)sa_attention=0;
    else if(label==SIGWINCH)sa_resize_pending=0;
    else{sa_shutdown=0;sa_shutdown_seen=1;}
}
int anka_signal_dispatch(int label){
    struct sigaction action;
    sigset_t saved;
    if(__anka_sa_charge()<0)return -1;
    if(!sa_label(label))return sa_fail(EINVAL);
    if(!sa_pending(label)||(sa_mask&sa_bit(label)))return 0;
    sa_read_action(label,&action);
    if(action.sa_handler==SIG_IGN){sa_consume(label);return ANKA_SIGNAL_CONSUMED;}
    if(action.sa_handler==SIG_DFL){
        sa_consume(label);
        if(label==SIGWINCH)return ANKA_SIGNAL_CONSUMED;
        return ANKA_SIGNAL_ORDERLY_EXIT;
    }
    saved=sa_mask;sa_mask=saved|action.sa_mask|sa_bit(label);sa_active=1;
    /* TC144 ordinary typed PCALL; no native event/upcall/supervisor frame.
       Invalid or stale callable protection faults do not restore execution. */
    action.sa_handler(label);
    sa_active=0;sa_mask=saved;sa_consume(label);
    return ANKA_SIGNAL_CONSUMED;
}
