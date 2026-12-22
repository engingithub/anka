> **Historical snapshot (2026-12-22).** Former `third_party/gnu-libiconv/README.md`. This preserves the pre-refresh explanation and checkpoint history; status claims and commands may be superseded. Relative Markdown links have been rebased. See the [live README](../../../third_party/gnu-libiconv/README.md) and [acceptance records](../../ACCEPTANCE.md) for current guidance.

# GNU libiconv 1.19.1

[The lockfile](../../../third_party/dependencies.lock.json) pins the original archive;
[build.json](../../../third_party/gnu-libiconv/build.json) pins `lib/iconv.c`, `libcharset/lib/localcharset.c` and
`lib/compat.c` from `lib/Makefile.in`. The command-line tool is not selected.
Anka port revision is **1** for its reviewed header-generation recipe, with no
source patches or target build acceptance.

Preserve upstream version reporting and per-file notices, including `COPYING`,
`COPYING.LIB` and libcharset license material. Upstream `compat.c` does not
introduce a legacy Anka request format or compatibility promise.

`localcharset.h` now preserves the exact released template bytes. Its source
consumer reaches the real `stdio.h` gap. `iconv.h` generation remains blocked
on `USE_MBSTATE_T`: wchar/mbstate representation and locale/codeset behavior
remain unresolved. Missing headers are actual PP136 first blockers. This source
pin does not authorize host iconv or assume its behavior matches Anka.
See [the continuation](../../DEPENDENCY_HEADERS.md) and
[current diagnostics](../../DEPENDENCY_HEADERS_AUDIT.md).
