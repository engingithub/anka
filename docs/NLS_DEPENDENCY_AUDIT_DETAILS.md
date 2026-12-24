# Regex dependency diagnostics

PP136 and actual AnkaCC C sources executed through native diagnostic adapters.
**No Rust build, guest execution, library link or complete nano build.**

Source selections are pinned; generated target configuration remains incomplete.
Unresolved configure decisions are not reported as false target features.

Anka base: `None`. Audit adapter changes are recorded separately in the JSON.

| Package | Units audited | PP136 blockers | Compiler reached | Stage-3 accepted | ABI-2 accepted | Empty under partial configuration |
|---|---:|---:|---:|---:|---:|---:|
| gnu-gettext | 125 | 78 | 44 | 9 | 9 | 3 |
| gnu-libiconv | 3 | 2 | 1 | 0 | 0 | 0 |
| gnu-regex | 47 | 34 | 13 | 0 | 0 | 0 |
| gnu-unicode | 16 | 0 | 16 | 16 | 16 | 0 |
| nano-with-regex-header | 16 | 16 | 0 | 0 | 0 | 0 |

Required library sources and conservative conditional support candidates are
separately identified in each build recipe and JSON row. The candidate inventory
does not claim every platform helper belongs in the eventual Anka link.

## First preprocessing blockers

