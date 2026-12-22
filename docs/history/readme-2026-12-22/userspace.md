> **Historical snapshot (2026-12-22).** Former `userspace/README.md`. This preserves the pre-refresh explanation and checkpoint history; status claims and commands may be superseded. Relative Markdown links have been rebased. See the [live README](../../../userspace/README.md) and [acceptance records](../../ACCEPTANCE.md) for current guidance.

# Anka64 userspace source tree

**SA148 first implementation slice:** See [ordinary signal adapter and compiler transport](../../SIGNAL_ADAPTER_RUNTIME.md). The selected target header and ordinary C library passed [local guest acceptance](../../SIGNAL_ADAPTER_ACCEPTANCE.md); trusted terminal/I/O integration remains pending, after [SM149](../../SESSION_AUTHORITY.md).

**TC146 checked integer implementation checkpoint, 2026-12-22:** [implementation and evidence](../../CHECKED_INTEGER_RUNTIME.md) cover C23 checked add/subtract/multiply through both AnkaCC paths. The developer confirmed all 342 positive and 342 hostile Kleis witnesses. Native compiler diagnostics and a fresh pinned audit pass their scoped checks; the audit advances regex to `stdcountof.h` (`lib/regex_internal.h:31`). Exact guest fixed point, protected runs and full Rust regression remain pending on the laptop. This is not functional acceptance of TC146 or the upstream libraries.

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

**TC142 implementation, 2026-12-17:** TC142 adds protected unions and the character/locale library, including the pinned Unicode table port. Both native compiler profiles and the subsequent Rust/guest acceptance passed (see UNIONS_LOCALE_ACCEPTANCE.md).
[Scope, evidence and commands](../../UNIONS_LOCALE_RUNTIME.md).

TH141's initial headers, protected errno and source maps passed the
[laptop guest/full-suite acceptance](../../TARGET_HEADERS_ACCEPTANCE.md).
The [new continuation](../../DEPENDENCY_HEADERS.md) adds `include/limits.h`
and extends `bin/target_headers_probe.c`. Native/formal checks pass; this
expanded probe now [passes both guest paths](../../DEPENDENCY_HEADERS_LAPTOP_ACCEPTANCE.md)
with the exact fixed point in 498.57 seconds. `MB_LEN_MAX` remains unresolved.

**TC140 accepted, 2026-12-16:** [globals and static storage](../../STATIC_STORAGE_RUNTIME.md)
now have compiler/linker/loader support and passing native diagnostics. Per-instance
objects persist across calls and retire with the instance. The exact fixed point
and ABI-2 service suite pass. All six ordinary-suite failures now pass the
[eight focused checks](../../STATIC_STORAGE_REGRESSION_ACCEPTANCE.md);
the dedicated Stage-3 suite also passes in 288.34 seconds.
[Final acceptance](../../STATIC_STORAGE_ACCEPTANCE.md) records both guest paths. Broad modernization still waits for
the shared capability/ABI checkpoint; bootstrap sources keep their required form.
[Third-party libraries](../../THIRD_PARTY_LIBRARIES.md) retain exact upstream
versions and separate Anka port revisions.

**TC139 accepted scope, 2026-12-15:** `lib/dirent.c`, `include/dirent.h` and `include/anka/path.h` add protected path/directory-stream adapters. Supply authorized headers and a delegated directory binding. The compiler supports nested array declarators and ATY1 v3 public record graphs.

[Scope and tests](../../NANO_ADAPTERS_RUNTIME.md): both dedicated guest suites passed on the laptop.
The corrected P107 also passed in 510.11 s; [acceptance by run](../../NANO_ADAPTERS_ACCEPTANCE.md) preserves the separate results.

**TC138 accepted on the laptop:** `bin/control_flow_probe.c` and the dedicated cases pass both guest compiler paths, with an exact compiler fixed point. The earlier library sweep's sole reported failure passed a focused P107 rerun. [Acceptance by run](../../CONTROL_FLOW_ACCEPTANCE.md).

