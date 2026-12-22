> **Historical snapshot (2026-12-22).** Former `README.md`. This preserves the pre-refresh explanation and checkpoint history; status claims and commands may be superseded. Relative Markdown links have been rebased. See the [live README](../../../README.md) and [acceptance records](../../ACCEPTANCE.md) for current guidance.

# Anka64

**SM149 runtime implementation checkpoint (2026-12-22):** [protected session authority](../../SESSION_AUTHORITY_RUNTIME.md) is implemented as an opt-in trusted, protocol-independent reference registry and sealed NE147 backing. The developer confirmed all 373 positive and 373 hostile Kleis witnesses. Work-environment formal regressions and six runner tests pass; 15 focused Rust tests, NE147 runtime regression, both compiler storage preflights and exact SA148 fixed point remain for laptop acceptance. No guest ABI or POSIX/kernel policy change, compiler source or existing Kleis contract change. Next: complete SA148 trusted terminal integration, then pinned dependency work toward nano.


**SM149 session authority (formal checkpoint, 2026-12-22):** [common contract](../../SESSION_AUTHORITY.md) before SA148 trusted terminal integration; independent session/member/attachment/operation authority, configurable resource and control reservations, and NE147 refinement. Formal checks passed in the work environment (373 positive / 373 hostile); laptop confirmation pending. NE147 and SA148 formal regressions passed. No runtime or protocol changes. Nano remains the immediate implementation target.

**SA148 ordinary local adapter accepted (2026-12-22):** [developer laptop evidence](../../SIGNAL_ADAPTER_ACCEPTANCE.md), [contract](../../SIGNAL_ADAPTER.md) and [implementation](../../SIGNAL_ADAPTER_RUNTIME.md). Formal checks passed (213 positive / 213 hostile); ten native C diagnostics, selected storage preflight and complete-byte fixed point (AOM 770,520 / image 500,208 bytes), both guest paths exit 42 on fresh launches. Full regression not part of this selection. Trusted terminal admission/provenance, cancellation and pinned nano port remain open; no POSIX semantics or new permissions in the kernel.

**TC146 checked integer implementation checkpoint, 2026-12-22:** [implementation and evidence](../../CHECKED_INTEGER_RUNTIME.md) cover C23 checked add/subtract/multiply through both AnkaCC paths. The developer confirmed all 342 positive and 342 hostile Kleis witnesses. Native compiler diagnostics and a fresh pinned audit pass their scoped checks; the audit advances regex to `stdcountof.h` (`lib/regex_internal.h:31`). The [developer laptop guest acceptance](../../CHECKED_INTEGER_ACCEPTANCE.md) confirms the exact complete-byte fixed point and both protected guest paths (594.84s); the full ordinary Rust regression is not shown. This does not establish complete upstream library acceptance.

**NE147 native event/process control (formal checkpoint):** [native contracts](../../NATIVE_EVENTS.md) separate capability-scoped event channels, atomic waits, optional bounded upcalls, lifecycle control, operation cancellation and terminal sessions from POSIX behavior. All 251 positive and 251 hostile witnesses pass. The formal-only packet introduced no kernel or header implementation; see the subsequent wait-first runtime checkpoint.

**NE147 native runtime checkpoint, 2026-12-22:** [wait-first implementation](../../NATIVE_EVENTS_RUNTIME.md) adds the native registry, configurable resource accounting, exact syscall wait/return, process control, operation ledger and terminal session APIs. The developer confirmed the formal gate on the laptop. Laptop Rust build and all 14 focused runtime tests passed (twice); ordinary regression reported 2,557 passed, 1 failed, 48 ignored. The sole failure was a TC145 compiler-storage preflight using the smaller default profile. The [corrected-profile exact rerun](../../NATIVE_EVENTS_REGRESSION_FIX.md) passed 1/1 on the developer laptop; uniform full regression remains unrerun; optional asynchronous upcalls, actual terminal/service adapters and a separate user-space signal adapter remain open. Restricted compiler/application envelopes are not widened.

**TC145 functional acceptance complete, 2026-12-22:** [protected stdio
and checked formatting](../../STDIO_FORMATTING_RUNTIME.md) passes all 27 focused checks, the
unchanged exact compiler fixed point, and Stage-3/ABI-2 fresh file-backed
launches returning 42. Full ordinary regression: **2,543 passed, zero failed,
47 ignored in 2,839.62s**. The [acceptance record](../../STDIO_FORMATTING_ACCEPTANCE.md)
distinguishes the supplied guest log from the reported full-suite summary.
The libraries reuse TC139/DR132/GF130/FS129 with configurable, publication-bound
resource policies. The historical TC145 audit reached
`stdckdint.h` in regex and `signal.h` in nano. Generated configuration, complete
dependency builds and interactive nano acceptance remain open.

**Historical TC144 dependency audit, 2026-12-21:**
[207 source units and 20 probes](../../NANO_DEPENDENCY_AUDIT.md) were checked on merged
`main` (`796765f53f39982bf286288305ea723692c2d913`) with native PP136 and both
AnkaCC paths. Five-argument, callback and variadic-declaration probes now pass.
Of 61 complete nonempty source units, 25 compile in both paths; all 35 accepted
unit/probe artifact pairs are byte-identical. At that revision regex stopped at `stdio.h`,
nano at `signal.h`, and libiconv at unresolved generated `iconv.h`. No source
sweep resource refusal occurred; usage and reservations are recorded separately.
TC145 now supplies stdio and formatting as described above. Truthful package
configuration and full dependency/nano acceptance remain open.

