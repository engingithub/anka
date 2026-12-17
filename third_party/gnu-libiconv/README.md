# GNU libiconv 1.19.1

[The lockfile](../dependencies.lock.json) pins the original archive;
[build.json](build.json) pins `lib/iconv.c`, `libcharset/lib/localcharset.c` and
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
See [the continuation](../../docs/DEPENDENCY_HEADERS.md) and
[current diagnostics](../../docs/DEPENDENCY_HEADERS_AUDIT.md).
