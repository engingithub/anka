/* TC163. These are addressable functions. Resolve the current locale per
 * invocation, including for callbacks saved before setlocale/uselocale. */
#include <uchar.h>
#include <wctype.h>

int c32isalnum(wint_t wc){return iswalnum(wc);}
int c32isalpha(wint_t wc){return iswalpha(wc);}
int c32isblank(wint_t wc){return iswblank(wc);}
int c32iscntrl(wint_t wc){return iswcntrl(wc);}
int c32isdigit(wint_t wc){return iswdigit(wc);}
int c32isgraph(wint_t wc){return iswgraph(wc);}
int c32islower(wint_t wc){return iswlower(wc);}
int c32isprint(wint_t wc){return iswprint(wc);}
int c32ispunct(wint_t wc){return iswpunct(wc);}
int c32isspace(wint_t wc){return iswspace(wc);}
int c32isupper(wint_t wc){return iswupper(wc);}
int c32isxdigit(wint_t wc){return iswxdigit(wc);}
