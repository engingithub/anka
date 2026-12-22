> **Historical snapshot (2026-12-22).** Former `third_party/gnu-gettext/README.md`. This preserves the pre-refresh explanation and checkpoint history; status claims and commands may be superseded. Relative Markdown links have been rebased. See the [live README](../../../third_party/gnu-gettext/README.md) and [acceptance records](../../ACCEPTANCE.md) for current guidance.

# GNU gettext 1.0: libintl runtime

[The lockfile](../../../third_party/dependencies.lock.json) pins the original archive and
[build.json](../../../third_party/gnu-gettext/build.json) pins source files. Anka port revision is **1**, with
no patches. Preserve gettext's upstream version and notices.

The target libintl runtime is selected, excluding host tools. The recipe covers
25 runtime units from `gettext-runtime/intl/Makefile.am` and 100 conservative
portability candidates. The released `plural.c` is used for `plural.y`; no Bison
regeneration is claimed. Conditional helpers are not all required Anka objects.
Configuration and overlapping gnulib providers must be resolved before linking.

Retain `COPYING`, `gettext-runtime/intl/COPYING.LIB` and per-file notices. Runtime
and bundled helper licenses apply at their actual source scopes.

NLS stays enabled; libiconv 1.19.1 is the selected encoding dependency.
`libgnuintl.h` is now generated from its exact released template and reviewed
facts. Thirteen source units pass that header and reach `locale.h`.
Libc/locale/catalog access, locking and formatting remain open.
`hash-string.c` passes both native AnkaCC adapters; the library has not been
linked or executed in a guest. See [the current report](../../DEPENDENCY_HEADERS_AUDIT.md)
and [generation contract](../../DEPENDENCY_HEADERS.md).
