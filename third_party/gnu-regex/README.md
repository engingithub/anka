# GNU regex — nano 9.3 bundled snapshot

[TC153 pinned audit](../../docs/NLS_DEPENDENCY_AUDIT.md) advances the
selected regex unit past `libintl.h` to `uchar.h` at
`lib/regex_internal.h:127`. NLS remains selected. The full target library
build is not yet accepted.

Source identity is the nano 9.3 archive and file hashes in
[build.json](build.json), referenced by the
[lockfile](../dependencies.lock.json). No separate gnulib release or commit
is asserted. Anka port revision is **0**, with no source patches.
Regex files retain GNU C Library copyright and LGPL 2.1-or-later notices; bundled support has its own notices. Preserve these and nano’s license material.

[TC179](../../docs/TC179-regex-index.md) adds a separate opt-in
[protected-index variant](index-port.json), revision 1. It uses a
caller-local Idx for the synchronous postorder callback. The stock recipe
above remains unchanged. The TC179 GNU gate checks both source identities.
The laptop passed all 31 callback and protection cases on Stage3 and ABI2.
The full ported regex unit still stops at lib/regcomp.c line 3510.

The recipe distinguishes required and conditional allocation, Unicode, locale and locking support. `lib/regex.c` includes `regex_internal.c`, `regcomp.c` and `regexec.c` as a single translation unit; do not link these as independent duplicates. TC146, TC151 and TC152 supply checked integers, array counting and truthful
integer-header support. The [TC152 native audit](../../docs/INTEGER_HEADER_DEPENDENCY_AUDIT.md)
advances the first selected regex preprocessing blocker to
`lib/gettext.h:26`, which includes `libintl.h`. The integer-header compiler
and runtime [acceptance](../../docs/INTEGER_HEADER_ACCEPTANCE.md) is complete.
Other candidates reach further headers and compiler gaps.
None of the 47 audited source units has been accepted through both native
adapters; a complete guest regex build is still open.

Consult the [regex dependency plan](../../docs/REGEX_DEPENDENCIES.md) and
[TC152 pinned audit](../../docs/INTEGER_HEADER_DEPENDENCY_AUDIT.md). The [post-TC151 audit](../../docs/POST_TC151_DEPENDENCY_AUDIT.md) remains a historical snapshot.
Historical details: [previous README](../../docs/history/readme-2026-12-22/third_party__gnu-regex.md).
