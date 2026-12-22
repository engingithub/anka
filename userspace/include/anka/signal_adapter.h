#ifndef ANKA_SIGNAL_ADAPTER_H
#define ANKA_SIGNAL_ADAPTER_H 1
#include <signal.h>
/* Explicit one-shot, process-local adapter work selection (attempts).
 * This is not a native authority/grant or an extension of kernel limits.
 * Static state and call frames use normal protected storage accounting. */
int anka_signal_configure(unsigned long work_attempts);
/* Call only at an ordinary, non-reentrant application safe point.
 * 0 no deliverable event, 1 consumed, 2 orderly-exit intent, -1 error.
 * No asynchronous callback or automatic syscall interruption. */
#define ANKA_SIGNAL_CONSUMED 1
#define ANKA_SIGNAL_ORDERLY_EXIT 2
int anka_signal_dispatch(int label);
/* Query latest committed geometry scalar; 0 unavailable, 1 available, -1 error. */
int anka_signal_geometry(unsigned long *value);
/* Native transport requires explicit trusted service-provisioned receive
 * grants, exact controller ProcessKey, session identity, attachment epoch and
 * cursor floors from that service's actual cut. The C type does not confer
 * or authenticate terminal authority. Ordinary native admission only.
 * Reattachment of the same session must advance the epoch. */
struct anka_signal_terminal_binding {
    unsigned long session;
    unsigned long attachment;
    unsigned long geometry_grant;
    unsigned long attention_grant;
    unsigned long source_slot;
    unsigned long source_generation;
    unsigned long geometry_floor;
    unsigned long attention_floor;
};
int anka_signal_bind_terminal(const struct anka_signal_terminal_binding *binding);
/* Nonblocking only: poll geometry, ordinary attention, and shutdown latch.
 * Return 0 if no newly committed observation, 1 if any, -1 on refusal.
 * No multiwait, upcall, I/O cancellation, or pretend EINTR. */
int anka_signal_poll(void);
#endif
