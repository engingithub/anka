# GNU libiconv 1.19.1

The [lockfile](../dependencies.lock.json) pins the upstream archive;
[build.json](build.json) selects `lib/iconv.c`, `libcharset/lib/localcharset.c`
and `lib/compat.c` from `lib/Makefile.in`. The command-line utility is
excluded. Anka port revision **1** covers reviewed header generation, without
source patches or target build acceptance.

Preserve upstream version reporting and per-file notices, including
`COPYING`, `COPYING.LIB` and libcharset license material. Upstream
`compat.c` does not create an Anka compatibility promise.

`localcharset.h` is generated from the released template. `iconv.h`
generation still needs a truthful target decision for `USE_MBSTATE_T` and
the corresponding representation/behavior. The TC146 audit reaches missing
`iconv.h` for `iconv.c` and `compat.c`; none of the three library units is
accepted by both native adapters. Host iconv is not an authorized substitute.

See [generation contract](../../docs/DEPENDENCY_HEADERS.md) and
[latest pinned audit](../../docs/CHECKED_INTEGER_DEPENDENCY_AUDIT.md).
Historical details: [previous README](../../docs/history/readme-2026-12-22/third_party__gnu-libiconv.md).
