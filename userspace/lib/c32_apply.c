/* TC163. PCALL must validate the target at use. Forward the full int. */
#include <uchar.h>

int c32_apply_type_test(wint_t wc,c32_type_test_t property){
    return property(wc);
}