**Current compiler checkpoint, 2026-12-13:** TC137 types, declarations, checked
integer semantics and configurable compiler-source policy are merged. PP136
preprocessing is also accepted and merged. Reuse these capabilities and the
existing strings/structures/file tools; see [current scope](../../TYPES_INTEGERS_RUNTIME.md)
and [nano gaps](../../NANO_GAPS.md). Broad userspace modernization still waits
for the agreed capability checkpoint, including global/static storage.

> **TC135 acceptance, 2026-12-12:** the structures baseline is merged. The integration/current-request follow-up passed 157 native checks, 14 watchdog checks, 73 positive and 73 hostile integration witnesses, the full release library (2,400 passed, zero failed, 29 ignored), and all ten explicitly selected guest tests. The developer confirmed this follow-up merged into `main`. [Correction and verification](../../STRUCTURES_INTEGRATION_IMPLEMENTATION.md).

TC135 adds `userspace/bin/structure_probe.c` as the complete local/nested structure,
initialization and typed-copy guest probe. Native compilation/linking pass in both
profiles, and the probe passed both protected guest paths on the laptop.
TC135 is merged; the integration/current-request correction passed full laptop acceptance and is merged into `main`. See
[structures runtime](../../STRUCTURES_RUNTIME.md).

TC134 implementation update (2026-12-11): protected C literals and the 28-function
`string.c` library are supplied with native diagnostics and laptop guest tests.
[Scope, limits and acceptance commands](../../STRINGS_RUNTIME.md). Rust/guest acceptance passed; both string guest suites also passed the TC135
integration regression run on 2026-12-12.

## Current integration status (2026-12-06)

