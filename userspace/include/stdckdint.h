#ifndef ANKA_STDCKDINT_H
#define ANKA_STDCKDINT_H
/* TC146: typed compiler intrinsics; arguments are each evaluated once.
 * The boolean result reports destination representability, not a fault.
 */
#define __STDC_VERSION_STDCKDINT_H__ 202311L
#define ckd_add(r,a,b) __anka_ckd_add((r),(a),(b))
#define ckd_sub(r,a,b) __anka_ckd_sub((r),(a),(b))
#define ckd_mul(r,a,b) __anka_ckd_mul((r),(a),(b))
#endif
