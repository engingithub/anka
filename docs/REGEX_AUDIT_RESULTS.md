# Regex dependency diagnostics

PP136 and actual AnkaCC C sources executed through native diagnostic adapters.
**No Rust build, guest execution, library link or complete nano build.**

Source selections are pinned; generated target configuration remains incomplete.
Unresolved configure decisions are not reported as false target features.

| Package | Units audited | PP136 blockers | Compiler reached | Empty under partial configuration |
|---|---:|---:|---:|---:|
| gnu-gettext | 125 | 114 | 8 | 3 |
| gnu-libiconv | 3 | 3 | 0 | 0 |
| gnu-regex | 47 | 47 | 0 | 0 |
| nano-with-regex-header | 16 | 16 | 0 | 0 |

Required library sources and conservative conditional support candidates are
separately identified in each build recipe and JSON row. The candidate inventory
does not claim every platform helper belongs in the eventual Anka link.

## First preprocessing blockers

| Package | Member and physical line | Diagnostic | Units |
|---|---|---|---:|
| gnu-gettext | gettext-runtime/intl/bindtextdom.c:23 | `#include <stddef.h>` | 1 |
| gnu-gettext | gettext-runtime/intl/gettextP.h:22 | `#include <stddef.h>		/* Get size_t.  */` | 10 |
| gnu-gettext | gettext-runtime/intl/finddomain.c:23 | `#include <stdio.h>` | 1 |
| gnu-gettext | gettext-runtime/intl/loadmsgcat.c:30 | `#include <assert.h>` | 1 |
| gnu-gettext | gettext-runtime/intl/localealias.c:55 | `#include <ctype.h>` | 1 |
| gnu-gettext | gettext-runtime/intl/l10nflist.c:34 | `#include <ctype.h>` | 1 |
| gnu-gettext | gettext-runtime/intl/explodename.c:24 | `#include <sys/types.h>` | 1 |
| gnu-gettext | gettext-runtime/intl/dcigettext.c:30 | `#include <sys/types.h>` | 1 |
| gnu-gettext | gettext-runtime/intl/plural.c:75 | `#line 1 "plural.y"` | 1 |
| gnu-gettext | gettext-runtime/intl/plural-exp.c:23 | `#include <ctype.h>` | 1 |
| gnu-gettext | gettext-runtime/intl/printf.c:45 | `#include <stdio.h>` | 1 |
| gnu-gettext | gettext-runtime/intl/setlocale.c:30 | `#include <locale.h>` | 1 |
| gnu-gettext | gettext-runtime/intl/version.c:23 | `#include "libgnuintl.h"` | 1 |
| gnu-gettext | gettext-runtime/intl/compat.c:22 | `#include "libgnuintl.h"` | 1 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/vasnprintf.h:26 | `#include <stdarg.h>` | 1 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/vasnwprintf.h:21 | `#include <stdarg.h>` | 1 |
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
| gnu-gettext | gettext-runtime/intl/gnulib-lib/free.c:28 | `# include <errno.h>` | 1 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/frexp.c:25 | `#include <math.h>` | 2 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/fseterr.h:25 | `#include <stdio.h>` | 1 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/getcwd-lgpl.c:20 | `#include <unistd.h>` | 1 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/getlocalename_l-unsafe.h:22 | `#include <locale.h>` | 1 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/glthread/lock.h:81 | `#include <errno.h>` | 1 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/glthread/once.h:42 | `#include <errno.h>` | 1 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/hard-locale.c:23 | `#include <locale.h>` | 1 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/isnan.c:33 | `#include <float.h>` | 4 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/iswblank.c:20 | `#include <wctype.h>` | 1 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/iswdigit.c:20 | `#include <wctype.h>` | 1 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/iswpunct.c:20 | `#include <wctype.h>` | 1 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/iswxdigit.c:20 | `#include <wctype.h>` | 1 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/itold.c:21 | `#include <float.h>` | 1 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/lc-charset-dispatch.h:19 | `#include <wchar.h>` | 1 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/localcharset.c:25 | `#include <stddef.h>` | 1 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/localeconv.c:20 | `#include <locale.h>` | 1 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/localename-unsafe.c:32 | `#include <stddef.h>` | 1 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/localename.c:28 | `#include <limits.h>` | 1 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/math.c:21 | `#include <math.h>` | 1 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/mbchar.c:20 | `#include <limits.h>` | 1 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/mbiterf.h:82 | `#include <assert.h>` | 2 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/mbrtoc32.c:22 | `#include <uchar.h>` | 1 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/mbrtowc.c:21 | `#include <wchar.h>` | 1 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/mbsinit.c:21 | `#include <wchar.h>` | 1 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/mbszero.c:23 | `#include <wchar.h>` | 1 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/memchr.c:32 | `#include <stddef.h>` | 1 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/printf-args.h:32 | `#include <stddef.h>` | 3 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/printf-frexp.c:28 | `#include <float.h>` | 2 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/pthread-once.c:22 | `#include <pthread.h>` | 1 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/setlocale_null.h:22 | `#include <stddef.h>` | 2 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/signbitd.c:20 | `#include <math.h>` | 1 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/signbitf.c:20 | `#include <math.h>` | 1 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/signbitl.c:20 | `#include <math.h>` | 1 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/stdio-consolesafe.c:20 | `#include <stdio.h>` | 1 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/stdio-read.c:21 | `#include <stdio.h>` | 1 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/stdio-write.c:21 | `#include <stdio.h>` | 1 |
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
| gnu-gettext | gettext-runtime/intl/gnulib-lib/vasnprintf.c:68 | `#if _GL_GNUC_PREREQ (10, 0)` | 2 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/wctype-h.c:23 | `#include <wctype.h>` | 1 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/wcwidth.c:20 | `#include <wchar.h>` | 1 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/wgetcwd-lgpl.c:20 | `#include <wchar.h>` | 1 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/windows-mutex.h:24 | `#include <windows.h>` | 1 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/windows-once.h:24 | `#include <windows.h>` | 1 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/windows-recmutex.h:24 | `#include <windows.h>` | 1 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/windows-rwlock.h:24 | `#include <windows.h>` | 1 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/wmemcpy.c:21 | `#include <wchar.h>` | 1 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/wmemset.c:21 | `#include <wchar.h>` | 1 |
| gnu-gettext | gettext-runtime/intl/gnulib-lib/xsize.h:27 | `#include <stddef.h>` | 1 |
| gnu-libiconv | lib/iconv.c:20 | `#include <iconv.h>` | 1 |
| gnu-libiconv | libcharset/lib/localcharset.c:23 | `#include "localcharset.h"` | 1 |
| gnu-libiconv | lib/compat.c:20 | `#include <iconv.h>` | 1 |
| gnu-regex | lib/libc-config.h:42 | `#include <errno.h>` | 6 |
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
| gnu-regex | lib/glthread/lock.c:24 | `#include <errno.h>` | 1 |
| gnu-regex | lib/glthread/once.c:24 | `#include <errno.h>` | 1 |
| gnu-regex | lib/iswctype.c:21 | `#include <wctype.h>` | 1 |
| gnu-regex | lib/localcharset.c:25 | `#include <stddef.h>` | 1 |
| gnu-regex | lib/mbrtowc.c:21 | `#include <wchar.h>` | 1 |
| gnu-regex | lib/mbsinit.c:21 | `#include <wchar.h>` | 1 |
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
| gnu-regex | lib/wcrtomb.c:21 | `#include <wchar.h>` | 1 |
| gnu-regex | lib/wctype.c:21 | `#include <wctype.h>` | 1 |
| nano-with-regex-header | lib/regex.h:23 | `#include <sys/types.h>` | 16 |

