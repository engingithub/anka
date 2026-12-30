# TC191 — GNU nano error reporting

## Inventory

The [pinned inventory](../scripts/fixtures/strerror/nano.json) covers all
16 nano 9.3 translation units and counts definitions.h and prototypes.h
once each. The TC186 marker projection selects direct references through
PP136, including sites in units that still lack unrelated headers. The
compiler audit separately uses unmodified nano source. Selection alone
does not establish runtime reachability.

| Translation unit | Selected strerror calls | Disabled calls |
| --- | ---: | ---: |
| files.c | 19 | 7 |
| history.c | 14 | 0 |
| rcfile.c | 3 | 0 |
| browser.c | 2 | 0 |
| text.c | 2 | 7 |
| nano.c | 1 | 0 |
| color.c | 0 | 1 |
| Total | 41 | 15 |

Of the 41 calls, 39 pass errno directly. files.c line 767 passes
errornumber and nano.c line 872 passes errnumber. The consumers are
statusline (23), jot_error (17) and warn_and_briefly_pause (1).
No selected site calls perror, strerror_r or strerror_l. The six
regerror calls use the separate regular expression error namespace.
The inventory includes adjacent stream and formatting operations.
Some of these also serve ordinary output.

The projection finds 57 selected errno references and four named error
codes. ENOENT occurs seven times, EINTR three, ENOSPC twice and ERANGE
once. The EPERM and ENAMETOOLONG sites are disabled. TC191 appends
EINTR (16) and ENOSPC (17) to the existing Anka namespace. No signal,
storage or descriptor service changes when or how it reports errors.

## Interface

Include string.h and link userspace/lib/strerror.c once. The C declaration
is `char *strerror(int errnum)`. The provider has no imports and requires
no new syscall, heap allocation, mutable scratch buffer or host locale.
It returns a NUL-terminated read-only literal in the current application
image. The C return type preserves source compatibility. An attempted
store through that pointer must fault. Retained pointers remain valid
across later lookups within that execution.

Zero maps to `Success`. Each of the 17 target errors has a fixed English
message. All other signed 64-bit inputs map to `Unknown error`, including
negative numbers and values that would alias a known code if narrowed.
Lookup preserves the caller's errno. Localized error catalogs and numeric
unknown-error formatting are outside this interface.

## Verification

Run bash scripts/check-anka110-strerror-runtime.sh with one selection.

| Selection | Coverage |
| --- | --- |
| --formal | Kleis examples and negations covering entry selection, errno preservation, literal bounds, retirement and write rejection |
| --gnu | Inventory, full nano audit and compiler function capacity checks |
| --native | Target headers, strings, stdio, 23 lookup cases, emitted literal bytes, rejected arities, dual compilation and missing-provider link refusal |
| --probe | Native checks followed by guest link and four protected launches |
| --all | All selections plus TC145 fixture verification and protected regressions |

The probe uses an explicit single-byte input grant to select each case.
R checks saved messages, errno and the formatted nano diagnostic, then
exits 42. W attempts to overwrite a known message and U attempts to
overwrite the fallback. Each must produce ProtectionFault. A fresh R
must exit 42 again. Diagnostic fault traces for W and U are expected.

The TC145 fixture manifest records the changed preprocessing lengths
from errno.h. The compiled fixture bytes are unchanged. Both compilers
advance to getenv("NANO_NOCATCH") at nano.c line 939. Twelve units
preprocess and three produce matching objects. The remaining build
requirements affect both MCPUR2 and standalone QEMU. Interactive
acceptance on each machine remains open.
