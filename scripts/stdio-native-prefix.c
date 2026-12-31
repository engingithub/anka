/* Host-only typed transport/receipt test double. Never linked into an Anka image. */
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
struct native_arg {uint64_t kind,value;void *pointer;};
struct native_args {struct native_arg *args;uint64_t count;};
struct native_range {void *p;uint64_t n;int writable,allocation;struct native_range *next;};
struct native_ref {void *state;uint64_t charge;int stream,closed;struct native_ref *next;};
static struct native_range *ranges;
static struct native_ref *refs;
static uint64_t limits[13],used,stream_count,lease_count;
static int64_t native_errno,native_utf8;
static unsigned char *file_bytes;
static uint64_t file_length,file_position,file_revision,file_request,file_window,file_effect_count;
static uint64_t reply[6];static int file_open,file_pending,write_fault,close_fault;
static int64_t tc_anka_stdio_io(void*,void*,int64_t,int64_t);
static void *tc_anka_stdio_ref(void*,void*,int64_t,int64_t);
static int64_t tc_anka_file_io(int64_t,void*,void*,int64_t);
static void *tc_anka_file_ref(int64_t,void*);
static int64_t tc_anka_byte_pair(void*,const void*,int64_t,int64_t);
static int64_t tc_syscall(int64_t,int64_t,int64_t,int64_t);
static void *tc_malloc(int64_t);
static void tc_free(void*);
static int64_t *tc___anka_errno_location(void){return &native_errno;}
struct __anka_locale_handle;
static int64_t tc___anka_locale_profile(struct __anka_locale_handle *p){(void)p;return native_utf8;}
static void *tc_anka_path_open(void *scope,const char *p){(void)p;return scope;}

/* TC202 host-only moving resize. Fail before changing the registered range. */
static int resize_fail;
void native_resize_fail(int fail){resize_fail=fail;}
int64_t native_line_errno(void){return native_errno;}
void native_release_line(void *p){tc_free(p);}
static void *tc_realloc(void *p,unsigned long n){
    if(resize_fail || !n || n>INT64_MAX)return 0;
    if(!p)return tc_malloc(n);
    for(struct native_range *r=ranges;r;r=r->next){
        if(r->allocation && r->p==p){
            void *q=tc_malloc(n);
            if(!q)return 0;
            memcpy(q,p,n<r->n?n:r->n);
            tc_free(p);
            return q;
        }
    }
    return 0;
}
