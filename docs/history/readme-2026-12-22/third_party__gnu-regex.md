> **Historical snapshot (2026-12-22).** Former `third_party/gnu-regex/README.md`. This preserves the pre-refresh explanation and checkpoint history; status claims and commands may be superseded. Relative Markdown links have been rebased. See the [live README](../../../third_party/gnu-regex/README.md) and [acceptance records](../../ACCEPTANCE.md) for current guidance.

# GNU regex: nano 9.3 bundled snapshot

Source identity is the nano 9.3 archive and file hashes in [build.json](../../../third_party/gnu-regex/build.json),
referenced by [the lockfile](../../../third_party/dependencies.lock.json). No separate gnulib
release/commit is asserted. Anka port revision is **0**, with no patches or
target build acceptance.

`lib/regex.c` includes `regex_internal.c`, `regcomp.c` and `regexec.c` as one
translation unit. The recipe distinguishes required and conditional allocation,
Unicode, locale and locking support, and pins the sixteen editor units used for
the real-regex-header diagnostic.

Regex files retain GNU C Library copyright and LGPL version 2.1-or-later notices.
Bundled support has its own notices; preserve these and nano's license material.
Do not relabel every bundled file as having one license.

Included regex, large offsets, UTF-8 and NLS are selected. Wide-character ABI,
generated gnulib wrappers and exact conditional object selection remain open.
Regex stops at `<errno.h>` in `lib/libc-config.h`; the editor header diagnostic
reaches `<sys/types.h>` in `regex.h`.
See [the dependency baseline](../../REGEX_DEPENDENCIES.md).