| Package | Member and physical line | Diagnostic | Units |
|---|---|---|---:|
| gnu-gettext | gettext-runtime/intl/libgnuintl.h:481 | `#  include <varargs.h>` | 18 |
| gnu-gettext | gettext-runtime/intl/loadmsgcat.c:30 | `#include <assert.h>` | 1 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/c32isalnum.c:21 | `#include <uchar.h>` | 1 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/c32isalpha.c:21 | `#include <uchar.h>` | 1 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/c32isblank.c:21 | `#include <uchar.h>` | 1 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/c32iscntrl.c:21 | `#include <uchar.h>` | 1 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/c32isdigit.c:21 | `#include <uchar.h>` | 1 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/c32isgraph.c:21 | `#include <uchar.h>` | 1 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/c32islower.c:21 | `#include <uchar.h>` | 1 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/c32isprint.c:21 | `#include <uchar.h>` | 1 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/c32ispunct.c:21 | `#include <uchar.h>` | 1 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/c32isspace.c:21 | `#include <uchar.h>` | 1 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/c32isupper.c:21 | `#include <uchar.h>` | 1 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/c32isxdigit.c:21 | `#include <uchar.h>` | 1 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/c32tolower.c:21 | `#include <uchar.h>` | 1 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/c32width.c:23 | `#include <uchar.h>` | 1 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/float.c:21 | `#include <float.h>` | 1 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/frexp.c:25 | `#include <math.h>` | 2 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/fseterr.c:78 | `#error "Please port gnulib fseterr.c to your platform! Look at the definitions of ferror and clearerr on your system, then report this to bug-gnulib."` | 1 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/getcwd-lgpl.c:20 | `#include <unistd.h>` | 1 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/getlocalename_l-unsafe.c:677 | `#error "Please port gnulib getlocalename_l-unsafe.c to your platform! Report this to bug-gnulib."` | 1 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/isnan.c:33 | `#include <float.h>` | 4 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/itold.c:21 | `#include <float.h>` | 1 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/math.c:21 | `#include <math.h>` | 1 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/mbchar.h:153 | `#include <uchar.h>` | 1 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/mbiterf.h:82 | `#include <assert.h>` | 2 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/mbrtoc32.c:22 | `#include <uchar.h>` | 1 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/printf-frexp.c:28 | `#include <float.h>` | 2 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/pthread-once.c:22 | `#include <pthread.h>` | 1 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/signbitd.c:20 | `#include <math.h>` | 1 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/signbitf.c:20 | `#include <math.h>` | 1 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/signbitl.c:20 | `#include <math.h>` | 1 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/tsearch.c:95 | `#include <search.h>` | 1 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/unicase/tolower.c:21 | `#include "unicase.h"` | 1 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/unictype/ctype_alnum.c:21 | `#include "unictype.h"` | 1 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/unictype/ctype_alpha.c:21 | `#include "unictype.h"` | 1 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/unictype/ctype_blank.c:21 | `#include "unictype.h"` | 1 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/unictype/ctype_cntrl.c:21 | `#include "unictype.h"` | 1 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/unictype/ctype_digit.c:21 | `#include "unictype.h"` | 1 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/unictype/ctype_graph.c:21 | `#include "unictype.h"` | 1 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/unictype/ctype_lower.c:21 | `#include "unictype.h"` | 1 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/unictype/ctype_print.c:21 | `#include "unictype.h"` | 1 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/unictype/ctype_punct.c:21 | `#include "unictype.h"` | 1 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/unictype/ctype_space.c:21 | `#include "unictype.h"` | 1 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/unictype/ctype_upper.c:21 | `#include "unictype.h"` | 1 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/unictype/ctype_xdigit.c:21 | `#include "unictype.h"` | 1 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/unistd.c:21 | `#include <unistd.h>` | 1 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/uniwidth/width.c:21 | `#include "uniwidth.h"` | 1 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/vasnprintf.c:72 | `#include <alloca.h>` | 2 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/wcwidth.c:27 | `#include "uniwidth.h"` | 1 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/windows-mutex.h:24 | `#include <windows.h>` | 1 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/windows-once.h:24 | `#include <windows.h>` | 1 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/windows-recmutex.h:24 | `#include <windows.h>` | 1 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/windows-rwlock.h:24 | `#include <windows.h>` | 1 |
| gnu-libiconv | lib/iconv.c:20 | `#include <iconv.h>` | 1 |
| gnu-libiconv | lib/compat.c:20 | `#include <iconv.h>` | 1 |
| gnu-regex | lib/regex_internal.h:127 | `# include <uchar.h>` | 1 |
| gnu-regex | lib/btoc32.c:23 | `#include <uchar.h>` | 1 |
| gnu-regex | lib/c32_apply_type_test.c:23 | `#include <uchar.h>` | 1 |
| gnu-regex | lib/c32_get_type_test.c:23 | `#include <uchar.h>` | 1 |
| gnu-regex | lib/c32isalnum.c:21 | `#include <uchar.h>` | 1 |
| gnu-regex | lib/c32isalpha.c:21 | `#include <uchar.h>` | 1 |
| gnu-regex | lib/c32isblank.c:21 | `#include <uchar.h>` | 1 |
| gnu-regex | lib/c32iscntrl.c:21 | `#include <uchar.h>` | 1 |
| gnu-regex | lib/c32isdigit.c:21 | `#include <uchar.h>` | 1 |
| gnu-regex | lib/c32isgraph.c:21 | `#include <uchar.h>` | 1 |
| gnu-regex | lib/c32islower.c:21 | `#include <uchar.h>` | 1 |
| gnu-regex | lib/c32isprint.c:21 | `#include <uchar.h>` | 1 |
| gnu-regex | lib/c32ispunct.c:21 | `#include <uchar.h>` | 1 |
| gnu-regex | lib/c32isspace.c:21 | `#include <uchar.h>` | 1 |
| gnu-regex | lib/c32isupper.c:21 | `#include <uchar.h>` | 1 |
| gnu-regex | lib/c32isxdigit.c:21 | `#include <uchar.h>` | 1 |
| gnu-regex | lib/c32rtomb.c:22 | `#include <uchar.h>` | 1 |
| gnu-regex | lib/c32tolower.c:21 | `#include <uchar.h>` | 1 |
| gnu-regex | lib/c32toupper.c:21 | `#include <uchar.h>` | 1 |
| gnu-regex | lib/mbrtoc32.c:22 | `#include <uchar.h>` | 1 |
| gnu-regex | lib/unicase/tolower.c:21 | `#include "unicase.h"` | 1 |
| gnu-regex | lib/unicase/toupper.c:21 | `#include "unicase.h"` | 1 |
| gnu-regex | lib/unictype/ctype_alnum.c:21 | `#include "unictype.h"` | 1 |
| gnu-regex | lib/unictype/ctype_alpha.c:21 | `#include "unictype.h"` | 1 |
| gnu-regex | lib/unictype/ctype_blank.c:21 | `#include "unictype.h"` | 1 |
| gnu-regex | lib/unictype/ctype_cntrl.c:21 | `#include "unictype.h"` | 1 |
| gnu-regex | lib/unictype/ctype_digit.c:21 | `#include "unictype.h"` | 1 |
| gnu-regex | lib/unictype/ctype_graph.c:21 | `#include "unictype.h"` | 1 |
| gnu-regex | lib/unictype/ctype_lower.c:21 | `#include "unictype.h"` | 1 |
| gnu-regex | lib/unictype/ctype_print.c:21 | `#include "unictype.h"` | 1 |
| gnu-regex | lib/unictype/ctype_punct.c:21 | `#include "unictype.h"` | 1 |
| gnu-regex | lib/unictype/ctype_space.c:21 | `#include "unictype.h"` | 1 |
| gnu-regex | lib/unictype/ctype_upper.c:21 | `#include "unictype.h"` | 1 |
| gnu-regex | lib/unictype/ctype_xdigit.c:21 | `#include "unictype.h"` | 1 |
| nano-with-regex-header | src/definitions.h:71 | `#include <curses.h>` | 16 |