**TC144 functional acceptance complete, 2026-12-21:** protected function pointers,
extended fixed arguments and typed variadics pass the exact compiler fixed point,
Stage-3 and ABI-2 guest construction, fresh launches and cleanup. The dedicated
guest witness passed in **584.28s**; the full ordinary suite passed **2,525 tests,
zero failed, 46 ignored in 2,916.32s**. All 47 focused prerequisites, P107 and four
frame-loader checks passed. The [acceptance record](../../CALLS_ACCEPTANCE.md) keeps
these evidence scopes separate. TC144 is now merged to `main`, verified at
`796765f53f39982bf286288305ea723692c2d913`; this audit does not rerun guest acceptance.
Nano remains the immediate milestone.

**TC143 functional acceptance complete, 2026-12-18; subsequently merged to main (developer confirmed).**
[Compact emission](../../COMPACT_EMISSION_RUNTIME.md) uses four-byte instructions
through active CC_B, Stage-3, ABI-2, AOM v4, manifest v6 and the guest linker.
The [laptop acceptance record](../../COMPACT_EMISSION_ACCEPTANCE.md) combines the
successful guest/fixed-point run, all 33 corrected focused checks and P107, and
the developer-reported full regression: **2,503 passed, zero failed, 45 ignored
in 1,726.00 seconds**. The exact comparator remains unchanged. All 15 earlier
regression failures are closed. Retain the per-selection evidence; the original
three performance benchmarks remain to be repeated. Nano is the next priority;
general peepholes/register allocation remain post-nano.

**Future self-hosting:** retain [two bootstrap options](../../SELF_HOSTING_OPTIONS.md):
AnkaCC-rooted GCC and a host-built LLVM/Clang cross-compiler. Neither is selected
or implemented. Feasibility planning can proceed while nano remains the immediate
implementation milestone.

**TC142 accepted, 2026-12-18:** [unions, character classes and locale support](../../UNIONS_LOCALE_RUNTIME.md)
pass the focused protected cases, exact compiler fixed point, all 22 Stage-3
modules and all 22 ABI-2 modules, with two fresh linked runs per profile. The
[corrected full ordinary regression](../../UNIONS_LOCALE_ACCEPTANCE.md) passes
**2,490 tests, zero failed, 45 ignored in 3,365.09 seconds**. ABI-2 previously
passed in 3,098.55 seconds. The inherited oversized-fixture quota is corrected
using the existing configurable storage profile; explicit owner/global denials
remain tested. TC142 runtime acceptance is complete. Nano remains the priority;
after compact emission, measured dependency blockers include stdio/signal, generated configuration and
remaining C/call support. Complete upstream dependency builds remain open.

**Immediate correction, 2026-12-17:** [checked scalar addressing](../../CHECKED_ADDRESSING.md)
now covers byte/halfword/64-bit loads and stores, `xchg`, and fetch, with one
checked map resolver. **104/104 Kleis witnesses, 90 Python checks and
[129 focused Rust tests](../../CHECKED_ADDRESSING_FOCUSED_ACCEPTANCE.md) pass.**
The Rust build and [full ordinary regression](../../CHECKED_ADDRESSING_ACCEPTANCE.md)
pass: **2,476 passed, zero failed, 42 ignored** in 2,789.68 seconds. Ready for PR;
merge is not yet recorded.

Future work: [post-quantum migration for TLS, boot identity and
Keycloak](../../POST_QUANTUM_MIGRATION.md), including Kleis contracts and
configurable resource limits. **Nano 9.3 remains the current priority.**

**TH141 continuation, 2026-12-17:** [integer limits and dependency headers](../../DEPENDENCY_HEADERS.md)
add Anka-correct `limits.h` and pinned gettext/libcharset header generation with
cumulative configurable budgets. All 116 native checks and 235 positive/235
hostile Kleis witnesses pass. Regex now reaches `ctype.h`; gettext `plural.c`
reaches the compiler's unsupported `union`. The [laptop continuation](../../DEPENDENCY_HEADERS_LAPTOP_ACCEPTANCE.md)
passes the fixed point and both guest paths in 498.57 seconds; `iconv.h` still
requires a multibyte-state contract.

**Earlier TH141 implementation checkpoint, 2026-12-16:** [target headers and line control](../../TARGET_HEADERS_RUNTIME.md)
now provide `errno.h`, partial `sys/types.h`, canonical `stddef.h`, generated target
facts and PP136 `#line`/`__LINE__`/`__FILE__` with bound source maps. All 101 native
checks pass. The pinned audit advances regex/gettext to `limits.h` and nano to
`signal.h`. [Laptop acceptance](../../TARGET_HEADERS_ACCEPTANCE.md) now
passes the Rust build, 37 focused tests, exact fixed point and ABI-2 continuation
(478.52 seconds). Stage-3 passed in the preceding run. Full ordinary regression
passed on 2026-12-17: **2,468 passed, zero failed, 42 ignored in 2,714.86 seconds**.
[Timing analysis](../../TARGET_HEADERS_REGRESSION_TIMING.md) identifies repeated
fixed-point construction as the main recorded test cost.

