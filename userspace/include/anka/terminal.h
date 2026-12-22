#ifndef ANKA_TERMINAL_H
#define ANKA_TERMINAL_H 1
#include <anka/signal_adapter.h>
/* Selected by an independent trusted terminal service. These scalar values
 * do not establish authority; NE/SM validate actual owner, route and grants.
 * A replacement attachment requires a new descriptor, never inherited grants.
 * Use the SA148 ordinary configure call before this interface. */
struct anka_terminal_binding {
    unsigned long epoch;
    unsigned long source_slot;
    unsigned long source_generation;
    unsigned long geometry;
    unsigned long attention;
    unsigned long wake;
    unsigned long request;
    unsigned long result;
};
/* Selected synchronous scalar read result, not host errno/POSIX ABI. */
#define ANKA_TERMINAL_VALUE 1
#define ANKA_TERMINAL_INTERRUPTED 2
#define ANKA_TERMINAL_CANCELLED 3
#define ANKA_TERMINAL_FAILED 4
struct anka_terminal_result {
    int kind;
    unsigned long value;
};
int anka_terminal_bind(const struct anka_terminal_binding *binding);
/* Poll at an ordinary safe point. Service dispatch is separately explicit. */
int anka_terminal_poll(void);
/* Dispatch resize, ordinary attention, cooperative shutdown. Returns 2 for
 * orderly-exit intent, 1 for consumption, 0 for no deliverable event, -1 error. */
int anka_terminal_service(void);
/* One synchronous read lane. Opt-in is effective only for an unmasked typed
 * SIGINT handler. Return 1 for a settled result, 2 for orderly-exit intent, -1 on refusal; a refusal
 * after request admission retains the exact outstanding request locally.
 * Retry with the same binding to reconcile it. No implicit restart.
 * Native wait blocks only on the trusted common wake route. */
int anka_terminal_read(int opt_in,struct anka_terminal_result *out);
#endif
