/* SA148/SM149 ordinary guest terminal adapter. All privileged admission,
 * epoch verification and operation settlement are in the trusted service.
 * No new intrinsic or syscall. No native frame is ever a C callback frame. */
#include <anka/terminal.h>
#include <anka/signal_internal.h>
#include <anka/native_event.h>
#include <errno.h>
static struct anka_terminal_binding terminal;
static int bound;
static unsigned long read_id;
static int saved_ready;
static int saved_kind;
static unsigned long saved_value;
static int saved_attention;
static int armed;
static sigset_t read_mask;
static struct sigaction read_action;
static int fail(int code){errno=code;return -1;}
static int own(unsigned long *reply){
    return reply[4]==terminal.source_slot && reply[5]==terminal.source_generation;
}
/* One exact ordinary projected receipt. Both the native gate and the
 * source/sequence comparison must succeed before local observation. */
static int take_one(unsigned long grant,unsigned long *reply){
    unsigned long taken[6];
    int status;
    status=anka_native_event_io(ANKA_NATIVE_PEEK,grant,0,0,0,reply);
    if(status!=ANKA_NATIVE_OK)return fail(EINVAL);
    if(reply[2]==0)return 0;
    if(!own(reply))return fail(EINVAL);
    status=anka_native_event_io(ANKA_NATIVE_TAKE,grant,reply[2],0,0,taken);
    if(status==ANKA_NATIVE_STALE || status==ANKA_NATIVE_EMPTY)return 0;
    if(status!=ANKA_NATIVE_OK || !own(taken) || taken[2]!=reply[2] || taken[3]!=reply[3])return fail(EINVAL);
    return 1;
}
int anka_terminal_bind(const struct anka_terminal_binding *binding){
    struct anka_terminal_binding next;
    unsigned long reply[6];
    if(__anka_sa_charge()<0)return -1;
    if(binding==0 || read_id!=0)return fail(EINVAL);
    next=*binding;
    if(next.epoch==0 || next.source_generation>4294967295UL ||
       next.geometry==0 || next.attention==0 || next.wake==0 || next.request==0 || next.result==0 ||
       next.geometry==next.attention || next.geometry==next.wake || next.geometry==next.request || next.geometry==next.result ||
       next.attention==next.wake || next.attention==next.request || next.attention==next.result ||
       next.wake==next.request || next.wake==next.result || next.request==next.result)return fail(EINVAL);
    if(bound && (next.epoch<=terminal.epoch || next.geometry==terminal.geometry ||
       next.attention==terminal.attention || next.wake==terminal.wake ||
       next.request==terminal.request || next.result==terminal.result))return fail(EINVAL);
    /* PEEK validates actual owner and live SM projection, not caller claims. */
    if(anka_native_event_io(ANKA_NATIVE_PEEK,next.geometry,0,0,0,reply)!=ANKA_NATIVE_OK ||
       anka_native_event_io(ANKA_NATIVE_PEEK,next.attention,0,0,0,reply)!=ANKA_NATIVE_OK ||
       anka_native_event_io(ANKA_NATIVE_PEEK,next.wake,0,0,0,reply)!=ANKA_NATIVE_OK ||
       anka_native_event_io(ANKA_NATIVE_PEEK,next.result,0,0,0,reply)!=ANKA_NATIVE_OK)return fail(EINVAL);
    terminal=next;bound=1;__anka_sa_reset_resize();return 0;
}
static int shutdown_poll(void){
    unsigned long reply[6];
    if(anka_native_event_io(ANKA_NATIVE_SHUTDOWN_QUERY,0,0,0,0,reply)!=ANKA_NATIVE_OK || reply[1]>1)return fail(EINVAL);
    if(reply[1]==1)return __anka_sa_observe_shutdown();
    return 0;
}
static int ordinary_poll(void){
    unsigned long reply[6];
    int x;
    int changed=0;
    x=shutdown_poll();if(x<0)return -1;if(x>0)changed=1;
    if(!bound)return fail(EINVAL);
    x=take_one(terminal.geometry,reply);
    if(x<0){__anka_sa_reset_resize();return -1;}
    if(x>0){__anka_sa_observe_resize(reply[3]);changed=1;}
    /* Always revalidate the projection, even if a masked local observation
       is pending. A retired route cannot dispatch the old geometry/attention. */
    if(read_id!=0 || __anka_sa_attention_pending()){
        if(anka_native_event_io(ANKA_NATIVE_PEEK,terminal.attention,0,0,0,reply)!=ANKA_NATIVE_OK){
            __anka_sa_reset_resize();return fail(EINVAL);
        }
    }else{
        x=take_one(terminal.attention,reply);
        if(x<0){__anka_sa_reset_resize();return -1;}
        if(x>0){__anka_sa_observe_attention();changed=1;}
    }
    return changed;
}
int anka_terminal_poll(void){
    if(__anka_sa_charge()<0)return -1;
    return ordinary_poll();
}
int anka_terminal_service(void){
    int x;
    int changed;
    if(__anka_sa_charge()<0)return -1;
    if(read_id!=0)return fail(EINVAL);
    changed=ordinary_poll();
    /* Native latch is independent of transport; it stays meaningful even
       when a projected route has been revoked. */
    x=anka_signal_dispatch(SIGTERM);
    if(x<0 || x==ANKA_SIGNAL_ORDERLY_EXIT)return x;
    if(changed<0)return -1;
    if(x>0)changed=1;
    x=anka_signal_dispatch(SIGWINCH);if(x<0)return -1;if(x>0)changed=1;
    x=anka_signal_dispatch(SIGINT);
    if(x<0 || x==ANKA_SIGNAL_ORDERLY_EXIT)return x;
    if(x>0)changed=1;
    return changed;
}
static int capture_plan(int opt_in){
    if(opt_in!=0 && opt_in!=1)return fail(EINVAL);
    if(sigaction(SIGINT,0,&read_action)<0 || sigprocmask(SIG_SETMASK,0,&read_mask)<0)return -1;
    armed=opt_in && !__anka_sa_attention_pending() && (read_mask&1UL)==0 &&
          read_action.sa_handler!=SIG_DFL && read_action.sa_handler!=SIG_IGN && read_action.sa_flags==0;
    return 0;
}
static int finish_read(struct anka_terminal_result *out){
    struct sigaction now;
    sigset_t mask;
    int x;
    if(saved_kind==ANKA_TERMINAL_INTERRUPTED){
        /* The selected handler and mask must still be the admitted snapshot;
           no changed action can be smuggled in through a continuation. */
        if(!armed || sigaction(SIGINT,0,&now)<0 || sigprocmask(SIG_SETMASK,0,&mask)<0)return fail(EINVAL);
        if(mask!=read_mask || now.sa_handler!=read_action.sa_handler ||
           now.sa_mask!=read_action.sa_mask || now.sa_flags!=read_action.sa_flags)return fail(EINVAL);
        __anka_sa_observe_attention();
        x=anka_signal_dispatch(SIGINT);
        if(x!=ANKA_SIGNAL_CONSUMED)return fail(EINVAL);
    }else if(saved_attention){
        /* A requested interrupt lost to a real result; retain the ordinary
           observation without replacing the value or native failure. */
        __anka_sa_observe_attention();
    }
    anka_byte_check(out,sizeof(struct anka_terminal_result),1);
    out->kind=saved_kind;out->value=saved_value;
    read_id=0;saved_ready=0;saved_attention=0;armed=0;
    return 1;
}
int anka_terminal_read(int opt_in,struct anka_terminal_result *out){
    unsigned long reply[6];
    unsigned long wake[6];
    unsigned long cursor;
    unsigned long tag;
    int x;
    int ready;
    int poll_status;
    if(__anka_sa_charge()<0)return -1;
    if(!bound || out==0 || (opt_in!=0 && opt_in!=1))return fail(EINVAL);
    anka_byte_check(out,sizeof(struct anka_terminal_result),1);
    if(saved_ready)return finish_read(out);
    if(read_id==0){
        if(ordinary_poll()<0 || capture_plan(opt_in)<0)return -1;
        if(anka_native_event_io(ANKA_NATIVE_POST,terminal.request,armed,0,0,reply)!=ANKA_NATIVE_OK || reply[1]==0)return fail(EINVAL);
        read_id=reply[1];
    }
    /* Atomic ready-or-wait: drain the wake head, inspect all selected sources,
       then wait on the identical cursor. A later service publication advances
       the cursor and wakes the exact stored native syscall context. */
    for(;;){
        if(__anka_sa_charge()<0)return -1;
        ready=take_one(terminal.wake,wake);
        cursor=wake[1];
        /* A retired route may have already published the exact result. Read
           that independent result first, even if the wake grant was closed. */
        x=take_one(terminal.result,reply);
        if(x<0)return -1;
        if(x>0){
            if(reply[2]!=read_id)return fail(EINVAL);
            tag=reply[3]>>32;
            saved_attention=(tag&2147483648UL)!=0;
            saved_kind=(int)(tag&2147483647UL);
            saved_value=reply[3]&4294967295UL;
            if(saved_kind<ANKA_TERMINAL_VALUE || saved_kind>ANKA_TERMINAL_FAILED ||
               (saved_kind==ANKA_TERMINAL_VALUE && saved_value>255) ||
               ((saved_kind==ANKA_TERMINAL_INTERRUPTED || saved_kind==ANKA_TERMINAL_CANCELLED) && saved_value!=0))return fail(EINVAL);
            saved_ready=1;
            return finish_read(out);
        }
        poll_status=ordinary_poll();
        /* No callback is invoked in the blocked native context. Geometry
           and ordinary attention can remain pending until a service point. */
        x=anka_signal_dispatch(SIGTERM);
        if(x<0 || x==ANKA_SIGNAL_ORDERLY_EXIT)return x;
        if(poll_status<0 || ready<0)return -1;
        if(anka_native_event_io(ANKA_NATIVE_WAIT,terminal.wake,cursor,1,0,reply)!=ANKA_NATIVE_OK)
            return fail(EINVAL);
    }
    return -1; /* conservative non-void return analysis */
}
