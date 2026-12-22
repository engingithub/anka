/* SA148 nonblocking ordinary NE147 ingress. No ambient terminal discovery.
 * Trusted provisioning and exact cursor floors are a separate service
 * obligation; this module has no way to mint a session or a receive grant. */
#include <anka/signal_internal.h>
#include <anka/native_event.h>
#include <errno.h>
static struct anka_signal_terminal_binding sa_binding;
static int sa_bound;
static unsigned long sa_last_geometry;
static unsigned long sa_last_attention;
static int sa_error(int error){errno=error;return -1;}
int anka_signal_bind_terminal(const struct anka_signal_terminal_binding *binding){
    struct anka_signal_terminal_binding next;
    unsigned long g[6];
    unsigned long a[6];
    if(__anka_sa_charge()<0)return -1;
    if(binding==0)return sa_error(EINVAL);
    next=*binding;
    if(next.session==0 || next.attachment==0 || next.geometry_grant==0 ||
       next.attention_grant==0 || next.geometry_grant==next.attention_grant ||
       next.source_generation>4294967295UL)return sa_error(EINVAL);
    if(sa_bound){
        if(next.session!=sa_binding.session || next.attachment<=sa_binding.attachment ||
           next.geometry_grant!=sa_binding.geometry_grant ||
           next.attention_grant!=sa_binding.attention_grant ||
           next.source_slot!=sa_binding.source_slot || next.source_generation!=sa_binding.source_generation ||
           next.geometry_floor<sa_last_geometry || next.attention_floor<sa_last_attention)return sa_error(EINVAL);
    }
    if(anka_native_event_io(ANKA_NATIVE_PEEK,next.geometry_grant,0,0,0,g)!=ANKA_NATIVE_OK ||
       anka_native_event_io(ANKA_NATIVE_PEEK,next.attention_grant,0,0,0,a)!=ANKA_NATIVE_OK)return sa_error(EINVAL);
    if(g[1]<next.geometry_floor || a[1]<next.attention_floor)return sa_error(EINVAL);
    sa_binding=next;sa_bound=1;sa_last_geometry=next.geometry_floor;
    sa_last_attention=next.attention_floor;__anka_sa_reset_resize();return 0;
}
static int sa_poll_one(unsigned long grant,unsigned long *last,int geometry){
    unsigned long peek[6];
    unsigned long taken[6];
    int status;
    if(!geometry && __anka_sa_attention_pending())return 0;
    if(anka_native_event_io(ANKA_NATIVE_PEEK,grant,0,0,0,peek)!=ANKA_NATIVE_OK)return sa_error(EINVAL);
    if(peek[2]==0)return 0;
    /* Origin is returned by the native gate, not taken from payload. The
       provisioned binding also supplies the authorized epoch cursor floor. */
    if(peek[4]!=sa_binding.source_slot || peek[5]!=sa_binding.source_generation)
        return sa_error(EINVAL);
    /* A stale pre-attachment ordered head must be drained without dispatch.
       Latest state may have been replaced between peek and take. Storage
       for both snapshots is already reserved in this ordinary frame. */
    status=anka_native_event_io(ANKA_NATIVE_TAKE,grant,peek[2],0,0,taken);
    if(status==ANKA_NATIVE_STALE || status==ANKA_NATIVE_EMPTY)return 0;
    if(status!=ANKA_NATIVE_OK)return sa_error(EINVAL);
    if(taken[2]!=peek[2] || taken[3]!=peek[3] || taken[4]!=peek[4] || taken[5]!=peek[5])
        return sa_error(EINVAL);
    if(taken[2]<=*last)return 0;
    *last=taken[2];
    if(geometry)__anka_sa_observe_resize(taken[3]);
    else __anka_sa_observe_attention();
    return 1;
}
int anka_signal_poll(void){
    unsigned long reply[6];
    int result=0;
    int x;
    if(__anka_sa_charge()<0)return -1;
    /* Shutdown is the native exact caller latch, independent of transport. */
    if(anka_native_event_io(ANKA_NATIVE_SHUTDOWN_QUERY,0,0,0,0,reply)!=ANKA_NATIVE_OK)
        return sa_error(EINVAL);
    if(reply[1]>1)return sa_error(EINVAL);
    if(reply[1]==1 && __anka_sa_observe_shutdown())result=1;
    if(!sa_bound)return result;
    x=sa_poll_one(sa_binding.geometry_grant,&sa_last_geometry,1);
    if(x<0)return -1;if(x>0)result=1;
    x=sa_poll_one(sa_binding.attention_grant,&sa_last_attention,0);
    if(x<0)return -1;if(x>0)result=1;
    return result;
}
