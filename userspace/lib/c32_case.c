/* TC164. Keep both symbols addressable. TC142 resolves LC_CTYPE at each
 * call and implements the target's single-wint_t mapping and WEOF rules. */
#include <uchar.h>
#include <wctype.h>

wint_t c32toupper(wint_t wc){
    return towupper(wc);
}

wint_t c32tolower(wint_t wc){
    return towlower(wc);
}