## Full-unit compiler diagnostics

Only complete, nonempty PP136 outputs reach either compiler. Status and cursor
are observed diagnostics; classification as a language or configuration gap
requires the original source context. Physical locations use TH141 token origins.

| Package / unit | Stage-3 | ABI-2 | Physical origin / emitted source at cursor |
|---|---:|---:|---|
| gnu-gettext / gettext-runtime/intl/l10nflist.c | 10 | 10 | stage3: gettext-runtime/intl/l10nflist.c:76; `static inline int`; abi2: gettext-runtime/intl/l10nflist.c:76; `static inline int` |
| gnu-gettext / gettext-runtime/intl/explodename.c | 9 | 9 | stage3: gettext-runtime/intl/explodename.c:49; `*modifier = ( ( void * ) 0 ) ;`; abi2: gettext-runtime/intl/explodename.c:49; `*modifier = ( ( void * ) 0 ) ;` |
| gnu-gettext / gettext-runtime/intl/plural.c | 12 | 12 | stage3: gettext-runtime/intl/plural-exp.h:134; `extern struct eval_result plural_eval (const struct expression *pexp,`; abi2: gettext-runtime/intl/plural-exp.h:134; `extern struct eval_result plural_eval (const struct expression *pexp,` |
| gnu-gettext / gettext-runtime/intl/plural-exp.c | 12 | 12 | stage3: gettext-runtime/intl/plural-exp.h:134; `extern struct eval_result plural_eval (const struct expression *pexp,`; abi2: gettext-runtime/intl/plural-exp.h:134; `extern struct eval_result plural_eval (const struct expression *pexp,` |
| gnu-gettext / gettext-runtime/intl/osdep.c | 15 | 15 | stage3: end of input; ``; abi2: end of input; `` |
| gnu-gettext / gettext-runtime/intl/gnulib-lib/asnprintf.c | 12 | 12 | stage3: gettext-runtime/intl/gnulib-lib/vasnprintf.h:66; `extern char * asnprintf (char *restrict resultbuf, size_t *lengthp,`; abi2: gettext-runtime/intl/gnulib-lib/vasnprintf.h:66; `extern char * asnprintf (char *restrict resultbuf, size_t *lengthp,` |
| gnu-gettext / gettext-runtime/intl/gnulib-lib/asnwprintf.c | 10 | 10 | stage3: gettext-runtime/intl/gnulib-lib/vasnwprintf.h:54; `extern wchar_t * asnwprintf (wchar_t *resultbuf, size_t *lengthp,`; abi2: gettext-runtime/intl/gnulib-lib/vasnwprintf.h:54; `extern wchar_t * asnwprintf (wchar_t *resultbuf, size_t *lengthp,` |
| gnu-gettext / gettext-runtime/intl/gnulib-lib/glthread/lock.c | 15 | 15 | stage3: end of input; ``; abi2: end of input; `` |
| gnu-gettext / gettext-runtime/intl/gnulib-lib/glthread/once.c | 15 | 15 | stage3: end of input; ``; abi2: end of input; `` |
| gnu-gettext / gettext-runtime/intl/gnulib-lib/glthread/threadlib.c | 15 | 15 | stage3: end of input; ``; abi2: end of input; `` |
| gnu-gettext / gettext-runtime/intl/gnulib-lib/hard-locale.c | 10 | 10 | stage3: gettext-runtime/intl/gnulib-lib/hard-locale.h:31; `extern bool hard_locale (int category);`; abi2: gettext-runtime/intl/gnulib-lib/hard-locale.h:31; `extern bool hard_locale (int category);` |
| gnu-gettext / gettext-runtime/intl/gnulib-lib/lc-charset-dispatch.c | 15 | 15 | stage3: end of input; ``; abi2: end of input; `` |
| gnu-gettext / gettext-runtime/intl/gnulib-lib/localcharset.c | 9 | 9 | stage3: gettext-runtime/intl/gnulib-lib/localcharset.c:1040; `const char *locale = ( ( void * ) 0 ) ;`; abi2: gettext-runtime/intl/gnulib-lib/localcharset.c:1040; `const char *locale = ( ( void * ) 0 ) ;` |
| gnu-gettext / gettext-runtime/intl/gnulib-lib/localeconv.c | 9 | 9 | stage3: gettext-runtime/intl/gnulib-lib/localeconv.c:94; `255 ,`; abi2: gettext-runtime/intl/gnulib-lib/localeconv.c:94; `255 ,` |
| gnu-gettext / gettext-runtime/intl/gnulib-lib/localename-environ.c | 10 | 10 | stage3: gettext-runtime/intl/gnulib-lib/localename.h:95; `_GL_ATTRIBUTE_CONST`; abi2: gettext-runtime/intl/gnulib-lib/localename.h:95; `_GL_ATTRIBUTE_CONST` |
| gnu-gettext / gettext-runtime/intl/gnulib-lib/localename-table.c | 15 | 15 | stage3: end of input; ``; abi2: end of input; `` |
| gnu-gettext / gettext-runtime/intl/gnulib-lib/localename-unsafe.c | 10 | 10 | stage3: gettext-runtime/intl/gnulib-lib/localename.h:95; `_GL_ATTRIBUTE_CONST`; abi2: gettext-runtime/intl/gnulib-lib/localename.h:95; `_GL_ATTRIBUTE_CONST` |
| gnu-gettext / gettext-runtime/intl/gnulib-lib/localename.c | 10 | 10 | stage3: gettext-runtime/intl/gnulib-lib/localename.h:95; `_GL_ATTRIBUTE_CONST`; abi2: gettext-runtime/intl/gnulib-lib/localename.h:95; `_GL_ATTRIBUTE_CONST` |
| gnu-gettext / gettext-runtime/intl/gnulib-lib/mbsinit.c | 9 | 9 | stage3: gettext-runtime/intl/gnulib-lib/mbsinit.c:65; `return ps == ( ( void * ) 0 ) \|\| *(const char *)ps == 0;`; abi2: gettext-runtime/intl/gnulib-lib/mbsinit.c:65; `return ps == ( ( void * ) 0 ) \|\| *(const char *)ps == 0;` |
| gnu-gettext / gettext-runtime/intl/gnulib-lib/mbszero.c | 15 | 15 | stage3: end of input; ``; abi2: end of input; `` |
| gnu-gettext / gettext-runtime/intl/gnulib-lib/memchr.c | 11 | 11 | stage3: gettext-runtime/intl/gnulib-lib/memchr.c:60; `{`; abi2: gettext-runtime/intl/gnulib-lib/memchr.c:60; `{` |
| gnu-gettext / gettext-runtime/intl/gnulib-lib/printf-args.c | 10 | 10 | stage3: gettext-runtime/intl/gnulib-lib/printf-args.h:130; `int32_t                     a_int32_t;`; abi2: gettext-runtime/intl/gnulib-lib/printf-args.h:130; `int32_t                     a_int32_t;` |
| gnu-gettext / gettext-runtime/intl/gnulib-lib/printf-parse.c | 10 | 10 | stage3: gettext-runtime/intl/gnulib-lib/printf-args.h:130; `int32_t                     a_int32_t;`; abi2: gettext-runtime/intl/gnulib-lib/printf-args.h:130; `int32_t                     a_int32_t;` |
| gnu-gettext / gettext-runtime/intl/gnulib-lib/setlocale_null-unlocked.c | 9 | 9 | stage3: gettext-runtime/intl/gnulib-lib/setlocale_null-unlocked.c:37; `const char *result = setlocale (category, ( ( void * ) 0 ) );`; abi2: gettext-runtime/intl/gnulib-lib/setlocale_null-unlocked.c:37; `const char *result = setlocale (category, ( ( void * ) 0 ) );` |
| gnu-gettext / gettext-runtime/intl/gnulib-lib/setlocale_null.c | 7 | 7 | stage3: gettext-runtime/intl/gnulib-lib/setlocale_null.c:179; `return setlocale_null_r_with_lock (category, buf, bufsize);`; abi2: gettext-runtime/intl/gnulib-lib/setlocale_null.c:179; `return setlocale_null_r_with_lock (category, buf, bufsize);` |
| gnu-gettext / gettext-runtime/intl/gnulib-lib/stdio-consolesafe.c | 9 | 9 | stage3: gettext-runtime/intl/gnulib-lib/stdio-consolesafe.c:38; `size_t l = strlen (ptr);`; abi2: gettext-runtime/intl/gnulib-lib/stdio-consolesafe.c:38; `size_t l = strlen (ptr);` |
| gnu-gettext / gettext-runtime/intl/gnulib-lib/stdio-read.c | 15 | 15 | stage3: end of input; ``; abi2: end of input; `` |
| gnu-gettext / gettext-runtime/intl/gnulib-lib/stdio-write.c | 15 | 15 | stage3: end of input; ``; abi2: end of input; `` |
| gnu-gettext / gettext-runtime/intl/gnulib-lib/stdlib.c | 15 | 15 | stage3: end of input; ``; abi2: end of input; `` |
| gnu-gettext / gettext-runtime/intl/gnulib-lib/string.c | 15 | 15 | stage3: end of input; ``; abi2: end of input; `` |
| gnu-gettext / gettext-runtime/intl/gnulib-lib/strncpy.c | 10 | 10 | stage3: gettext-runtime/intl/gnulib-lib/strncpy.c:25; `strncpy (char *dest, const char *src, size_t n)`; abi2: gettext-runtime/intl/gnulib-lib/strncpy.c:25; `strncpy (char *dest, const char *src, size_t n)` |
| gnu-gettext / gettext-runtime/intl/gnulib-lib/wctype-h.c | 15 | 15 | stage3: end of input; ``; abi2: end of input; `` |
| gnu-gettext / gettext-runtime/intl/gnulib-lib/wgetcwd-lgpl.c | 15 | 15 | stage3: end of input; ``; abi2: end of input; `` |
| gnu-gettext / gettext-runtime/intl/gnulib-lib/wprintf-parse.c | 10 | 10 | stage3: gettext-runtime/intl/gnulib-lib/printf-args.h:130; `int32_t                     a_int32_t;`; abi2: gettext-runtime/intl/gnulib-lib/printf-args.h:130; `int32_t                     a_int32_t;` |
| gnu-gettext / gettext-runtime/intl/gnulib-lib/xsize.c | 10 | 10 | stage3: gettext-runtime/intl/gnulib-lib/xsize.h:38; `_GL_INLINE_HEADER_BEGIN`; abi2: gettext-runtime/intl/gnulib-lib/xsize.h:38; `_GL_INLINE_HEADER_BEGIN` |
| gnu-libiconv / libcharset/lib/localcharset.c | 9 | 9 | stage3: libcharset/lib/localcharset.c:1041; `const char *locale = ( ( void * ) 0 ) ;`; abi2: libcharset/lib/localcharset.c:1041; `const char *locale = ( ( void * ) 0 ) ;` |
| gnu-regex / lib/malloc/dynarray_at_failure.c | 10 | 10 | stage3: lib/malloc/dynarray.h:109; `static inline size_t`; abi2: lib/malloc/dynarray.h:109; `static inline size_t` |
| gnu-regex / lib/malloc/dynarray_emplace_enlarge.c | 10 | 10 | stage3: lib/malloc/dynarray.h:109; `static inline size_t`; abi2: lib/malloc/dynarray.h:109; `static inline size_t` |
| gnu-regex / lib/malloc/dynarray_finalize.c | 10 | 10 | stage3: lib/malloc/dynarray.h:109; `static inline size_t`; abi2: lib/malloc/dynarray.h:109; `static inline size_t` |
| gnu-regex / lib/malloc/dynarray_resize.c | 10 | 10 | stage3: lib/malloc/dynarray.h:109; `static inline size_t`; abi2: lib/malloc/dynarray.h:109; `static inline size_t` |
| gnu-regex / lib/malloc/dynarray_resize_clear.c | 10 | 10 | stage3: lib/malloc/dynarray.h:109; `static inline size_t`; abi2: lib/malloc/dynarray.h:109; `static inline size_t` |
| gnu-regex / lib/glthread/lock.c | 15 | 15 | stage3: end of input; ``; abi2: end of input; `` |
| gnu-regex / lib/glthread/once.c | 15 | 15 | stage3: end of input; ``; abi2: end of input; `` |
| gnu-regex / lib/iswctype.c | 9 | 9 | stage3: lib/iswctype-impl.h:21; `return ((int (*) (wint_t)) desc) (wc);`; abi2: lib/iswctype-impl.h:21; `return ((int (*) (wint_t)) desc) (wc);` |
| gnu-regex / lib/localcharset.c | 9 | 9 | stage3: lib/localcharset.c:1040; `const char *locale = ( ( void * ) 0 ) ;`; abi2: lib/localcharset.c:1040; `const char *locale = ( ( void * ) 0 ) ;` |
| gnu-regex / lib/mbrtowc.c | 9 | 9 | stage3: lib/mbrtowc.c:115; `if (s == ( ( void * ) 0 ) )`; abi2: lib/mbrtowc.c:115; `if (s == ( ( void * ) 0 ) )` |
| gnu-regex / lib/mbsinit.c | 9 | 9 | stage3: lib/mbsinit.c:65; `return ps == ( ( void * ) 0 ) \|\| *(const char *)ps == 0;`; abi2: lib/mbsinit.c:65; `return ps == ( ( void * ) 0 ) \|\| *(const char *)ps == 0;` |
| gnu-regex / lib/wcrtomb.c | 9 | 9 | stage3: lib/wcrtomb.c:38; `if (ps != ( ( void * ) 0 ) && !mbsinit (ps))`; abi2: lib/wcrtomb.c:38; `if (ps != ( ( void * ) 0 ) && !mbsinit (ps))` |
| gnu-regex / lib/wctype.c | 7 | 7 | stage3: lib/wctype-impl.h:30; `if (streq (name + 3, "um"))`; abi2: lib/wctype-impl.h:30; `if (streq (name + 3, "um"))` |

