# GNU gettext 1.0 — libintl runtime

The [TC153 interface](../../docs/NLS_RUNTIME.md) supplies the reviewed
target `libintl.h` declarations, not the library itself. The
[pinned audit](../../docs/NLS_DEPENDENCY_AUDIT.md) still observes the
generated `libgnuintl.h` varargs selection and exact-width source gaps.
Actual translation remains unresolved.

The [lockfile](../dependencies.lock.json) pins the original archive and
[build.json](build.json) pins its source files. Anka port revision is **1**,
with no patches. Preserve gettext's upstream version and notices, including
`COPYING`, `gettext-runtime/intl/COPYING.LIB` and per-file notices.

The recipe selects 25 runtime units and 100 conservative portability
candidates. Host tools are excluded. Released `plural.c` is used for
`plural.y`; Bison regeneration is not claimed. Conditional helpers are not
all required objects; overlapping gnulib providers and configuration must
be resolved before linking.

NLS stays enabled; libiconv 1.19.1 is the selected encoding dependency.
`libgnuintl.h` is generated from the exact released template and reviewed
facts. The TC146 audit reports 9 units accepted by both native AnkaCC
adapters out of 125 candidate units. The major remaining preprocessing branch
is `varargs.h` in the generated header; other candidates reach missing
headers or explicit gnulib porting decisions. This does not warrant selecting
a false platform feature or using host libc.

See [header generation](../../docs/DEPENDENCY_HEADERS.md) and the
[TC146 source-unit audit](../../docs/CHECKED_INTEGER_DEPENDENCY_AUDIT.md).
The complete target library has not been linked and executed as a guest.

Historical details: [previous README](../../docs/history/readme-2026-12-22/third_party__gnu-gettext.md).