**Regex dependency baseline, 2026-12-16:** nano 9.3's bundled GNU regex,
gettext 1.0 and libiconv 1.19.1 now have exact source pins and per-file recipes.
[The native audit](../../REGEX_DEPENDENCIES.md) attempts 175 library/support
candidates and sixteen editor units, records concrete header/C/runtime blockers,
and preserves full UTF-8/NLS intent. Twelve harness checks pass. This is source
and diagnostic evidence; the libraries are not yet linked or guest accepted.

**TC140 accepted, 2026-12-16:** globals, static locals, internal/external
linkage and protected data initialization are implemented across both C compilers,
AOM, guest linking, validation and instance loading. **The laptop ABI-2 service
suite and exact compiler fixed point pass.** ABI-2 took 3,547.45 seconds because
the harness rebuilt the protected producer for each of 25 cases. The subsequent
ordinary suite recorded **2,453 passed, six failed, 40 ignored** in 2,339.93 seconds.
[Regression corrections and focused continuation](../../STATIC_STORAGE_REGRESSION_FIX.md)
repair obsolete test fixtures/assertions; production code is unchanged by this
correction. **All eight focused Rust checks now pass on the laptop**, closing
all six previous failures. [Acceptance by run](../../STATIC_STORAGE_REGRESSION_ACCEPTANCE.md)
records 7.35 seconds of focused Rust testing. **The dedicated Stage-3 suite now
passes in 288.34 seconds**, including its exact fixed point and protection controls.
[Final acceptance](../../STATIC_STORAGE_ACCEPTANCE.md) closes the last known test
blocker. The earlier full-suite result and focused reruns remain separate evidence.
[Scope and evidence](../../STATIC_STORAGE_RUNTIME.md) keep those results distinct
from the previously passed 301 positive/301 hostile Kleis witnesses.
[Third-party libraries](../../THIRD_PARTY_LIBRARIES.md) retain upstream versions
and Anka port identities and must build through AnkaCC.

**TC139 accepted scope, 2026-12-15:** both C compilers now lower
array typedefs, nested/parenthesized array declarators, inferred outer bounds and
pointer-to-array forms. ATY1 version 3 compares public record/array graphs across
modules. Protected path resolution and independent directory streams reuse
DR132/GF130/FS129 through the new real `dirent.h`/`anka/path.h` library.
[Scope, resource preflight and laptop command](../../NANO_ADAPTERS_RUNTIME.md).
**TC139 laptop acceptance is recorded:** both dedicated guest suites and
the exact fixed point passed. The earlier full library had 2,438 passes
and one failed test; the corrected P107 now passes separately in 510.11 s.
[Acceptance by run](../../NANO_ADAPTERS_ACCEPTANCE.md) records 262 native
checks, 14 watchdog checks and the successful continuation.
The [refreshed nano audit](../../NANO_ADAPTER_TARGET_AUDIT.md)
accepts 35/45 paired probes and advances all 16 units to missing `regex.h`.
Truncation, atomic append and replacement rename remain separate backend gaps;
stdio/metadata/seek bridges and complete nano acceptance remain open.

**TC138 accepted on the laptop, 2026-12-14:** both guest control-flow paths and the exact compiler fixed point passed. The earlier library sweep recorded 2,428 passes, one P107 failure and 36 ignored; the corrected P107 now passes separately in 456.64 seconds. [Acceptance record](../../CONTROL_FLOW_ACCEPTANCE.md) keeps these runs distinct. TC138 is merged into `main` at `12e6ddbdc8d98075a48fdc021a433c8fc892850c`; the subsequent TC139 native audit is linked above.

**Future work after nano:** [native compiler optimization](../../NATIVE_COMPILER_OPTIMIZATION.md) will use a pre-AOM instruction representation, guarded peepholes and register allocation, with exact fixed-point acceptance for each optimization mode. This is a documented plan, not an implemented optimizer.

**TC137 acceptance, 2026-12-13:** [implementation and evidence](../../TYPES_INTEGERS_RUNTIME.md) cover integer types/ranks, declaration and qualifier support, correct integer tokens, checked arithmetic, and configurable source admission across both compiler paths. Dedicated Stage-3 and ABI-2 guest acceptance passed, including source beyond the old 64-KiB and one-MiB limits. The full library sweep recorded 2,409 passes, six failures and 34 ignored tests; all six failures now pass focused reruns, with final P107 passing in 329.04 seconds. These are separate runs. Remaining declaration forms and nano build gaps stay explicit; TC137 is merged into `main`, verified at `e7de939ef085e3f3a5a2b82ffddf8baebc55ba7f`.

**PP136 preprocessing, 2026-12-13:** [implementation and acceptance evidence](../../PREPROCESSING_RUNTIME.md) cover conditionals, macros, continuations and authorized headers. The 235 positive/235 hostile Kleis witnesses and original 142 native checks passed; the added fixture check also passes. The reported library regression is closed: 2407 tests passed in the full run, and corrected P107 passed separately. The original native nano baseline without a target profile stops at the missing authorized Anka `config.h`; the target audit below advances it to missing `dirent.h`. The two dedicated PP136 guest witnesses have separate acceptance records.