## Minimized compiler diagnostics

These use separately identified source-derived forms and controls. They do
not bypass missing headers in the full-source attempts above.

| Probe | Stage-3 | ABI-2 | Source relationship |
|---|---:|---:|---|
| baseline | 0 | 0 | accepted control |
| scalar_bitfield | 10 | 10 | lib/regex.h: struct re_pattern_buffer flag fields |
| scalar_union | 10 | 10 | lib/regex_internal.h:354 token union |
| pointer_union | 10 | 10 | lib/regex_internal.h:354 pointer-bearing union |
| goto_cleanup | 9 | 9 | lib/regcomp.c:785 cleanup goto |
| static_inline | 10 | 10 | lib/regex_internal.h:721 inline helpers |
| restrict_parameter | 12 | 12 | lib/regex.h: _Restrict_ expansion depends on compiler feature configuration |
| five_parameters | 12 | 12 | five-argument regexec; scalar stand-ins isolate arity |
| four_parameters | 0 | 0 | four-argument admitted control |
| function_pointer | 10 | 10 | lib/c32_apply_type_test.c:37 property(wc) |
| pointer_difference | 9 | 9 | string cursor difference; compatible pointee types |
| pointer_order | 9 | 9 | cursor ordering |
| void_pointer_realloc_declaration | 0 | 0 | syntax acceptance does not supply realloc implementation |
| pointer_to_integer | 9 | 9 | negative capability control, not an allegation of an upstream pointer cast |
| compound_literal | 9 | 9 | lib/malloc/dynarray-skeleton.c:469 DYNARRAY_FINAL_TYPE compound literal |
| void_result | 0 | 0 | void helper definition control |
| static_assert | 10 | 10 | lib/verify.h: conditional static-assert route; fallback selection unresolved |
| wide_character_literal | 9 | 9 | lib/regex_internal.h:120 WIDE_NEWLINE_CHAR |
| variadic_declaration | 10 | 10 | libintl formatting and diagnostics |
| comma_expression | 0 | 0 | expression syntax used by imported support |

Zero is native parser/emitter acceptance, not linked or guest-executed correctness.
Nonzero is an observed diagnostic; source snippets and cursor locations are in the JSON.
A missing library declaration/header is distinct from unsupported C and a protection refusal.
