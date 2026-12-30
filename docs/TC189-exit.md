# TC189 — GNU nano process termination

## Source inventory

The [pinned inventory](../scripts/fixtures/exit/nano.json) covers the 16 nano 9.3
translation units and counts definitions.h and prototypes.h once each.
The TC186 PP136 marker projection identifies feature-selected references
even where an unrelated missing header prevents complete preprocessing.
Local helper references include definitions and declarations. The external
call counts below exclude those helpers.

| Selected source | Line numbers | Argument |
| --- | --- | --- |
| nano.c, finish | 263 | final_status |
| nano.c, die | 357, 389 | 11 on reentry, 1 otherwise |
| nano.c, main | 1983, 2033, 2120 | 0 |
| nano.c, main | 1928, 1974, 2078, 2152, 2170 | 1 |
| files.c, send_data | 954, 961, 964 | 4, 5, 6 respectively |

All 33 direct calls use exit. There are 14 selected sites. Five more
in files.c and fourteen in text.c are inactive under the fork, pipe
and wait guards. The sole call to send_data at files.c line 1074 is
also inactive. Selection alone does not establish runtime reachability.

definitions.h includes stdlib.h at line 65. final_status starts at zero
in global.c line 67, is reset in nano.c line 2745 and can become 2 at
files.c line 2110 and prompt.c line 788. Nano owns terminal restoration,
lock cleanup and emergency saves. There are no selected direct calls to
abort, _Exit, _exit, quick_exit or exit-handler registration functions.

## Protected interface

The target stdlib.h declares void exit(int) and defines EXIT_SUCCESS
and EXIT_FAILURE. Link exit.c with stdio and its providers. A single
pass over the process stream list shares the configured SI_WORK flush
budget. Each eligible stream uses the same token retirement, buffered
publication and handle release as fclose. A failed close leaves the
overall result failed while the pass visits later streams. An outstanding
receipt or retained closed stream counts as failure. Exit never retries
an uncertain publication. A committed prefix can remain visible.

The Anka policy promotes zero to 1 if cleanup fails and preserves an
explicit nonzero status. The existing SYS_EXIT gate receives a scalar
status with no eight-bit truncation. A transport that unexpectedly
returns falls through to abort. Kernel termination, pointer protection,
resource profiles and grants are unchanged. No callback registry,
signal-safe exit variant or change to implicit main return is included.

## Verification

Run bash scripts/check-anka110-exit-runtime.sh with one selection.

| Selection | Coverage |
| --- | --- |
| --formal | Kleis decision examples and independently negated examples |
| --native | Target profile, receipt doubles, stdio regressions, dual AnkaCC compilation, unresolved provider refusal and native reference link |
| --gnu | Exact inventory, original source audit and function table boundaries |
| --probe | Native checks, protected guest link against the reference and two fresh launches |
| --all | All selections plus fixture regeneration check and TC145 protected regressions |

The first protected process creates note, buffers three bytes and calls
exit(42) without an explicit flush or close. The next process reopens
the same temporary namespace with fresh grants, checks the exact file
contents and calls exit(0). Returning from either call fails the probe.
The host doubles and Kleis examples do not establish guest acceptance.

Both compilers advance past nano.c line 263 to the missing getpid()
at line 332 in emergency_save. Twelve units preprocess and three
produce identical objects. The remaining build gaps affect MCPUR2
and standalone QEMU. Interactive nano remains unverified on both.