## Minimized compiler diagnostics

These use separately identified source-derived forms and controls. They do
not bypass missing headers in the full-source attempts above.

| Probe | Stage-3 | ABI-2 | Source relationship |
|---|---:|---:|---|
| baseline | 0 | 0 | accepted control |
| scalar_bitfield | 10 | 10 | lib/regex.h: struct re_pattern_buffer flag fields |
| scalar_union | 0 | 0 | lib/regex_internal.h:354 token union |
| pointer_union | 0 | 0 | lib/regex_internal.h:354 pointer-bearing union |
| goto_cleanup | 9 | 9 | lib/regcomp.c:785 cleanup goto |
| static_inline | 10 | 10 | lib/regex_internal.h:721 inline helpers |
| restrict_parameter | 12 | 12 | lib/regex.h: _Restrict_ expansion depends on compiler feature configuration |
| five_parameters | 0 | 0 | five-argument regexec; scalar stand-ins isolate arity |
| four_parameters | 0 | 0 | four-argument admitted control |
| function_pointer | 0 | 0 | lib/c32_apply_type_test.c:37 property(wc) |
| pointer_difference | 9 | 9 | string cursor difference; compatible pointee types |
| pointer_order | 9 | 9 | cursor ordering |
| void_pointer_realloc_declaration | 0 | 0 | syntax acceptance does not supply realloc implementation |
| pointer_to_integer | 9 | 9 | negative capability control, not an allegation of an upstream pointer cast |
| compound_literal | 9 | 9 | lib/malloc/dynarray-skeleton.c:469 DYNARRAY_FINAL_TYPE compound literal |
| void_result | 0 | 0 | void helper definition control |
| static_assert | 10 | 10 | lib/verify.h: conditional static-assert route; fallback selection unresolved |
| wide_character_literal | 9 | 9 | lib/regex_internal.h:120 WIDE_NEWLINE_CHAR |
| variadic_declaration | 0 | 0 | libintl formatting and diagnostics |
| comma_expression | 0 | 0 | expression syntax used by imported support |

