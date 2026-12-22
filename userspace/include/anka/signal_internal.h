#ifndef ANKA_SIGNAL_INTERNAL_H
#define ANKA_SIGNAL_INTERNAL_H 1
#include <anka/signal_adapter.h>
/* Internal ordinary state transitions, not a native receipt verifier.
 * Only the native ingress module calls them after an exact admitted take or
 * shutdown query. No authority or native lifecycle effect can originate here.
 * Tests may inject local observations to check the pure C state machine. */
int __anka_sa_charge(void);
int __anka_sa_attention_pending(void);
void __anka_sa_observe_attention(void);
void __anka_sa_observe_resize(unsigned long geometry);
void __anka_sa_reset_resize(void);
int __anka_sa_observe_shutdown(void);
#endif