**Nano target audit, 2026-12-13:** [explicit target configuration](../../NANO_TARGET_CONFIGURATION.md),
[45 paired compiler probes](../../NANO_TARGET_AUDIT_RESULTS.md), and the
[concrete gap list](../../NANO_GAPS.md) are recorded. The partial diagnostic
configuration advances all 16 unchanged editor units to missing `dirent.h`.
TC137 types/declarations and compiler-source admission now pass their dedicated
guest gates; remaining declaration forms are recorded in the runtime evidence.
Production configuration and full nano compilation remain blocked.

**Next milestone: [upstream nano 9.3](../../NANO_MILESTONE_ROADMAP.md).** The pinned source baseline, partial target configuration, PP136 preprocessing
and TC137 types/integers are recorded and merged. TC140 static storage has passed
both dedicated guest paths; its [native audit](../../STATIC_STORAGE_NANO_AUDIT.md)
accepts 39/45 paired compiler probes. All 16 editor units stop at missing `regex.h`.
Complete real target headers, remaining declaration and pointer-operation gaps,
callbacks/variadics and runtime/browser-terminal integration. Reuse
accepted structures and file saving; completion requires guest-built interactive
open/edit/save/close/reopen. LLVM follows working nano.

> **TC135 acceptance, 2026-12-12:** the structures baseline is merged. The integration/current-request follow-up passed 157 native checks, 14 watchdog checks, 73 positive and 73 hostile integration witnesses, the full release library (2,400 passed, zero failed, 29 ignored), and all ten explicitly selected guest tests. The developer confirmed this follow-up merged into `main`. [Correction and verification](../../STRUCTURES_INTEGRATION_IMPLEMENTATION.md).

**Accepted structures foundation: [TC135 protected structures](../../STRUCTURES_RUNTIME.md).**
Extends existing C3.3–C3.5 with local/nested objects, initialization, typed copying,
member bounds and Stage-3 parity. The developer confirmed 167 positive and 167
hostile formal witnesses plus 52 gate tests; the later integration gate added
73/73 witnesses and one runner test. Both Stage-3 and ABI-2 focused guest
acceptance passed. TC135 is merged; the integration/current-request correction passed full laptop acceptance and is merged into `main`.

