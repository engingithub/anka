# GNU regex — nano 9.3 bundled snapshot

Source identity is the nano 9.3 archive and file hashes in
[build.json](build.json), referenced by the
[lockfile](../dependencies.lock.json). No separate gnulib release or commit
is asserted. Anka port revision is **0**, with no source patches.
Regex files retain GNU C Library copyright and LGPL 2.1-or-later notices; bundled support has its own notices. Preserve these and nano’s license material.

The recipe distinguishes required and conditional allocation, Unicode, locale and locking support. `lib/regex.c` includes `regex_internal.c`, `regcomp.c` and `regexec.c` as a single translation unit; do not link these as independent duplicates. The TC146 checked-integer work advances the
first real regex preprocessing blocker to
`lib/regex_internal.h:31`, which includes `stdcountof.h`.
Other candidates reach further headers and compiler gaps.
None of the 47 audited source units has been accepted through both native
adapters; a complete guest regex build is still open.

Consult the [regex dependency plan](../../docs/REGEX_DEPENDENCIES.md) and
[TC146 pinned audit](../../docs/CHECKED_INTEGER_DEPENDENCY_AUDIT.md).
Historical details: [previous README](../../docs/history/readme-2026-12-22/third_party__gnu-regex.md).