Zero is native parser/emitter acceptance, not linked or guest-executed correctness.
Nonzero is an observed diagnostic; source snippets and cursor locations are in the JSON.
A missing library declaration/header is distinct from unsupported C and a protection refusal.

## Observed resource usage

Native diagnostic usage up to each first blocker. Configured backing is reservation, not measured live guest usage; final output/scratch counters are not high-water marks. No guest dispatch, Fabric or owner-quota usage was measured.

| Metric | Maximum observed | Source |
|---|---:|---|
| bundle_bytes | 5739908 | lib/iconv.c |
| bundle_members | 299 | lib/iconv.c |
| bindings | 309 | lib/iconv.c |
| preprocessed_bytes | 56820 | gettext-runtime/intl/gnulib-lib/wprintf-parse.c |
| preprocessing_work | 985552 | gettext-runtime/intl/gnulib-lib/vasnwprintf.c |
| preprocessing_workspace_peak | 10206880 | lib/regex.c |
| preprocessing_partial_bytes | 87723 | lib/regex.c |
| preprocessing_location_records | 16667 | userspace/lib/unicode/toupper.c |
| preprocessing_logical_name_bytes | 487 | gettext-runtime/intl/gnulib-lib/localename.c |
| preprocessing_source_bytes_with_predefines | 5739973 | lib/iconv.c |
| preprocessing_member_count_with_predefines | 300 | lib/iconv.c |
| stage3 source_envelope_bytes | 56828 | gettext-runtime/intl/gnulib-lib/wprintf-parse.c |
| stage3 stage3_transport_end_bytes | 2227708 | gettext-runtime/intl/gnulib-lib/wprintf-parse.c |
| stage3 output_front_final_bytes | 58208 | userspace/lib/unicode/toupper.c |
| stage3 call_validation_steps | 2479 | gettext-runtime/intl/gnulib-lib/stdio-consolesafe.c |
| stage3 control_work_steps | 4320 | gettext-runtime/intl/gnulib-lib/iswpunct.c |
| stage3 control_depth_peak | 11 | lib/wctype.c |
| stage3 expression_depth_peak | 8 | gettext-runtime/intl/gnulib-lib/iswxdigit.c |
| stage3 artifact_bytes | 58208 | userspace/lib/unicode/toupper.c |
| abi2 source_envelope_bytes | 56828 | gettext-runtime/intl/gnulib-lib/wprintf-parse.c |
| abi2 stage3_transport_end_bytes | 2227708 | gettext-runtime/intl/gnulib-lib/wprintf-parse.c |
| abi2 output_front_final_bytes | 58208 | userspace/lib/unicode/toupper.c |
| abi2 call_validation_steps | 2479 | gettext-runtime/intl/gnulib-lib/stdio-consolesafe.c |
| abi2 control_work_steps | 4320 | gettext-runtime/intl/gnulib-lib/iswpunct.c |
| abi2 control_depth_peak | 11 | lib/wctype.c |
| abi2 expression_depth_peak | 8 | gettext-runtime/intl/gnulib-lib/iswxdigit.c |
| abi2 artifact_bytes | 58208 | userspace/lib/unicode/toupper.c |

| Worker | Wall seconds | Host peak RSS bytes |
|---|---:|---:|
| gnu-gettext | 16.367 | 324452352 |
| gnu-libiconv | 5.797 | 294563840 |
| gnu-regex | 4.322 | 294563840 |
| gnu-unicode | 4.558 | 294563840 |
| nano-with-regex-header | 1.333 | 294563840 |
| probes | 3.221 | 294563840 |

The JSON retains exact audit, preprocessing, compiler, structure and call policies,
archive expansion measurements, capacity requests and per-unit counters. No retries
with automatically increased budgets occur. Host worker RSS is not a guest quota.
