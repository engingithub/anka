# GNU gettext 1.0: libintl runtime

[The lockfile](../dependencies.lock.json) pins the original archive and
[build.json](build.json) pins source files. Anka port revision is **0**, with
no patches. Preserve gettext's upstream version and notices.

The target libintl runtime is selected, excluding host tools. The recipe covers
25 runtime units from `gettext-runtime/intl/Makefile.am` and 100 conservative
portability candidates. The released `plural.c` is used for `plural.y`; no Bison
regeneration is claimed. Conditional helpers are not all required Anka objects.
Configuration and overlapping gnulib providers must be resolved before linking.

Retain `COPYING`, `gettext-runtime/intl/COPYING.LIB` and per-file notices. Runtime
and bundled helper licenses apply at their actual source scopes.

NLS stays enabled; libiconv 1.19.1 is the selected encoding dependency. Generated
`libgnuintl.h`, libc/locale/catalog access, locking and formatting remain open.
`hash-string.c` passes both native AnkaCC adapters; the library has not been
linked or executed in a guest. See [the report](../../docs/REGEX_AUDIT_RESULTS.md).