TC134 acceptance update (2026-12-12): protected C literals and the 28-function
`string.c` library are supplied with native diagnostics and laptop guest tests.
[Scope, limits and acceptance commands](../../STRINGS_RUNTIME.md). The laptop now
passes both complete string guest suites, 23 small TC134 Rust checks and 297
bootstrap regressions. The seventh run accepts the configurable compiler-registry
repair and completes P107, C5, division/remainder and storage-profile regressions.
The eighth run passes the full release library suite: **2,364 passed, zero failed,
27 ignored, 586.26s**. TC134 formalization and implementation are accepted and merged into `main`
through [PR #80](https://github.com/engingithub/anka/pull/80) on 2026-12-12.
The diagnostic runner has phase/PC debug output, configurable deadlines and
saved logs; see [execution diagnostics](../../STRINGS_RUNTIME.md#interrupted-stage-3-rerun-execution-diagnostics).

Documentation status review: [current versus historical gaps](../../STATUS_AUDIT_2026-12-13.md).

**A computer architecture built around explicit authority, an inspectable
toolchain, and executable security contracts.**

Anka64 is a custom 64-bit architecture with a Rust reference implementation,
an authority-enforcing memory fabric, an operating-system runtime, a network
stack, and a self-hosting C-subset toolchain. It is a serious systems engineering
project aimed at a deployable secure computing platform, with server and
data-center workloads as a long-term objective.

## Directory trees: laptop runtime acceptance passed

DR132 formal acceptance passed (197 positive / 197 hostile). The
[DR132-R1 runtime](../../DIRECTORIES_RUNTIME.md) now implements bounded directory
trees, atomic subtree moves with cycle prevention, revision-based contention,
protected guest lookup/create/list/remove, and durable recovery over FS129 files.
The real guest witness and unchanged cat/wc on a resolved nested file passed.
[Acceptance](../../ACCEPTANCE.md#directories-runtime-accepted): 47 Python/compiler checks,
25 DR132 Rust tests, 38 existing file regressions, release build and three subprocess
methods passed. This focused gate does not establish a new full-library pass or a
DR132 merge. To repeat it, run
`bash scripts/check-anka110-directories-runtime.sh --rust`.

## C compiler toward nano 9.3

**Development order:** improve native C and its libraries together with the ISA
and memory fabric, get nano 9.3 working through an interactive edit/save workflow,
then begin LLVM work. The [LLVM future-work note](../../LLVM_FUTURE_WORK.md)
records the deferred integration questions and nano acceptance milestone.

The [short list of missing C features](../../NANO_COMPILER_TARGET.md#short-list-of-c-gaps)
is documented. [TC133 division/remainder](../../DIVISION_REMAINDER.md) is the first
implemented slice: Stage-3 and ABI-2 emit checked CPU `DIV`/`REM` instructions.
The laptop passed native/formal checks, ISA/CPU tests, Stage-3 guest execution and
TC133 ABI-2 test, complete C5 language/file regressions and TC126 storage-profile
acceptance. [Focused runtime acceptance is complete](../../DIVISION_REMAINDER_RUNTIME.md#final-focused-laptop-acceptance);
the subsequent full release suite passed **2,339 tests, zero failed, 25 ignored
(513.04s)**, and the developer confirmed merge to main.

[TC134 strings](../../STRINGS.md) keeps the formalization, compiler/library work and
acceptance in **one PR**. The [nano dependency inventory](../../NANO_STRING_INVENTORY.md)
and [literal/library semantic contracts](../../STRINGS_SEMANTICS.md) are delivered:
536 positive / 536 hostile Kleis checks passed, including the 113/113 foundation
checks already confirmed on the laptop. Run `bash scripts/check-anka110-strings.sh`.
The [compiler/library implementation](../../STRINGS_RUNTIME.md) and native checks
are supplied; laptop Rust/guest acceptance remains. Retain the
existing Phase 7 tests and [Apple/CPU review](../../STRINGS_CPU_REVIEW.md). CPU-facing work follows the
[Apple-first review rule](../../../DESIGN_NOTES.md#apple-first-operation-review). Later
priorities come from actual nano source. The HTTP terminal remains the UI direction.

## Installation and boot

`anka setup` prepares a private machine identity. Operator-selected existing
Keycloak trust and local Anka permission allow `anka setup handoff` to perform one
personal sign-in and publish the exact enrollment through the provider.
`anka boot --directory PATH` then uses machine mTLS, a current image/runtime grant,
and a separately retained one-use attempt to start a fresh Kernel and execute the
selected guest through the typed-socket/NIC/TCP/file download path. Normal boot
opens no browser, administers no Keycloak realm, and invokes no compiler.

**Real hosted boot acceptance passed on the laptop, December 5, 2026:**

- Initial public boot executed the installed guest to **exit 42**.
- A fresh host process executed it to **exit 42** using a separate consumed attempt.
- After explicit revocation, boot was denied without additional consumption.

Here **42 is the expected process exit status of the acceptance probe**. The
hosted C-application launcher calls `main` with protected return authority, then
passes its result to `SYS_EXIT`. A raw standalone process entry has no caller;
it must exit explicitly, for example `syscall(0, 42, 0, 0)`. These are different
entry contracts; a bare `return 42` is not sufficient for the raw-entry runner.


The observation-expiry repair passed all laptop Python suites, **2,202 release
library tests (zero failures, 22 ignored)**, the candidate build and seven CLI
checks. The existing hosted-boot Kleis gate passed 35 positive witnesses and 35
hostile disproofs in delivery. Counts from overlapping gates are not additive.
See [accepted evidence](../../ACCEPTANCE.md#hb117-live-accepted).

Reviewed runtime migration preserved the enrolled identity, original draft,
installed images and previous attempt history. **Boot permission is now deliberately
revoked** by the acceptance test. Preserve all three runtime executables and
`target/hosted-runtime-04/acceptance`, together with instance-02 and earlier failed-run
state. Do not repeat acceptance or rebuild a selected executable in place.
[Post-acceptance operation](../../../SETUP.md#hosted-boot-accepted) explains this checkpoint.

SU116/HB117, the operator connection and RM118 were merged previously. The
observation-expiry fix and its evidence update are also merged by developer
confirmation (December 6). Keycloak upgrade and backup integrity passed;
the full restore drill remains untested.

A binary distribution and managed provider service remain packaging work. Normal
boot loads durable precompiled images: compilation belongs to image preparation
or an explicit runtime upgrade. The accepted guest is bounded; this result does
not establish an interactive desktop/shell, a booted network-service stack,
production deployment or native/FPGA boot.

## Why Anka64 matters

The project's hypothesis is that inherited complexity can be removed rather
than carried indefinitely into the next system. A coherent architecture may
offer a smaller base to understand and verify, with less unnecessary overhead.
Those security and efficiency goals must be earned through implementation,
formal reasoning, and measurement.

Anka64 makes that hypothesis concrete at three connected boundaries:

- **Memory and execution:** knowing an address does not grant access. Object
  identity, authority, and physical placement are separate. Protected pointers
  carry metadata and lifetime information; copying integer bits cannot create
  pointer authority.
- **Processes and devices:** CPU, driver, and DMA operations are subject to
  explicit authority. Delegation can narrow permissions, and revocation must
  prevent stale authority from authorizing later transactions.
- **The software supply chain:** source bundles, guest compilation, linking,
  artifact publication, and execution have distinct contracts. Producing bytes
  does not grant permission to execute them. The rebuild path records the exact
  sources, tools, dependencies, and artifact identity it used.

The value sought is a system whose security boundaries can be stated and
examined across the whole stack. Novelty for its own sake is not the goal.

## A working implementation with demanding clients

The compiler, operating-system services, network stack, and hostile programs
exercise the architecture as real clients. Each new layer has exposed defects
and forced the abstractions beneath it to become more precise.

| Area | Implemented evidence |
|---|---|
| Machine and fabric | Custom ISA, protected object transactions, generation-qualified authority, placement management, modeled multicore and DMA agents |
| Operating environment | Process creation and supervision, IPC, protected calls/returns and event contexts, capability-mediated device operations |
| Networking | Ethernet, ARP, IPv4/ICMP, UDP, TCP, sockets, and an HTTP service that has demonstrated the original CPU-to-HTTP `/alive` path |
| Toolchain | Guest preprocessing, AOM object emission, guest static linking, and a concrete `CC2_0 → CC2_1 → CC2_2` byte-identical fixed point |
| Protected applications | Typed byte/word access, checked pointer arithmetic, local-frame lifetimes, protected calls and spills, typed console input/output |
| Protected allocation | Shared allocation/free service, supported C `malloc/free`, initialized heap/local storage, cleanup and independent-client reuse with stale-alias rejection |
| Compiler resources | Charged source/tool custody, protected ABI-2 producer, bounded output retry, retained artifacts and atomic publication; described workspace tables exercised by real guest CC2 |
| Module composition | Separately compiled protected C modules, merged frame metadata, ordered dependency receipts, publication and ordinary process execution |
| Durable compiler artifacts | Receipt-bound export and CC2 guest upload through the virtual NIC to a host-file store, including lost-reply recovery, charged retrieval and fresh live/restart launch |
| Formal development | Kleis/Z3 contracts, positive witnesses, and deliberately false claims that must be explicitly disproved |

The original MC68000 implementation remains in the repository as the project's
experimental foundation. Active architecture and toolchain development targets
Anka64.

<a id="current-checkpoint--hosted-boot-implementation-delivered"></a>
## Current checkpoint — real hosted boot accepted

The merged SU115–HB117 implementation connects authenticated provider checkpoints,
exact enrollment publication, full-width boot interfaces, immutable selected image
loading and durable one-use machine boot authority to the ordinary public command.
[Central acceptance evidence](../../ACCEPTANCE.md#hb117-live-accepted) records the
passing laptop gates and actual public boot/restart/revocation result, while
retaining the earlier failed attempts.
External identity remains 256 bits end-to-end; the generic authority core also has
an arbitrary-width representation and a 1024-bit test. No legacy u64 adapter is
used to narrow the hosted identity.

Earlier accepted work includes the protected compiler/runtime, guest artifact
upload/download, stored restart, Keycloak identity verification, local grants,
and the real LK110 guest/file bridge. The new public boot acceptance now
adds its own execution evidence to these foundations. Broad Phase 10.9 authority/supply-chain
closure and 10.10 deployment/retention work are not declared complete by this delivery.

CF119 compiler foundations are accepted and merged by developer confirmation
(2026-12-06): 107 positive laws/examples, 107 explicit hostile disproofs and 11
Python checks. Those abstract layout/copy/ABI models still require runtime refinement.
[TC120 / TC-1 C comments](../../../DESIGN_NOTES.md#compiler-comments) passed laptop acceptance:
48 positive laws and 48 hostile disproofs, 15 native checks, 13 gate checks,
22 focused Rust checks and the full release suite (2,206 passed, zero failed,
22 ignored). TC-1 is closed within its documented profile and merged.
[BT121 compiler-build table capacity](../../../DESIGN_NOTES.md#compiler-bootstrap-capacity):
a mandatory bounded descriptor replaces the active 64-function layout, with no
legacy fallback. Its default reservation is 128 functions and 1,024 deferred
calls. Laptop acceptance passed: 40 Python/native checks, 35 positive and 35
explicit hostile Kleis results, 33 focused Rust tests and the full release suite
(2,213 passed, zero failed, 22 ignored). The real fixed point, protected workspace
growth and concurrent service passed. TC120 and BT121 are now merged to main by
developer confirmation (2026-12-06).
The latest accepted compiler milestone is [TC122 / TC-2 short-circuit logic](../../../DESIGN_NOTES.md#compiler-short-circuit):
`&&` and `||` in both compiler paths, with left-to-right evaluation, skipped right
operands and normalized scalar/pointer truth. The delivery gate passed 53
Python/native checks and 53 positive / 53 explicit hostile Kleis results.
The second laptop run passed 14 focused Rust tests and compiled the logical
probe twice under the default registry limit. It then exposed a test-fixture
entry mismatch: the raw runner had no caller for `main` to return to. The new
standalone probes now use explicit exit syscalls on every path. The final laptop
run passed all 17 focused Rust tests, real fixed-point/guest/workspace/service
checks and the full release library suite: **2,218 passed, zero failed, 22 ignored**
in 310.82s. TC-2 is accepted; merge to main is confirmed by the developer. The installed hosted
runtime and boot permission are unchanged.
[TC123 / TC-3 entry selection](../../../DESIGN_NOTES.md#compiler-main-entry):
helpers may precede `main`, and its module may occur later in link order. The
checked entry survives publication, stored-image retrieval and startup. Formal
and native checks, both real compiler paths, fixed point, service, storage and
restart gates passed on the laptop. The full release suite passed **2,226 tests,
zero failed, 22 ignored** (311.79s). TC-3 is accepted and merged by developer confirmation.
The latest merged language slice is [TC124 / TC-4 array subscripting](../../../DESIGN_NOTES.md#compiler-subscript):
both compiler paths implement typed reads, writes and address-taking, preserving
protected pointer checks. The second laptop run passed 77 Python/native checks,
40 positive / 40 explicit hostile Kleis results, and the complete repaired p107
Stage-3 test. Actual ABI-2 service compilation then stopped with
`ExecutionFailure`. The third laptop run identified a pre-entry trace-capacity
failure: 6,688 completed records, capacity 8,192, configured bound 4,096, PC zero.
The [trace repair](../../../DESIGN_NOTES.md#compiler-subscript-trace-repair) retires only
completed provenance-read records and makes trace capacity explicitly configurable
and prepaid (default remains 4,096). Repair gates pass 79 Python/native checks and
40 + 35 positive/hostile Kleis pairs. The fourth laptop run passed the repair at
4,096 records: 10 trace tests, eight admission tests, 11 publication tests and the
real ABI-2 service test (83.31s). All 11 execution cases passed twice and all nine
invalid-source cases were rejected. The fifth laptop run passed the remaining
entry/storage/restart checks and the full release suite: **2,236 passed, zero
failed, 22 ignored** (320.51s). TC124 is laptop accepted and merged to main by developer confirmation. [Acceptance record](../../ACCEPTANCE.md#compiler-subscript-accepted).
[TC125 unary minus](../../../DESIGN_NOTES.md#compiler-unary-minus) is accepted and merged:
p107, the repaired C5 witness and the full release suite passed (2,236 passed,
zero failed, 22 ignored).
[TC127 / TC-6 scalar comparisons](../../ACCEPTANCE.md#compiler-comparisons) are accepted and merged.
[OF128 ordinary byte files](../../ORDINARY_FILES.md) passed the laptop formal gate.
OF128-R1 now supplies a host-side Rust service and create/write/close/reopen/read
witness, including a second-process read. Laptop acceptance passed: 18 focused
tests, 16 D110 regressions, four subprocess checks and the full suite (2,268 passed,
zero failed, 24 ignored). The retained lifecycle demo passed as well. OF128 merge
to main is confirmed by the developer; the minimal guest binding is now accepted and merged as GF130-R1. The document also compares these boundaries
with Google Zanzibar.
[FS129](../../FILE_SNAPSHOTS.md) now formalizes multiple handles, snapshot readers,
protected in-flight I/O, serialized publication and safe version reclamation.
The formal gate passed on the laptop. [FS129-R1](../../FILE_SNAPSHOTS_RUNTIME.md) now
supplies the local multi-handle Rust service, configurable capacities, protected
host read tickets and durable reclamation. The laptop runtime gate and full release
library suite passed: **2,291 passed, zero failed, 24 ignored**. Existing OF128
stores are unchanged. [GF130 guest interface contracts](../../GUEST_FILE_INTERFACE.md)
now specify opaque handles, protected byte buffers, completion effects and cleanup.
The GF130 formal gate passed on the laptop: 35 runner tests and 152/152 positive/hostile checks.
[GF130-R1](../../GUEST_FILE_RUNTIME.md) supplies protected C bindings and the real guest lifecycle/readback witness.
The final laptop gate passed, including 13 GF130 Rust tests, three subprocess
checks and the full release suite (2,304 passed, zero failed, 24 ignored).
The developer confirmed merge to main. [FT131](../../FILE_TOOLS.md) passed its laptop formal gate (186 positive / 186 hostile).
[FT131-R1](../../FILE_TOOLS_RUNTIME.md) adds executable guest `cat` and byte/newline
`wc`, sharing a bounded reader and the existing GF130 runner. Focused laptop runtime
acceptance passed and FT131 is merged. DR132 directory runtime acceptance also passed.
The [remaining work](../../ORDINARY_FILES_ROADMAP.md) includes the nano compiler target
and shell navigation/redirection. Thread runtime, databases and remote-file
semantics remain later work.
The preceding [TC126 configurable storage profiles](../../COMPILER_STORAGE_PROFILES.md) are accepted and merged.
`anka rebuild --storage-profile FILE` pins finite storage ceilings for a new
service. Laptop acceptance passed: 39/39 formal, 27 runner checks, the production
build, focused Rust checks, both real-service witnesses and the full release suite
(**2,250 passed, zero failed, 23 ignored**). TC126 merge to main is confirmed by the developer. TC127 implements TC-6 scalar `>`/`>=`; laptop Rust acceptance passed; merge to main is confirmed by the developer. The
[compiler roadmap](../../../DESIGN_NOTES.md#compiler-evolution-plan) now includes the
[C compatibility gaps and protected-library plan](../../C_COMPILER_CONVERGENCE.md).
Protection takes precedence over ISO compatibility; demonstrated conflicts get
explicit departures and protected alternatives informed by Rust library patterns. A separate
[resource-profile follow-up](../../../DESIGN_NOTES.md#compiler-resource-profiles) covers
configurable compiler execution quotas; the parser's 128-local regression budget
is not an OS-wide local-variable limit. Binary distribution and
provider service management should make the hosted user workflow simpler. File
CRUD, threads/SMP, remote TLS storage and native FPGA boot retain separate
contracts and validation work. See [the boot-to-compiler plan](../../../DESIGN_NOTES.md#boot-then-compiler-plan).

## Build and explore

These commands are for a development checkout. Preserve the existing instance-02
`target/release/anka` and both successor binaries; each digest is retained in
enrollment/migration history. The currently installed executable is
`target/hosted-observation-build/release/anka`. Use a separate checkout or fresh
Cargo target for further development; do not rebuild any of these in place. See
[SETUP.md](../../../SETUP.md#hosted-boot-accepted).

Use a Rust toolchain supporting edition 2024 and Cargo. From the repository root:

```sh
cargo build --release
./target/release/anka dev
```

Inside the development shell:

```text
help
compile bin/hello.c
run /bin/hello
```

The development shell lazily constructs CC_B on the first explicit `compile`.
This is compiler bootstrapping, a toolchain build operation. Ordinary system boot
uses installed executable images; it does not construct or invoke the compiler.
The CC2 rebuild and
protected-module path has separate acceptance tests; a shell hello program is
not its completion gate. See [the userspace guide](userspace.md).

The ordinary protected path is available separately:

```sh
cargo run --release -- rebuild --include shared.h --run main.c helper.c
```

For the accepted finite-input HTTP application witness:

```sh
bash scripts/check-anka108-http-application.sh --real
```

That script runs focused formal/runtime checks and the explicit real guest HTTP
witness. Long real witnesses are deliberately ignored by the ordinary test
runner and must be selected explicitly. To reproduce the historical Phase 10.8
closure gate (distinct from the RR110 acceptance gate):

```sh
bash scripts/check-anka108-closure.sh --final
```

The final command checks the formal prerequisites, runs the ordinary release
suite serially, and discovers and executes the ignored guest witnesses. Each
successful ignored witness has a log under `target/anka108-closure/`; rerunning
the command can reuse it for the same compiled test binary and inputs. The
older `--real` mode is a focused integration check.

Formal gates require Python 3, Kleis with Z3 support, and the matching standard
library. Override `KLEIS_BIN` and `KLEIS_ROOT` for the scripts, or run one gate:

```sh
python3 scripts/check-anka108-gates.py \
  --kleis "$HOME/.cargo/bin/kleis" \
  --kleis-root /path/to/kleis \
  --only-http-application
```

The root must contain `stdlib/prelude.kleis`. Hostile gates succeed on explicit
disproofs; errors, unknown results, and timeouts do not count as proofs.

## Read the architecture and work on it

| Location | Purpose |
|---|---|
| [ARCHITECTURE.md](../../../ARCHITECTURE.md) | Architectural rules, trust boundaries, implementation facts, and roadmap |
| [DESIGN_NOTES.md](../../../DESIGN_NOTES.md) | Dated decisions, alternatives and deferred work; historical “next” entries retain their original context |
| [SETUP.md](../../../SETUP.md) | User setup, issuer workflow, real acceptance and boot limitations |
| [KEYCLOAK_DEPLOYMENT.md](../../../KEYCLOAK_DEPLOYMENT.md) | Operator client/profile provisioning and the [local Podman runbook](../../../KEYCLOAK_DEPLOYMENT.md#local-podman) |
| [INSTALLATION_ENROLLMENT.md](../../../INSTALLATION_ENROLLMENT.md) | IE110 installation, rotation and recovery contract and inspection CLI |
| [ENROLLMENT_PROVIDER.md](../../../ENROLLMENT_PROVIDER.md) | EP110 contract, supervised integration and developer identity-input workflow |
| [docs/ACCEPTANCE.md](../../ACCEPTANCE.md) | Current evidence and historical BR110/LK110 acceptance records |
| [PERFORMANCE.md](../../../PERFORMANCE.md) | Xcode profiling procedure, measured SC110 results and measurement limits |
| [docs/RTL_FUTURE_WORK.md](../../RTL_FUTURE_WORK.md) | Deferred native RTL plan: fabric protocol, SystemVerilog/Verilator, reference comparison and synthesis |
| [src/anka64/](../../../src/anka64) | Rust machine, fabric, operating environment, toolchain adapters, and tests |
| [userspace/](../../../userspace) | Guest compilers, services, headers, and application sources |
| [theories/](../../../theories) | Executable Kleis contracts and hostile witnesses |
| [scripts/](../../../scripts) | Formal gate runners and development build helpers |

Development is **formal-first**: specify the architectural contract and hostile
witnesses, pass the relevant Kleis gates, implement a bounded piece, then demand
concrete execution evidence. A fixed point proves reproducible bootstrap
closure; it does not by itself prove every compiler transformation correct.

The current reference runtime depends on a trusted host. FPGA realization
and an Apple Silicon/Metal execution prototype are planned directions, not
implemented backends. They require refinement against the reference machine,
including authority, synchronization, memory ordering and observable timing.

Directory READMEs retain their local interfaces and commands. Current acceptance
results and their provenance are centralized in [docs/ACCEPTANCE.md](../../ACCEPTANCE.md).
Dated assessments and earlier checkpoint records retain their historical scope.


### DR132 directory-tree contracts

FT131 guest cat/wc passed its focused laptop runtime gate and is merged to main.
[DR132](../../DIRECTORIES.md) formalizes the implemented directory baseline: real directory identities,
capability-relative lookup/create, metadata, bounded enumeration, subtree rename,
unlink/rmdir, contention, uncertain publication and restart. The separate
[DR132-R1 runtime](../../DIRECTORIES_RUNTIME.md) passed laptop acceptance; existing
stores are not automatically migrated. Repeat the formal gate with `bash scripts/check-anka110-directories.sh`.
[Nano 9.3](../../NANO_COMPILER_TARGET.md) is the concrete compiler target after
the accepted directory baseline; unsupported ordinary C is not automatically a gate conflict.