CF119 is accepted and merged. TC120 block/line comments passed laptop acceptance,
including the real fixed point and full release suite (2,206 passed, zero failed,
22 ignored) and is merged. Accepted and merged
compiler construction uses
[BT121 compiler-build table capacity](../../../DESIGN_NOTES.md#compiler-bootstrap-capacity),
with no active legacy layout fallback. Laptop formal/native, fixed-point and
protected-service acceptance passed, with 33 focused Rust tests and a full suite
of 2,213 passed, zero failed and 22 ignored. The developer confirmed TC120 and
BT121 merged. [TC122 short-circuit logic](../../../DESIGN_NOTES.md#compiler-short-circuit):
both compiler paths implement `&&`/`||`; 53 Python/native checks and 53 positive /
53 explicit hostile Kleis results passed. The final laptop run also passed 17
focused Rust tests, real guest/fixed-point/workspace/service checks and the full
release suite (2,218 passed, zero failed, 22 ignored; 310.82s). TC-2 is accepted;
merge to main is confirmed by the developer. The repairs reduce recursive frame usage, add explicit
bounded registry configuration and correct standalone probe exits. No installed
hosted runtime is replaced.
TC123 implements source/module-order-independent application entry in the common
linker and runners used by both compiler paths. It has passed formal/native
checks and all focused Rust gates, including both compiler paths, service,
storage and restart. The full release suite passed 2,226 tests, zero failed,
22 ignored (311.79s). TC-3 is accepted and merged by developer confirmation.
Source definitions and linked code stay
in their original order; the selected `main` offset is retained and checked.
TC124 now implements array subscripting in both compiler paths: scalar and
pointer-valued reads/writes, `&a[i]`, chained subscripts, parenthesized bases and
exactly-once operand evaluation. Native/formal diagnostics, both real compiler
paths, affected integration checks and the full release suite now pass. The second laptop run passed the complete
repaired p107 Stage-3 test, then failed during actual ABI-2 service compilation
with `ExecutionFailure`. The third run identified setup trace accumulation before
case 0 executed. Completed provenance reads now retire their own records; compiler
trace capacity is explicitly configurable and charged before admission, with the
4,096 default retained. The fourth laptop run passed the trace/admission/publication
regressions and real ABI-2 service test: 11 execution cases each ran twice and nine
invalid sources were rejected. The fifth run passed the remaining integration
checks and full suite: 2,236 passed, zero failed, 22 ignored (320.51s). TC124 is
laptop accepted and merged to main by developer confirmation. Existing declaration restrictions remain:
no variable-length or multidimensional arrays, and protected local arrays with
multiple pointer elements are still rejected. See
[scope and validation](../../../DESIGN_NOTES.md#compiler-subscript).

[TC125 unary minus](../../../DESIGN_NOTES.md#compiler-unary-minus) is accepted and merged.
Both real compiler paths and the full release library suite passed (2,236/0/22).
[TC126 storage profiles](../../COMPILER_STORAGE_PROFILES.md) now let the operator
choose immutable owner, retained, transient and global byte ceilings for a fresh
rebuild service. TC126 laptop acceptance passed, including both real-service
witnesses and the full release suite (2,250/0/23). Merge to main is confirmed by the developer. Storage configuration preserves protection and explicit retention lifetimes.
The [C compatibility and protected-library roadmap](../../C_COMPILER_CONVERGENCE.md)
tracks eventual coverage while preserving protected-data restrictions. Rust library
patterns inform alternatives where standard behavior conflicts with those rules.

Compiler construction is a build operation; running the compiler as a guest after
system boot is an ordinary application launch.

HB117 selects precompiled guest images and starts a fresh Kernel. The initial acceptance guest exits 42; it is not an interactive installed service. Normal boot never invokes CC2. Broader compiler/library enrichment follows successful real hosted boot acceptance.

**Real HB117 hosted boot acceptance passed on the laptop (2026-12-05):**
initial guest exit 42, fresh-process guest exit 42 with a separate consumed attempt,
and denied boot after revocation. The selected runtime is the observation-repair
candidate; explicit migration committed at version 4 while preserving enrollment
and prior attempt history. Its full Rust gate passed 2,202 tests (22 ignored),
the build and seven CLI checks; all Python suites passed. The issuer, Keycloak
administration and compilation are not ordinary boot actions.

Boot permission is deliberately revoked after acceptance. Preserve the three
runtime executables, instance-02 state, earlier failed reports, and
`target/hosted-runtime-04/acceptance`. SU116/HB117, the operator connection and RM118
were previously merged; the observation repair and evidence update are also
merged by developer confirmation (2026-12-06).
See [accepted evidence](../../ACCEPTANCE.md#hb117-live-accepted) and
[post-acceptance operation](../../../SETUP.md#hosted-boot-accepted).
Binary distribution/service packaging, stronger provider rollback protection,
native/FPGA boot and the full backup restore drill remain separate work.
Earlier slice-specific acceptance and limitations below are historical.

This directory is a host-side source mirror, not a filesystem mounted into the
guest. Host paths, logical source names and runtime `(ObjectId, Generation)`
identities are distinct. A pathname never grants authority.

| Directory | Purpose |
|---|---|
| `system/compiler/` | Guest preprocessing, CC2 compilation and static linking |
| `system/services/` | Operating services, including the implemented network stack |
| `bin/` | User programs and explicit compiler/runtime acceptance probes |
| `include/` | Header source supplied as explicit source-bundle members |
| `lib/` | Reserved guest-library location; no complete libc is installed |
| `etc/` | Reserved configuration payload location |

## Protected rebuild path

From the repository root:

```sh
cargo run --release -- rebuild --run userspace/bin/protected_pointer_probe.c
```

The command builds accepted tool lineage once, runs guest preprocessing and the
protected ABI-2 compiler, retries admitted resource growth, publishes exact AOM,
guest-links and optionally executes a current linked receipt. Compilation,
publication and execution are distinct authority decisions. This is the current
protected path; it is not full ISO C or a Unix ABI.

`--include FILE` adds an explicit bundle member. The CLI uses **exact basenames**
for lookup, including the operands of `#include`; it does not search host include
directories. `--input FILE --run` provides an explicitly authorized bounded input
image to the spawned child. No input or NIC authority is inherited by name.

Phase 10.8 is closed: the protected packet/TCP/socket/HTTP path serves `/alive`
through the virtual NIC, with the original CC_B stack retained as a regression
oracle. Its final closure and the required post-malloc review are recorded in
[DN-71](../../../DESIGN_NOTES.md#dn71-status).

The accepted `bin/storage_upload.c` probe is compiled through CC2 and uploads real
linked compiler output to a durable host file through typed sockets, NIC DMA and
guarded localhost TCP. Its test harness supplies exact requests and trusted test
evidence; placement in `/bin` conveys no storage grant. The guest Select and upload
probes have separate acceptance scripts. Run the current upload witness with
`bash scripts/check-anka110-guest-artifact.sh --real` from the repository root.

Artifact upload, charged retrieval and fresh live launch are accepted. RR110 also
passed independent bounded guest/service restart: the precompiled download pump
and target are persisted before the compiler/lineage is destroyed. Fresh boot
admission reconstructs the guest; the retained target runs through the real
socket/NIC/file path without recompilation. Reproduce with
`bash scripts/check-anka110-stored-restart.sh --real`. The real witness passed in
92.13s; the subsequent full release suite passed 1,949 tests with 0 failures and
20 ignored. These are historical RR110 results; RR110 is accepted and merged to `main`.
There is no general guest filesystem/CRUD, whole-machine reboot integration,
S3/Ceph backend or production credential provider in this source tree. See [DN-72](../../../DESIGN_NOTES.md#dn72-status) for current
evidence and [the root README](root.md) for commands.

## Legacy development monitor

`anka dev` remains the Phase 9 development monitor. Its CC_B bootstrap compile
route and logical-install-path mapping are separate from `anka rebuild`:

```text
anka64> compile bin/hello.c
anka64> run /bin/hello
```

The original network services use explicit legacy mappings, device capabilities
and IPC. They are implemented software, but their original CC_B tests do not
certify their rebuild as protected CC2 applications. Keep the original stack as a protocol regression reference.

## Current hosted identity path and next priority

LK110's ten real Keycloak/holder/grant/CC2/socket/NIC/file cases remain accepted
and merged; [historical evidence](../../ACCEPTANCE.md#lk110-laptop-acceptance).
SU115–HB117 now connects live enrollment and the ordinary hosted boot command.
The implementation is merged after laptop regression acceptance; the real public
boot, fresh-process restart and revocation run is the immediate completion gate.
[Current evidence](../../ACCEPTANCE.md#hb117-live-accepted) records the distinction.

An exit status of 42 is the acceptance probe's result. The hosted callable-entry
launcher supplies a protected CALL to `main` and converts its return value to
`SYS_EXIT`. Direct process-entry probes instead use an explicit exit syscall;
ordinary helper functions still return to their callers.

The initial selected guest must exit 42 after a precompiled bootstrap downloads
it through the real typed-socket/NIC/TCP/file path into Kernel-accounted storage.
Normal boot runs no compiler and exposes no host credentials to the guest.
Use [the boot runbook](../../../SETUP.md#hosted-boot-runbook); this source tree supplies
neither enrollment authority nor a mounted guest filesystem.

The agreed sequence is [boot completion, then compiler enrichment](../../../DESIGN_NOTES.md#boot-then-compiler-plan).
After actual hosted execution passes, improve language coverage, diagnostics,
explicit headers/libraries and initial services. General file CRUD and threads/SMP
retain their separate OS contracts. Linux/macOS are hosted targets; native/FPGA
boot requires equivalent trusted suppliers and separate execution evidence.

## TC127 scalar comparisons

TC127 / TC-6 implements scalar `>` and `>=` in Stage-3 and ABI-2. The current
signed 64-bit `int` model and zero-extended `char` promotion produce an `int`
rvalue of 0 or 1. Both operands are evaluated once in written left-to-right order;
this is an Anka choice, not a general ISO C sequencing guarantee. Relational
precedence and left associativity match `<`/`<=`; `>>` and ABI-2 `->` retain their
existing tokenization. Pointer ordering, pointer/integer comparisons, void and
aggregate operands remain rejected, including in a skipped short-circuit branch.
No protected pointer metadata is converted or compared as an address.

Formal/native and laptop Rust acceptance passed; merge to main is confirmed by the developer. See
[the acceptance gate](../../ACCEPTANCE.md#compiler-comparisons).

## OF128 ordinary files: host backend before guest binding

[The durable-storage review and file contracts](../../ORDINARY_FILES.md) define the proposed
minimal protected file operations. Existing upload/download probes transfer
compiler artifacts; they are not a general file API. Ordinary contents are plain
bytes, while metadata and protected live handles remain separate. OF128 itself supplied no C header; GF130-R1 now adds the minimal protected
`anka/file.h` interface. OF128-R1 now implements a separate host-side Rust
backend and lifecycle witness; laptop Rust acceptance and the retained
fresh-process demonstration passed. OF128 merge to main is confirmed by the developer.
GF130-R1 enforces protected buffers in the local development runner; its synthetic
lab verifier still needs a production trust-anchor adapter.

[The ordinary-file roadmap](../../ORDINARY_FILES_ROADMAP.md) prioritizes concurrency
and lifetime contracts, the protected guest file interface and shared bounded
reader/writer helpers. Initial clients are `cat`, `wc`, literal-search `grep`,
`head` and `tail`. File following and thread sharing need separate explicit
semantics; no tool, guest C binding or thread support is implemented by this note.

[FS129](../../FILE_SNAPSHOTS.md) now specifies independent handles, snapshot
reads, in-flight buffer custody and deletion/refund ordering; laptop formal checks
passed. [FS129-R1](../../FILE_SNAPSHOTS_RUNTIME.md) now supplies a configurable
local multi-handle Rust service with laptop runtime acceptance passed (2,291
release library tests passed, zero failed, 24 ignored). It uses host Rust borrows.
[GF130](../../GUEST_FILE_INTERFACE.md) adds opaque-handle, protected-buffer,
completion and cleanup contracts, with laptop formal acceptance confirmed.
[GF130-R1](../../GUEST_FILE_RUNTIME.md) now adds minimal protected C bindings
and actual guest lifecycle/readback programs. Laptop runtime acceptance passed;
GF130-R1 is merged by developer confirmation.
FT131 supplied-capability `cat`/`wc` are accepted and merged; DR132 directory
runtime acceptance passed. Shell workflows remain open.
The ordinary call ABI is unchanged; dedicated protected file intrinsics carry
the extra pointer lanes without exposing scalar file descriptors.


## FT131-R1 current file tools

GF130-R1 is laptop accepted and merged; older pending labels above are historical.
FT131 formal acceptance also passed. `cat.c` and `wc.c` now share
`userspace/include/anka/file_tools.h`: bounded snapshot reading, exact byte output,
LF/byte counts, bounded decimal rendering and cleanup. The helper uses existing
file intrinsics and `write_bytes`; it adds no separate runtime library or ABI.
[Runtime gate and usage](../../FILE_TOOLS_RUNTIME.md); focused laptop guest execution acceptance passed; FT131 is merged by developer confirmation.

## DR132-R1 directories

`bin/directory_lifecycle.c` exercises real protected guest tree creation, two files,
atomic subtree move, cycle refusal, enumeration and retained reads after unlink.
`include/anka/directory.h` supplies bounded component operations over the existing
file intrinsics. Existing cat/wc can consume an explicitly resolved nested file.
[Runtime gate](../../DIRECTORIES_RUNTIME.md); Rust/guest acceptance passed (25 DR132 tests, existing file regressions and three subprocess methods).

## Userspace modernization policy

The [2026-12-09 decision](../../STRINGS.md#userspace-modernization-checkpoint) batches
broad cleanup after strings, types, aggregates and static storage share a stable
protected ABI. New and already-changing programs can adopt improvements sooner.
Bootstrap sources and primitive regression tests retain the forms they require.
