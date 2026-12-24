# Anka Project and Anka64 Architectural Principles

The [development methodology](docs/DEVELOPMENT_METHODOLOGY.md) describes the
post-nano standalone MCPUR and QEMU transition, separate from current
architectural acceptance. The shared
[Hardware Interface Completeness workstream](docs/HARDWARE_INTERFACE_COMPLETENESS.md)
coordinates research in Anka-Cranelift with future canonical Kleis/ISA/Fabric
acceptance in Anka and independent QEMU/FPGA conformance. It does not add
a nano dependency or approve new privileged instructions.

**Integrated TC146/NE147/SA148/SM149 acceptance (2026-12-22):** [developer laptop evidence](docs/SIGNAL_TERMINAL_ACCEPTANCE.md) confirms nine terminal tests, the protected C terminal callback (exit 42), all 15 SM149 and 14 NE147 focused tests, both storage preflights, exact compiler fixed point (770,520-byte AOM / 500,208-byte linked image; both guest paths exit 42), and the uniform ordinary Rust regression: **2,583 passed, zero failed, 50 ignored (3,039.10s)**. The trusted reference terminal remains distinct from physical terminal/curses and guest-built nano. Next: rerun the pinned dependency audit.

**SM149 selected runtime acceptance (2026-12-22):** [protected session authority](docs/SESSION_AUTHORITY_RUNTIME.md) is implemented as an opt-in trusted, protocol-independent reference registry with sealed NE147 backing. [Developer laptop evidence](docs/SESSION_AUTHORITY_ACCEPTANCE.md) confirms 373 positive / 373 hostile formal witnesses, all 15 SM149 and 14 NE147 focused runtime tests, both compiler storage preflights and the exact SA148 complete-byte fixed point with both guest paths returning 42 (669.10s). That earlier selection did not include the full ordinary Rust regression; the subsequent integrated acceptance above now covers it. No guest ABI, POSIX/kernel policy, compiler source or existing Kleis contract change.


**SM149 session authority (formal checkpoint, 2026-12-22):** [common contract](docs/SESSION_AUTHORITY.md) before SA148 trusted terminal integration; independent session/member/attachment/operation authority, configurable resource and control reservations, and NE147 refinement. Formal checks passed in the work environment and subsequently on the developer laptop (373 positive / 373 hostile). NE147 and SA148 formal regressions passed. This formal-only checkpoint introduced no runtime or protocol changes. Nano remains the immediate implementation target.

**SA148 ordinary local adapter accepted (2026-12-22):** [developer laptop evidence](docs/SIGNAL_ADAPTER_ACCEPTANCE.md), [contract](docs/SIGNAL_ADAPTER.md) and [implementation](docs/SIGNAL_ADAPTER_RUNTIME.md). Formal checks passed (213 positive / 213 hostile); ten native C diagnostics, selected storage preflight and complete-byte fixed point (AOM 770,520 / image 500,208 bytes), both guest paths exit 42 on fresh launches. Full regression was not part of this earlier selection; trusted reference-terminal admission/provenance and cancellation have since passed, while the pinned nano port remains open; no POSIX semantics or new permissions in the kernel.

**TC146 checked integer implementation checkpoint, 2026-12-22:** [implementation and evidence](docs/CHECKED_INTEGER_RUNTIME.md) cover C23 checked add/subtract/multiply through both AnkaCC paths. The developer confirmed all 342 positive and 342 hostile Kleis witnesses. Native compiler diagnostics and a fresh pinned audit pass their scoped checks; the audit advances regex to `stdcountof.h` (`lib/regex_internal.h:31`). The [developer laptop guest acceptance](docs/CHECKED_INTEGER_ACCEPTANCE.md) confirms the exact complete-byte fixed point and both protected guest paths (594.84s); the full ordinary Rust regression is not shown. This does not establish complete upstream library acceptance.

**NE147 native event/process control (formal checkpoint):** [native contracts](docs/NATIVE_EVENTS.md) separate capability-scoped event channels, atomic waits, optional bounded upcalls, lifecycle control, operation cancellation and terminal sessions from POSIX behavior. All 251 positive and 251 hostile witnesses pass. The formal-only packet introduced no kernel or header implementation; see the subsequent wait-first runtime checkpoint.

**NE147 native runtime checkpoint, 2026-12-22:** [wait-first implementation](docs/NATIVE_EVENTS_RUNTIME.md) adds the native registry, configurable resource accounting, exact syscall wait/return, process control, operation ledger and terminal session APIs. The developer confirmed the formal gate on the laptop. Laptop Rust build and all 14 focused runtime tests passed (twice); ordinary regression reported 2,557 passed, 1 failed, 48 ignored. The sole failure was a TC145 compiler-storage preflight using the smaller default profile. The [corrected-profile exact rerun](docs/NATIVE_EVENTS_REGRESSION_FIX.md) passed 1/1 on the developer laptop; the subsequent integrated regression passed under the selected profile. Optional asynchronous upcalls and physical frontend integration remain separate. Restricted compiler/application envelopes are not widened.

**TC145 functional acceptance complete, 2026-12-22:** [protected stdio
and checked formatting](docs/STDIO_FORMATTING_RUNTIME.md) passes all 27 focused checks, the
unchanged exact compiler fixed point, and Stage-3/ABI-2 fresh file-backed
launches returning 42. Full ordinary regression: **2,543 passed, zero failed,
47 ignored in 2,839.62s**. The [acceptance record](docs/STDIO_FORMATTING_ACCEPTANCE.md)
distinguishes the supplied guest log from the reported full-suite summary.
The libraries reuse TC139/DR132/GF130/FS129 with configurable, publication-bound
resource policies. The historical TC145 audit reached
`stdckdint.h` in regex and `signal.h` in nano. Generated configuration, complete
dependency builds and interactive nano acceptance remain open.

**TC144 functional acceptance complete, 2026-12-21:** protected function pointers,
extended fixed arguments and typed variadics pass the exact compiler fixed point,
Stage-3 and ABI-2 guest construction, fresh launches and cleanup. The dedicated
guest witness passed in **584.28s**; the full ordinary suite passed **2,525 tests,
zero failed, 46 ignored in 2,916.32s**. All 47 focused prerequisites, P107 and four
frame-loader checks passed. The [acceptance record](docs/CALLS_ACCEPTANCE.md) keeps
these evidence scopes separate. TC144 was subsequently merged to main; TC145 is based on the merged formal packet.
Nano remains the immediate milestone.

**TC143 functional acceptance complete, 2026-12-18; subsequently merged to main (developer confirmed).**
[Compact emission](docs/COMPACT_EMISSION_RUNTIME.md) uses four-byte instructions
through active CC_B, Stage-3, ABI-2, AOM v4, manifest v6 and the guest linker.
The [laptop acceptance record](docs/COMPACT_EMISSION_ACCEPTANCE.md) combines the
successful guest/fixed-point run, all 33 corrected focused checks and P107, and
the developer-reported full regression: **2,503 passed, zero failed, 45 ignored
in 1,726.00 seconds**. The exact comparator remains unchanged. All 15 earlier
regression failures are closed. Retain the per-selection evidence; the original
three performance benchmarks remain to be repeated. Nano is the next priority;
general peepholes/register allocation remain post-nano.

**TC142 accepted, 2026-12-18:** [unions, character classes and locale support](docs/UNIONS_LOCALE_RUNTIME.md)
pass the focused protected cases, exact compiler fixed point, all 22 Stage-3
modules and all 22 ABI-2 modules, with two fresh linked runs per profile. The
[corrected full ordinary regression](docs/UNIONS_LOCALE_ACCEPTANCE.md) passes
**2,490 tests, zero failed, 45 ignored in 3,365.09 seconds**. ABI-2 previously
passed in 3,098.55 seconds. The inherited oversized-fixture quota is corrected
using the existing configurable storage profile; explicit owner/global denials
remain tested. TC142 runtime acceptance is complete. Nano remains the priority;
after compact emission, measured dependency blockers include stdio/signal, generated configuration and
remaining C/call support. Complete upstream dependency builds remain open.

**Checked addressing, 2026-12-17:** [the CPU correction](docs/CHECKED_ADDRESSING.md)
requires nonwrapping effective addresses, representable exclusive ends, checked
object offsets and one unambiguous mapping for the entire operand. Fetch and
protected mapping share the resolver. Overflow refuses before an operand
transaction. The contract passes formal checks, and the
[corrected laptop build and 129 focused tests](docs/CHECKED_ADDRESSING_FOCUSED_ACCEPTANCE.md)
pass. The [full ordinary regression](docs/CHECKED_ADDRESSING_ACCEPTANCE.md)
also passes: 2,476 passed, zero failed, 42 ignored in 2,789.68 seconds.

**Future security work (2026-12-17):** the
[post-quantum migration plan](docs/POST_QUANTUM_MIGRATION.md) separates TLS key
establishment, peer/token authentication and boot-credential migration. It
requires Kleis contracts and configurable resource policies across every
producer and consumer. Nano 9.3 remains the current priority; no cryptographic
profile or installed authority changes are introduced by this plan.

**TH141 continuation, 2026-12-17:** [integer limits and dependency generation](docs/DEPENDENCY_HEADERS.md)
derive limits from TC137's target model. Package templates use exact upstream
identities and reviewed facts, with one cumulative generation budget. Generated
members require the existing explicit include bindings; unknown multibyte ABI
slots remain blockers. Native/formal checks and the [extended laptop guest probe](docs/DEPENDENCY_HEADERS_LAPTOP_ACCEPTANCE.md)
pass, including the exact fixed point and both guest profiles. The header
continuation itself changed no compiler, ISA or fabric implementation.

**TH141 implementation, 2026-12-16:** [target headers/configuration](docs/TARGET_HEADERS_RUNTIME.md)
reuse TC137 types, TC140 per-execution static storage and PP136 authorized bundles.
Presumed line labels remain separate from physical source authority. Current
transport version 141 binds effective source and location maps through receipts
and service publication. Native checks, the laptop fixed point and Stage-3 pass.
The ABI-2 service now passes with [explicit profile selection](docs/TARGET_HEADERS_STORAGE_FIX.md);
[acceptance](docs/TARGET_HEADERS_ACCEPTANCE.md) records both fresh launches,
authorization refusal and zero remaining transient storage. Full ordinary regression
passed on 2026-12-17: 2,468 passed, zero failed, 42 ignored in 2,714.86 seconds.

**TC140 accepted, 2026-12-16:** [static storage](docs/STATIC_STORAGE_RUNTIME.md)
adds per-instance identities and private initialized backing, AOM v3 data/internal
symbols and protected manifest v4. All identities precede pointer relocation;
self/mutual references are valid. Automatic frames use a separate range above
static backing. Exact templates and plans remain bound through linking,
publication and sealed-image admission. The laptop confirms the exact compiler
fixed point and ABI-2 service acceptance. [Selected linker memory](docs/STATIC_STORAGE_LINKER_MEMORY_FIX.md)
checks complete physical/virtual geometry and pins the shared-service RAM
selection across reservation and execution; its focused Rust checks pass.
All six ordinary-suite failures in old test fixtures/assertions now pass the
[focused laptop continuation](docs/STATIC_STORAGE_REGRESSION_ACCEPTANCE.md),
along with two adjacent fixture checks. The dedicated Stage-3 suite now passes in
288.34 seconds. [Final acceptance](docs/STATIC_STORAGE_ACCEPTANCE.md) records both
guest paths and closes the last known test blocker without claiming a new
single-run full-suite pass. The formal
packet passed 301/301 positive/hostile checks. No dependency version is changed.

**TC139 accepted scope, 2026-12-15:** both C compilers now lower
array typedefs, nested/parenthesized array declarators, inferred outer bounds and
pointer-to-array forms. ATY1 version 3 compares public record/array graphs across
modules. Protected path resolution and independent directory streams reuse
DR132/GF130/FS129 through the new real `dirent.h`/`anka/path.h` library.
[Scope, resource preflight and laptop command](docs/NANO_ADAPTERS_RUNTIME.md).
**TC139 laptop acceptance is recorded:** both dedicated guest suites and
the exact fixed point passed. The earlier full library had 2,438 passes
and one failed test; the corrected P107 now passes separately in 510.11 s.
[Acceptance by run](docs/NANO_ADAPTERS_ACCEPTANCE.md) records 262 native
checks, 14 watchdog checks and the successful continuation.
The [refreshed nano audit](docs/NANO_ADAPTER_TARGET_AUDIT.md)
accepts 35/45 paired probes and advances all 16 units to missing `regex.h`.
Truncation, atomic append and replacement rename remain separate backend gaps;
stdio/metadata/seek bridges and complete nano acceptance remain open.

**TC138 accepted on the laptop, 2026-12-14:** both guest control-flow paths and the exact compiler fixed point passed. The earlier library sweep recorded 2,428 passes, one P107 failure and 36 ignored; the corrected P107 now passes separately in 456.64 seconds. [Acceptance record](docs/CONTROL_FLOW_ACCEPTANCE.md) keeps these runs distinct. TC138 is merged into `main` at `12e6ddbdc8d98075a48fdc021a433c8fc892850c`; the subsequent TC139 native audit is linked above.

**Future compiler architecture after nano:** [structured instructions before AOM](docs/NATIVE_COMPILER_OPTIMIZATION.md) will support guarded peepholes and register allocation, with explicit metadata regeneration and per-mode fixed-point acceptance. This is a plan, not an existing IR or optimizer.

**TC137 acceptance, 2026-12-13:** [implementation and evidence](docs/TYPES_INTEGERS_RUNTIME.md) carry four source ceilings through construction, loading, custody and publication. Request profile 3 is 1152 bytes; ATY1 version 2 preserves integer identity and per-level qualifiers. Checked arithmetic instructions preserve architectural state on faults. Native and dedicated guest checks passed; all six failures from the completed library sweep now pass focused reruns. TC137 is merged into `main`, verified at `e7de939ef085e3f3a5a2b82ffddf8baebc55ba7f`.

**Next milestone: [upstream nano 9.3](docs/NANO_MILESTONE_ROADMAP.md).** The pinned source baseline, partial target configuration, PP136 preprocessing
and TC137 types/integers are recorded and merged. TC140 static storage has passed
both dedicated guest paths; its [native audit](docs/STATIC_STORAGE_NANO_AUDIT.md)
accepts 39/45 paired compiler probes. All 16 editor units stop at missing `regex.h`.
Complete real target headers, remaining declaration and pointer-operation gaps,
callbacks/variadics and runtime/browser-terminal integration. Reuse
accepted structures and file saving; completion requires guest-built interactive
open/edit/save/close/reopen. LLVM follows working nano.

> **TC135 acceptance, 2026-12-12:** the structures baseline is merged. The integration/current-request follow-up passed 157 native checks, 14 watchdog checks, 73 positive and 73 hostile integration witnesses, the full release library (2,400 passed, zero failed, 29 ignored), and all ten explicitly selected guest tests. The developer confirmed this follow-up merged into `main`. [Correction and verification](docs/STRUCTURES_INTEGRATION_IMPLEMENTATION.md).

**Accepted structures foundation: [TC135 protected structures](docs/STRUCTURES_RUNTIME.md).**
Extends existing C3.3–C3.5 with local/nested objects, initialization, typed copying,
member bounds and Stage-3 parity. The developer confirmed 167 positive and 167
hostile formal witnesses plus 52 gate tests, followed by 73/73 integration
witnesses. Both structures guest paths and 23 focused Rust checks passed on
the laptop. TC135 is merged; the integration/current-request correction passed full laptop acceptance and is merged into `main`.

**Earlier compiler milestone: TC134 strings, merged in one PR.** TC133 division/remainder
is accepted and merged; the reported full release suite passed 2,339 tests with
zero failures and 25 ignored (513.04s). [TC134](docs/STRINGS.md) now has the actual
nano inventory and [literal/library contracts](docs/STRINGS_SEMANTICS.md): the
combined formal gate passed 536 positive / 536 hostile checks on the laptop.
The [runtime implementation](docs/STRINGS_RUNTIME.md) now supplies protected
literal decoding/lowering and all 28 guest functions. Native diagnostics and both
compiler fixed points pass. The sixth laptop run passes both complete string
guest suites, 23 small Rust checks and 297 bootstrap regressions. The seventh
accepts the compiler-registry repair and completes P107, C5, TC133 and TC126.
The single-job profile reserves the existing compiler local allowance plus heap
headroom, with explicit slot/scope/byte overrides and retained-storage charging.
The eighth run passes the full release library suite: **2,364 passed, zero failed,
27 ignored, 586.26s**. TC134 is accepted and merged into `main` in
[PR #80](https://github.com/engingithub/anka/pull/80), confirmed on 2026-12-12.


**Earlier checkpoint, 2026-12-08: hosted boot, CF119, TC120 and BT121 accepted and merged; TC122 short-circuit logic accepted and merged; TC123 main entry is accepted and merged; TC124 subscripting and trace repair are accepted and merged by developer confirmation. TC125 unary minus is accepted and merged. TC126 configurable storage profiles are accepted and merged. TC127 / TC-6 scalar greater-than comparisons are implemented; formal/native and laptop Rust acceptance passed; merge to main is confirmed by the developer.**

**File/directory update:** GF130 protected guest files and FT131 cat/wc are laptop
accepted and merged. DR132 directory formal and focused runtime gates passed;
its standalone merge was not recorded in that checkpoint. The later TC133
full-suite result is recorded above. See the
[current documentation audit](docs/STATUS_AUDIT_2026-12-13.md) and
[DR132 results](docs/ACCEPTANCE.md#directories-runtime-accepted).



OF128 formal checks passed on the laptop. OF128-R1 adds a host-side Rust ordinary-file
backend and lifecycle witness on the durable compiler-output foundation. Plain
payloads, canonical head metadata and opaque live handles remain separate.
[The contracts, runtime scope and Zanzibar comparison](docs/ORDINARY_FILES.md)
distinguish that host backend from the new GF130-R1 protected guest bridge.
Laptop acceptance passed: 18 R1 tests, 16 D110 backend regressions, four real-binary
checks and the full release suite (2,268 passed, zero failed, 24 ignored). The
retained lifecycle and fresh-process read also passed. OF128 merge to main is confirmed by the developer.

The [FS129 contracts](docs/FILE_SNAPSHOTS.md) separate authority, synchronization
and lifetime. Snapshot readers retain immutable versions while every disclosure
requires current authority and protected-buffer custody. Pins derive from live
handles, admitted reads and the active writer source. Reclamation requires an
unselected, unpinned version, confirmed deletion and a durable exact refund.
The bounded formal model passed on the laptop. [FS129-R1](docs/FILE_SNAPSHOTS_RUNTIME.md)
now implements a configurable local multi-handle service with a separate durable
version catalog; laptop runtime acceptance passed, including the full release
library suite (2,291 passed, zero failed, 24 ignored). Existing OF128-R1 stores
remain single-handle and are not automatically converted. [GF130](docs/GUEST_FILE_INTERFACE.md)
adds guest boundary contracts: registered protected handles, exact byte-buffer
custody, separately reported status/effect, and cleanup that retains uncertain
operations. Its laptop formal gate passed (35 runner tests; 152 positive and
152/152 hostile checks). [GF130-R1](docs/GUEST_FILE_RUNTIME.md) now delivers the
minimal protected C ABI and real guest lifecycle, now laptop accepted and merged. Opaque registry records have no addressable backing; exact child
delegation and synchronous kernel custody preserve handle and buffer authority.
[FT131-R1](docs/FILE_TOOLS_RUNTIME.md) now supplies bounded guest `cat`/`wc`
(focused runtime accepted and merged). [DR132-R1](docs/DIRECTORIES_RUNTIME.md)
now supplies an accepted directory service composed over FS129. The numeric
directory ID inside an individual FS129 store remains a scope identifier. The
[roadmap](docs/ORDINARY_FILES_ROADMAP.md) retains compiler and shell integration.

TC127 / TC-6 implements scalar `>` and `>=` in Stage-3 and ABI-2. The current
signed 64-bit `int` model and zero-extended `char` promotion produce an `int`
rvalue of 0 or 1. Both operands are evaluated once in written left-to-right order;
this is an Anka choice, not a general ISO C sequencing guarantee. Relational
precedence and left associativity match `<`/`<=`; `>>` and ABI-2 `->` retain their
existing tokenization. Pointer ordering, pointer/integer comparisons, void and
aggregate operands remain rejected, including in a skipped short-circuit branch.
No protected pointer metadata is converted or compared as an address.

See [TC127 acceptance](docs/ACCEPTANCE.md#compiler-comparisons): formal/native checks passed;
Rust build, real guest/service and full-suite acceptance passed on the laptop; merge to main is confirmed by the developer.
TC123 removes the application entry-zero restriction without rearranging code.
Both compiler paths already emit function symbols; guest `ankald` selects `main`
and the host checks that the selected address names the unique correctly typed
export. The registry retains that address with the sealed artifact identity.
Callable startup validates a frame boundary, CALLs the selected address and exits
with its return value; direct process startup jumps to its selected entry without
inventing return authority. Stored envelopes already encode entry offsets, so no
format conversion or installed-state migration is required. The separate compiler
tool ABI remains pinned to its two-pointer entry contract. See
[TC123](DESIGN_NOTES.md#compiler-main-entry) for the accepted gate: 62 Python/native checks, 51 positive / 51 hostile
Kleis results, all focused Rust gates and 2,226 full-suite passes (zero failed,
22 ignored).

TC124 adds typed postfix `a[i]` to both guest compiler sources. Expression results
carry an internal value/reference category until an operator or value consumer
requires a load. An indexed assignment preserves the address across RHS
execution and stores through the existing scalar or pointer-cell instruction.
Protected indexing uses element-sized sequences of checked PTR_ADD instructions,
not wrapping integer multiplication of a capability. `&a[i]` does not read the
element; later access still needs current bounds, alignment, permission and
lifetime. The second laptop run passed native/formal checks and the complete
repaired p107 Stage-3 test, including the byte-pointer probe. Actual ABI-2 service
compilation then failed with `ExecutionFailure`. The diagnostic rerun located
retained provenance-read history exhausting the trace bound before case 0 entered
(PC zero; no active frames/locals). The repair removes only each synchronous
provenance read's own completed record, preserving earlier evidence and monotonic
transaction IDs. Trace capacity is now a typed, prepaid, immutable configuration:
4,096 records by default, selectable through 262,144 before admission. The fault
log retains its separate 128-record bound. No parser or execution-depth quota is
raised. The fourth laptop run passed the trace repair at the default 4,096:
10 trace tests, eight admission tests, 11 publication tests and real ABI-2 service
acceptance. All 11 execution/fault cases passed twice, and nine invalid sources
were rejected. The fifth run passed entry/storage/restart checks and the full
release suite: 2,236 passed, zero failed, 22 ignored (320.51s). TC124 is laptop
accepted and merged to main by developer confirmation. See the
[trace repair](DESIGN_NOTES.md#compiler-subscript-trace-repair).
[TC125 unary minus](DESIGN_NOTES.md#compiler-unary-minus) adds scalar negation
without relaxing protected operand checks. Laptop p107 passed, followed by the
repaired C5 service witness (112.94s) and full suite (2,236 passed, zero failed,
22 ignored; 290.08s). The developer confirmed merge to main.
[TC126 storage profiles](docs/COMPILER_STORAGE_PROFILES.md) now configure fresh
rebuild services through an explicit operator file. Retained and transient
charges share the existing owner/global ledger; each class also has a ceiling.
Configuration does not create authority or resize physical pools. TC126 laptop
acceptance passed: the production build, focused checks, both real-service witnesses
and full release suite (2,250 passed, zero failed, 23 ignored; 320.07s).
The [C compatibility roadmap](docs/C_COMPILER_CONVERGENCE.md) keeps protection
mandatory and records explicit standards gaps and Rust-inspired library alternatives.
See [TC124](DESIGN_NOTES.md#compiler-subscript) and the planned
[compiler resource profiles](DESIGN_NOTES.md#compiler-resource-profiles).

CF119 provides accepted executable models for checked layout, protected-value
copying and ABI compatibility. TC120 comments passed focused and full laptop
acceptance (2,206 passed, zero failed, 22 ignored) and is merged.
BT121 replaces the active compiler-build table layout with explicit bounded
storage. Its laptop gate passed 33 focused Rust tests, including the real fixed
point and protected service; the full suite passed 2,213 tests (zero failed,
22 ignored). The developer confirmed TC120 and BT121 merged to main.
TC122 adds adjacent `&&`/`||` tokens and checked conditional branches to both
compiler paths. Scalar/pointer truth becomes integer 0/1; the right operand is
compiled and type-checked but executes only when required. Protected pointer
truth inspects both lanes without dereferencing or granting authority. Existing
bitwise operations stay eager. The first laptop run reached the fixed point but exhausted registry slots
in the recursive compiler. The repair reduces that parser frame and exposes
bounded registry slots/scopes/storage configuration before realm creation.
The second laptop run passed the registry/configuration checks and compiled the
logical probe, then exposed a direct-entry test using RET without a caller. The
fixture now uses explicit SYS_EXIT. The final laptop run passed all 17 focused
Rust checks and the full release suite: 2,218 passed, zero failed, 22 ignored
(310.82s). TC-2 is accepted within this profile; merge to main is confirmed by the developer. Hosted C-application launchers separately provide a protected
CALL-to-main/return-to-exit path, so their accepted exit-42 results remain valid. See the
[TC122 contract](DESIGN_NOTES.md#compiler-short-circuit).
No installed runtime is replaced. See the
[compiler evolution plan](DESIGN_NOTES.md#compiler-evolution-plan).
The observation-repair candidate passed all laptop Python suites, 2,202 release
library tests (zero failed, 22 ignored), its build and seven compiled CLI checks.
The explicit successor migration committed at version 4. The public acceptance
runner then reported successful initial guest exit 42, exit 42 in a fresh host
process with another consumed attempt, and denied boot after revocation.

Enrollment, selected durable images and prior attempt history were retained.
Boot permission is deliberately revoked now. Preserve all three executables,
instance-02 state, the earlier failed runs and `target/hosted-runtime-04/acceptance`.
The earlier runtime/operator/RM118 work and the observation repair/evidence update
are merged by developer confirmation (2026-12-06). The new CF119 compiler-foundation
models are formal-only; they do not change this accepted runtime or installation. See [accepted evidence](docs/ACCEPTANCE.md#hb117-live-accepted)
and [post-acceptance operation](SETUP.md#hosted-boot-accepted).

This closes the live HB117 boot/restart/revocation gate, not the broader production
or native/FPGA deployment scope. Binary installer and service packaging, stronger
provider rollback protection and the full backup restore drill remain outstanding.
Keycloak administration is external; ordinary boot uses the enrolled machine and
precompiled durable images, with no issuer, browser login or compiler invocation.

Earlier checkpoint sections retain their historical scope. Their pending/next
statements describe those earlier revisions unless explicitly updated below.

## 1. Project Purpose

**Anka** is a vertically integrated computer architecture project built from the bottom up.
See [README.md](README.md) for the project rationale, current acceptance evidence
and development entry points. [DESIGN_NOTES.md](DESIGN_NOTES.md) records decisions
and deferred work. Current acceptance is summarized in
[Section 18](#18-current-implementation-facts); dated implementation checkpoints
below retain their original scope and counts.

The project began as an MC68000 emulator written in Rust and quickly grew into a complete experimental computing stack:

- MC68000 CPU emulator
- Memory and MMIO bus
- Console device
- ROM monitor
- Programmatic machine-code assembler backend
- Textual assembler (**AnkaASM**)
- Motorola S-record loader/writer
- Calling convention (**ACC v0**)
- Tiny C compiler (**AnkaCC**)
- Timer interrupts
- Supervisor/user mode
- Preemptive multitasking
- Capability-based memory protection
- Object table and generation-based revocation
- DMA agent support
- Secure OS experiments
- Hostile guest programs
- Kleis/Z3 formal verification of protection invariants

The long-term goal is not to reproduce the MC68000 indefinitely.

The 68000 is the experimental scaffold used to discover which architectural ideas survive contact with a real compiler, real operating-system code, asynchronous events, hostile software, and formal verification.

The active architecture is **Anka64**: a custom 64-bit machine designed from
those lessons. Its reference runtime and self-hosting toolchain are implemented;
native hardware remains a future direction.

---

## 2. Development Philosophy

The central development rule is:

> **Every architectural feature should acquire a demanding client above it.**

Unit tests exercise behaviors the implementer imagined.

Real software exercises behaviors the machine actually encounters.

The project repeatedly demonstrated this distinction.

A one-bit MOVEM decoder error survived dozens of tests, a working assembler, a working compiler, and ordinary guest programs. It was exposed only when the operating system became the first real client requiring MOVEM-to-registers for context switching.

The current methodology is formal-first. State the architectural contract and
its hostile witnesses, pass the required Kleis gates, implement a bounded piece,
then exercise it with a real client and adversarial tests. When a client exposes
a missing invariant, refine and recheck the contract before extending the
implementation. Retain the failure as a regression witness. Historical failures
explain how this discipline developed; formalization is no longer postponed
until the end of a feature.

A design is not considered strong merely because it looks elegant in isolation.

It must survive:

1. real software,
2. hostile software,
3. implementation tests,
4. symbolic/formal adversaries.

---

## 3. Current Vertical Stack

AnkaCC is a self-hosting C23 compiler under development for Anka64, with
documented protection-related restrictions. The current toolchain uses the
second-generation AnkaCC2 compiler, guest ankapp preprocessor and guest ankald
linker. ISO/IEC 9899:2024 is the reference target; neither complete freestanding
nor hosted conformance is claimed. See the [C23 policy](docs/C_COMPILER_CONVERGENCE.md). These execute on the Anka64
reference machine; the development host stores sources and orchestrates the
acceptance runs.

```mermaid
flowchart TB
    SRC["Immutable source bundles"] --> BUILD["Guest ankapp, AnkaCC2 and ankald"]
    BUILD --> ART["Protected modules and linked artifacts"]
    ART --> PUB["Explicit publication and execution authority"]
    PUB --> OS["Ordinary Anka process admission and supervision"]
    OS --> CPU["Anka64 core and protected pointer ABI"]
    CPU --> FAB["Authority-enforcing object fabric"]
    DMA["DMA and device agents"] --> FAB
    FAB --> MEM["Object backing through placement management"]
```

The established CC_A -> CC_B -> CC_C lineage remains the bootstrap foundation.
CC_A is frozen; new compiler semantics belong in guest source. The current
second-generation witness builds CC2_0 through extended CC_B, then compiles the
same CC2 source with CC2_0 and CC2_1 and checks `CC2_1 == CC2_2` byte for byte.
On 2026-10-17, the passing protected-module acceptance measured CC2_0 at
148984 bytes and CC2_1/CC2_2 at 168888 bytes, entry 166200.

A compiler fixed point establishes deterministic bootstrap closure. It is not
a proof of every compiler transformation; semantic tests, hostile programs and
formal contracts remain separate obligations. DN-69 records the latest
receipt-bound protected-module execution evidence.

The MC68000 stack (AnkaCC, AnkaASM, S-record loader, ROM monitor)
remains in the codebase as the experimental scaffold from which the
Anka64 architecture was derived.  It is no longer the primary development
target.

Formal verification sits beneath and beside the implementation:

```text
Hostile guest programs
        ↓
Rust implementation
        ↓
Kleis / Z3 model
```

Each layer answers a different question.

### Hostile programs

> Can a constructible program violate the implementation?

### Rust implementation and tests

> Does the code correctly implement the intended architecture?

### Kleis / Z3

> Can any representable transaction violate the abstract invariant?

None of these layers replaces the others.

---

## 4. Major Milestones

The project evolved through several major stages.

### Stage 1 — CPU execution

The initial machine executed:

```text
42 + 10 = 52
```

This established instruction fetch, decode, register state, arithmetic, program counter evolution, and cycle accounting.

### Stage 2 — Observable I/O

A memory-mapped console established:

```text
CPU
 → effective address
 → bus
 → MMIO
 → device
 → stdout
```

The machine was no longer merely manipulating invisible register state.

### Stage 3 — ROM monitor

The monitor allowed guest code to:

- inspect memory,
- modify memory,
- jump to arbitrary guest addresses.

A user could enter machine code byte-by-byte and execute it.

This established a primitive development environment *inside the emulated machine*.

### Stage 4 — ABI and object representation

ACC v0 established register and stack conventions.

Motorola S-record support separated object representation from emulator internals.

### Stage 5 — AnkaASM

A textual assembler was layered over the shared machine-code backend.

The same backend was used by:

- built-in programs,
- the monitor,
- external assembly,
- later, the compiler.

The Asm builder therefore became a machine-code intermediate representation rather than merely a convenience API.

### Stage 6 — AnkaCC

A C compiler established:

```text
C
 → compiler
 → machine code
 → S-record
 → CPU
```

The compiler exercised stack frames, function calls, ABI behavior, arithmetic, control flow, pointers, and strings.

### Stage 7 — Preemptive AnkaOS

Timer interrupts introduced asynchronous events.

The machine ceased to be merely:

```text
S[n+1] = I(S[n])
```

and became conceptually:

```text
S[n+1] = F(S[n], I[n], E[n])
```

where `E_n` includes external asynchronous events such as interrupts.

Two independent C programs were preemptively scheduled without yielding.

This stage exposed the MOVEM decoder bug that previous layers had missed.

### Stage 8 — Hostile-world protection

User/supervisor separation and capability-based protection were added.

Hostile programs attempted:

- writing another process's stack,
- rewriting exception vectors,
- rewriting scheduler state,
- changing the active protection domain,
- executing privileged instructions,
- crafting RTE frames.

The protection boundary was hardened until all hostile vectors were rejected.

### Stage 9 — Object lifecycle and DMA

The protection model was extended with:

- named objects,
- generation counters,
- capability attenuation,
- revocation,
- DMA access through the same protection fabric.

A device retained a stale capability after process death and repeatedly attempted access.

Every stale access was rejected.

### Stage 10 — Formal protection theory

Kleis/Z3 was used to formalize and prove the protection rules.

The formal work exposed specification and implementation weaknesses including:

- zero-length/zero-operation transactions,
- control-plane exclusion semantics,
- order-dependent capability scans,
- excessive kernel-data delegation,
- capability-forgery boundaries.

Each discovered weakness was fixed in the implementation and converted into a regression test.

### Stage 11 — Anka64 state and ISA

A clean 64-bit architecture was designed from the lessons of Stages 1–10.  The ISA uses a table-driven description (`desc.rs`) that serves as the single source of truth for the decoder, assembler, disassembler, and Kleis theory generator.  29 instructions.

### Stage 12 — Single-source ISA and compiler/OS bring-up

AnkaCC64 was built as a Rust AST-to-machine-code compiler targeting the 29-instruction ISA.  The OS kernel (syscalls, process lifecycle, trap handling) was co-developed.  The table-driven ISA description ensured the compiler and CPU agreed on encodings.

### Stage 13 — Multicore, sequential consistency, and atomics

Multiple CPU cores and DMA agents share the capability fabric.  The consistency model is sequential consistency.  XCHG provides atomic read-modify-write.  Per-transaction access context (Rule 20) was implemented.

### Stage 14 — Executable object lifecycle, W⊕X, protected returns

- W⊕X enforcement: Active objects reject EXECUTE grants; Sealed objects reject WRITE grants.  No object is simultaneously writable and executable.
- SYS_SEAL transitions Active → Sealed with generation bump.
- Protected return authority: CALL mints a return-stack entry; RET validates against it.  Corrupted LR faults with ControlFlowViolation.  An executable address is not control-flow authority (Rule 29).

### Stage 15 — Guest compiler (Phase 6A–6B.4)

The host compiler compiled user programs to machine code entirely within Anka64.  `int main() { return 42; }` was compiled and executed as a guest process.  The compiler grew through variables, if/else, while, user-defined functions, parameter ABI, recursion, and factorial. This is historical compiler/launcher evidence; the current raw process-entry runner requires an explicit exit syscall. Callable C-application runners supply their own protected CALL-to-main and exit launcher.

### Stage 16 — Canonical compiler source (Phase 6B.5.0)

All 42 compiler functions were rewritten as canonical Anka source text — ordinary programs in the language the compiler compiles.  The lexer, tokenizer, encoding layer, symbol/function/fixup tables, expression compiler, statement/control-flow compiler, and compiler main all exist as source.

### Stage 17 — Self-hosting fixed point (Phase 6B.5.1)

CC_A compiled canonical source → CC_B (57,176 bytes).  CC_B compiled canonical source → CC_C (57,176 bytes).  CC_B and CC_C are byte-identical.  CC_C passes a permanent 22-program semantic regression corpus.  The compiler is a fixed point of itself.

### Stage 18 — UTF-8 text literals and byte-buffer I/O (Phase 7)

Phase 7 established the complete text pipeline:

```text
UTF-8 source → validated string literal → immutable R-only object
→ pointer + explicit byte length → buffer SYS_WRITE → external UTF-8 bytes
```

The semantic boundaries are:

- **Bytes ≠ Text**.  String literals are validated RFC 3629 UTF-8.
- **byte length ≠ codepoint count ≠ grapheme count**.  Only byte length is tracked.
- **No NUL termination**.  Explicit byte length, embedded NUL is legal.
- **Validation is a gate, not a transcoder**.  No normalization, no replacement characters.  Input bytes = output bytes.

Key sub-phases:

- **7.0**: String literal tokenization (TOK_STRING, source-slice name representation).
- **7.1**: Literal object representation (separate R-only buffer, write_byte RMW, store_literal with length header).
- **7.2**: Two-ended executable image allocator (code grows upward, literals grow downward, disjoint authority via SYS_EXEC).
- **7.3**: Buffer-based SYS_WRITE with single-capability range authorization, sequential observation, and output-atomic commit.
- **7.4**: UTF-8 validation gate in canonical source only.  CC_A frozen as bootstrap seed.

Phase 7.4 established a post-self-hosting development process: new compiler semantics are implemented in canonical source and tested through CC_B, without modifying the CC_A bootstrap seed.  This was the first phase to fully embrace the distinction between CC_A (bootstrap seed) and CC_B (authoritative compiler).

At the current stage, the project has **418 tests with zero failures**.

### Stage 19 — Boot contract (Phase 8.0)

Phase 8.0 established the boundary between host machine instantiation and Anka process instantiation.  Before Phase 8, the host test harness performed both: it created objects and also constructed Anka64Core, set up address maps, and called `kernel.spawn()`.

The boot contract draws the line:

- **Host owns machine instantiation**: create Fabric, allocate objects, write and seal code.
- **Anka owns process instantiation**: create domain, grant capabilities, create stack, trap handler, address map, core.

The host calls `kernel.boot(BootInfo)` and then `kernel.run()`.  It never constructs an Anka64Core.

Key design elements:

- **Authority != placement (Rule 1)**: `BootImage` (what to execute), `BootGrant` (additional authority), and `BootMap` (virtual placement) are separate.
- **Shared primitive**: `prepare_process()` is used by both SYS_EXEC and `boot()`.  The only difference is the authority source: SYS_EXEC derives from a parent domain; boot grants from trusted boot state.
- **BootGrant may not overlap BootImage backing range**: preserves Rule 28 (one semantic fact, one definition) and Rule 29 (data is not control authority).
- **BootMap virtual ranges may not overlap**: each other or implicit code/literal/stack/trap mappings.
- **One-success-only**: successful boot sets a permanent flag.  Failed boot is transactional — no domain, capability, mapping, process, or object survives.
- **boot() returns without running**: it installs init as runnable.  The host calls `run()` afterward.  Scheduling is the host's responsibility.

### Stage 20 — Capability-shaped process lifecycle (Phase 8.2)

Phase 8.2 established `SYS_SPAWN` (asynchronous process creation) and `SYS_WAIT` (lifecycle observation).  The decisive design property: **a name is not a capability** (DN-8, Rule 8).  Phase 8.4 extended `SYS_SPAWN` to consume R1–R8, carrying an explicitly delegated initial environment (grants, maps, layout).  See DN-11 for the ABI design.

Key design elements:

- **LifecycleHandle**: parent-local opaque reference `(slot_generation:u32 | slot:u32)`.  Meaningful only within the calling process's kernel-protected lifecycle table.  Returned by SYS_SPAWN, consumed by SYS_WAIT.
- **ProcessKey**: kernel-internal identity `{ slot, generation }`.  Never exposed to user space.  Slot is reusable kernel storage; PID is a separate monotonic public name (see DN-8 Phase 8.3 refinement).
- **Two generations**: `slot_generation` prevents stale lifecycle-slot reuse within a long-lived parent; `ProcessKey.generation` prevents stale slot reuse across the kernel.
- **WaitKind**: distinguishes `Exec` (historical single-register ABI, 0xDEAD for faults) from `Lifecycle` (two-register tagged ABI: R0=tag, R1=detail).
- **Atomic consumption**: handle consumed at moment of result delivery, not before.  Second WAIT on same handle returns invalid.
- **Security property**: full knowledge of a handle's bit representation does not create authority.  Non-owner WAIT is rejected because the handle resolves only in the caller's own table.

Test count at Phase 8.2 close: 418.

### Stage 21 — Supervised process lifecycle and reclamation (Phase 8.3)

Phase 8.3 closed the refinement chain from formal specification through implementation to empirical steady-state validation.  The central result: repeated process death and restart converges to constant resource occupancy.

**Formal model (Kleis Petri net):**

A bounded Petri-net model of the single-slot lifecycle was verified by Z3.  13 places, 4 transitions, 4 reachable markings (M0–M3) as ground axioms.  Three meaningful P-invariants:

- **Lifecycle uniqueness**: R + Z + C + F = 1 (a slot is in exactly one state).
- **Stack extent conservation**: SE + FSE = 1 (stack extents are never leaked or duplicated).
- **Trap extent conservation**: TE + FTE = 1 (trap extents are never leaked or duplicated).

Total token count is *not* a P-invariant — it varies across markings (8, 8, 6, 3).  The meaningful conservation properties are the three above, plus cycle closure: spawn(M3) = M0 — no resources leak across incarnation cycles.  26 verified properties plus 1 intentional falsifiability witness.

**Five-concept separation (now exercised end-to-end):**

- **PID** — monotonic public name (u64, never reused).
- **Process slot** — reusable kernel storage index.
- **ProcessKey(slot, generation)** — incarnation identity.
- **LifecycleHandle** — parent-local observation authority.
- **PhysicalExtent** — physical memory placement.

None of these may be substituted for another.  `resolve_pid()` is the only path from PID to slot, and it only resolves Running processes.

**Process states:**

`Running → Zombie → Free(g+1) → Running` (reuse), or `Free → Retired` when generation reaches `u32::MAX`.  Generation advances on reclaim (not allocation) via `checked_add(1)` — never wraps.

**Reclamation:**

`reclaim_process(slot)` atomically: destroys owned Fabric resources (domain, objects), returns physical extents to pools, clears incarnation metadata (parent, waiting_on, result, exit_code), clears mailbox and lifecycle table, advances generation.  `OwnedResources` (domain, stack_obj, trap_obj, stack_extent, trap_extent) tracks what each incarnation owns.

**Scrubbed physical extent reuse:**

`alloc_stack_extent()` / `alloc_trap_extent()` attempt exact-size pool reuse with scrubbing (zero bytes before reuse), then fall back to bump allocation from `next_phys`.  Stack and trap pools are separate.

**Central death transition:**

All termination paths (SYS_EXIT, user HALT, SupervisorFault, ProtectionFault, unknown syscalls) converge to `finish_process(slot, result)`.  This eliminates partial death states and ensures orphan handling is never skipped.

**Depth-first orphan termination:**

`terminate_orphans(dead_parent_key)` recursively discovers and reclaims descendants: grandchild first, then child, then parent is eventually collected.  No parent relation is erased before its subtree has been discovered.

**Process-slot reuse:**

`spawn()` searches for `Free` slots before appending.  Reuse preserves the existing generation and assigns a fresh PID.  `Retired` slots (generation `u32::MAX`) are skipped.

**ankad — native Anka64 supervisor:**

ankad is an ordinary booted Anka64 process that spawns and supervises other processes using only runtime interfaces (SYS_SPAWN, SYS_WAIT, SYS_WRITE, SYS_EXIT).  The host boots ankad; ankad spawns children.  The host observes a supervisor rather than impersonating one.

**Same-code restart (B₁/B₂):**

ankad restarts a faulting service into the same slot at a new generation: B₁ = (S, 0), B₂ = (S, 1).  Different PIDs, different ProcessKeys, different LifecycleHandles, same sealed executable, same fault behavior, reused scrubbed physical extents.

**100-cycle resource steady state:**

After one warm-up cycle, ankad performs 100 consecutive spawn-fault-collect-reclaim cycles.  Decisive assertions:

- `next_phys` remains constant (no physical memory growth).
- Domain count remains constant.
- Object count remains constant.
- Process table size remains constant.
- The service slot is reused throughout; its generation advances monotonically.

PID growth is intentional (monotonic names), not a leak — a useful negative control.

**Adversarial checks:**

- Stale `ProcessKey` rejected after slot reuse.
- Physical extent scrubbed (no remanence from prior incarnation).
- `SYS_SEND` to a dead process fails cleanly.

Test count: 440 (418 prior + 5 extent allocation + 4 reclaim + 4 finish/orphan + 3 slot reuse + 1 ankad boot + 1 B₁/B₂ restart + 4 steady-state/adversarial).

---

# 5. The Anka64 Design Goal

Anka64 is not intended to be “a 64-bit 68000.”

The MC68000 provides useful inspiration:

- orthogonal instruction design,
- explicit operand sizes,
- readable assembly,
- clean register structure,
- supervisor/user distinction,
- exception-driven control transfer.

But Anka64 should not inherit historical constraints merely for compatibility.

The architectural question is:

> **What machine would we design today if the compiler, OS, protection model, devices, and formal semantics were co-designed from the beginning?**

---

# 6. Fundamental Anka64 Principles

## Rule 1 — Authority, placement, and consistency are separate concerns

Anka64 must not conflate:

```text
authority     = may this agent perform this operation?
placement     = where are the bytes physically located?
consistency   = when do other agents observe the operation?
```

Formally:

```text
authority != translation != coherence/consistency
```

Traditional paging often entangles all three.

Anka64 should keep them architecturally distinct.

---

## Rule 2 — The memory transaction is the unit of authorization

Protection must be applied to the **entire transaction before decomposition into bus beats**.

The core request shape is:

```rust
struct MemoryRequest {
    context: AccessContext,
    object: ObjectId,
    generation: Generation,
    offset: u64,
    width: Width,
    kind: AccessKind,
}
```

where:

```rust
struct AccessContext {
    agent: AgentId,
    domain: DomainId,
    privilege: Privilege,
}
```

The authorization function is conceptually:

```text
authorize(R) in {allow, deny}
```

before translation or physical access occurs.

---

## Rule 3 — Denied transactions have no side effects

The central noninterference invariant is:

```text
if !authorize(R):
    ordinary_state_after(R) = ordinary_state_before(R)
```

except for fault metadata.

More explicitly:

```text
if !authorize(R):
    M' = M
    D' = D
    O' = O
    C' = C
    L' = L ++ [fault(R)]
```

where:

- `M` = memory state,
- `D` = device state,
- `O` = object/translation state,
- `C` = architectural control state,
- `L` = fault log.

This property is foundational.

Everything above the protection fabric should be able to assume it.

---

## Rule 4 — Every bus master is an agent

CPUs are not privileged conceptually simply because they are CPUs.

Every entity capable of initiating memory transactions is an **agent**:

```text
CPU core
DMA engine
GPU
storage controller
network controller
accelerator
future coprocessor
```

The same authority model must apply to all of them.

A device must not gain omnipotent memory access merely because it performs DMA.

---

## Rule 5 — Protection belongs to domains, not CPU cores

A process or protection domain may migrate between cores.

Authority therefore belongs to the executing domain, not to a particular physical core.

Conceptually:

```text
Core 0 runs Domain 7
Core 3 later runs Domain 7
```

The authority remains the same.

A scheduler should not need to rebuild the protection universe during migration.

---

## Rule 6 — Capabilities represent authority

A capability identifies authority over an object.

Conceptually:

```text
C = (O, g, o, length, permissions)
```

where:

- `O` = object identity,
- `g` = generation / revocation epoch,
- `o` = offset within the object,
- `length` = extent,
- `permissions` = permissions.

Permissions include at least:

```text
Read
Write
Execute
```

and may later include domain-specific rights.

---

## Rule 7 — Capabilities may be attenuated, never amplified

Delegation must obey:

```text
Authority(C_child) <= Authority(C_parent)
```

A derived capability may:

- narrow its range,
- reduce permissions,
- possibly shorten lifetime.

It may not:

- widen range,
- add permissions,
- change object identity,
- resurrect a revoked generation.

The formal principle is:

```text
C' <- derive(C)
therefore Authority(C') <= Authority(C)
```

---

## Rule 8 — Authority cannot arise from nowhere

No user or device may manufacture new authority merely by constructing bit patterns.

Capability creation must be controlled.

The architectural invariant is:

> **Authority cannot arise from nowhere.**

Capability construction must therefore be mediated by trusted minting/derivation operations or by hardware-backed unforgeable representations.

---

## Rule 9 — Revocation is generation-based

Objects possess generations.

A capability is valid only when:

```text
g_C = g_O
```

Revocation changes the object's generation:

```text
g_O <- g_O + 1
```

making all old capabilities stale.

Thus:

```text
if g_C != g_O:
    access denied
```

This rule applies equally to:

- CPU references,
- shared memory,
- DMA,
- future GPU/accelerator queues.

---

## Rule 10 — Object identity is not physical address

An object should remain conceptually the same object when moved.

Authority should therefore reference logical object identity.

Translation later resolves:

```text
(O, offset) -> physical location
```

Physical placement is not itself authority.

---

## Rule 11 — User code cannot access control-plane state merely by address

Control-plane resources include things such as:

- active protection domain,
- capability/object-management registers,
- interrupt-controller state,
- scheduler-critical machine state,
- privileged device-control regions.

A broad ordinary memory capability must not accidentally imply control-plane authority.

Control-plane exclusion is part of the definition of authorization.

---

## Rule 12 — Kernel policy is separate from protection mechanism

A correct capability mechanism can faithfully enforce a bad policy.

Therefore:

```text
mechanism correctness !=> policy correctness
```

The OS must be tested for what authority it actually delegates.

For example, kernel scheduler state must never be delegated writable to ordinary user processes.

---

## Rule 13 — Capability collections have set semantics

If a domain contains multiple capabilities, authorization is existential:

```text
authorize(D, R) iff there exists C in D such that:
    valid(C) and C authorizes R
```

Capability ordering must not change authority.

Adding a capability must not revoke authority granted by another valid capability.

Monotonicity should hold:

```text
Authority(D1) <= Authority(D2)
    implies
Allowed(D1) <= Allowed(D2)
```

unless an explicit deny/revocation mechanism is separately defined.

---

## Rule 14 — A request must be real

A transaction must have a nonzero width and a real operation.

For the current model:

```text
width > 0 and operation != none
```

Zero-length or zero-operation accesses are rejected before range checking.

There is no architectural “empty memory transaction.”

---

## Rule 15 — Fetch, read, and write are distinct operations

Instruction fetch must not be modeled as ordinary data read.

Anka64 should distinguish:

```rust
enum AccessKind {
    Fetch,
    Read,
    Write,
}
```

This enables real execute permission and meaningful W⊕X policy.

---

## Rule 16 — Privilege and authority checks happen before operand effects

The architectural invariant is:

> **Privilege/authority validation precedes all architecturally visible operand access.**

A faulting or privileged instruction must not partially alter state before the fault is recognized.

This is required for precise, restartable faults.

---

## Rule 17 — Faults should be precise and forensic

Protection faults should carry enough information to reconstruct the attempted transaction.

A future fault record should include at least:

```text
agent
domain
privilege
object
generation
offset/address
width
operation
program counter
fault reason
```

Possible reasons include:

```text
NoCapability
WrongPermission
StaleGeneration
InvalidObject
ControlPlaneDenied
ExecuteDenied
OutOfBounds
DeviceAccessDenied
```

---

## Rule 18 — DMA uses the same protection ontology as CPUs

DMA must not bypass CPU protection.

A device receives delegated authority to a buffer/object.

Example:

```text
C_DMA = (O_buffer, g, 0, 4096, {Write})
```

The device may write only through that capability.

This provides IOMMU-like security without inventing a separate protection philosophy for devices.

---

## Rule 19 — Device access itself is capability-mediated

Knowing an MMIO address must not automatically grant device authority.

User-space drivers should receive capabilities for specific device objects or register regions.

This supports:

- user-space drivers,
- fault containment,
- least privilege,
- device isolation.

---

## Rule 20 — Multicore protection must be per transaction

Global bus fields such as:

```text
current_domain
supervisor
```

cannot represent multiple simultaneous CPU cores.

Every request must therefore carry its own access context.

For example:

```text
CPU0: supervisor, kernel domain
CPU1: user, process 7
DMA0: delegated buffer capability
```

may all coexist simultaneously.

---

## Rule 21 — Concurrency must not create authority

The eventual concurrent invariant is stronger than single-core protection:

> **No agent can increase its authority through concurrency.**

In particular, Anka64 must define the interaction between:

```text
authorize transaction
        │
        └── races with ── revoke object
```

The architecture must explicitly choose whether an already-authorized in-flight transaction:

- commits,
- aborts,
- or participates in a generation/epoch protocol.

That choice must then be formalized.

---

## Rule 22 — No transaction may commit under stale authority

A likely target invariant is:

> **No transaction authorized under generation `g` may commit after revocation to `g + 1`.**

unless the architecture explicitly defines grandfathered in-flight transactions.

This is a central future concurrency theorem.

The [threading survey and proposed milestone](#guest-threads-plan) connects these
rules to explicit thread authority, shared-memory ordering and resource ownership.

---

# 7. Secure OS Principles

Anka Secure OS should consume hardware authority explicitly rather than reconstructing it from raw addresses.

## Process creation

Process creation should allocate objects and initial capabilities.

It should not merely assign address ranges.

## Syscalls

Syscalls are controlled transitions into privileged authority.

User code should request authority or services through explicit system calls rather than direct access to kernel state.

## IPC

IPC must answer:

> What authority is transferred with this message?

Authority transfer should be explicit.

## Shared memory

Shared memory is explicit shared authority over an object.

Different participants may receive different permissions.

For example:

```text
Process A: RW
Process B: R
Device C: W
```

## File handles and services

Handles should represent capabilities to objects or services, not merely integer indices without authority semantics.

Guest C programs creating, reading, updating and deleting persistent files are an
explicit future goal. See the [guest file CRUD milestone](#guest-file-crud-plan)
for its authority boundary and planned acceptance; general file CRUD is not yet
implemented by the stored-artifact download and launch path.

## Drivers

Drivers should ideally operate as user-space services holding narrowly scoped device capabilities.

## Process exit

Process death must trigger object lifecycle handling:

- revoke owned objects where appropriate,
- invalidate stale generations,
- prevent late DMA from reaching recycled memory.

---

# 8. Formal Verification Rules

Formal verification is not an afterthought.

The protection architecture should be designed so its important invariants are small enough to state and prove.

## Formal model rule

Important security properties should be **theorems/proof obligations**, not assumptions.

Avoid proving desired behavior by first declaring the desired behavior as an axiom.

## Bitvector fidelity

Machine-level concepts should be modeled using machine-level representations when practical.

For example:

```text
BitVec1
BitVec3
BitVec24
BitVec64
```

rather than abstract mathematical integers or Booleans when the hardware representation itself matters.

## Zero-axiom goal

For core protection invariants, prefer:

```text
definitions
+
proof obligations
```

with no Anka-specific axioms.

## Current proven themes

The Kleis/Z3 protection theories currently establish properties including:

- no authority from an empty capability,
- read does not grant write,
- write does not grant execute,
- stale generations are denied,
- supervisor bypass semantics,
- control-plane denial for users,
- no cross-capability stitching,
- one-past-end denial,
- valid read/write reachability,
- capability attenuation,
- delegation non-amplification,
- denied-transaction noninterference,
- fault recording behavior.

---

# 9. Testing Rules

Every formal property that exposed a real implementation bug should become a regression test.

Every architectural feature should eventually have:

```text
unit test
integration test
hostile/adversarial test
formal invariant
```

where appropriate.

Examples already established include:

- hostile cross-stack write,
- privilege escalation through SR/RTE,
- vector-table rewriting,
- scheduler-state modification,
- protection-domain switching,
- stale capability access,
- capability ordering,
- forged range validation,
- degenerate zero-width request.

---

# 10. Security Model

The system should assume that hostile software knows:

- every opcode,
- every MMIO address,
- every ABI convention,
- every kernel data structure,
- every capability encoding,
- every syscall number,
- every timing behavior that is architecturally observable.

No security property should depend on obscurity.

The attacker may be:

- hand-written hostile code,
- fuzz-generated code,
- compiler-generated code,
- symbolic code,
- LLM-generated adversarial software.

The goal is not to make exploitation difficult.

The goal is to make forbidden state transitions **architecturally impossible**.

---

## Current Host Trust Boundary

The present Anka64 implementation runs as software on a host operating system. Therefore the host is currently part of the trusted computing base. Anka can enforce its architectural rules among modeled agents only so long as the host faithfully executes the emulator/runtime.

Inside the Anka model, requests follow the intended chain:

```text
Core / DMA / Agent
        -> Fabric
        -> Capability and generation checks
        -> Commit or fault
```

But the host sits outside that model. A hostile or compromised host can potentially inspect or modify Anka process memory, patch the emulator, alter generated code, forge device input, bypass a guard, roll back state, or otherwise change execution without Anka being able to observe the violation.

Therefore the current security claim must be stated precisely:

> **Current Anka64 proves/enforces its architecture under an honest-host assumption.**

This does **not** invalidate the internal authority model. It identifies the present lower boundary of enforcement. An additional check inside Anka cannot solve this problem, because a hostile host can bypass the check itself. The enforcement point must eventually move below the host's authority.

A natural progression is:

```text
ordinary host process
    -> confidential VM / TEE
    -> native Anka hardware
```

A confidential-computing environment can protect the Anka runtime from an untrusted host or hypervisor, while Anka continues to protect its own agents from one another. The composition is conceptually:

```text
TEE protects Anka from the host
+
Anka protects agents through explicit authority
```

The strongest realization is native hardware in which every CPU, DMA, or accelerator transaction must pass through the capability fabric before memory commit. At that point a compromised kernel cannot simply skip the authorization function because authorization is below software.

### Envisioned trust anchor

An installation is intended to recognize one explicitly configured trust anchor.
That anchor defines the person identifiers Anka64 accepts; recognition alone does
not grant administration, execution or access to a service. Installation,
workload and execution-instance identity must be bound to scoped authority.

[Phase 10.9](#phase-109-authority) defines the next architectural work;
[DN-72](DESIGN_NOTES.md#dn-72) records the decisions, open assumptions and formal
sequence. No identity protocol, credential encoding or hardware identity scheme
is selected. Earlier consideration of OIDC is not an architectural requirement.

**Hardware direction deferred (2026-10-17).** Native FPGA/hardware realization
is a future research direction, not current implementation work or a prerequisite
for the software “Anka64 is alive” milestone. Its architecture and required
timing/cache proof work are recorded in the following section.

This yields three distinct implementation stages:

| Stage | Security meaning |
| --- | --- |
| Current Anka | Architectural security model under a trusted host |
| Anka in a TEE | Host-isolated realization of that model |
| Anka hardware | Hardware-enforced realization of the model |

The long-term confidential-computing opportunity is therefore not merely an enclave. It is the composition of host isolation, measured/attested execution, and Anka's fine-grained object authority:

```text
capability fabric
+ memory confidentiality
+ measured execution
+ remote attestation
```

The architectural lesson is:

> **A security invariant is only as strong as the lowest layer capable of bypassing its enforcement point.**

<a id="future-fpga"></a>

## Future Native FPGA Realization — Deferred

**Scope decision, 2026-10-17:** preserve native FPGA implementation as a future
direction. No RTL, board bring-up or hardware implementation is being started.
Substantial Kleis specification and refinement work on execution timing,
caches and shared microarchitectural state must precede any implementation.
This direction adds no completion requirement to the current software phases.

**Future-work update, 2026-12-14:** the [RTL implementation plan](docs/RTL_FUTURE_WORK.md)
records SystemVerilog/Verilator bring-up, a small fabric before the native core,
clock-level protocol contracts, differential checking of success and faults,
explicit hardware capacities and early synthesis. It retains this section's
trust boundaries and timing/cache obligations. The native compiler and nano milestone
remain the priority; this update starts no RTL work.

### Native machine and memory organization

The proposed machine contains native Anka64 execution cores, an authority-
enforcing fabric, protected metadata and memory controllers, and eventually
DMA and peripheral agents. An auxiliary host or ARM processor may help load
an image; native execution means the FPGA's Anka64 core executes that image.

The architectural distinction is the separation of **identity, authority and
placement**. Physical RAM and instruction fetch remain, but a raw address does
not confer access to an object. Every participating agent must use the common
fabric enforcement path. Boot, debug and maintenance paths require explicit
trusted controls and cannot provide an unmediated route to object payloads.

This changes the organization of a von Neumann-style machine's addressing and
protection. Conventional machines already have mechanisms such as MMUs and
IOMMUs; Anka64's proposed distinction is object-based access through a common
authority boundary, with physical placement independent of that authority.

| Concern | Conventional address-centered organization | Proposed native Anka64 organization |
|---|---|---|
| Memory reference | Virtual/physical address checked by platform protection | Object identity, generation-qualified authority, bounded offset and operation |
| CPU and device access | CPU and device translation/protection paths | Common fabric obligations for every participating agent |
| Executable publication | Executable mappings and platform W^X controls | Object sealing with separate SEAL authority |
| Movement | Address translation and mapping changes | Placement changes without minting authority |

| Logical memory region | Intended role and boundary |
| --- | --- |
| Object store | Object payloads addressed through object identity and bounded offsets. The fabric checks authority and current generation, then resolves physical placement. Guest code, stacks and application/compiler scratch remain protected objects. |
| Conventional machine RAM | Trusted bootstrap, controller-private scratch and possibly protected metadata backing. Permitted masters and address windows must be defined; this region cannot alias object-store payloads through an unchecked path. |

These are logical trust regions. Separate chips are not required by the
proposal; a shared memory device would need enforced access separation.
Descriptors, capability/domain records, placement mappings and revocation
state belong to protected metadata. On-chip metadata caches with protected
external backing are a possible implementation, not a selected design or a
measured capacity claim.

The object store may use external DDR; it need not fit in FPGA on-chip memory.
Metadata may be cached in BRAM/URAM/registers with protected external backing.
One million objects remains a sizing scenario, not a validated capacity:
descriptor size, capability cardinality, fragmentation, cache misses, bandwidth
and concurrency must be accounted for separately. The Rust Fabric currently
uses software maps and byte-vector backing; two physical RAM controllers are
not an implemented feature of that reference model.

```mermaid
flowchart TB
    CPU["Native Anka64 cores"] --> IN["Trusted requester identity"]
    DMA["DMA and peripheral agents"] --> IN
    IN --> FAB["Fabric: authorize, translate, order and commit"]
    FAB <--> META["Protected authority and placement metadata"]
    FAB --> OBJ["Object-store payloads"]
    META <--> RAM["Restricted conventional RAM"]
    BOOT["Trusted boot and maintenance"] --> FAB
    BOOT --> RAM
```

This diagram identifies trust boundaries, not a final bus or controller design.
Requester identity must come from trusted ingress/execution context, rather
than an untrusted request's claimed domain. The native core must also preserve
protected pointer-kind, return and event-context state; the fabric must preserve
pointer descriptors and pointer-bearing memory-cell state. Reproducing visible
integer bits must not reproduce authority.

Each request must establish trusted requester identity; validate object
lifecycle, generation, capability provenance, permissions, bounds and overflow;
resolve placement; and only then commit an authorized operation. Denial must
produce no prohibited memory effect. Sealing, grants, revocation and movement
must compose with concurrent requests. `Object` deliberately carries no physical
address, while `Capability64` records object, generation, offset, length and
permissions. Current placement uses 4 KiB page-granular contiguous extents;
scatter/gather backing needs its own design and proofs.

### Required Kleis work on timing and caches

Hardware introduces observable behavior beyond architectural return values and
memory contents. A denied access with no architectural memory effect can still
affect a timing observation. Existing software tests and architectural Kleis
gates do not establish hardware timing-channel confidentiality.

The future formal work must cover:

1. **Observer and information-flow model.** Define what each domain can observe:
   latency, completion order, cache effects, faults, counters and contention.
   State permitted public influences and intentional disclosures. Formulate
   timing noninterference by comparing observable traces from executions with
   equivalent public inputs and different protected state.
2. **Cache authority and confidentiality.** Cover data, instruction, descriptor
   and placement caches, including hits, fills, replacement and writeback.
   Bind relevant state to identity, generation and authority context. A cached
   entry cannot bypass a current authority check.
3. **Logical spans and physical transfers.** Specify how cache-line fills and
   wider memory transfers preserve exact logical byte bounds. Co-fetched bytes
   must not become accessible through returned data or forbidden observations.
4. **Cycle-level transaction refinement.** Define acceptance, backpressure,
   authorization, commit, cancellation and response delivery. Include prefetch
   and speculative side effects if those mechanisms are introduced.
5. **Revocation, sealing, retirement and movement.** Define ordering against
   in-flight operations, cached grants, dirty lines and late responses. Specify
   drain/invalidation/revalidation obligations before storage or identity reuse.
6. **Shared resources and additional agents.** Model queues, arbitration,
   coherence, memory-controller contention, multiple cores and DMA. Fairness and
   eventual completion are separate properties from timing confidentiality.
7. **Protected context and lifecycle.** Preserve authority across stalls and
   context switches; define safe reset, boot and debug behavior, including stale
   transactions and residual cache state.
8. **Implementation correspondence.** Relate future RTL traces to the Kleis
   model under stated assumptions. Combine refinement checks with adversarial
   measurements and identify physical effects outside the proved model.

Partitioning, flushing, deterministic scheduling and an initially cache-free
design are alternatives for future evaluation. None is selected or proved by
this roadmap. A cache-free design would still require analysis of arbitration,
queues and memory timing. RTL clock timing closure and security against timing
observations are distinct obligations; no hard real-time guarantee is made.

### Conditional future implementation sequence

If this direction is explicitly resumed, first specify and prove the relevant
Kleis contracts and hostile witnesses. A bounded fabric prototype with small
memory and synthetic agents could then test request/response refinement before
a native core, external memory, DMA or multicore integration is attempted.
Each extension would require its corresponding formal gates, conformance tests
against the Rust reference and physical validation. No hardware schedule,
board selection, clock target or resource utilization is committed here.

The consolidated [DN-70](DESIGN_NOTES.md#dn-70) retains the board discussion,
conditional bring-up stages, demonstration criteria and source-code anchors.
The current software objective is the [nano milestone](docs/NANO_MILESTONE_ROADMAP.md),
with TC138 laptop acceptance complete and the target audit refresh next. The broader hosted/self-hosting chain
and native-hardware acceptance retain their own evidence.


<a id="future-metal"></a>

## Future Apple Metal Execution Backend — Deferred

**Scope decision, 2026-10-26; Metal 4 documentation update, 2026-10-27:**
retain a hosted heterogeneous realization as a future research direction.
No Metal implementation begins here, and this adds no prerequisite to C1-C5
or Phase 10 closure. R1 is accepted on the existing Rust backend.

The proposal is a Metal compute interpreter for existing Anka64 instructions.
CC2 continues to emit Anka64 binaries. GPU buffers represent virtual registers,
PC/flags, protected pointer kinds, saved contexts, object storage and working
RAM. Indexed tables and bounded queues implement the Fabric's identity,
authority, lifetime and placement rules; Rust's BTreeMap is not an architectural
requirement. Guest references remain authenticated object/offset tokens and
cannot become unchecked native GPU addresses. A trusted host bridge handles
external I/O, dispatch and resource admission between bounded execution batches.

Metal 4 supports a broader execution plan than a GPU interpreter alone. One
Anka64 machine can expose the same architectural contracts while its backend
submits suitable work to different M5 engines. The following are documented
platform mechanisms and proposed Anka64 uses, not implemented backend features:

| Interface | Documented execution path | Candidate Anka64 use |
|---|---|---|
| Metal compute / MSL kernels | GPU execution | Bounded interpreter batches and independent Fabric operations |
| Metal 4 tensor operations and Metal Performance Primitives | GPU matrix operations, including M5 GPU neural accelerators | Suitable tensor workloads exposed through an explicit application/service contract |
| `MTL4MachineLearningCommandEncoder` | Packaged Core ML model inference; the system selects an engine such as GPU or Apple Neural Engine (ANE) | Model inference integrated with compute passes and their data dependencies |

The M5 GPU neural accelerators and the separate ANE are distinct facilities.
Apple documents render, compute and machine-learning passes in the same command
buffer, without an intervening CPU round trip between dependent stages. An ANE
model can overlap independent GPU work; barriers still express dependencies.
Models are converted to Metal packages at development time. Automatic engine
selection applies to supported model inference, not arbitrary Anka64 opcodes.
The host CPU remains available for scheduling, I/O and appropriate native work;
backend selection and performance must be measured for each workload.

This documentation establishes no automatic AMX acceleration of capability
checks, rollback or logging, and no ANE implementation of Kleis/Z3 proof search.
Exact authority and lifetime decisions remain obligations of the trusted
implementation. Any proposed accelerator replacement must first preserve those
semantics under an explicit refinement contract.

Metal 4 command buffers do not retain strong references to their resources.
The backend must retain buffers, authority metadata and intermediate heaps
for the complete lifetime of submitted work. Reusable command buffers do not
make their outstanding resources reusable. Submission must pin the exact
allocation/epoch, and completion must match the current job/attempt before
effects are accepted or pins released. A timeout or cancellation request alone
cannot establish drainage, even when the work executes on the ANE.

The first candidate is many independent machine instances with disjoint state.
Compare exact architectural state, effects and faults with the Rust reference,
then measure end-to-end performance including submission and synchronization.
A shared multicore Fabric is a later extension. Parallel instances may improve
throughput; no speedup is claimed for a single sequential CC2 compilation.
Batch size, state footprint, branching and transfer/dispatch overhead need
measurement before selecting a backend. Large independent Fabric operations
are another candidate, without presuming that small local-frame clears benefit.

Required Kleis contracts and hostile witnesses precede implementation:

1. A completed GPU batch refines a valid sequence of Anka64 transitions,
   preserving instruction semantics, events, faults and bounded execution.
2. Every native memory access is preceded by the required authority/lifetime/
   bounds checks; machine-instance payload and metadata remain isolated.
3. Pointer payload/kind publication and shared effects have explicit serialized
   commit rules, with defined ordering across GPU threads and dispatches.
4. CPU/GPU/ANE ownership, resource retention and memory visibility are explicit.
   Unified memory does not grant permission or remove synchronization.
   Cancellation, faults and host process death cannot release or reuse backing
   until outstanding device work is accounted for; partial batches cannot
   masquerade as committed ones. Reject stale completions after allocation,
   process or job reuse.
5. Resource admission, completion identity and failure cleanup are bounded and
   generation-qualified, including queued work, retained buffers and model
   scratch storage. Shared-core/DMA extensions need their own refinement.
6. A mixed-engine dependency graph preserves the specified visibility and
   commit order. Model/tensor results are application data and confer no Fabric
   authority. Any new guest accelerator interface needs its own typed contract.

These are proposed proof obligations, not delivered gates or performance
results. This backend would trust macOS, Metal's compiler/driver, any selected
model runtime and the Apple execution engines used, in addition to the
interpreter. Architectural equivalence would not
establish timing/cache noninterference or a native FPGA implementation. The
future hardware observer model remains a separate obligation.

Official platform references, checked 2026-10-27:
[Metal compute](https://developer.apple.com/documentation/metal/performing-calculations-on-a-gpu),
[Apple GPU storage modes](https://developer.apple.com/documentation/metal/choosing-a-resource-storage-mode-for-apple-gpus),
[resource synchronization](https://developer.apple.com/documentation/metal/resource-synchronization),
[Metal 4 core API and resource retention](https://developer.apple.com/documentation/metal/understanding-the-metal-4-core-api),
[machine-learning passes and engine selection](https://developer.apple.com/documentation/metal/machine-learning-passes),
[inference on the GPU timeline](https://developer.apple.com/documentation/metal/running-a-machine-learning-model-on-the-gpu-timeline),
and [M5 GPU neural accelerators with Metal 4](https://machinelearning.apple.com/research/exploring-llms-mlx-m5).

---

# 11. What Anka64 Should Avoid

Anka64 should avoid inheriting complexity without evidence that the software needs it.

In particular, avoid assuming that the machine must reproduce:

- conventional page-table semantics,
- TLB behavior,
- Unix process semantics,
- omnipotent DMA,
- kernel-only drivers,
- raw-address authority,
- hidden privilege side channels,
- separate CPU and device protection models.

Compatibility may eventually require adaptation layers.

It should not dictate the fundamental architecture.

---

# 12. Design Heuristics

## Prefer explicit state

If a property matters, represent it explicitly.

Examples:

```text
agent
domain
generation
operation kind
object identity
fault reason
```

Do not infer important security state indirectly from unrelated structures.

## Prefer one semantic source of truth

The same definitions should guide:

- CPU behavior,
- bus behavior,
- OS policy,
- compiler assumptions,
- formal proofs.

## Prefer monotone authority

Ordinary delegation should attenuate authority.

Adding unrelated authority should not invalidate existing authority.

## Prefer compositional security

A subsystem should be able to rely on guarantees of the layer below it.

For example:

> If the protection fabric denies a transaction, higher software may assume that ordinary machine state was untouched.

## Prefer demanding clients over decorative demos

A feature is not mature when it produces a pleasing example.

It is mature when an adversarial client depends on its exact semantics and fails safely.

---

# 13. Anka64 Research Questions

Design questions, with current status.

### Implemented

4. **Multicore memory consistency** — Sequential consistency model.  DMA participates through the same capability fabric.
5. **Atomic operations** — XCHG (atomic exchange) authorized through the standard capability mechanism.
8. **Executable authority** — W⊕X enforced structurally: Active ⇒ ¬Execute, Sealed ⇒ ¬Write.  SYS_SEAL transitions Active → Sealed with generation bump.  CALL mints return-stack authority; RET validates it.  Code capabilities are attenuated through `derive()`.
10. **Formal architecture specification (partial)** — Table-driven ISA description (`desc.rs`) is the single source of truth for decoder, assembler, disassembler, and Kleis theory generator.  Compiler backend and full architecture generation remain future work.

### Open

1. **Concurrent authorization and revocation** — What happens if an object is revoked while a memory transaction is in flight?
2. **Physical translation** — How should `(ObjectId, offset)` map to physical memory?  Is a TLB needed?  Can translation caching remain independent of authority?
3. **Capability representation** — How are capabilities made unforgeable in hardware?  Tagged memory, capability registers, object handles plus protected metadata, or hybrid approaches?
6. **Interrupt and exception model** — **Resolved in Phase 9.0.**  Event entry (TRAP, timer interrupt) pushes a protected `EventFrame` containing `return_pc`, `return_privilege`, `interrupts_were_enabled`, and `cause`.  A single `event_return()` primitive consumes the frame, used by both `ERET` (ISA instruction) and `resume_from_trap()` (host-mediated).  Asynchronous delivery: `deliver_pending()` fires at instruction boundaries when `pending_event.is_some() && interrupts_enabled`.  `FabricTimer` is a machine-global instruction-step timer on `Fabric`.  Generation ≠ routing ≠ pending ≠ delivery.  Formally verified: `anka_interrupts.kleis` (7-place Petri net, 6 reachable markings, 4 conservation invariants, 10 safety proofs, 2 falsifiability witnesses).
7. **Device model** — **Substantially resolved through Phase 9.2c.**  A block device demonstrates capability-mediated asynchronous I/O (9.1).  Device capabilities are delegated as narrow, request-local DMA domains derived at submission time from the submitter's authority.  Command slots are bounded (F + O\_wait + O\_dma + C = N\_slots) with generation-qualified handles.  Completion queues are the source of truth; interrupts are level-triggered notifications (L\_dev := C > 0).  Phase 9.2c introduced kind-sensitive device authority (`DeviceRights`, `CapabilitySlotState` as `Free`/`Memory`/`Device` sum type), `SYS_DEV_SUBMIT` with seven-gate preflight, and exact-AuthorityId DMA delegation — the driver presents two handles (device + buffer) and the kernel derives DMA authority from the exact buffer handle's AuthorityId, not from ambient domain privilege.  Phase 9.2d proved composition: a real two-process guest (client + driver) uses SYS\_SEND\_CAP, SYS\_RECV, SYS\_DEV\_SUBMIT, and SYS\_SEND\_KEY to perform isolated device I/O without new mechanism.  Remaining open: user-space interrupt delivery, multi-device routing, device-capability transfer over SYS\_SEND\_CAP.
9. **Capability transfer through IPC** — **Resolved in Phase 9.2b.**  `SYS_SEND_CAP` resolves the sender's handle via the three-condition check (9.2a), derives a child capability from the exact `AuthorityId` into the receiver's domain using `derive_from_authority_id()`, installs it in the receiver's cap table with a fresh `DelegationId`, and enqueues a cap-bearing message -- all atomically after a complete read-only preflight.  The receiver observes the transferred handle via the extended `SYS_RECV` ABI.  Non-amplification: `C_child ⊆ C_source`.  Memory-only scope in 9.2b; device capabilities deferred to 9.2c.

### New (post-self-hosting)

11. **Text and string semantics** — **Resolved in Phase 7.**  `Bytes ≠ UTF8Text`.  UTF-8 string literals are validated at compile time (RFC 3629 scalar-value legality).  Representation: explicit byte length, no NUL termination, immutable R-only literal object.  Validation is a gate (not a transcoder): input bytes = output bytes.  Codepoint count and grapheme count are not tracked; only byte length.  No normalization, escapes, or Unicode identifiers yet.
12. **Host independence** — **Substantially resolved through Phase 8.5.**  The boot contract (`kernel.boot(BootInfo)`) eliminates host-side process construction (Phase 8.0).  ankad is now a native Anka64 supervisor that spawns, waits on, and restarts children using only runtime interfaces — the host boots ankad, then observes a supervisor rather than impersonating one (Phase 8.3).  Phase 8.4 resolved compiler supervision: ankad spawns CC_B as an ordinary supervised process with an explicitly delegated initial environment, requiring no kernel-side compiler awareness.  Phase 8.5 retired all four compiler-integration harnesses (`run_6b4_harness`, `build_ccb`, `run_ccb_harness`, `compile_with_ccb`), routing every compiler process through `run_supervised_compiler` → boot → SYS_SPAWN → SYS_WAIT.  The Linux x86_64 host binary demonstrates that the same Anka64 guest images produce identical architectural behavior on a different host.  Remaining: package the system image.

---

# 14. Long-Term Direction

### Single-source ISA — current state

The table-driven ISA description (`desc.rs`) already generates:

```text
         Anka64 ISA description (desc.rs)
              /       |       \
             ▼        ▼        ▼
         decoder  assembler  Kleis theory
                disassembler  generator
```

### Single-source ISA — target state

The eventual goal is full toolchain generation from one description:

```text
         Anka machine description
          /       |       |      \
         ▼        ▼       ▼       ▼
      decoder  assembler compiler Kleis semantics
             disassembler backend

```

The remaining gap is the compiler backend: the self-hosted compiler currently encodes instructions using its own `enci`/`encr`/`encs`/`encb` functions rather than deriving encodings from the ISA table.  Closing this gap would make the ISA table the single source of truth for all consumers.

---

# 15. Project Identity

Anka is not fundamentally a retrocomputing project.

The MC68000 implementation is a laboratory.

The project is exploring whether a computer architecture can be developed by allowing:

- real software,
- hostile software,
- operating-system requirements,
- compiler requirements,
- peripheral requirements,
- and formal proofs

to shape the hardware model together.

The guiding principle is:

> **Build the software early enough that it can tell you what the hardware should be.**

And the security counterpart is:

> **Design forbidden state transitions so they cannot occur, rather than merely making them difficult to exploit.**

---

# 16. Current Core Rules — Compact Form

For quick reference:

1. **Every architectural feature gets a demanding client.**
2. **Authority, placement, and consistency are separate.**
3. **The full memory transaction is the unit of authorization.**
4. **Denied transactions have no side effects except fault metadata.**
5. **Every bus master is an agent.**
6. **Protection domains are independent of physical CPU cores.**
7. **Capabilities carry authority over named objects.**
8. **Delegation may attenuate authority, never amplify it.**
9. **Authority cannot arise from nowhere.**
10. **Revocation is generation-based.**
11. **Object identity is independent of physical placement.**
12. **Control-plane authority is explicit.**
13. **Mechanism correctness and policy correctness are separate.**
14. **Capability collections have set semantics.**
15. **Zero-width and zero-operation requests are invalid.**
16. **Fetch, read, and write are distinct transaction types.**
17. **Privilege and authority checks precede architecturally visible effects.**
18. **Faults are precise and forensic.**
19. **DMA uses the same authority model as CPUs.**
20. **Device control is capability-mediated.**
21. **Multicore protection state is carried per transaction.**
22. **Concurrency must not create authority.**
23. **Revoked authority must not commit new transactions.**
24. **Security invariants should be proved, not assumed.**
25. **Formal counterexamples become implementation regression tests.**
26. **The architecture assumes fully informed hostile software.**
27. **Build vertically; let higher layers adversarially test lower ones.**
28. **One semantic fact has one authoritative definition.**
29. **Data that names executable code is not authority to transfer control to it.**
30. **A security invariant is only as strong as the lowest layer capable of bypassing its enforcement point.**

---

# 17. Phase 6B Self-Hosting Result

The canonical Anka compiler source is compiled by the bootstrap compiler into CC_B.  CC_B recompiles the same source into CC_C.  CC_B and CC_C are byte-identical.  CC_C passes the permanent semantic compiler corpus.

```text
CC_A(source_CC) → CC_B     (bootstrap seed compiles canonical source)
CC_B(source_CC) → CC_C     (authoritative compiler compiles canonical source)
assert(CC_B == CC_C)        (binary fixed point)
```

### Key facts (as of Phase 6B; see Section 18 for current numbers)

- **42** canonical functions at Phase 6B (46 at the Phase 7 checkpoint)
- **15,030** bytes of canonical source text at Phase 6B (~17 KB at Phase 7)
- **57,176** bytes — fixed-point compiler binary at Phase 6B (63,808 at Phase 7)
- **29** ISA instructions — no expansion was needed for self-hosting
- **Stage-2/stage-3 binary identity** — hard assertion, not advisory
- **22-program permanent semantic corpus** — literals, arithmetic, variables, if/else, while, function calls, recursion, pointer dereference, bitwise, comparisons

### Bugs self-hosting exposed

Self-hosting was the demanding client that exposed two latent bugs:

1. **`encr(0, ...)` — illegal opcode in canonical epilogue**.  Three functions used opcode 0 (illegal) instead of OP_MOV (10) for register moves in the return epilogue.  The code compiled successfully but generated illegal instructions in the grandchild.  The bug only manifested when CC_B's output was executed as real machine code.

2. **Code/data address overlap**.  CC_B (57KB) exceeded TEXT_SIZE (24KB), so loading it at virtual address 0 overlapped with data regions at LAYOUT_SRC (0x6000).  The fix exploited a structural ISA property: CALL and BCC use PC-relative displacements, so the compiler binary is position-independent for code.  CC_B loads at a high virtual base (0x30000) while data regions remain at their canonical addresses.

Both are exactly the class of bugs that self-hosting is designed to find: code paths that were never exercised as generated machine code, and layout assumptions that broke under a real-sized client.

### What self-hosting does not include (resolved in later phases)

- ~~String literals and UTF-8 text facilities~~ → **resolved in Phase 7**
- Unicode identifiers
- Removal of host-side orchestration (loading, sealing, launching)
- Native execution (still requires Rust host)

---

# 18. Current Implementation Facts

Real public hosted boot, fresh-process restart and revoked-run denial passed on
the laptop after explicit runtime succession. The latest full library gate is
2,202 passed / zero failed / 22 ignored. The observation-expiry repair/evidence update and earlier runtime/operator/RM118
work are merged by developer confirmation. See
[accepted evidence](docs/ACCEPTANCE.md#hb117-live-accepted). Historical checkpoints
below retain their named revision and scope.

**Historical foundation checkpoint (2026-11-28):** Phase 10.8 and the earlier stored live-launch
milestone are accepted and merged. RR110's bounded independent guest/service
restart is now accepted on the developer Mac: **14 focused tests in 4.21s** and
its separately selected **real CC2/typed-socket/NIC/file witness in 92.13s**.
The formal gate passed **234 positive / 192 explicit hostile disproofs**.
After correcting the GD110 test's one-nanosecond constructor race with the
existing test-only expiry hook, the full release library suite passed
**1,949 tests, 0 failed, 20 ignored, 0 measured, 0 filtered out in 317.84s**.
The 20 ignored tests are not claimed as run by that suite. The user subsequently
confirmed that RR110 was merged to `main` on 2026-11-19. The subsequent SC110
checkpoint is accepted on the laptop: 146 positive / 146 hostile formal witnesses,
15 focused tests, **1,964 passed / 0 failed / 20 ignored in 267.06s**, and separately
passing real guest-download, stored-launch and restart witnesses. Original and
comparison profiles are reviewed: median rebuild and whole restart workload times
fell 19.8% and 17.6%. See [evidence and limitations](PERFORMANCE.md#sc110-accepted-results).
The developer confirmed profiling/SC110 and then KC110 preflight merged to `main`.
KC110 acceptance includes 201/201 formal witnesses, 40 Python checks, the Rust
binary build and all 14 real Keycloak cases. See the
[identity boundary](#keycloak-adapter-boundary). The developer has confirmed
[SA110 serialized current authority](#serialized-current-authority): 185 positive
witnesses and 185/185 explicit hostile disproofs. The bounded Rust coordinator and
33 focused tests passed on the laptop. SA110 and AC110 are accepted and merged
by user confirmation; AC110 passed its 15 focused Rust tests and real Podman probe.
The SA110/AC110 checkpoint full suite passed 2012 tests, with 0 failures and 20 ignored.
The [LG110 contract](#local-grant-contract) separates external identity
evidence from locally controlled grants; AC110 remains an administrative test harness.
LG110/LA110 and LT110 are accepted and merged. LK110 subsequently passed all ten
real Keycloak/holder/grant/CC2/socket/NIC/file/E11 cases and is merged to `main`
by developer confirmation (2026-11-28). BR110 hosted readiness is also accepted
and merged. IE110's formal contract is merged in PR #48; its hosted owner and
candidate inspection subsequently passed laptop acceptance and is now merged by
user confirmation (2026-12-01).
The latest full release library suite passed **2,198 tests, 0 failed, 22 ignored
in 271.53s**. SU115–HB117 is merged: provider checkpoints, exact live enrollment
publication, full-width boot identity and current one-use machine admission are
connected. Real public enrollment committed; successful boot/restart/revocation subsequently passed;
see [current evidence](docs/ACCEPTANCE.md#hosted-live-connection). Earlier IE110 inspection
and [LK110 guest/file acceptance](docs/ACCEPTANCE.md#lk110-laptop-acceptance) remain
separate historical results, not acceptance of the new public boot command.


The accepted persistence chain covers AS110/CS110 file custody and receipt
binding, AT110/AG110 guarded transfer, GA110 guest upload, AR110 bounded reads,
GD110 charged private download, SR110 fresh live execute admission and RR110
restart composition. The restart witness persists a precompiled pump and target,
drops the original compiler/lineage, and runs the retained target to exit 42
after service-only, guest-only and combined restarts. Current boot/read/execute
evidence remains distinct from validated bytes. Ordinary launch preserves the
durable boot record and selection; service-only restart preserves the surviving
peer's exact charge and state.

The completed storage/authority milestones are listed in the [current checkpoint](README.md#current-checkpoint--hosted-boot-implementation-delivered).
Remaining deployment work is current enrollment publication, independently retained
recovery/attempt state, final boot admission and the broader hostile audit.
The bounded restart adapter does not replace whole-machine boot or supply
production credentials/external nonrollback freshness. General guest file CRUD,
concurrent peer scheduling and distributed storage are outside this acceptance.
The [DN-71 status table](DESIGN_NOTES.md#dn71-status) and its
[final evidence](DESIGN_NOTES.md#phase-108-final-evidence) preserve historical
10.8 closure. [DN-72](DESIGN_NOTES.md#dn72-status) and the
[RR110 record](DESIGN_NOTES.md#stored-restart-runtime) own current persistence
acceptance. Older dated counts below are historical, not additional current passes.

| Property | Status |
|----------|--------|
| ISA | Single-source instruction descriptions, including byte and protected-pointer operations; see `src/anka64/desc.rs` |
| Self-hosted compiler | Exact CC2_1 == CC2_2 fixed point; CC_B == CC_C remains the bootstrap foundation |
| CC_A (bootstrap seed) | 45 functions, frozen at Phase 7.3 semantics |
| Current CC2 witness | Accepted lineage witness: CC2_0 = 168840 bytes; exact CC2_1 = CC2_2 = 191576 bytes; entry 188888 (confirmed again by the RR110 witness). Protected producer images are separate artifacts. |
| CC2 source | `userspace/system/compiler/ankacc2_stage3.c` and protected producer `ankacc2_abi2.c` |
| Regression evidence | Latest reported full suite: 2202 passed, 0 failed, 22 ignored in 255.21s for the observation-repair candidate; real public boot/restart/revocation acceptance passed. Repair/evidence merge was confirmed by the developer on 2026-12-06. Earlier HB117 checkpoint: 2198/0/22 in 271.53s. Historical IE110 suite: 2128/0/22 in 270.84s. LK110 ten-case real witness passed separately and is merged. Historical SC110: 1,964 passed, 0 failed, 20 ignored in 267.06s; 15 focused cases and separately selected real GD110/SR110/RR110 witnesses passed (70.30s/69.50s/69.53s). Historical RR110 real witness: 92.13s. Historical final 10.8 acceptance: 1628 ordinary library tests passed, 15 ignored guest witnesses explicitly passed, complete Cargo suite passed; formal sweep: 48 pairs, 4467 positive witnesses and 3664 explicit hostile disproofs. See DN-71 for scope and input digest. |
| Protected modules | Typed separate compilation, exact interface evidence, guest linking, ordered dependency receipts and separately authorized protected execution accepted, including heap-list and stale/bounds denial witnesses. |
| Module formal gate | Included in the final 48-pair sweep; per-theory counts and development history are retained in DN-65 through DN-71. |
| Shared allocation and compiler resources | Shared protected allocation/free, C malloc/free, post-malloc review and R1 local initialization accepted. C1–C5 resource growth, charged preprocessing/link/run storage, retained publication and concurrent compiler/rebuild jobs accepted within configured profiles. |
| Allocation A2.3 | Fixed charged metadata, private Fabric attachment, full backing initialization, closure, exact work accounting, worker recovery, retirement, scrub and safe reuse. Process-private heap DMA/export remain outside this profile. |
| Residual-data isolation | New private lifetimes must receive initialized bytes and no inherited pointer kinds before authority publication. A2.3.2 private heap initialization is developer-accepted; A3 guest heap publication and zeroed reuse are accepted. R1's formal pair and full-frame byte/tag initialization runtime are developer-accepted, including fresh/reused C locals and typed nulls (DN-71). |
| Protected application ABI | Metadata-bearing pointers, checked arithmetic, local-frame lifetimes, protected calls/spills and event-context save/restore |
| Typed I/O | Protected-buffer console I/O, process-owned input and incarnation-bound typed socket copy boundary. |
| Toolchain artifacts | Guest preprocessing, AOM emission, static linking, separate admission/publication/execution authority and ordered dependency receipts |
| Networking | Bounded rebuilt packet/TCP/socket/HTTP path serves `/alive` through the virtual NIC. General TCP, host-network deployment and external requester authentication are not established by 10.8. |
| Multicore | Existing emulator SC + XCHG support; A3 malloc acceptance covers serialized guest interleavings, not a native SMP allocation refinement |
| DMA | Protected fabric agent, narrow request-local delegation |
| W⊕X | Implemented (Active ⇒ ¬X, Sealed ⇒ ¬W) |
| Protected CALL/RET | Implemented (return-stack authority) |
| Table-driven ISA | Decoder, assembler, disassembler, Kleis generator |
| Interrupt architecture | Multi-source pending (P\_timer, P\_device), bounded-service arbiter |
| Block I/O | Async capability-mediated: 2-slot controller, completion queue, level-triggered |
| SYS\_BLOCK\_READ | Suspended syscall continuation via EventFrame + IoWait |
| I-format immediates | fits\_imm18() — assembler and compiler share single range predicate |
| Capability table | Per-process 16-slot, generation-qualified handles, AuthorityId-backed |
| Capability transfer | SYS_SEND_CAP: atomic preflight-then-commit, kind-sensitive memory/device authority and DelegationId provenance; transfer lifetime differs from dependent delegation or a loan. |
| Device authority | Kind-sensitive cap slots (Memory/Device sum type), DeviceRights, per-domain device-authority collection |
| SYS\_DEV\_SUBMIT | Exact-handle device syscall: seven-gate preflight, exact-AuthorityId DMA delegation, DelegationId propagation |
| IPC | SYS\_SEND (legacy PID), SYS\_SEND\_KEY (ProcessKey), SYS\_RECV (extended: tag + cap + sender) |
| Mailbox bound | MAX\_MAILBOX\_SIZE = 16, enforced by all producers |
| Host trust boundary | Still present (honest-host assumption) |
| UTF-8 text literals | Implemented (RFC 3629 compile-time validation) |
| SYS_WRITE | Buffer-based, capability-checked, output-atomic |
| Literal authority | Immutable R-only, two-ended image allocator |
| Bootstrap development model | CC_A frozen; new features via canonical source + CC_B |
| Boot contract | `kernel.boot(BootInfo)` establishes runtime root authority from trusted boot state. RR110 composes T2/BootLatch with a private accounted guest. Merged SU116/HB117 connects exact enrollment, one-use machine authority and public hosted boot; real laptop boot/restart/revocation acceptance passed. Native boot and broader Phase 10.9 work are separate. |
| Shared process primitive | `prepare_process()` used by boot, SYS_EXEC, and SYS_SPAWN |
| Process lifecycle | SYS_SPAWN (R1-R8) / SYS_WAIT with capability-shaped authority |
| Initial environment | SpawnGrant (authority) ≠ SpawnMap (placement) ≠ SpawnLayout (process structure) |
| Process states | Running, Zombie, Free, Retired (non-wrapping generations) |
| Reclamation | Atomic collect/reclaim: domain, objects, extents, metadata |
| Extent reuse | Scrubbed physical stack/trap extents returned to pools |
| Orphan termination | Depth-first recursive on parent death |
| Slot reuse | Free slots reused with advanced generation, fresh PID |
| Supervision | ankad: native Anka64 supervisor (boot → spawn → wait → restart → all compiler paths) |
| System image | Declarative boot manifest: encode → decode → load_into(Fabric, phys_base) → kernel.boot() |
| Steady-state conservation | 100-cycle resource fixed point verified |
| Formal lifecycle model | Kleis Petri net: 3 P-invariants, cycle closure, 26 properties |
| Linux x86_64 host binary | Historical Podman checkpoint: 440/440, stripped ELF, ~649 KiB; not a current-suite total or native Anka64 hardware result |

---

## Closing

The 68000 prototype served its main purpose: it forced the project to encounter real architecture rather than hypothetical architecture.

Anka64 preserved the lessons that survived those encounters and discarded the historical constraints that did not.

The self-hosting result (Phase 6B) demonstrated that the 29-instruction ISA is already expressive enough for a nontrivial self-hosted software stack: recursion, variables, pointers, control flow, calls, syscalls, code generation, and a self-reproducing fixed-point compiler.

Phase 7 demonstrated that the self-hosted compiler can evolve semantically (UTF-8 validation, buffer I/O) without expanding the ISA or modifying the bootstrap seed.  The canonical compiler is now the authoritative compiler; CC_A is a frozen seed sufficient to construct it.

Phase 8.0 established the boot contract: the host creates the machine, Anka creates the process.  The test `p80_boot_return_42` proves the boundary — it boots and runs a process without the test ever constructing an Anka64Core.  13 hostile boot descriptor tests verify that invalid descriptors are rejected without corrupting kernel state.

Phase 8.2 established capability-shaped process lifecycle: `SYS_SPAWN` creates a child and returns a `LifecycleHandle` — the only authority to observe that child's termination.  A name (PID) is not a capability (DN-8, Rule 8).

Phase 8.3 closed the refinement chain from formal specification through implementation to empirical steady-state validation.  A Kleis Petri-net model established lifecycle uniqueness, extent conservation, and cycle closure as provable invariants.  The kernel implementation separated five distinct concepts (PID, slot, ProcessKey, lifecycle authority, physical placement), centralized all death transitions through `finish_process()`, terminated orphans depth-first, and reclaimed process-owned resources atomically.  ankad — a native Anka64 supervisor — demonstrated that ordinary process orchestration occurs inside Anka, not on the host.  The decisive result: after warm-up, 100 consecutive restart cycles produce zero resource drift — `next_phys`, domain count, object count, and process table size all remain constant while incarnation identity advances monotonically.  The formal model predicted cycle closure; the implementation confirmed it holds over sustained operation.

The Linux x86_64 portability seal confirmed identical behavior on a different host:

```text
440/440 macOS = 440/440 Linux x86_64
```

The same Anka64 guest images, the same Petri-net invariants, the same steady-state conservation — under a different host executable on a different operating system.

Phase 8.4 extended `SYS_SPAWN` to accept an explicitly delegated initial environment and proved that the self-hosted compiler is an ordinary supervised service.  The canonical ABI now consumes R1–R8:

| Register | Purpose |
|---|---|
| R1 | code_addr |
| R2 | code_size |
| R3 | lit_start |
| R4 | grant_table_addr (ignored when R5=0) |
| R5 | grant_count |
| R6 | map_table_addr (ignored when R7=0) |
| R7 | map_count |
| R8 | layout_addr (0 = default ProcessLayout) |

Three distinct concepts compose the initial environment:

- **SpawnGrant** = initial authority (what the child may access)
- **SpawnMap** = initial placement (where delegated objects appear in child virtual space)
- **SpawnLayout** = process structure (where code, stack, and trap handler reside)

A map never creates authority; every map must be covered by a corresponding grant.  All descriptor validation occurs transactionally before any child resources are allocated — failure is cheap and leaves no partial state.  Once a register acquires syscall meaning, callers must initialize it deliberately at every call site; stale caller state is not part of the ABI.

The decisive Phase 8.4 result: ankad boots as init, constructs SpawnGrant/SpawnMap/SpawnLayout descriptors on its own stack using SP-relative addressing, and calls `SYS_SPAWN(R1–R8)` to launch CC_B with source=R, output=RWS, workspace=RW.  CC_B compiles `int main() { return 42; }`, seals its output, `SYS_EXEC` runs the compiled child, and ankad observes `Exited(42)` via `SYS_WAIT`.  No kernel change was required — the compiler became an ordinary client of the same mechanisms used for general process creation.  The ownership result confirmed the Phase 8.3 resource semantics under delegation: CC_B's process slot is reclaimed to Free while the delegated source, workspace, and output objects survive, because authority held by an incarnation is not resource owned by that incarnation.

Phase 8.5 retired the last host-side compiler construction paths.  `run_6b4_harness`, `build_ccb`, `run_ccb_harness`, and `compile_with_ccb` now delegate to a single `run_supervised_compiler` helper that boots ankad and uses `SYS_SPAWN`/`SYS_WAIT` to execute every compiler invocation.  The closure invariant: compiler/system integration tests ∩ host-side process construction = ∅.  The host still constructs executable artifacts (AST → code bytes); Anka constructs every compiler process.  ankad preserves the structured `SYS_WAIT` result (tag in R10, detail as exit code), so the host can distinguish normal exits from faults without consuming `byte_output`.  The parent-side compiler mapping always uses `SUPERVISOR_COMPILER_VADDR = 0x30000`, while `SpawnLayout.code_vaddr` is parameterized: 0 for CC_A, `CCB_CODE_BASE` for CC_B.

Phase 8.6 packaged the entire initial software object graph as a declarative system image — a deterministic byte stream that the host loads into a Fabric and boots without manually constructing the trusted object graph.  A system image is a boot construction manifest, not a runtime snapshot, filesystem image, or machine configuration.  It carries logical objects, their initial bytes/state, boot authority, and virtual placement.  The host-side loader resolves image-local identity (`ImageObjectRef`) into runtime identity (`ObjectId`) and chooses physical placement; `kernel.boot()` remains the single authority on boot semantics.

Six concepts remain distinct throughout the load path:

- **name** — diagnostic metadata, never identity
- **ImageObjectRef** — image-local index into the object table
- **ObjectId** — runtime identity within a single machine instance
- **authority** — capabilities derived from boot grants
- **virtual placement** — ABI-level addresses in boot maps
- **physical placement** — host-chosen, image-independent

The decisive Phase 8.6 test encodes one image, decodes it, and loads it into two independent machines at different physical bases (0x100000 and 0x300000) with deliberately different ObjectId mappings (a pre-allocated dummy object shifts IDs in machine B).  Both machines boot ankad → CC_B → compiled program → 42.  Same image bytes, different physical placement, different runtime ObjectIds, identical architectural behavior.

`Permissions::from_bits_checked(u64)` is now the single authority for valid permission bits, replacing the previous `VALID_PERMS_MASK` constant.  The wide `u64` parameter prevents silent truncation when validating the SPAWN ABI's native register-width permission field.  The ankad supervisor program has a single authoritative source in `ankad.rs`, used by both the test helper and the production image builder.

Phase 9.0 introduced architectural interrupts and asynchronous event delivery — the first feature of Chapter 9 (Anka64 as an independent architecture).  The design was formalized first in a Kleis/Z3 Petri-net model (`anka_interrupts.kleis`: 7 places, 6 reachable markings, 4 conservation invariants, 10 safety proofs) before any Rust code was written.  The implementation followed the formal model without deviation.

The interrupt architecture introduced three new architectural concepts without expanding the ISA:

- **EventFrame** — protected event-entry record (return_pc, return_privilege, interrupts_were_enabled, cause).  TRAP and interrupt delivery push frames; a unified `event_return()` consumes them.  ERET on an empty stack faults (INT-5).
- **deliver_pending()** — generic architectural gate: if `pending_event ∧ ¬masked`, push EventFrame, enter Supervisor, mask, redirect to trap_vector.  Cause-agnostic (FRAME-UNIFIED-1).
- **FabricTimer** — machine-global instruction-step timer on Fabric.  Knows only how to count and say "I fired."  Generation ≠ routing ≠ pending ≠ delivery.

The machine sequencing rule is:

> Before any instruction fetch, if P ∧ ¬M, delivery gets first refusal.

This handles both post-commit delivery (timer fires after instruction) and post-event_return delivery (pending event preserved through ERET).  Committed instructions tick the timer; faulted instructions do not (INT-6).

The decisive Phase 9.0 test: two infinite-loop processes, each incrementing a counter in its own data memory, preempted by the architectural timer (period 10).  After 200 scheduler rounds, both counters are > 0 (A = 666, B = 666).  The only cause of context switching is the architectural timer path — the host-loop quantum is set to 100,000 (never reached).

The system-image compatibility gate also passed: all 10 Phase 8.6 system-image tests run unchanged on the new event architecture.  Same image + improved machine = same software behavior, confirming that machine state (EventFrame, pending_event, interrupts_enabled) is correctly separated from image state.

Phase 9.1 introduced asynchronous capability-mediated block I/O — the second demanding client of the Chapter 9 event architecture.  The block device was chosen because it attacks every part of the architecture simultaneously: Fabric transactions must span 512 bytes (not just ISA widths), DMA authority must be delegated narrowly and revocable, completion and notification must be separated, multiple interrupt sources must coexist without starvation, and asynchronous identity must survive across the time gap between request submission and completion.

The design was again formalized first (`anka_block_device.kleis`: 2-slot Petri net, 63 properties, 3 falsifiability witnesses).  Before formalization could even begin, the block-device client exposed a Fabric transaction-span bug — authorization was based on ISA width while commitment used payload length — forcing a Fabric hardening phase (9.1-pre) that introduced byte-span authority, an all-or-nothing precommit gate, and checked arithmetic throughout.

The implementation layered five independent concerns: BlockStorage (bytes), BlockController (slot lifecycle and DMA orchestration), Fabric DMA (narrow delegation), multi-source interrupt architecture (independent pending bits with bounded-service arbitration), and kernel integration (level-triggered routing, generation-qualified waking, EventFrame-based syscall continuation).

The decisive test runs a guest program that issues `SYS_BLOCK_READ`, blocks with its syscall EventFrame outstanding while another process executes, receives a device interrupt on DMA completion, undergoes double identity validation (RequesterKey + RequestHandle), resumes via `event_return()`, and verifies all 512 bytes of the DMA buffer word-by-word through its own address space.  Two independent observation paths — guest loads and host physical reads — agree on the result.

A secondary discovery: the block-device test pushed guest buffer addresses beyond the MOVI signed 18-bit immediate range, exposing a silent aliasing bug in the assembler and compiler.  The fix established a shared `fits_imm18()` predicate as the single definition of representability, preventing any code-generation layer from silently manufacturing a different immediate than the programmer requested.

One known limitation was explicitly recorded: the device clock advances only on committed instruction boundaries, so all-processes-blocked-on-I/O produces deadlock.  This is a named architectural pressure point, not a bug to be silently worked around.

### Stage 22 -- Capability-table architecture and protected naming (Phase 9.2a)

Phase 9.2a established the per-process capability table, the naming relationship between user-space handles and Fabric authority, and the resolution and drop semantics that make capabilities a protected interface rather than a raw data structure.

The central architectural contribution is three-condition resolution.  A `CapabilityHandle` resolves to authority iff:

1. The handle's generation matches the slot's current generation (name currency).
2. The backing `AuthorityId` still exists in the Fabric domain (authority currency).
3. The object's generation has not been advanced by revocation (object currency).

These three conditions are independent.  Each tracks a different lifetime.  Together they realize the relationship:

```text
AuthorityId-backed cap-table authority  <=>  valid protected cap-table name
```

`AuthorityId(u64)` is a monotonic, never-reused identifier that distinguishes independently installed capabilities even when they are structurally equal (same object, offset, length, permissions).  This is the decisive design property: `drop(H1)` removes exactly the authority named by H1, not a structurally equal twin.

Handle generation advancement uses `checked_add(1)`, not `wrapping_add(1)`.  When a slot's generation reaches `u32::MAX`, the slot is retired and never reused.  AuthorityId allocation uses the same checked pattern on its `u64` counter.  Neither counter can wrap.  A stale handle can never become current through wraparound resurrection.

`SYS_CAP_DROP` uses a complete preflight: handle valid, AuthorityId exists in Fabric, and slot is recyclable (generation < `u32::MAX`).  Both the cap-table slot and the Fabric authority entry are removed only after all conditions pass.

The entire phase was driven by formal-first methodology: all "correspondence holes" (non-atomic install, missing three-condition check, generation wraparound, non-recyclable drop, retired-slot reuse) were discovered by comparing the Rust implementation against the Kleis specification, not against the test suite.  Every hole became a hostile witness test.

584/584 tests; 29 instructions.

### Stage 23 -- User-space capability-mediated transfer (Phase 9.2b)

Phase 9.2b implemented atomic runtime capability transfer between live processes.  This is the architectural answer to research question 9 ("How does the kernel prove that transferred authority was possessed by the sender?").

Three new syscalls:

- `SYS_SEND_CAP` (11): Atomic capability transfer with checked ABI decode, preflight-then-commit transaction shape, and Memory-only scope restriction.
- `SYS_SEND_KEY` (12): ProcessKey-addressed ordinary send, replacing PID-addressed SYS_SEND for the 9.2 protocol.
- `SYS_RECV` (4): Extended return ABI (R0=value, R1=tag, R2-R5=cap handle and sender ProcessKey).

The transfer transaction has a strict preflight-then-commit structure.  The preflight is a sequence of read-only gates:

```text
gate 0:  decode ABI exactly (u32::try_from, Permissions::from_bits_checked)
gate 1:  destination ProcessKey is current
gate 2:  source handle fully resolves (three-condition)
gate 2b: source is ObjectKind::Memory only
gate 3:  child is a valid attenuation of source
gate 4:  receiver has an allocatable cap slot
gate 5:  mailbox has capacity (MAX_MAILBOX_SIZE = 16)
gate 6:  both AuthorityId and DelegationId spaces have room
```

Only after all gates pass does the commit phase execute: allocate identities, derive into destination domain from the exact source AuthorityId, install in receiver cap table with DelegationId, and enqueue the message.  Preflight rejection consumes no identities.  Unexpected commit failure may burn monotonic identities but cannot leak authority, handles, or messages.

`DelegationId { client: ProcessKey, driver: ProcessKey, incarnation: u64 }` is structured provenance stamped on each transfer.  The Kernel owns DelegationId allocation (because it contains ProcessKeys); the Fabric owns AuthorityId allocation (because it identifies domain entries).  A fresh DelegationId is the identity of the immediate transfer event, not inherited provenance.

`ProcessKey` was moved from `os.rs` to `state.rs` as a neutral generation-qualified identity type, enabling `DelegationId`, `Message`, and future block-request metadata to reference it without circular dependencies.

Cross-domain derivation uses `derive_from_authority_id()`, which locates the source capability by exact AuthorityId rather than structural equality.  This preserves the identity discipline from Phase 9.2a: value-equal twins are never confused during transfer.

The extended `SYS_RECV` returns a unified message envelope.  There is no SYS_RECV_CAP -- capability transfer is message metadata, not a separate IPC channel.  Installation occurs at send time; receive merely reveals the committed handle.  A handle may become stale between send and receive if the underlying object is revoked; this is defined behavior (capabilities do not pin objects).

The ABI treats syscall registers as untrusted input.  Every narrow field uses `u32::try_from()` to reject high-bit aliasing (`0x1_0000_0001` cannot silently become 1).

The entire 9.2 protocol is generation-qualified: SYS_SEND_CAP, SYS_SEND_KEY, and SYS_RECV all use ProcessKey semantics.  Legacy SYS_SEND (PID-addressed) is preserved only for old tests.

616/616 tests; 29 instructions.

### Stage 24 -- Device capability and kind-sensitive authority (Phase 9.2c)

Phase 9.2c introduced kind-sensitive device authority and `SYS_DEV_SUBMIT` — the first user-space-mediated device syscall.  The architectural thesis: the exact two handles presented by the driver are the only authorities that can justify the accepted request.  No ambient authority may rescue a deficient handle.

The central design decision is kind-sensitive capability representation.  `CapabilitySlotState` is now a sum type: `Free`, `Memory`, or `Device`.  Memory authority carries `Permissions` (R/W/X/S); device authority carries `DeviceRights` (SubmitRead, future SubmitWrite).  Illegal combinations such as executable devices or SubmitRead memory are structurally impossible.  `ResolvedCapability` is similarly restructured.

Device authority has its own Fabric collection (`Vec<DeviceAuthorityEntry>` per domain), separate from memory capabilities because their protected fields differ.  `AuthorityId` uniqueness is enforced across both collections within each domain.  Kind boundaries are enforced positively: memory paths require `ObjectKind::Memory`, device paths require `ObjectKind::Device`.

`SYS_DEV_SUBMIT` (syscall 13) takes two handles: a device handle (`H_d`) with SubmitRead rights, and a buffer handle (`H_b`) with Memory WRITE permission.  The preflight is a seven-gate sequence including checked ABI decode, IoWait exclusion, device binding validation, kind-correct resolution of both handles, and provenance verification.  DMA delegation uses `delegate_dma_span_from_authority_id()`, which derives the DMA span from the exact authority entry named by the buffer handle's AuthorityId — not from ambient domain search.

`DelegationId` propagation: the syscall copies the buffer handle's `delegation_id` into `BlockRequest` and `BlockCompletion`.  9.2c propagates provenance; it never creates it.  A request-metadata consistency invariant ensures `source_authority_id = None => delegation_id = None`, preventing the ambient path from carrying asserted provenance.

Device objects have identity without physical placement: Active with a zero-size span, consuming no physical memory.  The device-to-controller binding is one-shot and generation-qualified.

The centerpiece test proves the exact-authority chain: a driver holds a READ-only buffer handle alongside an ambient WRITE capability over the same span.  `SYS_DEV_SUBMIT` fails.  This demonstrates `H_b → A_b^exact → A_DMA`, not `H_b → ambient domain → A_DMA`.

Legacy `SYS_BLOCK_READ` remains unchanged: kernel-mediated, ambient-domain delegation, no device capability required.

635/635 tests; 29 instructions.

### Stage 25 -- Client-driver-device composition (Phase 9.2d)

Phase 9.2d proved that the 9.2a-c mechanisms compose into a working isolated user-space device driver — without new mechanism, new syscall, or kernel code change.

The decisive test uses two real Asm64 guest programs.  A client program writes sentinel values, delegates a narrow 512-byte WRITE capability to a driver via `SYS_SEND_CAP`, polls `SYS_RECV` for completion, and verifies the DMA data plus sentinel integrity.  A driver program polls `SYS_RECV`, extracts the client's ProcessKey and transferred buffer handle, invokes `SYS_DEV_SUBMIT` with its own pre-provisioned device capability plus the received buffer handle, blocks in IoWait, resumes on device completion, sends a generation-qualified completion message to the exact client incarnation via `SYS_SEND_KEY`, and exits.

The authority chain:

```text
A_DMA ⊆ A_driver_buffer ⊆ A_client_buffer
```

Device authority is an independent conjunct — it cannot substitute for the transferred buffer authority, and ambient driver memory authority is not an input to the exact-presented-authority composition gate.

A formal Kleis composition theory (`anka_driver_composition.kleis`) was derived before any Rust test, establishing 9 composition properties and 4 falsifiability witnesses from existing 9.2a-c predicates with no new axioms.  Z3 confirms all 9 intended properties and rejects all 4 false witnesses.

The hostile composition suite attacks the joins between layers: driver cannot submit without client's buffer (mechanism ordering), client never acquires device authority (COMP-6), DelegationId flows end-to-end from SEND_CAP into the accepted block request (COMP-5), authority postconditions after completion + CAP_DROP (COMP-8), ambient WRITE cannot rescue a READ-only transferred handle (FALSE-COMP-2), CAP_DROP after request acceptance does not cancel DMA (COMP-7), stale client incarnation is rejected by completion SEND_KEY, and the non-amplification chain holds through the narrow transferred handle.

The composition path uses exactly four existing syscalls: SYS_SEND_CAP, SYS_RECV, SYS_DEV_SUBMIT, SYS_SEND_KEY.  No new mechanism was needed.

644/644 tests; 29 instructions.

Through self-hosting, capabilities, multicore, W⊕X, protected calls/returns, process lifecycle, formal Petri nets, reclamation, a genuine supervisor, an explicitly delegated initial-environment ABI, a compiler managed by Anka rather than merely running inside it, zero host-fabricated compiler processes, a declarative system image, architectural interrupts with preemptive multitasking, asynchronous capability-mediated block I/O with suspended syscall continuations, atomic inter-process capability transfer with structured provenance, kind-sensitive device authority with exact-handle DMA delegation, and now a fully composed client-driver-device user-space driver system, the ISA still has not demanded instruction 30.  Twenty-nine instructions.  644/644 tests.  The software keeps asking for better abstractions rather than instruction proliferation.

### Stage 26 -- Blocking IPC, idle progress, and PeerDied causal barrier (Phase 9.2e)

Phase 9.2e added blocking exact-peer IPC (`SYS_RECV_WAIT`, syscall 14), autonomous idle I/O progress, and quiescence-gated `PeerDied` with a formal causal barrier.

The central question was temporal composition: what happens when every guest process is blocked and only autonomous DMA remains?  The prior scheduler's "all exited ⇒ stop" rule was incorrect in the presence of request-local DMA authority that outlives its submitting driver.

The scheduler became a four-phase selector: Resolve (drain completions, reevaluate RecvWaits, wake waiters), Run (schedulable guests), Idle (advance block controller without ticking the timer), Stop.  These phases are exhaustive and mutually exclusive.  `is_schedulable()` consolidates all three scheduling blockers (`waiting_on`, `io_wait`, `recv_wait`) under one predicate.

All three message producers (`SYS_SEND`, `SYS_SEND_KEY`, `SYS_SEND_CAP`) route through a single `deliver_message()` with three delivery modes: Direct (bypasses mailbox into RecvWait), Enqueue, Full.  Direct delivery requires a live Running destination with a matching RecvWait.

`PeerDied` is gated by pair-level quiescence: `has_nonterminal_pair_request(client, driver)` scans Waiting, DmaReady, and DmaInFlight slots using ProcessKey pair matching (ignoring DelegationId incarnation).  The death predicate is incarnation-based: a generation mismatch means the awaited incarnation was reclaimed, so knowledge of death survives recycling.  Only Running clients receive PeerDied delivery.  `reevaluate_recv_waits()` runs after every completion drain.

The causal barrier established:

```text
PeerDied(C,D) ⇒ no accepted nonterminal work attributable to (C,D)
                 can subsequently mutate client-visible DMA state.
t ≥ t_PeerDied ⇒ M_target(t) = M_target(t_PeerDied).
```

Two decisive guest-level composition tests demonstrate the architecture:

1. **Blocking composition** (`p92e6`): Client delegates buffer via `SYS_SEND_CAP`, then blocks with `SYS_RECV_WAIT(driver)`.  Driver receives cap, submits I/O, enters IoWait.  The four-part all-blocked state (`RecvWait ∧ IoWait ∧ AutonomousIO ∧ ¬Runnable`) is explicitly witnessed.  Idle progress advances DMA, driver wakes, sends completion via direct delivery.  Both exit 200.

2. **Death/quiescence integration** (`p92e7`): Same guest setup, but driver is killed while DMA is nonterminal.  Quiescence gate holds; client stays blocked.  Idle progress completes DMA autonomously.  PeerDied fires with exact block data already committed.  Post-notification memory is frozen.

The positive Kleis gate is 45/45 in `anka_blocking_receive.kleis` (63 functions, 0 new axioms, imports only `anka_userspace_driver.kleis`).  A separate falsifiability companion (`anka_blocking_receive_false_witnesses.kleis`) rejects 7/7 forbidden claims.  The hostile test suite contains 42 targeted p92e_ tests covering all 15 required adversarial scenarios.

690/690 tests; 29 instructions.

### Stage 27 -- Multi-request pair quiescence (Phase 9.2f)

Phase 9.2f extended the single-request quiescence gate from 9.2e to handle multiple concurrent I/O requests per (client, driver) pair.

Two new syscalls: `SYS_DEV_SUBMIT_ASYNC` (15) for non-blocking I/O submission returning a `RequestHandle`, and `SYS_DEV_WAIT` (16) for blocking on a specific handle.  The shared preflight (`preflight_dev_submit(&self)`) is side-effect free — it cannot create DMA domains or consume authority IDs — making failure atomicity trivially provable.

The per-process async request ledger (`async_requests: Vec<AsyncDeviceRequest>`, bounded by `MAX_ASYNC_REQUESTS = 16`) is deliberately larger than the two hardware controller slots, separating software completion-record lifetime from hardware slot availability.  This separation is proved by hostile test 3, where a completion for handle `h_A = (slot=0, gen=g)` remains retrievable via `DEV_WAIT` even while the same controller slot is occupied by a new request `h_B = (slot=0, gen=g+1)`.

Completion drain routing applies two guards before touching any process state: exact-incarnation match and Running-state check.  A completion belonging to a dead or recycled incarnation is consumed at the controller level (making the request terminal for pair-quiescence purposes) but produces zero software mutation — no register, EventFrame, IoWait, or ledger changes.

The quantitative predicate `nonterminal_pair_request_count(C, D)` replaces the Boolean `has_nonterminal_pair_request` (which is now defined as `count != 0`).  The decisive pair-quiescence test witnesses the full count sequence `2 → [1] → 0`, with the client explicitly remaining in `RecvWait(D)` at counts 2 and 1, and receiving `PeerDied(D)` only at count 0.  At the intermediate count=1 state, exactly one DMA has committed while the other target retains its baseline value — proving the intermediate state corresponds to a real mixed terminal/nonterminal machine configuration, not just a counter transition.

A four-point domain-count witness (D₀ → D₀+2 → D₀+1 → D₀) proves that two request-local DMA domains were actually created, that one was destroyed when its request terminated, and that both were destroyed by PeerDied.  A two-buffer causal barrier confirms `(A₀,B₀) ≠ (A_P,B_P) = (A_∞,B_∞)` — both DMA mutations are frozen after PeerDied.

The recycled-driver concurrency adversary (`p92f8`) proves the strongest form of per-generation isolation: `PeerDied(C, D_g)` is delivered when `PairCount(C, D_g) = 0` even though `PairCount(C, D_{g+1}) = 1` and the machine has active autonomous I/O.  This demonstrates that pair quiescence is generation-scoped, not global.

The final PeerDied predicate:

```text
PeerDied(C, D_g) ⟺ Dead(D_g) ∧ PairCount(C, D_g) = 0
```

Controller-slot reuse, unread software completions, and D_{g+1}'s active work are all irrelevant to that predicate.

The positive Kleis gate is 11/11 in `anka_multi_request_quiescence.kleis` (imports `anka_blocking_receive.kleis`).  A falsifiability companion rejects 5/5 forbidden claims.  The hostile suite contains 10 p92f_ tests.

700/700 tests; 29 instructions.

With multi-request pair quiescence closed, the 9.2 umbrella is complete: capabilities (9.2a) → device authority (9.2b–c) → composition (9.2d) → blocking IPC (9.2e) → multi-request quiescence (9.2f).  The user-space driver system now handles concurrent I/O with generation-scoped lifecycle isolation, formally verified from Kleis theory through hostile Rust tests.

### Stage 28 -- Runtime device-capability transfer (Phase 9.3a)

Phase 9.3a extends `SYS_SEND_CAP` to transfer device capabilities at runtime, removing the last special-case kernel-to-driver provisioning path.  The syscall is now kind-sensitive: it resolves the source capability kind before interpreting R5/R6/R7.  Device authority is non-spatial (R5=R6=0 required); R7 is decoded as `DeviceRights` only after the source kind is known, preventing accidental cross-kind interpretation.

The transfer enforces dual attenuation: `child_rights ⊆ presented_rights` (syscall gate) and `child_rights ⊆ backing_rights` (Fabric primitive, independently verified).  `DeviceRights::NONE` is the bottom element: a zero-rights device capability can be created but cannot authorize any device operation.

Rollback symmetry ensures that a post-commit failure removes both the Fabric `DeviceAuthorityEntry` and the receiver `CapabilityEntry::Device`: `Error(8) ⇒ ΔLiveAuthority = ΔLiveCapability = ΔMessage = 0`.

The decisive integration test (`p93a_4_supervisor_to_driver_integration`) proves:

```text
KernelBootstrap → Supervisor → SYS_SEND_CAP → Driver → SYS_DEV_SUBMIT → Device
```

The kernel bootstraps root device authority; the supervisor delegates via ordinary capability transfer; the driver performs I/O; the supervisor drops its cap; the driver's authority survives.  DMA commits through the delegated authority chain.

The Kleis gate: 12/12 positive (`anka_device_capability_transfer.kleis`) and 0/5 false witnesses (`anka_device_capability_transfer_false_witnesses.kleis`).  The hostile suite adds 15 tests covering attenuation, non-amplification, kind preservation, ABI canonicalization, revocation independence, atomicity, delivery-full precommit safety, and direct delivery semantics.

716/716 tests; 29 instructions.

### Stage 29: Multiple Device Instances and Routing (Phase 9.3b)

The architecture now supports multiple simultaneously registered devices.  A
`DeviceRegistry` replaces the singleton block controller, and every device
operation routes through exact `DeviceBinding = (ObjectId, Generation)` match.

The central discovery: `RequestHandle` is controller-local, not machine-global.
Two controllers independently issue `(slot=0, gen=0)`.  Without qualification,
this is a silent identity alias.  `DeviceRequestKey = (DeviceBinding,
RequestHandle)` resolves the ambiguity at every layer: `IoWait`, async ledger,
completion matching, and the guest ABI.

The identity hierarchy:

```text
ProcessIdentity        = (slot, generation)
DeviceIdentity         = (ObjectId, Generation)
LocalRequestIdentity   = (slot, generation)
MachineRequestIdentity = (DeviceIdentity, LocalRequestIdentity)
```

Key architectural properties:

- **Exact routing**: the presented Device capability selects the controller.
  `Present(H_A) ⇒ Controller_A` with `ΔController_B = 0`.
- **Aggregate interrupt**: one tick pass covers all devices; one interrupt;
  one handler drains all completions.
- **Interrupt target ≠ completion owner**: completion delivery uses
  `Completion.requester` and `DeviceRequestKey`, not the interrupted process.
- **Registry-wide quiescence**: `Count_registry(C,D) = Σ Count_device(C,D)`.
- **Request lifetime ≠ capability lifetime**: an accepted request outlives
  possession of the device capability.

The hostile suite (11 tests) deliberately constructs the collision
`h_A = h_B = (0,0)` and proves `DeviceRequestKey_A ≠ DeviceRequestKey_B`:
completion from B cannot wake IoWait on A, and both coexist in the async
ledger with independent reaping.

727/727 tests; 29 instructions.

With the multi-device registry in place, the architecture can now support
distinct device types without special-casing.  The NIC will be the next
device to register, and it will inherit the same identity, routing,
completion, and quiescence machinery.

### Stage 30: Generic Device Substrate (Phase 9.3c)

Phase 9.3c extracts the generic asynchronous device machinery from
the block-specific implementation, creating a substrate that any
device type can inhabit.

**Central theorem:** `Generic(Block) = Block` — genericization may
change representation, but not semantics.

**Architecture changes:**

| Component | Change |
|-----------|--------|
| `DeviceController` | `enum { Block(BlockController) }` — generic dispatch surface |
| `DeviceCompletion` | `enum { Block(BlockCompletion) }` — lossless completion envelope |
| `DeviceSlot.controller` | `BlockController` → `DeviceController` |
| `drain_completions` | Renamed from `drain_block_completions`; uses generic accessors |

**Generic surface (device-type-agnostic):**

```text
tick, has_autonomous_work, requires_attention,
completion_count, consume_completion,
nonterminal_pair_request_count, has_nonterminal_pair_request,
free_slot_count
```

**Block-specific surface (explicit unwrap via `as_block()`):**

```text
submit, storage_ref, storage_mut, in_flight_requests
```

**Key properties:**

- `HasNonterminal(C,D) <=> Count(C,D) != 0` — derived, not independent
- Lossless completion: `block_number` and `delegation_id` preserved
- No information destroyed at the abstraction boundary

**Formal basis:**

```text
anka_generic_device_refinement.kleis              — 13/13 positive
anka_generic_device_refinement_false_witnesses.kleis — 0/5 false claims pass
```

**Refinement-hostile suite (5 tests):**

| Test | GENDEV | Property |
|------|--------|----------|
| generic_block_observables_preserved | 1–4 | tick/autonomous/attention/pair-count identical |
| generic_binding_identity_preserved | 5 | DeviceBinding unchanged |
| generic_registry_pair_count_equals_block | 6 | Count_registry = Count_A + Count_B |
| generic_registry_order_independent | 13 | Count([A,B]) = Count([B,A]) |
| block_completion_round_trip_preserves_payload | — | handle, requester, status, block_number, delegation_id intact |

732/732 tests.

### Stage 31: User-Space Device Event Delivery (Phase 9.3d)

Phase 9.3d adds a generic event mechanism for user-space drivers to
learn that a device has produced new activity since a given epoch.

**Central theorem:**

```text
Delivery = AcceptedWait ∧ ExactProcessIncarnation ∧ ExactDeviceBinding ∧ EpochChanged
```

with `CapabilityPossession`, `InterruptTarget`, and `CompletionExistence`
intentionally excluded from delivery.

**Architecture changes:**

| Component | Change |
|-----------|--------|
| `DeviceRights::EVENT_WAIT` | New right 0x04; `ALL_BITS` = 0x05; 0x02 still undefined |
| `BlockController.event_sequence` | `u64` counter, `checked_add` at Nonterminal→CompletionReady |
| `DeviceController::event_sequence()` | Generic accessor via enum dispatch |
| `DeviceEventWait` | Process wait record: `{ device: DeviceBinding, observed_sequence: u64 }` |
| `Process.event_wait` | `Option<DeviceEventWait>` — third blocking state |
| `SYS_DEV_EVENT_WAIT` (17) | 3-register input (cap slot, cap gen, epoch), atomic check-or-block |
| `reevaluate_event_waits()` | Broadcast delivery in all three service paths |
| `finish_process()` | Clears `event_wait` on death → Zombie |

**Syscall ABI:**

```text
R1 in  = device capability slot       R0 out = status
R2 in  = device capability generation  R1 out = current/new epoch
R3 in  = observed activity epoch
```

**Check-or-block protocol (zero mutation before branch):**

```text
DecodeHandle → ResolveExactDeviceCap → ValidateExactBackingAuthority(EVENT_WAIT)
→ LookupExactDeviceBinding → ReadEpoch → { Return(current) | InstallWait }
```

**Key properties:**

- Blocking branch: EventFrame outstanding, no `resume_from_trap` — like RecvWait
- Broadcast: all waiters on (device, epoch) wake; sequence is device state, not token
- `reevaluate_event_waits()` runs even when `drain_completions` drains zero
  (`EventWake ≠> CompletionExists` — preparation for unsolicited NIC RX)
- `IoWait + RecvWait + DeviceEventWait ≤ 1` for any process incarnation
- Incarnation isolation: lifecycle erasure enforces ExactProcessKey structurally

**Formal basis:**

```text
anka_user_device_events.kleis              — 16/16 positive
anka_user_device_events_false_witnesses.kleis — 0/8 false claims pass
```

**Hostile suite (12 reachable witnesses):**

| Test | Property |
|------|----------|
| `immediate_return` | epoch changed → R0=0, R1=current |
| `blocks_on_same_epoch` | epoch unchanged → unschedulable |
| `wakes_on_completion` | Nonterminal→Ready ⇒ epoch++ ⇒ wake |
| `requires_event_wait_right` | SUBMIT_READ alone → error 4 |
| `no_ambient_rescue` | ambient EVENT_WAIT cannot rescue presented handle |
| `transfer_blocks_and_wakes` | SYS_SEND_CAP(0x05→0x04) → SYS_DEV_EVENT_WAIT → blocks → wakes |
| `irq_target_not_owner` | P2 takes IRQ, P1 wakes (deliver_pending asserted) |
| `cross_device_isolation` | event on B ≠ wake wait on A |
| `0x02_remains_invalid` | hostile decoder: 0x02, 0x03, 0x06, 0x07 rejected |
| `broadcast_two_waiters` | P1 and P2 on (A, e=0) both wake |
| `cursor_loop` | 3-round strictly monotone epoch progression |
| `incarnation_isolation` | Wait(P_g) → kill → reclaim → spawn P_(g+1) → epoch++ → untouched |

802/802 tests at the closed 9.3e.4a baseline.  The path forward:

```text
9.3e.4b — finite NIC TX
9.3f    — host-controlled NIC backend / loopback
9.4     — user-space networking: Ethernet → ARP → ICMP → UDP/TCP → Socket → HTTP
```

### Stage 32: User-Space NIC — ABI groundwork and NicController (Phase 9.3e.1--9.3e.3)

Phase 9.3e introduces the second device type: a NIC (network interface
controller).  The NIC is the first genuinely unsolicited-event producer
in the architecture.  Block I/O completions are responses to guest-initiated
requests; packet arrival has no guest-side antecedent.

**Phase 9.3e.1** (generic request/completion cleanup) extracted
`RequestHandle` and `DeviceCompletionStatus` from block-specific
namespaces into `state.rs`, making the types available to future device
kinds without block namespace contamination.  Pure representational
refactoring with zero semantic change.

**Phase 9.3e.2** (guest compiler syscall extension) widened the syscall
ABI from four registers to six:

```text
syscall(n, a, b, c)       → R0..R3   (existing)
syscall(n, a, b, c, d)    → R0..R4   (new)
syscall(n, a, b, c, d, e) → R0..R5   (new)
```

and added `sysret(1)` for retrieving secondary return values (`R1`).
Both compiler generations (CC_A and CC_B) were updated together;
CC_B = CC_C = 67,824 bytes with the extended syntax.  The ABI was
directly witnessed via invalid-syscall register probes that observe
`(R0..R5)` at the TRAP boundary.  The evaluate-spill-load strategy
prevents function-call arguments from clobbering previously staged
registers.  A two-ended arena invariant (`out_pos < lit_pos`) was
added to catch compiler-output exhaustion.

**Phase 9.3e.3** (NicController) introduced `nic.rs` with a bounded
device-private RX queue and unsolicited-arrival semantics.

**Central theorem:**

```text
PacketArrival → DevicePrivateQueue + EpochAdvance + AttentionLatch
ΔGuestMemory = ΔDeviceRequests = ΔDelegations = 0
```

This separates "the world has delivered a packet" from "the driver has
authorized movement of that packet into guest memory."

**Architecture changes (9.3e.3):**

| Component | Change |
|-----------|--------|
| `NicController` | Bounded RX queue, checked epoch, attention latch |
| `DeviceController::Nic` | Second enum variant; generic dispatch extended |
| `DeviceRights::NIC_RX` | 0x08 — authority to copy queued RX into guest memory |
| `DeviceRights::NIC_TX` | 0x10 — authority to transmit from guest memory |
| `DeviceRights::ALL_BITS` | 0x05 → 0x1D (decoder-level mask, not kind-valid mask) |
| `install_device_capability` | Kind-sensitive rights enforcement at install time |
| `register_nic_device` | Kernel method — allocates Device object and registers |
| `inject_nic_rx` | Host-initiated packet injection with `reevaluate_event_waits()` |

**Kind-sensitive rights:**

```text
Allowed(Block) = SUBMIT_READ | EVENT_WAIT           = 0x05
Allowed(NIC)   = EVENT_WAIT  | NIC_RX    | NIC_TX   = 0x1C
Defined        = ALL_BITS                            = 0x1D
```

Bit 0x02 remains deliberately undefined.  Expanding `ALL_BITS` does not
cause registered Block capabilities to acquire NIC rights. Precisely,
`RegisteredDevice(d, k) ⇒ Rights(d) ⊆ Allowed(k)`. Unregistered generic Device
objects retain the `ALL_BITS` encoding mask for generic capability transfer;
they cannot route an operation without a registered controller.

**NicController semantics:**

| Method | Behavior |
|--------|----------|
| `inject_rx(frame)` | All checks precede mutation; success: Q' = Q+[frame], epoch' = epoch+1, attention = true |
| `tick()` | No-op (host-driven arrival, not autonomous) |
| `has_autonomous_work()` | Always false |
| `completion_count()` | Always 0 (no completion model in 9.3e.3) |
| `consume_completion()` | Always None |
| `nonterminal_pair_request_count()` | Always 0 |
| `requires_attention()` | Returns attention latch |
| `acknowledge_attention()` | Ack(Q, e, true) = (Q, e, false) |

**Reachable interrupt acknowledgement:**

The generic device interrupt handler drains completions, reevaluates receive
and event waits, then calls `DeviceController::acknowledge_attention()` for
sources still requiring attention. Block attention deasserts through completion
draining; the generic Block acknowledgement is a no-op. NIC acknowledgement
clears its latch while preserving the private RX queue and event epoch.

The machine witness `p93e3_device_interrupt_acknowledges_nic_attention`
executes guest instructions to post and deliver the interrupt. Service preserves
the frame and epoch, clears attention, and subsequent instructions do not repost
the interrupt. A second arrival raises a fresh notification; the guest exits
with both frames still queued. This closes the missing production ACK path that
previously left NIC attention asserted after every committed instruction.

**Formal basis:**

```text
anka93e3_nic_controller.kleis              — 32/32 positive
anka93e3_nic_controller_false_witnesses.kleis — 0/10 false claims pass
anka_userspace_nic.kleis                   — 24/24 positive (broad 9.3e)
```

No new axioms.

**Hostile suite (21 integration + 11 unit tests):**

| Test | Property |
|------|----------|
| `nic_registration` | Fresh NIC: epoch=0, queue=0, no attention |
| `host_inject_success` | inject enqueues, advances epoch, latches attention |
| `inject_no_guest_memory_mutation` | Physical memory snapshot unchanged |
| `queue_full_atomic_rejection` | Δepoch = Δqueue = Δattention = 0 on full |
| `oversize_frame_rejection` | 1515-byte frame rejected, no mutation |
| `attention_ack_preserves_state` | Ack preserves queue and epoch, clears latch |
| `wrong_binding_rejected` | Nonexistent binding → false, original NIC unchanged |
| `stale_generation_rejected` | Stale generation → false, original NIC unchanged |
| `block_binding_not_nic_target` | Block device → false on inject_nic_rx |
| `cross_nic_isolation` | NIC A injection does not affect NIC B |
| `event_wait_wake_on_injection` | inject → reevaluate → process wakes, R1 = new epoch |
| `event_wait_no_cross_nic_wake` | NIC B injection → waiter on A stays blocked |
| `block_cannot_get_nic_rx` | install_device_capability(Block, NIC_RX) → None |
| `nic_cannot_get_submit_read` | install_device_capability(NIC, SUBMIT_READ) → None |
| `undefined_bit_rejected` | Bit 0x02 rejected for both Block and NIC |
| `wrong_kind_accessor_returns_none` | as_nic() on Block → None (no panic) |
| `nic_pair_count_zero` | Pair count zero before and after injection |
| `nic_tick_noop` | tick() changes nothing |
| `nic_consume_completion_none` | consume_completion() → None |
| `generic_event_sequence` | Generic accessor exposes NIC epoch |
| `device_interrupt_acknowledges_nic_attention` | Real interrupt service clears latch; later commits stay quiet; new arrival rings again |

787/787 tests; 29 instructions; CC_B = CC_C = 67,824 bytes.

Deferred to 9.3e.4: `SYS_NIC_RX`, `SYS_NIC_TX`, guest DMA, `NicCompletion`,
`pop_rx()`, finite DMA admission for NIC, protocol parsing.

The target remains:

```text
GET /alive HTTP/1.1 → "Anka64 is alive."
```

The NIC is now the first genuinely unsolicited-event producer.
The event mechanism it inherits was designed for devices generally,
rather than a block-completion mechanism wearing a generic name.

The project continues to evolve by the same rule that produced its strongest results:

```text
design
→ implement
→ run real software
→ attack it
→ formalize the failure
→ repair the architecture
→ prove the invariant
→ turn the counterexample into a regression test
```

That process is the Anka design method.

### Stage 33: Finite NIC DMA and Host-Controlled Ethernet Boundary (Phase 9.3e.4--9.3f)

Phase 9.3e.4 turns the NIC from an unsolicited-event source into a bidirectional
finite-DMA device without weakening the exact-presented-authority model.

**9.3e.4a — RX (closed):**

```text
PrivateRxFrame
  + exact NIC_RX authority
  + exact Memory.WRITE authority
  + exact DeviceBinding
  -> narrow DMA delegation
  -> Fabric WRITE
  -> NicCompletion(status, transferred_len)
```

Pre-admission rejection preserves the private RX queue and creates no DMA
domain.  Once accepted, the frame belongs to the finite request; commit-time
fault consumes the request without requeueing.  Private queued RX is neither
autonomous work nor pair-attributed work, while accepted nonterminal DMA is
pair-attributed when DelegationId provenance names the exact client/driver
pair.  RX completion does not advance the unsolicited-arrival epoch.

9.3e.4a closed locally at **802/802 Rust tests**.

**9.3e.4b — TX (implementation candidate):**

```text
exact NIC_TX authority
  + exact Memory.READ authority
  + exact DeviceBinding
  + finite frame length (1..1514)
  -> narrow DMA delegation
  -> Fabric READ
  -> committed read_data
  -> host-visible TX sink
  -> NicCompletion(status, transferred_len)
```

`Transaction::read_data` is populated only inside Fabric's commit phase after
commit-time generation/authority/span revalidation.  Asynchronous NIC TX never
peeks at physical memory after authorization.  Therefore:

```text
Committed Fabric READ -> TXSink += exact committed bytes
Faulted Fabric READ   -> Delta TXSink = 0
```

The source capability may disappear after acceptance because the controller
owns the narrow derived DMA authority.  Revocation of the underlying object is
still detected by Fabric commit-time revalidation.

`SYS_NIC_TX = 19` uses the six-register syscall ABI introduced in 9.3e.2:

```text
R1 = NIC capability slot
R2 = NIC capability generation
R3 = buffer capability slot
R4 = buffer capability generation
R5 = frame length
R0 = completion status
R1 = committed byte count
```

**9.3f — host NIC backend boundary:**

The host/emulator owns connectivity policy.  Anka owns only authorized frame
production and consumption:

```text
Anka userspace -> NicController -> host backend -> {loopback, synthetic LAN,
                                                    future external bridge}
```

The first backend is deterministic Ethernet-level loopback.  It preserves exact
`DeviceBinding` and frame bytes, but does not inject anything automatically.
The host must explicitly extract a committed TX frame and explicitly call
`inject_nic_rx` on a backend RX offer.  Thus:

```text
GuestTx(frame) != permission to transmit on a physical host network
HostRxOffer(frame) != guest-memory mutation
Loopback policy    != NicController semantics
```

`host_net.rs` contains the host-only `HostNicBackend`, `HostNicFrame`, and
`LoopbackBackend` abstractions.  They carry no Anka AuthorityId or DelegationId;
the backend is machine-environment policy, not an Anka principal.

**Formal-first networking contracts added before guest protocol code:**

```text
anka93e4_finite_nic_dma.kleis                  19/19 positive
anka93e4_finite_nic_dma_false_witnesses.kleis  0/11 false claims pass
anka93f_host_nic_backend.kleis                 13/13 positive
anka93f_host_nic_backend_false_witnesses.kleis  0/8 false claims pass
anka94a_ethernet_contract.kleis                 8/8 positive
anka94a_ethernet_contract_false_witnesses.kleis 0/4 false claims pass
anka94b_arp_contract.kleis                      9/9 positive
anka94b_arp_contract_false_witnesses.kleis      0/4 false claims pass
anka94c_ipv4_icmp_contract.kleis               14/14 positive
anka94c_ipv4_icmp_contract_false_witnesses.kleis 0/7 false claims pass
```

All five positive theories contain no new axioms.  The new formal package is
**63/63 positive assertions verified; 0/34 deliberately false claims pass**.

The Ethernet contract freezes the virtual-NIC frame boundary as:

```text
dst MAC[6] | src MAC[6] | EtherType[2] | payload
```

with no guest-visible preamble/SFD/IFG or FCS and VLAN deferred.  ARP is limited
to Ethernet/IPv4 ARP, and the first IPv4/ICMP contract supports only fixed-IHL (20-byte header),
nonfragmented local IPv4 plus length-safe ICMP echo; IPv4 options are deferred.  These are user-space protocol
contracts; protocol parsing is deliberately not moved into the kernel.

The 9.3e.4b/9.3f candidate source contains **822 Rust tests**.  Closure requires
a local Rust run; the prior closed runtime baseline remains 802/802.

### Stage 34: Dynamic Object and Process Placement (Phase 9.3g)

Phase 9.3g removes per-object hexadecimal placement from the path that will
construct the user-space network stack.  It is deliberately a placement layer,
not a general VM subsystem, guest heap, pager, or filesystem.

The trigger is the first multi-object user-space service composition:

```text
multiple dynamic objects / NIC-driver complexity -> extent allocator
```

The phase has two independent mechanisms.

**PhysicalPlacementManager** owns one bounded page-aligned physical pool.  It
uses deterministic first fit over a sorted/coalesced free list and keys live
reservations by `ObjectId`:

```text
ObjectId -> PhysicalExtent
```

Generation is deliberately not a placement coordinate.  Sealing may advance an
object generation while the same object remains at the same physical location.
The allocator knows nothing about domains, permissions, capabilities,
AuthorityIds, DelegationIds, or DMA.

**VirtualLayoutBuilder** is a monotonic per-process region allocator.  Starting
at the first page boundary after an executable image, it reserves page-rounded,
non-overlapping virtual extents for later process structure such as stack, trap,
and protocol buffers:

```text
image end -> stack -> trap -> future buffers/services
```

The architectural separation remains:

```text
object identity != authority != virtual placement != physical placement
```

#### Allocator/Fabric composition

`PhysicalPlacementManager::allocate_and_place_object()` is the commit boundary
between convenience policy and architectural enforcement:

```text
reserve extent
  -> Fabric::place_object
     -> accept: allocator and Fabric agree on exact base
     -> reject: allocator reservation rolls back completely
```

Fabric remains the final overlap/provenance firewall.  Allocator success alone
cannot create an architectural placement.

Teardown now has the symmetric checked boundary.  The Fabric-blind reservation
release primitive is internal; committed reservations must use the public
Fabric-aware path:

```text
Fabric still places O -> release_unplaced(O) = reject, no mutation
Fabric placement removed -> release_unplaced(O) may return extent to free pool
```

This prevents an extent from becoming allocatable to a new owner while an old
Fabric translation still names the same bytes.  A manager pool is exclusive to
manager-mediated placement; unmanaged direct `Fabric::place_object()` calls do
not allocate from that pool.

#### Runtime security witnesses

The Rust suite contains direct witnesses for the two placement laws that matter
most once physical bytes begin to be reused:

```text
P8: placement creates no authority
    PM place O + empty domain -> NoCapability

P5: physical-byte reuse does not revive stale authority
    O_old @ P -> destroy/release -> O_new @ P
    old ObjectId/generation capability -> StaleGeneration
    old domain has no authority over O_new
```

The decisive 9.3g.3 integration witness is
`p93g3_ccb_program_runs_with_managed_physical_and_virtual_placement`:

```text
CC_A -> CC_B
CC_B("int main() { return 42; }") -> executable artifact

PhysicalPlacementManager
  -> places supervisor object
  -> places CC_B-produced child object

VirtualLayoutBuilder
  -> derives supervisor child-map/stack/trap regions
  -> derives child stack/trap regions

boot supervisor
  -> ordinary SYS_SPAWN with generated SpawnLayout
  -> ordinary SYS_WAIT
  -> child returns 42
```

The witness supplies a physical *pool* and a virtual *limit*, but no individual
object physical base and no hand-calculated stack/trap address.  The returned
PM extents remain exactly equal to Fabric's translations after real software has
executed.

The Phase 9.3g formal package now contains:

```text
anka93g1_physical_placement.kleis                   18 positive examples
anka93g1_physical_placement_false_witnesses.kleis   12 deliberate false claims
anka93g2_virtual_layout.kleis                       15 positive examples
anka93g2_virtual_layout_false_witnesses.kleis       10 deliberate false claims
anka93g3_placement_composition.kleis                14 positive examples
anka93g3_placement_composition_false_witnesses.kleis 12 deliberate false claims
```

No new axioms.  The two new 9.3g.3 claims freeze checked teardown: live Fabric
placement forbids allocator release; allocator ownership is required for a
successful checked release.

The candidate tree contains **842 Rust `#[test]` witnesses**, including 19 local
placement tests and the CC_B end-to-end closure witness.  A normal local Rust
and Kleis gate is required before declaring the branch closed.

#### Deliberate non-goals

Phase 9.3g does not add guest `malloc`, paging, swapping, demand allocation,
physical compaction, or a general-purpose VM system.  It also does not replace
the kernel's existing process stack/trap recycling allocator or change
`SystemImage` relocation semantics.  Those are separate lifecycle concerns.

The next development phase is intentionally outside this branch:

```text
9.3g  placement manager
  -> 9.3h  Anka Development Shell / host artifact loader
  -> 9.4a  Ethernet
  -> 9.4b  ARP
  -> 9.4c  IPv4/ICMP
  -> ...
  -> HTTP
```

The end-to-end target remains literal:

```text
GET /alive HTTP/1.1 -> "Anka64 is alive."
```

### Stage 35: Developer Artifact Ingress and Anka Development Shell (Phase 9.3h)

Phase 9.3h begins with a formal trust boundary before adding shell commands.
The host filesystem is a development artifact store, not part of the Anka
namespace or protection model.

The ingress chain is:

```text
DeveloperIngressAuthority
  -> host artifact bytes
  -> Anka ObjectId/generation
  -> PhysicalPlacementManager
  -> initialize/seal
  -> shell artifact registry
```

The three authorities remain distinct:

```text
artifact ingress != physical placement != execution/spawn authority
```

The Placement Manager has no authority to execute injected code and mints no
capabilities.  A registry name is not a capability.  After import, the host
pathname is not part of artifact identity; the shell tracks the exact sealed
`(ObjectId, Generation)` incarnation.

Import is transactional: only a completely read, allocated, placed,
initialized, and sealed artifact may be published.  Failed import rolls back
resources created by the attempt and publishes no runnable registry entry.

For C source, CCB success and sealed current-generation output are required
before registration as an executable.  `run <name>` remains an ordinary Anka
spawn request and requires both exact artifact validity and separately
presented execution authority.  The host shell must not bypass this by directly
constructing a privileged core or mutating live guest authority as an ambient
host privilege.

The formal Phase 9.3h.0 package is:

```text
anka93h0_developer_artifact_ingress.kleis                    15 positive
anka93h0_developer_artifact_ingress_false_witnesses.kleis    13 deliberate false claims
```

No new axioms.  It composes with the Phase 9.3g placement contract.  Benign
Ethernet/ARP/ICMP programs and intentionally hostile bytecode have the same
ingress semantics: the developer may introduce them, PM may place them, and
Anka independently determines what authority they receive.

The intended implementation sequence is:

```text
9.3h.0  formal developer-ingress contract
9.3h.1  host artifact loader/registry
9.3h.2  C source through CCB
9.3h.3  ordinary run/spawn path with PM + VLB
9.3h.4  minimal interactive Anka Development Shell
  -> 9.4a Ethernet
  -> 9.4b ARP
  -> 9.4c IPv4/ICMP
  -> ...
  -> GET /alive HTTP/1.1 -> "Anka64 is alive."
```

**9.3h.1 — host artifact loader/registry (implemented):**

`src/anka64/dev_shell.rs` introduces a development-only ingress layer with
`DevelopmentMode`, an explicit `DeveloperIngressAuthority`, exact
`ArtifactKey { object, generation }` registry entries, and transactional raw
bytecode import from the host filesystem.  The host path is consumed only to
obtain bytes and is not retained as artifact identity.

The runtime import path is:

```text
development mode + explicit developer authority
  -> host read
  -> fresh Memory ObjectId
  -> PhysicalPlacementManager/Fabric placement
  -> physical-range preflight + zero
  -> initialize exact bytes
  -> seal (generation bump)
  -> publish friendly-name -> exact ArtifactKey
```

Expected failures before publication are side-effect free.  A new narrow
`Fabric::rollback_unpublished_object()` primitive can rewind only the exact
most-recent Active object when no memory/device authority has been published;
this closes the ObjectId-allocation side of failed ingress instead of merely
leaving an identity hole.  Composed PM placement is released only after the
Fabric translation has been rolled back.

The loader grants no capability and performs no spawn.  A successfully imported
artifact is therefore placed and sealed but still cannot execute without the
separate Phase 9.3h.3 execution-authority/spawn path.  Twelve Rust witnesses
cover development/sealed policy, missing authority, host-read failure, empty
input, PM exhaustion, invalid PM/Fabric pool composition, exact post-seal
generation, host-path irrelevance, no ambient authority, stale/unsealed registry
rejection, duplicate-name atomicity, and rollback refusal after publication.

**9.3h.2 — mirrored userspace tree and compile-only CC_B path (implemented):**

The host project now contains a deliberately small `userspace/` hierarchy that
mirrors the logical namespace Anka64 is growing toward:

```text
userspace/
  system/
    services/
      net/
    compiler/
  bin/
  lib/
  include/anka/
  etc/
```

This is not a Unix filesystem clone and not a guest mount.  Directory roots are
introduced only when real Anka software gives them a semantic role.  In
particular, networking programs belong under `system/services/net`, not under
`examples`.  C source paths map mechanically to future logical install paths:

```text
userspace/system/services/net/arp.c -> /system/services/net/arp
userspace/bin/hello.c               -> /bin/hello
```

Host path, logical install path, and runtime artifact identity remain distinct:

```text
host pathname != logical namespace path != (ObjectId, Generation)
```

The logical path is registry metadata only and grants no authority.  The
development loader rejects sources outside the declared userspace root, rejects
non-`.c` source mappings, and enforces one published artifact per logical path.

CC_B now has an explicit workspace mode word.  Historical bootstrap behavior
remains mode 0 (`compile + seal + SYS_EXEC`), while the development shell writes
mode 1 (`compile + seal only`).  This closes a security/semantic gap discovered
before implementation: a shell `compile` command must not execute developer
source merely because CC_B historically used `SYS_EXEC` as its compiler test
closure.

`src/anka64/dev_compiler.rs` runs the real self-hosted CC_B under ankad in a
transient Anka64 machine.  ankad still creates the compiler process through
ordinary `SYS_SPAWN`/`SYS_WAIT`; the host does not manufacture a privileged CC_B
core.  On success the bridge exports the sealed compiler output as executable
image bytes plus `code_size`/`lit_start` geometry.  Literal-bearing images retain
the full CC_B output arena so future execution can map code RX and literals R
without changing their compiled offsets.  The target development registry then
imports and seals those bytes through the normal 9.3h.1 PM/Fabric path, creating
no execution authority.

The additional formal package is:

```text
anka93h2_compile_only.kleis                    4/4 positive
anka93h2_compile_only_false_witnesses.kleis    0/4 false claims pass
```

No new axioms.  It states that successful sealed current-generation CC_B output
may be published, `compile` may not execute the produced artifact, and logical
install paths are non-authoritative.

Phase 9.3h.2 adds six Rust tests over the 854-test 9.3h.1 baseline.  The
executable gate is closed at **860/860 Rust tests passing**, with the 9.3h.2
Kleis gate at **4/4 positive + 0/4 false claims**.

**9.3h.3 — explicit execution authority and ordinary spawn (implemented):**

Compilation and execution are now separate host-development acts.  A registered
artifact remains inert until the developer presents a distinct
`DeveloperExecutionAuthority`; `DeveloperIngressAuthority` does not satisfy this
gate.  `src/anka64/dev_runner.rs` resolves the exact current sealed
`ArtifactKey`, verifies PM/Fabric placement agreement, and creates VLB-derived
layouts for both a one-shot supervisor and the target child.

The execution bridge deliberately does not manufacture a child core.  The
explicit developer token authorizes presentation of ordinary Anka authority to
the transient supervisor:

```text
code     -> RX over [0, code_size)
literals -> R  over [lit_start, logical_size), when present
```

No WRITE authority is presented and a no-literal artifact receives no redundant
literal grant.  The token itself is host policy: it is not a Fabric capability,
is never placed in a guest capability table, and therefore cannot be inherited
by the child.

The supervisor is itself a PM-placed sealed Anka object.  Its read-only control
object contains the VLB-generated `SpawnLayout`; the supervisor performs real
`SYS_SPAWN`, receives a normal lifecycle handle, and performs `SYS_WAIT`.  Thus
the constructive run path is:

```text
DeveloperExecutionAuthority
  + exact sealed ArtifactKey
  -> exact RX(code) + R(literals) presentation
  -> VLB SpawnLayout
  -> guest SYS_SPAWN
  -> guest SYS_WAIT
  -> ProcessResult
```

The PM pool and the kernel's transient stack/trap arena remain disjoint: the
one-shot Kernel begins dynamic physical allocation above both the PM pool and the Fabric's current physical high-water mark.
After the wait result is collected, supervisor/child domains and process-owned
resources are reclaimed, the temporary supervisor/control objects are destroyed
and their PM extents released, and the original Fabric is returned to the
development registry with the registered artifact still sealed and placed.

The formal Phase 9.3h.3 package is:

```text
anka93h3_execution_authority.kleis                    5/5 positive
anka93h3_execution_authority_false_witnesses.kleis    0/5 false claims pass
```

No new axioms.  The hostile companions reject ingress-as-run-authority, stale
RX presentation, executable literal authority, presentation-as-execution, and
any shell run that bypasses normal spawn admission.

Phase 9.3h.3 adds eight Rust witnesses over the 860-test 9.3h.2 baseline.
The executable gate is closed at **868/868 Rust tests passing**, with the
9.3h.3 Kleis gate at **5/5 positive + 0/5 false claims**.

**9.3h.4 — minimal interactive development shell (implemented):**

`src/anka64/dev_monitor.rs` is a deliberately thin line-oriented monitor over
the already-proved 9.3h mechanisms.  It adds no authority primitive and no
alternate execution route.  Its commands are:

```text
compile <source.c> [name]
load bin <file> [name]
run <name|/logical/path>
artifacts
objects
placements
help
quit | exit
```

`compile` delegates to the 9.3h.2 compile-only path; `load bin` delegates to
transactional 9.3h.1 ingress; and `run` creates a short-lived explicit
`DeveloperExecutionAuthority` and delegates to the 9.3h.3 VLB + ordinary
`SYS_SPAWN`/`SYS_WAIT` path.  Observation commands create no guest authority.
The monitor intentionally has no pipes, globbing, redirection, environment
expansion, or host-shell language.

The self-hosted compiler is bootstrapped lazily on the first `compile`.  The
Rust AST seed CC_A runs under ankad and compiles the same canonical C source
used by the fixed-point regression into CC_B in compile-only mode.  CC_B is
then cached as development bytes for the session; developer source is still
compiled only by CC_B.  This promotes the former test-only CC_B construction
into normal development tooling without substituting a host C compiler.

The command-line entry point is `anka dev [--userspace PATH]`, defaulting to
`userspace/`.  Source arguments may be written relative to that mirror, e.g.
`compile bin/hello.c`, while logical execution uses `/bin/hello`.  `run` is
synchronous in 9.3h.4 because the 9.3h.3 runner already performs `SYS_WAIT`; a
separate `wait`/`ps` surface is therefore not invented before persistent
process management requires it.

Phase 9.3h.4 adds nine Rust witnesses over the closed 868-test baseline,
bringing the source tree to 877 tests.  No additional Kleis theory is required:
the shell is a parser/dispatcher over the 9.3h.0, 9.3h.2, and 9.3h.3 authority
contracts.  The executable 877-test gate must pass before Phase 9.3h is merged.



### Stage 36: Ethernet as Real Anka C System Software (Phase 9.4a)

Phase 9.4a crosses the boundary from device infrastructure to protocol code.
The Ethernet parser is no longer a Rust fixture: it is the real CC_B source
`userspace/system/services/net/ethernet.c`.

The executable path is:

```text
host source ethernet.c
  -> self-hosted CC_B
  -> sealed Anka executable image
  -> user process with exact NIC_RX + buffer WRITE handles
  -> SYS_NIC_RX finite DMA
  -> 14..1514 byte validation
  -> EtherType bytes 12,13 in network order
  -> ARP / IPv4 / unknown dispatch result
```

No Ethernet parsing was added to the kernel, NIC controller, or host backend.
The NIC remains an opaque frame transport.  A 13-byte raw NIC frame can be
delivered by finite DMA but is rejected by the user-space Ethernet parser; an
unknown EtherType remains structurally valid and is ignored/identified without
being reclassified as malformed.

The Phase 9.4a test environment starts with an empty capability table and seeds
only the exact authorities needed by this one-service witness: NIC_RX as handle
`0:0` and the mapped DMA buffer's WRITE authority as `1:0`.  The buffer is
mapped at virtual `0x10000`.  These values are a deterministic bootstrap ABI
for the current witness, not authority derived from a host path or logical Anka
path.  A future service manager may replace this startup convention without
changing Ethernet syntax.

The formal contract already present in the tree remains the governing gate:

```text
anka94a_ethernet_contract.kleis                  8/8 positive
anka94a_ethernet_contract_false_witnesses.kleis  0/4 false claims pass
```

No new axioms or new Kleis semantics are introduced by the runtime bridge.
Five Rust witnesses are added over the 877-test 9.3h baseline; the expected
Phase 9.4a executable gate is 882 tests.


### Stage 37: ARP as Bidirectional Anka C System Software (Phase 9.4b)

Phase 9.4b extends the real user-space network path from classification to the
first protocol response.  The implementation is
`userspace/system/services/net/arp.c`; neither the kernel, virtual NIC, nor host
backend interprets ARP.

The executable path is:

```text
opaque Ethernet frame
  -> exact NIC_RX + RW buffer authority
  -> SYS_NIC_RX finite DMA
  -> user-space Ethernet/ARP structural validation
  -> Ethernet/IPv4 ARP request + local-target test
  -> in-place ARP reply construction
  -> exact NIC_TX + same RW buffer authority
  -> SYS_NIC_TX finite DMA
  -> committed virtual-NIC TX frame
```

The first service identity is deliberately fixed configuration for the
one-service witness:

```text
MAC  02:00:00:00:00:02
IPv4 10.0.0.2
```

It is not kernel policy and it creates no authority.  A future service manager
or configuration object may supply the same information without changing ARP
syntax or the NIC capability rules.

The service accepts only Ethernet/IPv4 ARP with HTYPE=1, PTYPE=0x0800, HLEN=6,
PLEN=4.  Since the parser receives the whole guest-visible Ethernet frame, at
least 42 bytes are required before any ARP fixed-field access.  Requests are
answered only when opcode is 1 and the target IPv4 equals the configured local
address.  Incoming replies and nonlocal requests produce no TX.  The reply is
serialized in network byte order, uses the request sender MAC/IP as target
identity, uses the local MAC/IP as sender identity, and retains the received
frame length so existing Ethernet padding is conserved.

The Phase 9.4b bootstrap capability surface is explicit and minimal: a single
NIC device handle containing NIC_RX|NIC_TX at `0:0`, and the mapped DMA buffer
with RW authority at `1:0`.  RX therefore consumes WRITE from the exact buffer
authority and TX consumes READ from that same exact authority.  Logical path
`/system/services/net/arp` supplies no capability and no authority.

No new kernel mechanism or Kleis axiom is introduced.  The existing formal
contract remains the governing protocol gate:

```text
anka94b_arp_contract.kleis                  9/9 positive
anka94b_arp_contract_false_witnesses.kleis  0/4 false claims pass
```

The earlier finite-NIC-DMA theories remain the authority proof for RX/TX.  Six
new Rust witnesses are added over the closed 882-test Ethernet baseline; the
expected Phase 9.4b executable gate is 888 tests.


### Stage 38: IPv4 + ICMP Echo as Real Anka C System Software (Phase 9.4c)

Phase 9.4c adds the first checksum-bearing Internet protocol path in real
CC_B-compiled user-space C.  The sources are
`userspace/system/services/net/ipv4.c` and
`userspace/system/services/net/icmp.c`; the kernel, virtual NIC, and host
backend remain protocol-opaque.

The IPv4 witness is:

```text
opaque Ethernet frame
  -> exact NIC_RX + buffer WRITE authority
  -> SYS_NIC_RX finite DMA
  -> Ethernet EtherType 0x0800
  -> fixed IPv4 version/IHL = 4/5
  -> total-length containment
  -> valid 20-byte IPv4 header checksum
  -> no MF flag and zero fragment offset
  -> configured local IPv4 destination
  -> protocol dispatch: ICMP / other
```

The first stack intentionally rejects IPv4 options and fragmentation.  The
one-shot IPv4 service uses exit tag `1` for local ICMP dispatch, `2` for a
valid packet addressed elsewhere, `3` for a valid local non-ICMP packet, and
`64` for malformed or currently unsupported IPv4 structure.

The ICMP witness continues the same finite-DMA path bidirectionally:

```text
opaque Ethernet/IPv4 frame
  -> SYS_NIC_RX
  -> IPv4 validation
  -> protocol = 1
  -> ICMP length >= 8
  -> valid ICMP checksum
  -> echo request type 8, code 0
  -> in-place echo reply construction
  -> recomputed ICMP + IPv4 checksums
  -> SYS_NIC_TX
  -> committed virtual-NIC TX frame
```

The executable witness uses the same local identity established by ARP:

```text
MAC  02:00:00:00:00:02
IPv4 10.0.0.2
```

The reply addresses Ethernet and IPv4 back to the request sender, sets ICMP
type to echo reply (`0`), preserves identifier, sequence, and opaque payload
bytes exactly, resets IPv4 TTL to 64, and preserves any Ethernet padding beyond
IPv4 total length.  Both even- and odd-length ICMP messages are checksumed in
network byte order.

CC_B still has no linker and Anka does not yet have a network-service startup
or IPC protocol.  Therefore both files are deliberately standalone translation
units.  `ipv4.c` is the generic IPv4 validation/dispatch executable witness;
`icmp.c` validates the small Ethernet+IPv4 envelope it depends on directly
before owning echo reply semantics.  This is the same temporary composition
seam used by ARP, not a kernel protocol path and not a claim that the final
stack will duplicate parsers.

The IPv4 parser needs only NIC_RX at handle `0:0` and a WRITE DMA capability at
`1:0`.  The echo responder receives explicit NIC_RX|NIC_TX and RW buffer
authority at the same deterministic handles so RX consumes WRITE and TX
consumes READ from the exact presented buffer capability.  Service names and
logical paths remain non-authoritative.

The existing formal contract is the governing gate:

```text
anka94c_ipv4_icmp_contract.kleis                  14/14 positive
anka94c_ipv4_icmp_contract_false_witnesses.kleis   0/7 false claims pass
```

No new axiom or kernel mechanism is introduced.  Six new Rust witnesses are
added over the closed 888-test ARP baseline; the expected Phase 9.4c executable
gate is 894 tests.


### Stage 39: UDP as Real Anka C Transport Software (Phase 9.4d)

Phase 9.4d adds the first real transport-layer path in CC_B-compiled user-space
C.  `userspace/system/services/net/udp.c` receives an opaque Ethernet frame
through finite `SYS_NIC_RX`, validates the strict Phase 9.4c IPv4 subset, then
validates and reflects one UDP endpoint without adding protocol knowledge to
the kernel or virtual NIC.

The executable boundary is:

```text
Ethernet/IPv4 frame
  -> exact NIC_RX + buffer WRITE authority
  -> protocol = 17
  -> UDP length >= 8 and exactly equals IPv4 payload length
  -> IPv4 UDP checksum 0 accepted as omitted, otherwise pseudo-header checksum
  -> development endpoint 49152
  -> opaque payload reflection
  -> recomputed UDP + IPv4 checksums
  -> exact NIC_TX + buffer READ authority
```

The fixed port is a development witness, not a socket table and not kernel
policy.  The formal gate is `anka94d_udp_contract.kleis`: 13 positive examples
with five deliberate false witnesses.  Seven executable witnesses were added
over the closed 894-test IPv4/ICMP baseline, closing Phase 9.4d at 901 tests.


### Stage 40: Single-Connection TCP State Machine in Real Anka C (Phase 9.4e)

Phase 9.4e introduces the first stateful transport service.  The protocol logic
lives in `userspace/system/services/net/tcp.c`; Rust remains virtual-NIC test
scaffolding and the kernel remains protocol-opaque.

The first TCP service is deliberately a strict single passive connection:

```text
LISTEN
  -- valid SYN --> SYN_RCVD
  -- exact final ACK --> ESTABLISHED
  -- exact in-order data --> ESTABLISHED + ACK
  -- exact in-order FIN|ACK --> final ACK + CLOSED
```

The accepted envelope is the strict Phase 9.4c IPv4 subset with protocol 6,
local destination `10.0.0.2`, fixed 20-byte TCP header (`data offset = 5`),
mandatory IPv4-pseudo-header TCP checksum, and temporary development endpoint
`49153`.  TCP options, IP fragmentation, retransmission timers, out-of-order
queues, simultaneous open, multiple connections, congestion control, and
socket multiplexing are explicitly deferred.

The passive-open witness uses deterministic local ISS `0x414e4b41` (`ANKA`).
This is test/service configuration, not a claim about production TCP ISN
selection.  SYN consumes one peer sequence number.  The final handshake ACK
must name the exact saved peer IPv4/port tuple and satisfy
`SEQ == RCV.NXT` and `ACK == SND.NXT`.  Established payload is accepted only
in-order with the same exact acknowledgement relation, and advances `RCV.NXT`
by the exact payload byte count.  FIN similarly requires the exact current
sequence/acknowledgement and consumes one sequence number.

Control replies are freshly serialized as 60-byte Ethernet frames containing a
40-byte IPv4/TCP packet.  Bytes 54..59 are zeroed before TX.  This is important
for an ACK generated in response to a longer data segment: received payload is
not accidentally reflected as Ethernet padding.  IPv4 and TCP checksums are
recomputed in C for every SYN-ACK or ACK.

The persistent TCP service adds no new authority mechanism, but unlike the
one-shot UDP/ICMP witnesses it must wait for future unsolicited NIC activity.
Its exact device handle at deterministic slot `0:0` therefore carries
`EVENT_WAIT|NIC_RX|NIC_TX`, with one exact RW DMA-buffer capability at `1:0`
and the buffer mapped at `0x10000`.  `SYS_NIC_RX` remains a finite DMA
operation: an empty RX queue returns error 9 rather than blocking.  The service
then uses `SYS_DEV_EVENT_WAIT` with the last observed device epoch and retries
finite `SYS_NIC_RX` after wakeup.  RX still requires WRITE and TX still
requires READ on the presented buffer capability; TCP state and event waiting
add no ambient authority.

The governing formal gate is:

```text
anka94e_tcp_contract.kleis                  16 positive examples
anka94e_tcp_contract_false_witnesses.kleis   7 deliberate false claims
```

Eight executable witnesses are added over the closed 901-test UDP baseline;
the expected Phase 9.4e Rust gate is 909 tests.


### Stage 41: Process-Facing Stream Socket Service (Phase 9.4f)

Phase 9.4f places the first application-facing byte-stream boundary above the
single-connection TCP state machine.  No kernel socket syscall is added.
`userspace/system/services/net/socket.c` remains an ordinary CC_B-compiled
user-space process that owns the NIC/TCP state, while
`userspace/bin/socket_echo.c` is an ordinary client process with no NIC
capability.

The executable topology is:

```text
external TCP peer
  -> exact EVENT_WAIT|NIC_RX|NIC_TX authority
  -> /system/services/net/socket
       owns peer tuple + RCV.NXT + SND.NXT
       owns TCP checksum/header serialization
       |
       | exact ProcessKey IPC: CONNECTED / DATA(n) / CLOSED
       | explicitly shared 1024-byte stream buffer
       v
     /bin/socket_echo
       no NIC capability
       no TCP sequence/acknowledgement inputs
       |
       `-- exact ProcessKey IPC: SEND(n)
```

The first socket service is deliberately one passive stream connection on the
same development TCP endpoint `49153`.  It is not yet a descriptor table or a
POSIX API.  Its process-facing protocol is intentionally tiny:

```text
1             CONNECTED
2             CLOSED
4096 + n      DATA(n), 1 <= n <= 1024
8192 + n      SEND(n), 1 <= n <= 1024
```

`DATA(n)` means exactly `n` opaque TCP payload bytes have been copied into the
shared stream buffer.  `SEND(n)` means the exact client requests that the first
`n` bytes currently in that same buffer be serialized as TCP payload.  The
application never supplies a peer tuple, TCP flags, sequence number,
acknowledgement number, checksum, Ethernet address, or NIC handle.

The shared buffer is explicit bootstrap authority rather than ambient memory.
The socket service maps it at `0x1c000`; the client maps the same object at
`0x18000`.  The service retains its private NIC DMA buffer at `0x18000`.
The ordinary client receives no capability-table entries at all in the Phase
9.4f witness; in particular it has no device capability and no DMA capability.
CPU access to the shared object comes only from the explicit per-domain memory
grant used to construct the two-process witness.

Generation-qualified IPC is the process boundary.  The socket service sends
notifications with `SYS_SEND_KEY` to the exact client `ProcessKey`, and after a
DATA notification blocks with `SYS_RECV_WAIT` for that exact client
incarnation before consuming a SEND request.  The client similarly uses
`SYS_RECV_WAIT` against the exact socket-service incarnation.  A pathname or
socket endpoint does not create IPC or NIC authority.

The first socket protocol intentionally alternates network and application
work rather than introducing a new kernel wait-any primitive.  While waiting
for future network traffic, the service uses the Phase 9.3d finite-RX plus
`SYS_DEV_EVENT_WAIT` discipline.  After delivering one bounded DATA event it
waits on the exact client for the corresponding SEND request, then returns to
network waiting.  This half-duplex request/reply seam is sufficient for the
next HTTP milestone and leaves general event multiplexing to a phase that
actually requires it.

A client SEND is serialized with TCP sequence `SND.NXT` and acknowledgement
`RCV.NXT`; the application cannot select either value.  After successful TX,
`SND.NXT` advances by the exact application byte count.  Incoming data reaches
the shared buffer only after the same exact-tuple, checksum, in-order SEQ, and
ACK validation frozen by Phase 9.4e.  Accepted FIN becomes a CLOSED
notification after the final TCP ACK.

The governing formal gate is:

```text
anka94f_socket_contract.kleis                  14 positive examples
anka94f_socket_contract_false_witnesses.kleis   7 deliberate false claims
```

Seven executable witnesses are added over the closed 909-test TCP baseline;
the expected Phase 9.4f Rust gate is 916 tests.  The end-to-end witness sends
`ping` over TCP, proves the ordinary client sees only those four stream bytes,
has the client write `pong` into the shared buffer, and verifies that the
socket service alone constructs the corresponding TCP payload and sequence
state.


### Stage 42: HTTP `/alive` Above the Process-Facing Socket Boundary (Phase 9.4g)

Phase 9.4g reaches the original networking milestone without adding any new
kernel networking primitive. `userspace/system/services/net/httpd.c` is an
ordinary CC_B-compiled application process above the Phase 9.4f socket service.
It has no NIC capability, no DMA capability, no TCP peer tuple, and no access to
TCP sequence or acknowledgement state.

The executable topology is:

```text
external TCP peer
  -> /system/services/net/socket
       owns Ethernet / IPv4 / TCP / NIC state
       |
       | CONNECTED / DATA(n) / CLOSED
       | explicitly shared 1024-byte stream buffer
       v
     /system/services/net/httpd
       parses HTTP request bytes only
       writes HTTP response bytes only
       |
       `-- SEND(n)
```

The first HTTP contract is deliberately bounded. One complete request must
arrive in one socket `DATA(n)` notification with `1 <= n <= 1024`. The accepted
route has the exact request line:

```text
GET /alive HTTP/1.1\r\n
```

and the request must terminate in `\r\n\r\n`. Header bytes between the request
line and the terminating blank line are opaque at this stage: they affect no
authority and are not interpreted. A matching request produces exactly:

```text
HTTP/1.1 200 OK\r\n
Content-Length: 16\r\n
Connection: close\r\n
\r\n
Anka64 is alive.
```

The HTTP stream response is 74 bytes and its body is exactly 16 bytes. Any
other complete/incomplete first request receives the bounded 64-byte response
`HTTP/1.1 404 Not Found` with `Content-Length: 0` and `Connection: close`.
The application then waits for socket `CLOSED`; it never manipulates transport
state directly.

This phase intentionally does not claim general HTTP stream semantics. Request
reassembly across multiple DATA notifications, pipelining, request bodies,
chunked transfer coding, persistent HTTP connections, general header semantics,
TLS, and concurrent clients are deferred. The one-DATA rule matches the current
half-duplex socket protocol and is sufficient to close the literal architectural
milestone:

```text
GET /alive HTTP/1.1 -> "Anka64 is alive."
```

The governing formal gate is:

```text
anka94g_http_contract.kleis                  15 positive examples
anka94g_http_contract_false_witnesses.kleis   8 deliberate false claims
```

Seven executable witnesses close Phase 9.4g over the 916-test socket baseline;
the runtime gate is 923/923 tests.  The formal gate closes at 15/15 positive
examples with 0/8 deliberate false witnesses accepted. The end-to-end witness performs
a real TCP handshake, delivers the HTTP request through the socket process,
verifies the exact 200 response bytes and checksums on the transmitted TCP
segment, acknowledges the response, sends FIN, and observes both socket and HTTP
processes terminate through their ordinary protocols.

### Stage 43 (in progress): Second-Generation Self-Hosted Anka C Toolchain (Phase 10)

Phase 9.4g closed the original CPU-to-HTTP vertical slice and supplied the client
for Phase 10. The historical CC_B limitations—eight-character identifiers,
restricted literals and absent source/module composition—motivated AnkaCC2.
Phases 10.0–10.8 have now delivered the second-generation toolchain and protected
service rebuild. The remaining Phase 10 work includes the 10.9 authority/supply-chain
audit and the ongoing 10.10 network persistence refinement; the lineage and bootstrap
rationale below remain applicable.

Phase 10 therefore builds **AnkaCC2**, a second-generation self-hosted C
toolchain, using the existing authoritative CC_B as its bootstrap compiler.
The goal is not immediate ISO C conformance.  The goal is an explicitly defined
freestanding **Anka C v2 (AC2)** profile large enough to write the Anka compiler,
system services, libraries, and applications without shaping their architecture
around bootstrap-era compiler limits.

The existing compiler lineage is historical and remains unchanged:

```text
CC_A --compile canonical AnkaCC64 source--> CC_B
CC_B --compile canonical AnkaCC64 source--> CC_C
                                           CC_B == CC_C
```

`CC_C` is already the fixed-point witness for CC_B and is not renamed or reused
for the new compiler.  AnkaCC2 uses an explicit generation-qualified bootstrap
lineage:

```text
CC_B   + source(AnkaCC2) -> CC2_0        bootstrap image
CC2_0  + source(AnkaCC2) -> CC2_1        first self-compile
CC2_1  + source(AnkaCC2) -> CC2_2        second self-compile

required fixed point:  CC2_1 == CC2_2

on closure: authoritative AnkaCC2 := CC2_1
```

`CC2_0` is not required to equal the fixed point because it is produced by the
older compiler.  The initial AnkaCC2 source must remain expressible in the
language CC_B already compiles.  After AnkaCC2 reaches a fixed point, later
source may adopt AC2 features only through staged bootstrap:

```text
old authoritative CC2 -> compile new CC2 source -> candidate new CC2
candidate new CC2      -> recompile same source -> fixed-point witness
```

The compiler bootstrap is therefore provenance, not nomenclature: every
accepted compiler artifact must have an exact compiler generation, exact source
artifact, successful compilation result, and sealed output behind it.

#### Artifact provenance is not defined by PKI

Anka treats provenance as a policy-recognized relationship between an authority
and an **exact sealed artifact**, not as a synonym for any particular network
PKI.  The irreducible statement is:

```text
this authority, trusted here for this purpose, vouches for this exact sealed artifact
```

The evidence carrying that statement may be a conventional certificate/signature
chain, an offline signing key, a locally controlled build authority, an
organization-specific attestation service, or a physical chain of custody.  A
high-assurance installation may legitimately send its own courier/emissary to a
supplier, receive physical media under observation, and carry that exact object
across an air gap.  Historically the equivalent chain often looked like:

```text
known vendor -> ordered media -> sealed package -> postal/courier custody
             -> receiving records -> machine-room operator
```

That channel is not magically trustworthy merely because it is physical; rather,
local policy may recognize the vendor, custodian, purchasing record, package, and
operator as evidence establishing the artifact's provenance.  The Internet
collapses much of that surrounding institution into `untrusted network -> bytes`,
so cryptography must often carry evidence that was previously supplied out of
band by custody, records, recognizable media, and people.

Accordingly PKI is one **mechanism for transporting an attestation**, not the
definition of provenance.  A valid signature from an unrecognized key creates no
Anka authority, and provenance by itself creates no execution authority.
Cryptography can authenticate/integrity-protect the attestation; Anka policy
decides whether the attesting authority is recognized for the namespace/purpose,
and ordinary exact-artifact + execution admission still decides whether state may
change.  The eventual Phase 10.9 supply-chain closure should therefore preserve
both lineages explicitly:

```text
artifact lineage:   source -> compiler generation -> sealed output -> linked artifact
trust lineage:      local policy -> recognized attesting authority -> exact artifact

provenance != transport mechanism != execution authority
```

#### AC2 language pressure and first scope

Phase 10.0 freezes the exact AC2 profile before implementation.  The planned
first profile is driven by software already present in the tree and includes,
in staged form:

- practical identifier lengths rather than the current eight-character limit;
- integer literals capable of denoting full target-width values, including
  hexadecimal constants needed by systems code;
- ordinary character/string literal use without bootstrap-specific contortions;
- function prototypes and explicit declarations across translation units;
- arrays and pointers with specified target-width semantics;
- `struct`, `typedef`, and `enum` sufficient for system interfaces and packet
  descriptions;
- explicitly specified global/constant-data semantics once the executable
  image model can represent them safely;
- separate translation units with named imports/exports;
- source/header composition sufficient for the real
  `userspace/include/anka/...` tree.

This list is a roadmap, not a claim of ISO C conformance.  Optimizing code
generation, dynamic linking, ELF compatibility, a hosted libc/POSIX
environment, C++, a complete historical C preprocessor, and undefined-behavior
compatibility are not Phase 10 goals unless a real Anka client demonstrates the
need.

#### Relocatable object modules and linking

Separate compilation introduces a new artifact class.  Phase 10 will define a
small **Anka Object Module (AOM)** rather than inheriting ELF wholesale.  The
minimum semantic content is:

```text
AOM = {
  version,
  code / read-only-data sections,
  exported symbols,
  imported symbols,
  typed relocations,
  section bounds and alignment metadata
}
```

The exact byte format is frozen only when Phase 10.3 begins.  The important
architectural rules are fixed now:

```text
symbol name          != authority
source/header path   != authority
successful compile   != execution authority
successful link      != execution authority
relocation           != capability creation
```

The static Anka linker (`ankald`, working name) is an ordinary user-space tool.
It resolves only declared symbols, rejects duplicate or unresolved required
symbols, validates every relocation against its owning section, and constructs
a linked executable artifact transactionally.  A failed link publishes no
partially linked executable.  Final W/X/R permissions continue to come from
Anka object lifecycle and capability rules, not from source-language names or
linker convention.

The linked output should preserve Anka's existing permission separation rather
than flattening everything into one writable image: executable code is sealed
and executable, literal/read-only data is non-writable, and any future writable
data image is represented explicitly rather than hidden inside an executable
blob.  Phase 10 may extend the executable-artifact descriptor as required, but
must not weaken W⊕X to accommodate a conventional object format.

#### Source bundles and headers without host semantic compilation

Anka still has no general guest filesystem, while development source lives in
the mirrored host `userspace/` tree.  Header support therefore must not quietly
turn the host into the C preprocessor.  The planned boundary is:

```text
host paths
  -> explicit read-only source bundle (path metadata + exact bytes)
  -> AnkaCC2 include/source resolution inside Anka
  -> AOM modules
  -> ankald inside Anka
  -> linked artifact
```

The Development Shell may package bytes and logical names into a source bundle,
but it must not perform C parsing, macro expansion, symbol resolution,
relocation, or linking.  Logical source/include names remain metadata and grant
no Anka authority.  The first source-composition step should support the header
mechanisms actually required by Anka userspace; full macro/preprocessor
semantics are earned by real clients rather than copied wholesale from Unix C
toolchains.

#### Phase 10 decomposition

| Phase | Delivered scope | Status |
|---|---|---|
| 10.0 | AC2 language, bootstrap and object/link authority contracts | Closed |
| 10.1 | AnkaCC2 lexer/parser under CC_B | Closed |
| 10.2 | Declarations, types and calling convention | Closed |
| 10.3 | AOM objects and separate translation units | Closed |
| 10.4 | Guest static linker and permission-aware artifacts | Closed |
| 10.5 | Immutable source bundles, headers and include preprocessing | Closed |
| 10.6 | Exact AnkaCC2 self-host fixed point | Closed |
| 10.7 | Protected local pointer ABI and application rebuild | Closed; DN-59 fixes its scope |
| 10.8 | Shared allocation, compiler resource growth, typed modules and protected network-service rebuild | Closed; final evidence in DN-71 |
| 10.9 | Identity/authority model, supply-chain closure and hostile CPU-to-HTTP audit | T1 and initial T2 model delivered; persistence/evidence refinements implemented in 10.10; bounded RR110 boot admission accepted; general enrollment/whole-machine reboot, broader T3–T5 and production integration open; DN-72 |
| 10.10 | Durable network persistence using the artifact/publication foundation | Bounded upload/download, stored launch/restart, SC110 profiling, hosted identity/local grants, LK110 real guest/file bridge, BR110 readiness and IE110/EP110 reference checkpoints accepted. SU112 real issuance and SU113 private Rust continuation passed and merged. SU114 local permits passed laptop acceptance and merged; SU115–HB117 passed laptop Python, focused/full Rust and CLI gates and merged. Publication and public hosted boot are connected; real composed laptop boot/restart/revocation acceptance passed; stronger provider rollback resistance remains open. See [current evidence](docs/ACCEPTANCE.md#current-checkpoint) and DN-72. |

Phase 10.8's implementation chronology and test commands live in
[DN-71](DESIGN_NOTES.md#dn-71). The repeated allocation/worker/compiler progress
narrative formerly here has been consolidated there. Phase 10 as a whole remains
open for 10.9 and 10.10 persistence work; producing `/alive` is not
evidence of requester authorization or durable storage.

#### Phase 10.8 accepted architectural boundary

The common allocation service supports independent process-private C clients.
Owner identity binds process incarnation, execution context, domain and a fresh
account serial. Stable slot/generation history, checked ObjectId issuance,
physical/virtual claims, cleanup credit and quota are reserved together before
publication. Generations do not rewind; exhausted identities retire. Fixed
retained metadata stays charged. Reusable extent indices include precharged
insertion capacity; cancellation returns only exact unpublished reservations.

Private attachment gives no application authority. The entire rounded backing
and pointer tags are initialized before logical bounds, grants and a protected
result become visible together. Later trusted writes invalidate initialization
evidence. Attached failure always retains custody and charges for cleanup.
Current lifetime checks reject stale aliases in registers, cells and saved
contexts; clearing one alias is not revocation. Full-frame initialization also
precedes local authority publication, while event return restores an existing
lifetime without scrubbing it. Legacy object destruction is not a universal
zero-on-free guarantee.

Cleanup closes access, accounts for admitted work, retires authority, scrubs and
returns backing in that order. Exact backend tickets remain pinned and counted
until terminal consumption; timeouts and notifications do not prove drainage.
Worker fencing/recovery preserves obligations and invalidates old leases. Each
software scrub step clears at most 4096 bytes and tags under exclusive Fabric
access; recovery restarts with fresh evidence. Release refunds only returned
payload, never retained capacity. New allocations still need current
initialization evidence. Shared heap export/DMA, moving compaction, native SMP
and cache/timing guarantees require separate refinements.

Compiler jobs are clients of this shared service. Immutable inputs, producer
admission, source/workspace/output growth, capture, retained candidates,
preprocessing, linking and application execution have explicit bounded custody
and charges. Retry requires actual prior-owner cleanup, unchanged frozen source
and provenance, and the carried finite work budget. Another client's authority
and publication survive failure or exhaustion. No partial artifact becomes a
successful publication. Configured quotas, language/format limits and profile
bounds still apply; automatic growth does not promise unlimited compilation.

Publication binds exact bytes, ordered dependencies, tools, profile and current
authority into a fresh READ-only artifact and receipt. It grants no execution
permission. Separate admission and execution checks preserve W⊕X and lifetime
rules. Typed module interfaces compare public type evidence rather than local
numeric type IDs; private heap pointers retain authority through supported calls.
The ordinary rebuild command composes these steps and the protected network
services. The accepted network boundary is the bounded virtual-NIC packet path
and single-connection TCP/socket/HTTP exchange, with legacy tests retained as
reference coverage. It is not yet an authenticated external service.

<a id="phase-109-authority"></a>

#### Phase 10.9 — identity, authority and supply-chain closure

**Historical T1/T2 formal checkpoint, 2026-11-04.** The bounded hosted
authority/enrollment/boot composition subsequently passed SU116/HB117. Production
registration and independently retained rollback protection remain open.
Three new Kleis pairs locally pass 132 positive witnesses (18 quantified laws)
and explicitly disprove all 114 hostile assertions. Recognition, installation
enrollment and direct-anchor grant admission are modeled; the source and exact
proof boundary are recorded in [DN-72](DESIGN_NOTES.md#dn72-t1).
The remaining work refines the existing grants, attenuation, execution authority,
artifact receipts and process-incarnation contracts into an installation-wide
identity/authority model. [DN-72](DESIGN_NOTES.md#dn-72) is the detailed plan.

One deliberately configured trust anchor defines recognized principals. A person
is its opaque person identifier; Anka64 does not resolve human aliases or civil
identities. An enrolled installation and a logical workload are distinct from
where they run. Each boot and process execution has its own incarnation. CPU/GPU
serial numbers, VM placement and physical ownership are not mandatory identity
representations. An artifact has exact identity/provenance but does not itself
act as a principal.

Recognition, artifact endorsement and permission to execute or perform an
operation are separate decisions. A valid credential supplies evidence; it does
not mint ambient capability authority. Scoped grants must bind the subject,
issuer, resource, operation, validity and delegation conditions. A service acting
for a caller must preserve that caller's authorized scope rather than donate its
own authority. Network and local requests use the same grant semantics, with
separate evidence-validation boundaries.

Initial installation deliberately selects the anchor and requires authorized
enrollment/administration. Reboot retains enrollment but revalidates the trust
configuration, selected artifacts and applicable grants before admitting normal
work under a fresh boot incarnation. Saved process capabilities, continuations
and outstanding request identities cannot simply become live again. Expiration,
revocation freshness, rollback and recovery require explicit evidence and failure
policies. A valid old signature alone cannot establish current authorization.

The technology and standards remain undecided. Formalization must state its
trusted evidence, time, persistence and host assumptions, and distinguish them
from proved transition properties. The first bounded gate covers enrollment,
principal recognition and direct-anchor scoped grant admission. It checks current
resource generation, exact scope, expiry, evidence status and serialized
before/after state; it grants no executable capability. Reboot/freshness and
request-to-execution composition require refinement before production runtime integration. The final 10.9
CPU-to-HTTP gate must demonstrate authorized operation and hostile denial under
that model, building on the accepted 10.8 rebuild rather than reopening it.

<a id="phase-1010-storage"></a>

#### Persistence foundation and Phase 10.10 implementation

**Historical foundation (2026-11-04):** the initial T2 model, Rust core and
host-local durable adapter were delivered without a network service. Subsequent
10.10 work now accepts guarded host TCP/file transport, guest upload/download,
fresh live launch and bounded RR110 restart.
The initial results below retain their original scope; see
[DN-72 current status](DESIGN_NOTES.md#dn72-status) for the latest evidence.
The [DN-72 storage review](DESIGN_NOTES.md#dn72-storage-foundation) inventories the
existing artifact, receipt and publication contracts and records the original
formal work sequence. The persistence/reboot contract belongs in Phase 10.9 T2, composed with
T3 caller authority and T4 artifact/execution admission. Phase 10.10
supplies the concrete durable network service. This is an explicit roadmap
extension, not a change to the accepted Phase 10.8 boundary.

**Launching a stored program (SL110 foundation; SR110 live and RR110 bounded restart accepted).** A running Anka64 installation must
be able to start a fresh process from a durable linked image named by artifact
identity. This ordinary launch neither reads the boot selection to choose the
program nor changes it, and does not reserve a boot incarnation. After a normal
reboot, the same loader must work with fresh local bindings and current execute
authority. See the [live and post-reboot acceptance tests](DESIGN_NOTES.md#dn72-stored-launch).

The [T2 evidence record](DESIGN_NOTES.md#dn72-t2) reports 87 positive witnesses
(including 15 quantified laws) and 72 explicit hostile disproofs. The initial
model separates durable conditional record commit from boot admission, bounds
retry history to one retained outcome with a nonresetting sequence, and requires
external fresh boot-attempt evidence after restart. A complete backend commit is
a trusted premise in the abstract T2 model, refined by the host-local adapter
and its stated filesystem assumptions. The developer passed all 29 core/backend
tests in 0.37 seconds and the 51-positive/45-hostile backend theory gate. Use
`scripts/check-anka110-persistence-reference.sh` for the expanded reference suite
without CC2/bootstrap. RR110 now wires T2/BootLatch into bounded guest admission;
general installation/enrollment and whole-machine boot integration remain open.
Neither this bounded acceptance nor the earlier results close all of T2 or 10.10.

AOM supplies structured executable-object bytes and type/interface evidence.
Full source/tool/dependency provenance and publication authority are maintained
by the surrounding receipt/publication services, not wholly inside AOM. Their
atomic in-memory record insertion is the semantic foundation for durable
publication, but neither a disk commit nor a portable authenticated receipt.
Fabric object IDs, heap generations and process/context handles are local;
persistent references must be distinct and imported into fresh local bindings.

The initial design separates immutable artifacts from mutable revision-controlled
records for enrollment, current selections and boot-incarnation reservation.
It uses one authoritative server with concurrent clients. Authorized conditional
commit, durable request-outcome recovery, bounded retention/quotas and current
policy checks must be formalized before implementation. Stored evidence grants
no execution permission; authentic old records do not establish freshness.
Bootstrap access to the store cannot depend solely on credentials held inside it.

A Rust reference server can run with local backing and loopback tests without
an external cloud service. Anka64 C will implement the same defined protocol and
state transitions, first as a client. The first host backend uses a private local snapshot file with atomic rename,
flush barriers and a stable advisory writer lock. A version-1 bounded reference
wire contract is formalized; its Rust codec/dispatcher/loopback/client has 83
passing developer tests and the checkpoint is merged.
This original bounded core consumes trusted evidence. Later LA110/LK110 provide
real hosted identity verification, and SU116/HB117 subsequently passed bounded
hosted enrollment/boot. Production registration and independent rollback protection
remain open; reference hosted acceptance does not establish them.
The core's fixed CRC-protected encoding detects corruption and is
not authenticated remote evidence. See the [backend record](DESIGN_NOTES.md#dn72-local-backend)
for host assumptions, uncertain-commit fencing and developer test commands. Crash injection and common Rust/C operation traces must distinguish
volatile visibility from acknowledged durability. Replication, general filesystem
semantics and protection against malicious storage or whole-snapshot rollback
require additional explicit assumptions/refinements; they are not implied by
hashes or the existing in-memory epoch counters.

#### Historical phase contracts

The sections below retain language/ABI and mechanism detail from their delivery
checkpoints. Intermediate test counts are historical; current closure evidence
is the [DN-71 final record](DESIGN_NOTES.md#phase-108-final-evidence).

#### Phase 10.0 closure: AC2, bootstrap, and AOM/link contracts

Phase 10.0 is formal-first and is closed before AnkaCC2 implementation begins.
It adds no compiler code and no new axioms.  The contract is intentionally split
into three independently executable theories so language-profile decisions,
bootstrap provenance, and object/link authority cannot hide inside one another.

**AC2 profile contract** (`anka100_ac2_profile_contract.kleis`): the first AC2
target profile uses C-style ASCII identifiers of 1..63 bytes, preserving a
bounded symbol representation while decisively removing CC_B's eight-byte
ceiling.  Unicode identifiers remain deferred.  Integer tokens must preserve
the complete 64-bit target magnitude; exact signed/type interpretation belongs
to Phase 10.2.  Byte character/string literals, prototypes, pointers, arrays,
`struct`, `typedef`, `enum`, separate translation units, and source/header
composition are requirements of the target AC2 profile.  Development source
bundles are exact read-only bytes plus unique logical names.  Host C parsing,
macro expansion, symbol resolution, or linking makes the authoritative closure
path invalid.  Source and header names grant no authority.

**CC2 bootstrap contract** (`anka100_cc2_bootstrap_contract.kleis`): the only
initial lineage is

```text
CC_B -> CC2_0 -> CC2_1 -> CC2_2
```

and every published compile result requires successful compilation, sealed
output, and exact current compiler/source generations.  `CC_B -> CC2_1` and
other skipped edges are invalid.  Fixed-point acceptance requires the exact
same source across the bootstrap chain and byte-identical `CC2_1 == CC2_2`;
`CC2_0 == CC2_1` is explicitly *not* required because CC2_0 is produced by the
older compiler.  Host compiler/preprocessor/symbol-resolver/linker semantics are
forbidden from the closure chain.

**AOM/link authority contract** (`anka100_aom_link_contract.kleis`): AOM version
1 is the first semantic version; its exact byte encoding remains deferred to
Phase 10.3.  Required imports resolve to exactly one definition, duplicate strong
definitions are rejected, sections must be bounded/nonempty/aligned, relocations
must have nonzero in-section width and compatible declared targets, and linked
permissions preserve RX code plus R-only non-executable literal/data sections.
Link publication is transactional: a failed, incomplete, unsealed, stale, or
semantically invalid link publishes no executable artifact.  Even a valid linked
artifact remains inert until exact artifact validation, explicit execution
authority, and normal spawn admission all hold.  Source names, header names,
symbol names, relocations, and successful linking create no capability and may
not amplify runtime authority.

The six Phase 10.0 theories close at:

```text
AC2 profile:       12/12 positive, 0/6 hostile accepted
CC2 bootstrap:     13/13 positive, 0/7 hostile accepted
AOM/link:          30/30 positive, 0/13 hostile accepted
-------------------------------------------------------
Phase 10.0 total:  55/55 positive, 0/26 hostile accepted
```

The hostile suites explicitly assert the forbidden shortcuts: restoring the old
identifier ceiling, using host preprocessing, treating paths as authority,
skipping bootstrap generations, accepting stale compiler/source generations,
closing on changed source or nonidentical self-compiles, resolving zero/multiple
definitions, accepting out-of-bounds or incompatible relocations, permitting
W+X output, publishing failed links, or deriving execution/capability authority
from names or linking.  Every hostile claim is disproved by Z3 rather than merely
left unobserved.

These are structural/toolchain-protocol proofs, not a claim that Kleis has proved
all AC2 or AnkaCC2 compiler semantics.  Semantic correctness remains subject to
the permanent compiler corpus, self-hosting, fixed-point identity, hostile source
programs, and the Phase 10 CPU-to-HTTP rebuild gate.

#### Phase 10.1 implementation: CC_B-built AnkaCC2 stage 1

Phase 10.1 introduces the first real AnkaCC2 implementation at
`userspace/system/compiler/ankacc2_stage1.c`.  The source is intentionally
written inside CC_B's existing source language so the bootstrap edge is real:

```text
CC_B + ankacc2_stage1.c -> sealed AnkaCC2 stage-1 compiler
```

The stage-1 compiler reuses the already-audited CC_B compiler-process ABI: exact
source bytes are mapped read-only, compiler workspace/output mappings remain the
same, and compile-only mode seals output without executing it.  A development
bridge may present the CC_B-built compiler image to that ABI, but it does not
grant execution authority to the produced program.

The first parser envelope is deliberately smaller than the full AC2 target:

```text
identifier := [A-Za-z_][A-Za-z0-9_]{0,62}
integer    := decimal-u64 | 0[xX]hex-u64
function   := int identifier() { return expression; }
expression := integer | identifier()
program    := function+
```

Decimal and hexadecimal width are magnitude rules, not spelling-length rules:
leading zeroes do not consume the 64-bit magnitude budget.  The lexer preserves
all 64 bits, and the direct backend synthesizes a full target word rather than
forcing values through the old 18-bit `MOVI` source-literal ceiling.

Stage 10.1 intentionally emits the existing direct executable form.  It emits no
AOM and performs no static linking; those boundaries remain Phase 10.3 and 10.4.
Its direct code generator supports zero-argument functions, exact function-name
resolution, forward-call fixups, one return expression, and a small stack frame
that preserves Anka64 CALL/RET return authority across nested calls.

The stage-1 workspace diagnostic contract is stable:

```text
1  invalid lexical byte/token
2  identifier exceeds 63 bytes
3  integer magnitude exceeds 64 bits or malformed hex token
4  source is outside the stage-1 parser grammar
5  duplicate function definition
6  missing main
7  unresolved function call
8  compiler table/output resource bound exceeded
```

Nine executable Phase 10.1 witnesses exercise the real compiler path:
CC_B builds AnkaCC2; a 63-byte identifier containing uppercase/underscore
characters compiles and executes; 64-byte identifiers fail; maximum hexadecimal
and decimal `u64` literals execute as `0xffffffffffffffff`; leading zeroes do
not fake width; above-u64 spellings fail; intentionally unsupported parameter
and expression grammar fails; and duplicate/missing/unresolved function cases
produce stable diagnostics.  After correcting the bootstrap-source grammar
issue described in DN-43, the complete Rust regression suite closes at:

```text
932 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out
```

Thus all nine new Phase 10.1 runtime witnesses and the prior 923-test baseline
pass together.  Phase 10.1 is runtime-closed.

The Phase 10.1 refinement theory closes independently at:

```text
anka101_ankacc2_frontend.kleis                  15/15
anka101_ankacc2_frontend_false_witnesses.kleis  0/8 hostile accepted
```

with no new axioms.  The theory explicitly records that Stage 10.1 does not yet
emit AOM and that successful compilation creates no execution authority.

#### Phase 10.2 implementation: AC2 declarations, types, and direct ABI

Phase 10.2 adds a second CC_B-buildable compiler source at
`userspace/system/compiler/ankacc2_stage2.c`.  Stage 1 remains intact as the
closed lexical/parser checkpoint; Stage 2 deliberately keeps the same supervised
source/workspace/output process ABI and the same compile-only sealing boundary:

```text
CC_B + ankacc2_stage2.c -> sealed AnkaCC2 stage-2 compiler
AnkaCC2 stage 2 + typed AC2 source -> sealed direct executable
```

This is still pre-AOM.  Type-system growth does not silently introduce a linker,
a writable global-data segment, or execution authority.

The first explicit AC2 data model is:

```text
int       size 8, align 8
char      size 1, align 1
pointer   size 8, align 8
enum      int representation (size 8, align 8)
void      no object representation
```

Pointers may be nested.  Fixed local arrays have a positive extent and decay to
an element pointer when used as function parameters.  Struct fields are laid out
in declaration order with each field aligned to its type alignment; the final
struct size is rounded to the maximum field alignment.  Thus, for example,
`struct { char c; int x; }` places `c` at 0, `x` at 8, and has size 16.
For the Stage-2 arithmetic subset, `char` values are integer-promoted to `int`
before `+`/`-`; this does not change their one-byte object representation.  Scalar
value compatibility admits both `char`→`int` widening and `int`→`char` narrowing;
the latter stores the low byte and later loads it zero-extended into the word ABI.  Arrays,
structs, and local frame growth are bounded explicitly: Stage 2 admits at most
1024 elements per fixed extent and at most 8192 bytes of stack-resident typed
objects per function.  Incomplete recursive-by-value fields are rejected;
pointers to previously introduced/incomplete struct identities remain the
recursion mechanism.

`typedef` preserves the exact target type.  Named enums have the `int`
representation and introduce compile-time enumerator constants.  Stage 2 also
adds `sizeof(type)` and `sizeof(type[extent])` as an executable layout witness.
The current direct expression slice supports integer/enum values, scalar locals,
address-of, 64-bit pointer dereference, function calls, and integer `+`/`-`.
Struct member expressions and general array indexing are intentionally not
claimed by 10.2; the phase establishes declaration/layout/ABI semantics rather
than pretending the entire C expression language arrived at once.

The function ABI is now explicit rather than inherited accidentally from the
bootstrap compiler:

```text
arguments 0..3 : R0, R1, R2, R3
return value   : R0
caller         : evaluates arguments, then loads R0..R3
callee         : spills named parameters into its stack frame
LR / FP        : saved and restored by the callee
local objects  : stack-resident, bounded frame
```

Stage 2 supports at most four scalar or pointer parameters.  Arrays in parameter
position decay to element pointers.  Struct-by-value parameters/returns remain
deferred rather than inventing an aggregate ABI prematurely.  Prototypes and
definitions must match exactly in return type, argument count, and parameter
types.  A called prototype must resolve to a definition before publication.
`main` remains exactly an `int` zero-argument definition for the direct runner.

The direct executable format has no writable data mapping.  Consequently mutable
file-scope objects are rejected with a dedicated diagnostic instead of being
smuggled into executable memory:

```text
sealed code artifact != writable global-data authority
```

This is an architectural choice, not a permanent rejection of C globals.

TC140 update: the protected static-object path is now implemented; see
[its runtime checkpoint](docs/STATIC_STORAGE_RUNTIME.md). The older code-only
backend discussion below remains historical context.
  The
first honest file-scope data representation belongs with AOM section semantics,
where code/data permissions and relocation are explicit.

Stage-2 diagnostics extend the stable 10.1 set without changing codes 1..8:

```text
9   type/object mismatch
10  declaration/tag/alias error
11  prototype/definition signature mismatch
12  direct ABI limit or invalid aggregate-by-value use
13  object/layout/frame bound violation
14  mutable file-scope data unsupported by the direct backend
```

Twelve new Rust witnesses exercise the intended implementation path: CC_B builds
Stage 2; compatible four-register prototypes execute; array-parameter decay plus
address/dereference executes; typedefs and enum constants participate in typed
calls; struct/array `sizeof` reflects real layout; byte-sized `char` survives a
word-register ABI; prototype mismatch, fifth argument, struct-by-value ABI,
recursive-by-value layout, zero arrays, mutable globals, unresolved prototypes,
void objects, and unknown typedefs are rejected with stable diagnostics.  The
final Cargo closure is **944/944 tests passing**, including all twelve `p102_`
witnesses, with 0 failures.

The executable formal refinement is already closed independently:

```text
anka102_ac2_types_abi.kleis                  23/23
anka102_ac2_types_abi_false_witnesses.kleis   0/14 hostile accepted
```

with no new axioms.  The hostile theory explicitly rejects word-sized `char`,
void objects, zero/over-bound arrays, misaligned struct layout, incompatible
prototypes, a fifth register argument, struct-by-value admission, failure to
decay array parameters, mutable globals in the code-only backend, premature AOM,
denial of the supported `int`→`char` scalar conversion, and type-checking as a source of execution authority.

The bootstrap source itself is statically constrained before runtime testing.
After the first runtime attempt exposed CC_B's flat per-function local-symbol
scope, block-local redeclarations in `primary`, `unary`, and `topitem` were
renamed so every bootstrap local is unique within its function.  The corrected
source is compact multiline C rather than a single minified line: 19,745 source
bytes remain below CC_B's 20,472-byte source limit while still being readable.
It uses at most four parameters per bootstrap function, 61/64 bootstrap
functions, at most 14/32 flat symbols in any function, no duplicate flat local
names, and about 368 call sites against CC_B's 512-fixup bound.  The largest
source integer literal remains 81,920, below CC_B's 131,071 source-literal cap.
Generated-text size is no longer estimated from source shape.  The
`p102_ccb_builds_real_ankacc2_stage2` runtime witness now measures the sealed
artifact returned by the real CC_B build and prints exact `code_bytes`,
`literal_bytes`, total occupied bytes, free-gap bytes, and the 81,920-byte output
arena limit.  It also asserts that occupied bytes plus the free gap account for
the complete arena.  This makes output pressure an executable measurement rather
than a design-note guess.  The authoritative value is the number printed by the
real Anka runtime test.

The flat-scope restriction is a property of the *bootstrap compiler*, not an
AC2 language rule.  A successor compiler must be written in the language of its
predecessor until the bootstrap edge has been crossed.

#### Phase 10.3 implementation: AOM v1 object emission and translation units

Phase 10.3 replaces the Stage-2 direct-executable publication path with a real
relocatable object boundary.  `userspace/system/compiler/ankacc2_stage3.c` is
still compiled by the real self-hosted CC_B lineage, but compiling an AC2
translation unit with Stage 3 produces an **Anka Object Module (AOM)** rather
than a runnable image:

```text
CC_B + ankacc2_stage3.c -> sealed AnkaCC2 stage-3 compiler
AnkaCC2 stage 3 + one AC2 translation unit -> sealed AOM v1 module
AOM v1 module != linked executable != execution authority
```

AOM v1 is now frozen at the byte level.  The format begins with magic
`ANKAOM1\0`, version 1, and a 112-byte header.  It contains one nonempty
8-byte-aligned code section, an optional read-only-data section, fixed-width
160-byte function symbol records, and fixed-width 48-byte typed relocation
records.  The first relocation kind is an eight-byte `CALL_PC20` code
relocation.  The Rust `AomModule` parser validates version, total/table geometry,
section bounds and alignment, symbol shape and uniqueness, public signature
types, relocation width/kind/bounds, and the requirement that an external call
relocation target an import record.  Parsing a structurally valid AOM creates no
capability and grants no execution authority.

Translation-unit semantics are deliberately linker-ready but stop before
linking.  Function definitions become strong code exports.  A called prototype
that has no same-module definition becomes a required import with its AC2 return
and parameter type metadata preserved.  An uncalled prototype is omitted.  A
forward call whose definition appears later in the same translation unit is
patched locally and therefore emits no external relocation.  A translation unit
does not require `main`; `main` becomes relevant only when a later link/load path
chooses an executable entry contract.  Raw translation-unit-local struct-tag
identity is not portable public ABI, so Stage 3 rejects public signatures that
would export such local type identity rather than silently assigning it a
cross-module meaning.

The Phase-10.3 bootstrap exposed an independent compiler-arena boundary that is
now an explicit architectural invariant.  The historical canonical/development-
shell CC_B fixed point retains its exact **81,920-byte (0x14000)** output arena;
that ABI is not enlarged and its legacy executable/literal geometry remains
unchanged.  Stage 3 is instead bootstrapped through a separately scoped extended
CC_B path whose output limit is supplied in the supervised workspace.  Its arena
is not estimated from source size: it is the largest page-aligned region that
fits below the fixed compiler-code mapping while preserving the existing child
stack and trap regions:

```text
0x30000 compiler-code base
- 0x12000 output base
- 0x04000 child stack
- 0x01000 child trap
= 0x19000 = 102,400-byte Phase-10 bootstrap output arena
```

`PhysicalPlacementManager` still chooses the physical extent.  The supplied
output limit determines the compiler child's virtual output extent, and ankad
derives the following stack/trap placement from that extent.  The distinction is
therefore explicit: **placement chooses where an extent lives; the compiler ABI
still has to state how large that extent is.**  Enlarging the Phase-10 bootstrap
arena must not mutate the canonical CC_B fixed-point source, ordinary development
shell compilation, or historical 80-KiB artifact geometry.

Stage 3 adds two stable diagnostics after the Phase-10.2 set:

```text
15  AOM module cannot be published (for example, empty code section)
16  public AOM signature uses translation-unit-local/nonportable type identity
```

The executable formal refinement closes independently at:

```text
anka103_aom_emission.kleis                  22/22
anka103_aom_emission_false_witnesses.kleis   0/15 hostile accepted
```

with no new axioms.  Eleven `p103_` runtime witnesses cover real Stage-3
bootstrap, export/import behavior, independent caller/callee translation units,
local forward-call patching, omission of unused prototypes, typed signature
preservation, rejection of code-empty modules and nonportable public types,
parser rejection of unknown versions and out-of-bounds relocations, and the
non-execution of emitted AOM bytes.  Together with the prior suite, Phase 10.3
closes at **955/955 Rust tests passing, 0 failures**.

Static linking remains exclusively Phase 10.4: no Phase-10.3 component resolves
imports across modules, applies relocations, creates writable data mappings, or
publishes a linked executable.

#### Phase 10.4 closure: userspace `ankald` and permission-aware linked artifacts

Phase 10.4 closes the first real static-link path without moving linker semantics
onto the host.  `userspace/system/compiler/ankald.c` is compiled by canonical
CC_B and runs as an ordinary Anka process.  It consumes an ordered set of exact
AOM v1 objects, resolves required imports to exactly one compatible export,
rejects duplicate strong definitions and signature mismatches, applies only the
first earned zero-addend `CALL_PC20` relocation, and constructs deterministic
linked code/read-only-data geometry.  AOM container headers are not copied into
the executable image, and out-of-range CALL displacements are rejected rather
than truncated.

The process transport and publication path preserve the authority distinction
proved before implementation.  `ankald` receives read-only AOM inputs plus an
RW scratch/result transport; it does not receive execution or SEAL authority
over its output.  After successful linker exit, the non-linking publication
path validates the result metadata, copies exactly the completed image into a
fresh object, and seals that object transactionally.  Symbol names, entry names,
relocations, and successful linking remain non-authoritative.

The two executable formal gates close independently at:

```text
anka104_ankald_static_linker.kleis                  37/37
anka104_ankald_static_linker_false_witnesses.kleis   0/28 hostile accepted
anka104_ankald_process_abi.kleis                    14/14
anka104_ankald_process_abi_false_witnesses.kleis      0/13 hostile accepted
```

The full runtime regression closes at **967/967 Rust tests passing, 0 failures**.
The Phase-10.4 witnesses include canonical-CC_B bootstrap of the real userspace
linker, real Stage-3-produced AOM caller/callee linking, exact forward/backward
CALL patching, deterministic ordered layout, duplicate/unresolved/signature
rejection, nonzero-addend rejection, AOM-header exclusion, optional read-only
data separation, exact sealed publication, and failed-link transactional
behavior.

#### Phase 10.5 formal gate: source bundles and include-only preprocessing

Phase 10.5 begins formal-first.  Before implementation, the source-composition
boundary is split into two executable Kleis refinements so source identity/name
resolution cannot hide inside preprocessing behavior.

The source-bundle contract defines an explicit closed namespace of exact,
immutable source members with unique canonical logical names and one exact root
translation unit.  Logical names are lookup metadata rather than capabilities.
Bundle construction may package host-resident development bytes, but once the
bundle exists, authoritative resolution has no ambient host filesystem fallback,
no implicit current-directory authority, and no host include-search semantics.
The same exact bundle and root must resolve identically.

The first preprocessing slice is deliberately **include-only**.  An include may
resolve only another member already present in the supplied bundle.  Expansion
is deterministic and bounded; missing targets, duplicate names, cycles, depth
violations, or other preprocessing failures emit and publish nothing.  Included
headers remain part of the same translation unit; this phase does not introduce
macro expansion, conditional preprocessing, host `-I` search paths, package
resolution, or any name-derived authority.  Those mechanisms remain unearned
until a real Anka client demonstrates the need.

The formal gate closes at:

```text
anka105_source_bundle.kleis                           20/20
anka105_source_bundle_false_witnesses.kleis             0/16 hostile accepted
anka105_include_preprocessing.kleis                   21/21
anka105_include_preprocessing_false_witnesses.kleis      0/17 hostile accepted
```

The intended implementation pipeline is therefore:

```text
host development paths/bytes
  -> explicit immutable source bundle
  -> exact logical-name resolution inside Anka
  -> include-only preprocessing inside Anka
  -> one effective translation unit
  -> AnkaCC2 Stage 3
  -> AOM v1
  -> ankald
  -> linked artifact
```

Phase 10.5 implemented this pipeline and closed at the 980-test checkpoint.
The formal gate specifies its semantics; DN-64 records the later consolidated
status and the current roadmap supersedes the earlier formal-only plan.

#### Formal scope

Kleis is used first for the structural and authority-bearing parts of the
compiler protocol rather than pretending Phase 10 immediately proves complete C
compiler correctness.  The planned formal gates include:

- bootstrap provenance is exact-generation and cannot skip a compiler/source
  generation;
- compilation/link failure cannot publish an executable artifact;
- source path, header path, symbol name, and relocation create no authority;
- imports resolve uniquely or linking fails;
- every relocation is in bounds and targets a compatible declared section;
- linker output permissions do not amplify input/runtime authority;
- linking does not imply execution authority;
- fixed-point acceptance requires the exact same source and byte-identical
  `CC2_1 == CC2_2`;
- hostile witnesses assert the forbidden shortcuts explicitly and must be
  disproved rather than merely unobserved.

Compiler semantic correctness continues to be attacked by the permanent
compiler corpus, self-hosting, byte-identical fixed points, hostile source
programs, and real Anka userspace.  Formal compiler-semantics proofs may grow
later, but they are not faked by calling object/link invariants a full compiler
proof.

#### Phase 10 acceptance criterion

Phase 10 closes only when the toolchain can rebuild the software that forced it
to exist.  The final acceptance chain is:

```text
CC_B(source_CC2)       -> CC2_0
CC2_0(source_CC2)      -> CC2_1
CC2_1(source_CC2)      -> CC2_2
assert(CC2_1 == CC2_2)

CC2 + ankald
  -> build the real Anka userspace modules
  -> Ethernet / ARP / IPv4 / ICMP / UDP / TCP / socket / HTTP
  -> boot through ordinary Anka mechanisms
  -> GET /alive HTTP/1.1
  -> "Anka64 is alive."
```

The host may store source and package bytes for development, but the closure
build must contain no host C compiler, host preprocessor, host symbol resolver,
or host linker semantics.  The authoritative compiler and linker execute as
ordinary Anka programs under the same authority model as the software they
produce.

This makes the HTTP milestone a permanent toolchain regression rather than a
one-time networking demonstration: if AnkaCC2 cannot rebuild the path from
userspace source to `Anka64 is alive.`, Phase 10 is not complete.


### Phase 10.7 byte-instruction substrate

`ldb` (opcode 0x24) and `stb` (opcode 0x25) use the existing I-format base plus
signed displacement. They reject effective-address overflow/underflow and require
one unambiguous mapping with a nonoverflowing object offset. `ldb` submits a
one-byte READ and zero-extends its result; `stb` submits a one-byte WRITE containing
only the source register's low eight bits. It requires no READ capability.
Both preserve flags and use ordinary Fabric lifecycle, generation and permission
checks. Word instructions retain their existing encodings and behavior.
The CPU never fetches an enclosing operand word. Fabric validates before reading
or writing the exact operand span. This is an architectural/simulator transaction
claim, not a host microarchitecture confidentiality proof. CC2 now selects these byte instructions for `char*` dereferences and local
`char` accesses, preserving word instructions for `int*`. The expanded concrete
CC2_1 byte application witness passed; Phase 10.7 subsequently closed with the
protected local application ABI at 1037 passing tests (DN-59). Current Phase
10.8 acceptance evidence is recorded in DN-69 and Section 18 above.

### Protected local application profile (Phase 10.7)

CC2's protected profile emits canonical PMOV/PADD/PLOAD/PSTORE/PREAD/PWRITE and
PFRAME/PLOCAL/PUNFRAME instructions plus an exact v2 local-frame manifest. Trusted
loader admission binds that manifest to current sealed code. Even register pairs
carry opaque pointer payloads with protected kind state; aligned 16-byte slots
preserve kind across spills and calls. Local allocation bounds, ownership and
retirement live in Fabric/context state. Fixed local arrays need no malloc.

The initial profile permits scalar exit and rejects numeric-address syscalls,
raw memory instructions, DMA export of local stacks and unsupported nested block
allocations. Legacy compiler and application profiles retain their existing ABI.
See root DESIGN_NOTES.md, DN-59, for representation, storage and lifetime details.


### Phase 10.8 C3/C4: checked geometry and public type evidence foundation

The C3/C4 implementation foundation (2026-11-01) provides checked source,
workspace-table and link geometry in `compiler_adapter::resources::growth`, and
bounded, zero-copy ATY1 interface validation in `compiler_adapter::interfaces`.
The full wire contract, supported type subset and integration order are in
DN-71 (`DESIGN_NOTES.md`). Guest integration and C3/C4 acceptance followed this
foundation and are included in the final 10.8 closure record.

ATY1 uses full public structure tags and exact complete layouts rather than
module-local ordinals or hashes. Opaque declarations permit pointer transport;
object-size-dependent operations require a complete local definition. Pointer
recursion is finite metadata; strictly decreasing embedded-value ranks reject
recursive value layouts. Every complete definition for a tag is checked across
the link unit, so opaque declarations cannot conceal conflicting definitions.
Four argument lanes and existing protected pair alignment remain unchanged.

The parser borrows immutable bytes; TC139 comparison uses a bounded visited-pair
queue over validated descriptor graphs. Parsing/comparison consume selected
`control_work`; Rust queue allocations and guest linker scratch are bounded.
The caller must charge and retain the backing. Type compatibility grants no
access or executable authority. C4/TC135 bind exact evidence to module bytes and
sealed dependencies. TC139 requires ATY1 version 3, preserving TC137 integer
identity/qualifiers and adding named, anonymous and array descriptor kinds.
Anonymous local IDs are lookup keys, never public identity; member names,
recursive structure, dimensions and qualifiers determine compatibility.
Runtime kind, rights, bounds, generation and lifetime checks remain independent.

C3.1 introduced an explicit workspace directory. The current protected ABI-2
producer accepts only TC138 profile 4: a 1,216-byte read-only request with
structures policy, source/execution policy and eight canonical table descriptors,
including a function-frame table coupled to the function count. The shared loader
allocates and zeroes the described workspace. Guest CC2 consumes the directory,
relocating its output pseudo-base with the workspace boundary. Publication binds
the directory and selected policies into the sealed plan before execution.
Obsolete profiles 0, 1 and 2 are rejected; see the
[current request and historical migration](docs/COMPILER_REQUEST_CURRENT.md).

The following C3.1/C3.2 measurements describe their original checkpoints. TC137
supersedes the source ceilings with four configurable roles; see
[current resource policy](docs/TYPES_INTEGERS_RUNTIME.md#resource-selection-through-the-complete-path).

C3.1 is developer-accepted: seven fast tests, the affected 83-test bridge group,
and the real guest workspace witness (762.05s). C3.2 extends directory-profile
source admission to 1 MiB minus 8 bytes. The current-request correction applies
that existing bound to every protected compiler request; the old 65,528-byte
request path is removed.
Source/loader storage remains charged, zero-padded, READ-only and bound to exact
publication provenance. The guest include-preprocessor growth driver has an
explicit capacity/attempt policy and one cumulative instruction budget. Only a
verified ordinary capacity exit authorizes a fresh attempt, after the isolated
software machine has been destroyed; failed output is never returned.

The developer confirmed the expanded source-growth gate at 56 positive / 50
hostile witnesses, the 87-test compiler bridge, and real C3.2 acceptance in
110.74 seconds. The corrected >64-KiB scanner stage completed in 28.49 seconds
with monotonic observed source-cursor progress; its prior run timed out at 900s.
C3.2 was accepted at that checkpoint without accounting the isolated
16-MiB preprocessor machine or external ingress buffers in the shared heap.
Subsequent C2/C5 accounted transport and service work closed that scoped gap;
see the later ordinary-service entries and [final Phase 10.8 evidence](DESIGN_NOTES.md#phase-108-final-evidence).
That closure does not establish hardware/DMA cleanup or exact host allocator RSS.
The private type encoding was widened by C3.4; ATY1 emission, guest linker
integration, directory retry and C4 larger-image acceptance subsequently passed
as recorded in the later closure entries and DN-71. TC135 and TC137 extend that
accepted path. The original component checks alone did not close C3/C4.


C3.3 adds forward tag registration and self/mutually recursive pointer declarations
in the protected ABI-2 compiler. Registration preserves local tag identity;
definition starts at the current field-table tail. Only completed definitions
provide object size; a definition being built cannot embed itself by value,
even after earlier fields have accumulated a nonzero provisional size. Repeated
forward declarations are idempotent; duplicate definitions and empty structures
are rejected. This remains the explicit file-scope subset: block-scope tag
shadowing is not introduced. At that delivery the 16-tag bound and exported-signature
restriction remained; C3.4 below widens the private encoding.
The extended module-type gates pass 57 positive / 51 hostile witnesses locally;
real guest C3.3 acceptance subsequently passed in 137.92s. DN-71 tracks the next concrete command.


C3.4 separates local struct identity from pointer depth in private compiler
state: 16 bits for the base and 16 for depth. It supports directory struct counts
through 4096, still constrained by shared quota and workspace geometry. Legacy
profile-0 tables retain 16 slots. Pointer construction rejects overflow before
packing; public primitive/pointer AOM signatures are converted to the unchanged
legacy representation. Local struct ordinals remain forbidden as public type
identity. Module-type Kleis gates pass 69 / 61; native diagnostics pass, while
protected guest C3.4 acceptance passed in 211.55s. ATY1 guest emission/linking, complete job charging and the ordinary concurrent
rebuild were subsequently accepted; see the DN-71 status table.


#### C3/C4 typed modules and protected member lowering

AOM v2 appends exact ATY1 evidence after relocations while preserving the v1
section/header layout. Rust admission and guest ankald both validate the evidence
against actual symbol tables and compare full tag names and complete layouts.
Struct-pointer signature markers alone are insufficient. Exact AOM capture and
publication include the trailer; they remain distinct from executable admission.

The protected ABI-2 compiler lowers heap struct-member reads/writes through
PMOV/PADD and PREAD/PWRITE or PLOAD/PSTORE. Nested pointer members retain protected
kind; freed aliases fail the same runtime lifetime authentication as other heap
pointers. Opaque layouts and unknown members reject during compilation.
A separate trusted large-application link profile admits up to 2 MiB of combined
code/metadata, still subject to transport placement, frame and output validation.
It does not widen the legacy or compiler-producer profiles.

The application profile is frozen with ordered module dependencies and retained
in the linked receipt. Publication checks the executed profile and actual control
word; loading validates the receipt and image under that same policy. The default
module-store producer remains bounded to 256 KiB per module. The ordinary rebuild command uses the shared-Kernel ABI-2 job service described
below; this legacy module-store limit does not define its growth policy.

Extended CC_B rejects fixups to un-emitted output slots after capacity failure;
the real fixed-point toolchain uses its extended arena for the typed linker.
Fabric continues to enforce the original mapping permissions.

Kleis module-type gates pass 125 positive / 115 hostile witnesses. Native compiler
and linker diagnostics passed. The supplied Rust log confirms the bootstrap
regression, typed-link component checks and receipt-profile checks passed.
The parser-dispatch refactor passed the real typed-module heap-list witness
in 249.11 seconds, including capacity parity and stale/incompatible rejection.
DN-71 records the subsequent accounting/service integration and final closure.
These mechanisms do not establish whole-system verification.


The shared-Kernel compiler publication consumer now binds the existing protected
linker directly to current ABI-2 publication records. It accepts an ordered list
of local publication epochs and a trusted Standard/Large application policy;
no detached receipt or supplied byte buffer establishes identity. It rechecks
original sealed provenance and current grants, reads exact lengths in bounded
chunks, validates protected module evidence, and requires identical linker bytes
across inputs. The borrowing guard excludes Kernel mutation while inputs are in
use. Compiler-producer profile 2 is not an application-link option.

Input copies/parser allowance and retained linked bytes use shared host-storage
reservations before allocation. On success or error they are destroyed before
refund; input publications are never discarded by this consumer. A failed refund
retains its charge. The initial linked result is borrowed data with ordered dependencies
and selected profile. Explicit publication authority can transfer its existing
charges and payload into a persistent in-memory linked receipt, alongside a
separately charged READ-only heap artifact. Neither form grants execution
authority. The shared consumer now separately reserves its bounded isolated linker machine
before construction, as specified below; payload charges alone do not establish
that bound.

Kleis consumption/ordering/authority/profile/refund prerequisites pass within the
publication gate (256 positive / 221 hostile). The developer accepted seven
consumer tests and seven linked-publication tests. Linked publication uses the existing nonwrapping publication epoch and one
record insertion. Current source receipts, seals, grants, host reservations, heap
authority and exact bytes are rechecked on access. Failed commits expose no
record and preserve prior publications; physical cleanup stays with existing
workers. Individual discard and custodian shutdown destroy host payload before
refund and fence the heap artifact before reuse. A current linked receipt has a separately authorized execution bridge to ordinary
protected SYS_SPAWN/SYS_WAIT. The eight-test direct-exit fixture group passed;
real CC2 ordinary-main execution exposed the missing C startup contract.
The explicit C runner now binds the exact sealed object/generation/geometry and
validates protected metadata. On matching process creation, a sealed launcher in
the existing owned trap page executes CALL main, moves its R0 result to R1 and
invokes SYS_EXIT. The real CALL mints ordinary return authority; no loader pushes
a synthetic return token or weakens RET. The core starts there only after normal
protected-program admission. Entry/offset and CALL displacement are checked.

Original code/metadata and READ-only receipt bytes stay unchanged. Direct process
entry APIs keep their behavior, including faulting on a bare unauthorized RET.
An explicit SYS_EXIT from main remains valid. The launcher and its binding are
trusted runtime policy, not guest-selectable receipt data. The trap vector still
starts with HALT; startup is at offset 16. Existing trap-page ownership handles
reclamation. Startup is covered by the refined publication gate (256 positive /
221 hostile); the developer subsequently passed four startup tests and nine
receipt-execution tests. Subsequent real-producer, large-image, charged runner
and ordinary-service acceptance is recorded in DN-71. The charged envelope
below applies to the service path, not every legacy runner.


Directory-profile compiler retries use exact capacity roles 32..38, identifying
one of the seven workspace tables. Their minimum is a record count. The runtime
binds the directory before execution and carries its checked geometric growth in
the non-Clone retry budget; function and frame counts grow together. Counts are
bounded at 4096 and canonical workspace geometry at 1 MiB. No reply chooses
addresses or strides. Old ownership must be released before the next budget is
available; current admission still checks shared quota. Retried directory
substitution is rejected before allocation, cumulative work is preserved, and
output-only retries keep the directory. Fixed-profile error 8 remains terminal.
The workspace contract and real automatic-retry witness are included in final
10.8 acceptance; see DN-71 for the complete job accounting and command integration.


#### Kernel-owned compiler jobs (Phase 10.8 integration)

Compiler jobs now retain effective source, pinned provenance and cumulative retry
budgets in Kernel custody (`os/compiler_retry/jobs.rs`). Their handles carry an
exact host-storage reservation and custodian incarnation; integers do not create
jobs. A retry is observable only after the prior producer's actual cleanup, and
fresh admission cannot substitute source, tools or retry fuel. The old provenance
snapshot stays charged until the next snapshot is frozen. Cancellation and
custodian/service teardown destroy job payload before refund; published artifacts
and receipts have independent lifetimes.

The ordinary rebuild service composes this coordinator with charged admission,
preprocessing, linking and execution. Its final acceptance is recorded in DN-71.


#### Accounted preprocessing boundary (Phase 10.8)

The compiler-job path now has an explicit shared-quota preprocessing entry:
`Kernel::preprocess_compiler_source`. It borrows an admitted immutable Tool input,
reserves bounded isolated-machine storage before allocation, runs real guest
include expansion with an exit-only syscall profile and bounded stack/trace
storage, then transfers exact successful output to charged EffectiveSource
custody before releasing staging. Retry work is cumulative. Other live compiler
clients remain in the parent Kernel and retain their authority and charges.

This policy bounds retained software-machine payloads, not physical allocator RSS.
Legacy preprocessing entry points remain separate. The service path composes
this boundary with accepted compiler admission and charged link/run integration;
precise bounds and acceptance are recorded in DN-71.


### Compiler-service admission storage (Phase 10.8 refinement)

The compiler job coordinator now has a charged admission arena: a separately
authorized, sealed producer image and one to eight reusable stack slots. Quota
precedes construction and remains held for the arena's entire Kernel lifetime,
even when slots are idle. Code remains retained for publication receipts. This
is fixed service capacity; dynamic source/workspace/output allocations continue
to use the shared protected heap and the carried retry budget.

A stack slot is reusable only after the exact producer incarnation exits, all
of its heap storage is actually released, and Fabric transactions are terminal.
Retirement removes saved CPU contexts and domain/agent state; the next use gets
a fresh stack object identity and zeroed backing. Compile-only bounded dispatch
excludes devices/timers and bounds call/frame/event metadata. These restrictions
are a current software service profile, not general ISA or future-hardware
limits. The Kleis compiler-admission gate specifies admission/reuse conditions;
The developer confirms the focused/runtime and real-toolchain admission checks
passed. Linker, application-run accounting and bounded protected network-service
rebuild integration are included in final 10.8 acceptance.


The shared compiler publication consumer runs guest ankald under a separately
charged scalar transport envelope. It reserves RAM, bounded registry/core/trace
metadata, module/control descriptors and capture allowances before constructing
the isolated machine. The established exit-only preprocessor transport also
serves this scalar tool: 256-instruction slices, bounded calls/events, no devices,
no heap and no dynamic syscalls. Slices consume the existing finite total work.
Input/parser staging and retained image reservations remain independent. The
machine is destroyed before its charge is refunded; the exact guest image stays
charged through publication, and failures preserve prior/peer publications.
The linker-storage Kleis gate passed 33 positive and 23 disproved hostile
witnesses; the developer accepted 146 runtime tests and the real C5 job (249.26s). The separately authorized
application runner now has the enforced and charged envelope described below;
the developer accepted eight focused tests, 149 runtime tests and the real C5
run in 247.31s. Subsequent network-service composition is covered by the final
10.8 record rather than inferred from these component tests.


Receipt-authorized application execution reserves a conservative isolated-machine
capacity and a separate report-output allowance in the shared custodian ledger
before constructing the realm. The execution profile permits one scalar
supervisor, a cleanup worker and one protected child, with one spawn attempt,
finite dispatch, bounded calls/frames/saved contexts and terminal CPU trace.
Devices and timers are excluded. Protected typed I/O is limited to 4096 bytes
per call and 64 KiB captured output. Existing pointer/span authentication and
heap retirement remain mandatory. These are service-profile limits, not ISA or
C-language limits.

The machine is destroyed before its reservation is refunded. The borrowed
`LinkedCompilerRunReport` keeps its output buffer charged until drop and exposes
execution data by reference. Publication remains READ-only and separate execution
authority is required. DN-71 records the conservative charge formula, explicit
test budgets and exact acceptance command. The application-run Kleis gate passes
29 positive and 19 disproved hostile witnesses; the developer accepted its
focused/runtime and real C5 results.
Ordinary command/service integration and concurrent/network rebuild acceptance
are recorded separately in the final DN-71 evidence.


### Ordinary protected rebuild command

`anka rebuild` composes the admitted source/preprocessor/compiler-job, publication,
guest-link and charged application-run paths. The reusable runtime coordinator
has two independent job slots; the command links up to eight module roots in
argument order and optionally executes the resulting receipt. It freezes exact
provenance before execution, carries the existing growth budget through retries,
requires actual owner release before replacement, and never uses a guessed reply.
Realm/serial-bound handles prevent replay across service instances and slot reuse.

Provisioning accepted tools remains an explicit trusted bootstrap boundary. The
service's fixed RAM/provenance arena and metadata remain quota charged for its
lifetime; receipt dependencies are not refunded on producer exit. Dynamic source,
workspace, output, retained artifacts, link transport and run reports keep their
existing shared-ledger charges. This CPU-only service profile has bounded quotas,
work and immutable evidence capacity; it does not claim unlimited compilation.

The composition Kleis gate passes 29 positive / 21 hostile witnesses. Ordinary
service runtime acceptance passed: six focused tests, 154 runtime tests (ten
ignored), and actual concurrent A/B/C compiler reuse in 75.79s. DN-71 gives the policy, commands and evidence. The protected socket/HTTP path
below completes the bounded `/alive` rebuild; legacy raw-address sources remain
reference coverage rather than the protected production path.


### Protected HTTP application input

The ordinary rebuild command can now supply an explicit finite input image to a
linked protected application with `--input FILE --run`. A separate input authority
is required; execution/publication authority alone cannot supply it. The bounded
application profile accepts at most 64 KiB, reserves input-copy and conversion
capacity before construction, attaches the image to the exact child incarnation
before execution, and destroys it with the isolated realm before refund. Existing
READ_BYTES span/lifetime checks and no-input behavior remain distinct. Startup
handoff steps consume the same finite dispatch bound as the application run.

`httpd_protected.c` uses a private 1024-byte buffer and typed byte I/O to implement
the existing restricted `/alive` response. Oversized/empty input emits nothing;
other bounded nonmatching requests receive the existing 404. Its ordinary rebuild
and guest execution witness passed locally; its corrected Kleis gate passes
34 positive / 21 hostile witnesses. This finite input image is not a network
endpoint, DMA mapping or permission lease. The subsequent S1–S5 socket/NIC
contracts and runtime path supply that separate endpoint boundary. DN-71 records
the final evidence and the retained legacy reference profile.


### Compiler frame capacity and protected network migration

The ordinary two-job rebuild service uses a charged 36864-slot registry, with a
16384-live-local compiler execution envelope per job and 4096 slots of service/
heap headroom. Application execution keeps its 4096-local envelope. Pending-frame
budget checks precede frame initialization; quotas and finite work still bound
admission. The latest guest HTTP compile completes in 21.83 seconds with the occupied-row
lookup correction below. The later corrected HTTP witness passed locally.
DN-71 records evidence and test commands.

The legacy CC_B network stack remains the protocol regression reference during
migration. The S1 boundary below specifies a typed socket endpoint copying into private
protected buffers, with formal RX/TX authority, incarnation, length, short I/O,
EOF, quota, cancellation and close contracts. NIC buffers stay under driver/
controller authority and require drain-before-reuse. No SEND implies revocation.
A legacy transport bridge is an intermediate test configuration, not completion
of the protected full-stack rebuild.

The existing Metal 4 direction now calls for an early, bounded differential
CPU/Fabric prototype. Benchmark serial compilation separately from independent
job throughput, including dispatch and transfer costs. Preserve reference fault,
ordering, lifetime and pointer-kind semantics; formalize backend refinement
before broadening execution. Metal 4 compute/barrier facilities enable this work
but supply no automatic compiler speedup. Its GPU shader compilation features
are separate from AnkaCC2 compilation. See Apple's
[Discover Metal 4](https://developer.apple.com/videos/play/wwdc2025/205/).


Private heap membership lookup traverses an occupied-row prefix rather than all
reserved slots. Attachment/initialization/publication maintain its upper bound;
clean release trims only empty trailing rows. Sparse and retired-but-retained
rows remain visible. The bound grants no authority and does not cache lifetime
validation; all existing access checks remain current. Fixed capacity and the
boundary field remain charged. This removes reserved-table-size work from the
ordinary translation path, which became costly in the larger compiler profile.
DN-71 records the HTTP timeout and subsequent successful 21.83-second guest
compilation. At that checkpoint the protected application entry contract required exported
`int main()` at code offset zero: the HTTP source declares helpers, defines main
first, then defines helpers. TC123 now carries the linker-selected entry through
publication and launch; its laptop acceptance passed on 2026-12-06. The subsequent local run compiled in 22.47 seconds and passed linking. HTTP
execution subsequently passed after correcting its read-loop condition
to the supported scalar bitwise conjunction of parenthesized comparisons. At
that checkpoint CC2 did not implement C short-circuit logical operators.
[TC122](DESIGN_NOTES.md#compiler-short-circuit) now implements them, with laptop
acceptance passed on 2026-12-06; the accepted HTTP source remains unchanged. Native C
execution alone cannot validate source compatibility with this subset. Neither source
correction relaxes linker, memory, input authority or resource validation.


### Typed socket copy boundary (S1)

One protected process incarnation may bind one connected endpoint once. A trusted
adapter holds the endpoint ticket; the guest cannot select a peer or supply an
object ID. The ticket binds a nonwrapping epoch, process key, core context,
domain and current storage reservation. Each Kernel admits at most one endpoint
in this profile. The two 1024-byte queues are private and charged to the owner
before allocation. The finite-input run profile and its syscall allowlist stay
separate. No network device is admitted into that profile.

| Saved syscall image | Effect |
|---|---|
| R0 = 23 (receive), R1/R5 = 0, tagged R2:R3, scalar R4 = capacity | Require RX authority and a writable span covering the **whole** request. Copy only the prefix available. |
| R0 = 24 (send), same register convention | Require TX authority and a readable span covering the **whole** request. Copy only the prefix that fits. Success means queued, not transmitted or acknowledged. |

R4 is at most 1024. R0 alone returns a scalar count, `u64::MAX-1` (would
block) or `u64::MAX` (denied/error). Zero request length is an authenticated
no-op; for nonzero receive, zero means FIN and all earlier data consumed.
FIN does not disable sending. An app retries with the remaining span after a
short transfer and yields to a bounded driver/scheduler on backpressure. A
guest pointer never crosses the call boundary. Close requires empty queues;
cancellation or process death discards them before refund. The transport owns
bytes copied out and must separately drain its controller before device-buffer
reuse. The S1 implementation passed its five focused Rust tests. S2 adds
CC2 builtins `srecv(char *,int)` and `ssend(char *,int)`. Both evaluate the
pointer before the scalar length and use typed spill/reload to preserve the
pair. Only the explicitly socket-authorized, receipt-checked C startup can
select an ordered-stream run; the finite-input runner retains its own policy.
On this run the child cannot use console I/O. The negotiated TX window is
1–1024 bytes, bounded by the original charged storage. A successful normal exit
requires that accepted TX has drained. Errors, cancellation and faults still
tear down the endpoint. This adapter has bounded input, capture and execution,
no packet or DMA authority, and no claim of TCP/NIC acceptance.

**Phase 10.10 configurable queues (Kleis gate passed; Rust endpoint implemented).**
At bind, the trusted adapter requests independent, positive RX and TX backing
capacities. The Rust profile permits 1–65,536 bytes per direction, with a
1,024-byte default for each. Admission checks each
direction against policy and reserves the checked sum of both capacities and
endpoint metadata; the existing heap ledger charges that logical reservation
rounded up to pages against both owner and global budgets. Publish the ticket
only after reservation and initialization succeed. The capacities are immutable
for that binding; queue space grants neither memory rights nor peer authority.

The protected call limit remains 1,024 bytes, even when the queue is larger.
Conversely, a valid call may request more than a small queue can hold and
transfer only the available prefix. Ingress retains the all-or-none ordered
fragment and FIN rule. The transport must offer fragments that can fit and
make progress as the reader drains them. These capacities describe local
copy storage; they do not specify TCP's advertised receive window, a packet
size or a storage message limit. See the Phase 10.10 socket-capacity entry
in DESIGN_NOTES.md for the runtime acceptance criteria.

**Phase 10.10 outbound storage profile (guest Select accepted; artifact extension below).**
A trusted adapter binds one guest incarnation to one configured route and a
fresh connection. Only handshake control may precede storage-server verification.
The guest cannot nominate a peer by putting an address or a credential in its
request. The same current E11 evidence is required separately at enqueue and
at each publication of a request prefix to the NIC.

Write shutdown is a distinct event for the frozen 112-byte Select. It closes
the guest's TX side to new writes once the whole request has been accepted.
Queued bytes may still drain; FIN may commit only after the final payload byte
and a fresh authority check. A failed NIC offer advances neither the relevant
cursor nor FIN state. Local FIN preserves RX; 144 reply bytes alone do not
establish an outcome. Require actual peer EOF, exact framing and correlation,
and current storage-server evidence. Protected syscall 25 requests write shutdown.
The Rust adapter runs one fixed virtual route. A shared verifier lock covers
both the final evidence check and the synchronous NIC write; authority updates
must serialize on that same lock. A busy lane or zero peer window cannot emit
FIN. The receiver stages the bounded reply privately until peer EOF and
rechecks evidence before each copy to the guest. The passive HTTP session is
unchanged. This profile does not implement TCP retransmission, authenticated
credential acquisition. The later guest Select and GA110 sections add receipt-managed
CC2 application integration without extending this TCP profile to general networking.

The pre-socket checkpoint passed 1,614 tests with 12 ignored; the final DN-71
record supersedes that count and includes protected network acceptance. C logical
operators and symbol-selected entry retain separate future contracts.

### Packet-service development boundary (Phase 10.8 S3)

The S2 protected HTTP guest passed on ordered bytes. The separate one-frame
profile joins a fresh bounded virtual NIC driver to a receipt-validated C
application with explicit network, input and execution authority. One opaque
RX frame crosses through the ordinary NIC syscall, generation-checked DMA and
a Fabric-authorized read. The application sees a private copy; its heap, code
and socket state are never mapped into the driver's domain. A clean reply offer
may cross back through a Fabric write and the ordinary TX syscall. The only
wire output is a frame taken from the virtual controller's committed TX queue.
S3 does not connect to the host network or widen the socket realm's allowlist.
UDP uses this same one-frame boundary. The C service checks port 49152 and
requires the UDP length to consume exactly the declared IPv4 payload. Ethernet
padding may be echoed only from the actual RX prefix; it never enters the
pseudo-header checksum. UDP introduces no new driver grant, socket state, or
retained peer. DN-71 records the acceptance evidence.

### Bounded TCP conversation (Phase 10.8 S4)

The accepted S3 frame driver establishes the opaque packet boundary. S4 keeps
the same controller and driver process across a session and runs the protected
TCP transition program against each committed RX prefix. Only previously
committed private state can seed another step. Receive credit, the exact
published TCP and HTTP programs, and the finite exchange budget are bound at
the broker. The protected HTTP application receives socket bytes and has no NIC
or DMA handle. Its captured response is passed to the TCP guest and the caller
observes only committed NIC transmissions. An explicit application scheduling
point allows replay of a client waiting for its response before closing.
See DN-71 for the profile limits, accounting, and evidence.


##### Bounded persistence protocol — formal contract and accepted reference implementation

The [DN-72 protocol contract](DESIGN_NOTES.md#dn72-persistence-protocol) defines
one 112-byte request and one 144-byte reply per connection, canonical versioned
fields, complete request/outcome binding, current authority checks, finite work
and bounded connection reservations. `anka110_persistence_protocol` passed
137 positive witnesses (11 quantified laws) and 108 explicit hostile disproofs,
including loopback and client lifecycle refinements.
Run `scripts/check-anka109-gates.py --only-protocol` with the usual Kleis paths.
No new runtime acceptance is claimed by these word-level contracts.

The durable sequence and retained exact request determine retry identity;
connection correlation only binds transport replies. A missing reply leaves an
unknown outcome and cannot undo a committed record. Reopening an uncertain
backend must settle its validated head before retry recovery. Select and
ReserveBoot are the only operations; reservation never admits execution.
Trusted peer/server bindings and current validator results are outside untrusted
message fields. Loopback does not authenticate a principal. The fixed
Rust codec/dispatcher/loopback/client is accepted by 83 developer tests. The server
implements owned reservations, actual EOF, finite poll work/deadlines and
partial-write authority rechecks. The bounded client adds default-deny server
evidence checks, real half-close/EOF and exact retries sharing one finite budget
and deadline; all 83 reference tests passed in 0.39s.
The 384-byte reservation is logical protocol accounting, excluding host TCP and
allocator overhead. No loopback identity assumption replaces the verifier. See the
[client delivery](DESIGN_NOTES.md#dn72-persistence-client). Authenticated remote storage and Anka64 enrollment/boot integration
remain separate acceptance obligations.


### Persistence evidence admission refinement

The next formal gate composes T1 recognition with T2 persistence access:
`anka110_evidence_admission` passed **119 positive witnesses (9 quantified laws)
and 99 explicit hostile disproofs** in the authoring environment. The gate runner
now supports `--only-evidence`. This is a validator-output contract; no new Rust
verifier or cryptographic mechanism is claimed.

A trusted current observation identifies the actual live channel, runtime and peer
incarnations, challenge, role/operation and authority snapshot serial. Separate
validated identity, direct-anchor permit and channel-binding evidence must agree
with that observation and the selected anchor/installation/policy. Unknown,
revoked, expired, stale or substituted evidence denies. Opaque binding handles are
not authentication by themselves, and local counters do not establish restart
freshness. Current observation and effect must share a trusted serialized lane.

Caller admission produces only an exactly scoped T2 access projection with the
intersection of identity/permit validity. The retained binding must be rechecked
on every use; a projected access record alone is insufficient. Storage-server
recognition is a separate role, explicitly bound to the expected service and
namespace, and cannot grant caller or execution authority. An all-input-field
refinement theorem establishes that admitted caller projections satisfy
`p109_authorized` under the stated trusted-input assumptions.

See [DN-72 evidence admission](DESIGN_NOTES.md#dn72-evidence-admission) for proof
scope, provider assumptions and the local gate command. The
[E2 implementation](DESIGN_NOTES.md#dn72-evidence-runtime) now retains private
caller/server admissions, rechecks current evidence on every use, and adapts
both existing verifier interfaces. The developer
confirmed all 105 persistence tests, including its 22 new tests, in 0.39s. Concrete evidence providers and enrollment/reboot integration
remain open; no technology/standard is selected by this contract.


### Serialized evidence-provider use (E3)

The [DN-72 provider contract](DESIGN_NOTES.md#dn72-evidence-provider) extends E1
with bounded registry indices, generation-qualified handles, nonwrapping use
tickets and an exclusive authority lane. The new Kleis pair passed **116 positive
witnesses (6 quantified laws) / 94 hostile disproofs** in the authoring environment.
E2 remains accepted at 105 Rust tests; no runtime changes are included in E3.

Authority observation and the protected effect must share the same held lane.
Updates and slot reuse cannot interleave that effect. Release permits an authority
update; a subsequent outcome disclosure must revalidate against current state.
This orders revocation with effects, rather than promising that revocation can
preempt an already admitted operation or undo its durable commit. Do not hold the
lane across network waiting, and do not unlock an in-flight backend effect merely
because a timer expires. Work bounds and admission deadlines are not I/O liveness
proofs. Restart requires trusted fencing, drainage and fresh runtime/challenge
evidence; changing an integer counter alone is insufficient.

[E4](DESIGN_NOTES.md#dn72-evidence-registry) now implements the bounded reference
registry and guard-scoped dispatch path, accepted in the developer reference run.
The existing verifier's returned Context/Access does not itself hold a guard.
Cryptographic evidence acquisition, policy/time/revocation sources and deployment
integration remain explicit trust/refinement obligations.


### Guarded registry implementation (E4)

The reference implementation adds a fixed 64-slot maximum registry, private
registry/generation/channel-bound handles, and a non-cloneable mutex guard.
Authority updates and slot changes use `try_lock`: Busy means no change was
applied. The guard survives the entire backend load/commit operation, including
errors; it passes its frozen request to the backend. Retry work remains in an
embedding-owned budget and is not refunded on release or backend failure.

The additive `protocol::guarded::dispatch` entry point returns a PendingReply
with private bytes. Each nonblocking write checks a trusted sink's actual peer
handle and obtains a new guarded admission. The write itself occurs under that
guard; revocation may block the next suffix without undoing a prior commit or
recalling a prefix. No guard is held while waiting for network readiness.

These are reference mechanisms, not automatic hardening of the older Verifier-
only loopback Server. That path retains its documented host-serialization
obligation. A concrete authenticated transport/provider integration must use the
guarded entry point and retain its transport reservation through reply completion.
No default allow-provider or wire credential parser is installed. E4 passed all 130 reference tests. The E5 transport contract
requires the owning connection to retain the reservation and frozen request
through partial writes and to reacquire authority before every suffix.
The E6 opt-in GuardedServer now owns the accepted stream, registry entry and
budget through cleanup. The original verifier-only Server is still available
for reference tests; guarded admission never falls back to it. Five real-loopback tests cover the guarded adapter, including revocation
after a partial reply. Neither server supplies cryptographic peer evidence.


### CC2 guest Select refinement (focused acceptance passed)

The explicit receipt-runner Select mode connects a protected CC2 application to
one configured storage peer through the bounded virtual NIC driver. Guest
`ssend`/`srecv` retain their typed-pointer checks; `sshut()` is a protected,
zero-argument builtin for syscall 25. Only a current Select binding admits it,
and only after all canonical request bytes have been accepted. Ordinary replay
sockets receive no new shutdown authority. Child incarnation, current receipt,
independent NIC authority, queue charges and driver charges precede execution.

The isolated application owns no NIC or DMA capability. The driver/session adds
12 MiB to the parent admission charge, with a 16-MiB child accounting limit to
cover its nested reservation; physical guest heap backing remains bounded by
the existing 2-MiB pool. All other application modes retain their prior limits.
The reference peer receives only Ethernet frames. Finite instruction/event
budgets and the existing deadline bound every run; cancellation destroys the
realm and refunds only its own admitted storage.

The acceptance witness compiles C, links/publishes it, executes through the
receipt runner, performs guarded FileRecord Select, loses a committed reply,
reopens the file and retries the same logical request on a fresh connection.
It checks both 64-byte and 4-KiB queues and exactly one durable revision advance.
The extended outbound Kleis gate passed 64 positive / 60 disproved witnesses;
The developer Mac passed nine quick tests and the explicit CC2 guest/file
witness (83.36 seconds), including both capacities and lost-reply recovery.
The developer subsequently reported **1,795 passed, 0 failed, 16 ignored** in
**296.54 seconds** (2026-11-17); ignored cases remain separate acceptance gates.
Deterministic evidence fixtures are not a production authentication implementation. This step does
not store or launch executable bytes; see DN-72's stored-launch contract for
that subsequent boundary and the live-launch/reboot distinction.


Process generation zero is a valid initial incarnation (`Kernel::spawn`).
Outbound application binding checks the requested generation against the live
slot rather than imposing the nonzero rule used by separate connection and
reservation identities. Reused or mismatched process keys remain rejected.

### Durable artifact storage and accepted launch boundaries

The accepted AS110/CS110/AT110/AG110/GA110 path retains executable payload bytes
and their metadata, beyond the earlier Select record. The proposed deployment is a Rust
network service backed by host files, optionally in Podman with a persistent
host-mounted directory. This requires no guest filesystem or disk driver.
S3/Ceph can later supply backend adapters without defining Anka64 authority.

Transfers use bounded chunks; socket-window capacity does not cap artifact size.
Private staging, explicit quotas and cleanup precede durable finalization. A
committed selection may reference only recoverably retained, validated artifact
bytes and required metadata. Exact retry semantics and conditional publication
must survive lost replies and service restart. Host filesystem durability and
recovery assumptions remain explicit; container restart alone is not a power-loss
proof. Stored references never confer live Fabric capabilities.

Compile/export/upload/publication, charged retrieval and fresh live launch now
have acceptance, followed by RR110's independent bounded guest/service restarts.
RR110 adds boot admission and reconstructs a retained precompiled pump without
CC2 after restart. GA110's earlier file-service recreation remains outcome-recovery
evidence only. The later SU116/HB117 path adds accepted machine-authenticated
hosted boot/restart. Production registration and native whole-machine reboot
remain unimplemented. Later GF130/DR132 add accepted local guest byte-file and
directory operations; general distributed object storage is not established.
New storage transitions require Kleis gates before Rust implementation; the
existing stored-launch gate is not a proof of blob storage or publication.
See [DN-72 durable artifact storage plan](DESIGN_NOTES.md#durable-artifact-storage-plan)
for the implementation order and acceptance obligations.

### AS110 artifact-storage formal boundary

The first bounded artifact-storage refinement is now specified in
`theories/anka110_artifact_storage.kleis` and its hostile-witness pair: **125
positive witnesses and 89/89 hostile claims explicitly disproved** locally.
`--only-artifact-storage` selects this gate in `check-anka109-gates.py`. The
fixed-ledger/cleanup refinement subsequently extends the passing local gate to
**149 positive / 108 hostile witnesses**. A bounded Rust file backend is now
implemented and has passed developer macOS focused/reference acceptance; a
deployed remote binary server remains future work.

The model separates private staging, durable unreferenced objects and published
retained objects. Durable reservation precedes handle issuance; exact bounded
chunk retry consumes work without duplicating bytes. Finalization verifies the
complete immutable manifest after work drains and backend barriers complete.
Publication atomically binds the immutable object reference, revision and retry
outcome, with current authority rechecked before disclosure. A crash may leave
an accounted orphan; cleanup cannot refund before durable deletion or reclaim a
published object in this slice. A reader receives no implicit execute authority.

Scope is one serialized candidate plus a prior selected object and independent
peer. Trusted authority projections, byte-identity validation, reservation
recovery and host durability are explicit implementation obligations. This is
not a proof of arbitrary byte codecs, production cryptography, multi-candidate
scheduling or garbage collection. DN-72's
[artifact-storage checkpoint](DESIGN_NOTES.md#durable-artifact-storage-plan)
records the scope, acceptance evidence and next Rust refinement.

### AS110 host-file artifact backend: focused acceptance passed

`authority_persistence::artifact::ArtifactStore` implements one candidate payload
plus a fixed durable ledger, using the existing host lock and barrier primitives.
A reservation is durable before handle issuance; a payload prefix is durable
before acknowledgement. Finalization validates complete actual bytes and their
manifest. Selection and exact retry outcome commit together. A deletion-intent
journal retains charges until removal is durable and permits recovery without
reanimating an old ticket. Published objects cannot be overwritten or reclaimed.

Current authority, caller retirement and artifact inspection enter through a
trusted provider that denies by default. CRC64 detects accidental file corruption;
it is not authentication. The configured prior selection and other retained
objects remain an external custodian obligation. No guest transport, production
cryptographic provider, compiler-format validator, launch adapter, asynchronous
DMA ownership or multi-object garbage collector is introduced by this backend.

Developer macOS evidence in `test-output-storage.txt` confirms successful Rust
compilation, **26 focused artifact tests passed in 3.46s**, and **180 persistence
reference tests passed in 4.55s**, all with zero failures. The focused tests are
included in the reference total. The expanded Kleis pair also passed on the Mac:
**149 positive / 108 explicitly disproved hostile witnesses**. The existing unused
`GuardedServer::shutdown` warning remains; no new artifact warning is reported.
This accepts the bounded host-file backend, not guest artifact transfer, loading,
production authentication or a new full-system regression run.


### CS110 live compiler receipt to durable artifact

The host integration bridge `Kernel::persist_linked_compiler_publication` borrows
a validated, READ-only linked publication and streams a canonical envelope into
AS110 without cloning the whole image. It reserves bounded host scratch, retains
all source custody/charges, and refunds only scratch on return or unwind.

The version-1 `ANKACS01` envelope stores image geometry/profile, persistent
namespace and artifact identities, ordered persistent dependencies and the exact
linked bytes. Its header is 136 bytes; each dependency record is 40 bytes. Runtime
publication epochs, ObjectIds and protected pointer authority are excluded.
Complete stream comparison against the borrowed validated image precedes sealing
and initial publication. Transfer uses at most 4096 bytes and respects the backend
window and finite work allowance. Authorized progress and exact outcome recovery
support retry without a new publication effect or implicit budget reset.

Persistent identity mapping, dependency/provenance retention and current storage
grants are trusted policy inputs with deny-by-default behavior. This bridge does
not provide production credentials or a multi-object custodian. Existing honest
host, private directory and durability assumptions still apply. Current authority
is checked again before outcome disclosure; a denied reply cannot undo a commit.

The CS110 Kleis pair passes **57 positive / 45 explicitly disproved hostile
witnesses**. Developer macOS acceptance confirms **9 CS110 integration tests
passed in 2.77s**, **28 artifact tests in 3.75s**, and **182 persistence reference
tests in 4.60s**, all with zero failures. The artifact tests are included in the
reference total; the nine integration tests ran separately in the full Anka crate.
The AS110 26/180-test results above describe the previous backend. A subsequent
cleanup removes two unused CS110 re-exports without changing behavior; that
import-only edit has not been recompiled in the authoring environment. Guest upload, stored-image decoding/admission and live/reboot
launch remain subsequent gates; storing bytes does not mint execution authority.
See [DN-72 CS110](DESIGN_NOTES.md#compiler-storage-binding) for the exact format,
trust obligations and focused acceptance commands.


### AT110 bounded artifact upload protocol

`authority_persistence::artifact::transfer` provides a canonical codec and
finite-budget dispatcher for Begin, Append, Seal, Publish, Progress and Outcome.
It connects complete bounded frames to AS110's real file backend. Requests are
168-byte headers plus at most 4096 bytes; replies are 72-byte headers plus a full
request echo. The echo includes append payload bytes. Role, profile, operation
shape, bounds, EOF, reserved fields and reply results are checked before acceptance.

Current channel evidence supplies caller identity. Wire tickets and manifests
are selectors, never credentials. Default evidence denies. Backend scope checks,
post-effect caller/channel revalidation and final operation-grant checks protect
reply disclosure. Committed effects remain durable if their replies are withheld;
exact outcome recovery does not publish a second time.

Malformed attempts consume finite dispatch work before decoding. Retry preserves
that allowance and backend upload work. Trusted transport must reserve at least
8600 accounting bytes for maximum request/reply storage and establish real EOF;
this codec does not itself create a socket, allocate a Kernel buffer, verify
cryptography or assert a physical TCP close. Server evidence is rechecked at client
reply admission, separately from the pre-send verification obligation.

The AT110 Kleis pair passed **61 positive / 50 hostile explicitly disproved**.
Developer macOS acceptance confirms **12 focused tests passed in 0.49s** and
**194 persistence reference tests passed in 5.05s**, with zero failures; the 12
are included in the 194. The first build's incorrect child-module resolution was
corrected with explicit `transfer/codec.rs` and `transfer/tests.rs` paths. The
subsequent passing run accepts that correction.
Guarded transport wiring, CC2 guest upload over the virtual NIC, retrieval and
stored-image launch remain explicit subsequent integration gates. See
[DN-72 AT110](DESIGN_NOTES.md#artifact-transfer-protocol) for wire fields and commands.


### AG110 serialized artifact TCP exchanges

`artifact::transfer::transport::Service` owns the artifact backend and trusted
transport evidence in one serialized lane. Its session accepts a bound localhost
TCP stream, observes actual EOF before dispatch, and rechecks current channel,
frozen caller, ticket/manifest and operation grant for each reply fragment. The
lane remains held through the actual nonblocking write; provider updates use the
same lane. No upload is reinterpreted as a legacy Select grant.

Admission reserves a live slot and 32768 accounting bytes. Fixed request storage
includes an extra byte to detect an oversized frame. A service-wide ingress
allowance reserves 4265 bytes per connection without refund on reconnect; poll
work and the AT110 dispatch budget also never reset on reconnect. Reads/writes
are bounded to 64 bytes per poll, with fixed deadlines. Busy/transient IO retains
the prefix and spends work. Cancellation clears buffers and refunds only its
live session reservation, preserving staged or committed backend state.

Binding defaults deny; loopback addresses and channel numbers do not authenticate.
Providers must route relevant authority updates through the lane and avoid
reentrant/blocking callbacks. File synchronization and serialized cleanup can
still block on the host; this is not a hard real-time implementation. Poisoned
provider state cannot authorize further IO, and stale sessions cannot redispatch.

The AG110 gate passes **51 positive / 42 hostile explicitly disproved**. Developer
macOS acceptance confirms **12 focused TCP/file tests passed in 0.46s** and
**206 persistence reference tests passed in 5.59s**, all with zero failures. The
12 are included in the 206; this does not establish a full-system regression. Production
credentials and stored-image launch remain explicit integration work. The GA110
guest/NIC upload implementation below now has focused acceptance. See
[DN-72 AG110](DESIGN_NOTES.md#artifact-guarded-transport) for scope and commands.


**AG110 closure correction (accepted):** the first developer build
compiled and passed 5 of 12 transport tests; seven timed out while draining the
response. Terminal sessions now take/drop their owned TCP stream immediately,
rather than retaining it after an ignored shutdown result. This enforces the
existing socket-closure invariant without changing the 51/42 Kleis contract.
Tests assert descriptor ownership release and retain full-reply/prefix checks;
expanded timeout diagnostics distinguish transport progress from terminal errors.
The subsequent developer build passed all 12 transport tests and all 206 reference
tests. The old failure remains in the log as historical output. Only the existing
unused `GuardedServer::shutdown` warning remains.


### GA110 guest upload integration (developer acceptance passed)

`StorageRequest::Artifact` binds one canonical AT110 request to a fresh protected
application socket. The separate `verify_artifact` hook defaults to denial; the
legacy Select verifier cannot authorize upload. Fixed request/reply staging is
charged with endpoint storage. Current authority, the exact transmitted prefix,
explicit FIN, exact reply echo and outcome are checked before guest disclosure.
The final receive/ACK and later typed copies use the verifier's serialized lane.

The receipt runner reserves input storage before provisioning a length-prefixed
request for this exact process/context. Protected input is enabled only for this
artifact socket mode and detached on all exit paths. `storage_upload.c` uses
malloc/free and typed input/socket calls; a 1024-byte syscall limit does not limit
the total binary size. Append requests carry up to 4096 bytes across configurable
queues. Each connection carries one bounded request and reply, with finite work,
NIC event, instruction and time budgets.

The drained-driver trace refinement passes **44 positive / 36 hostile explicitly
disproved**. The latest developer run passes **7 quick tests in 0.10s**, including
two real-Driver trace regressions, **21 supporting matches in 0.48s** (including
AG110 overlap), and the explicit **real CC2 witness in 85.09s**. All report zero
failures; the real witness is ignored by ordinary test selection and was run
explicitly. It uploads an 11,984-byte linked-image envelope in three Append
payloads (4096, 4096 and 3792 bytes), alternating 64/1024-byte queues. Publish
commits before deliberate reply loss; service recreation and a fresh Outcome
exchange recover the original revision 8.

The private TCP Driver reclaims terminal diagnostic history before new commands
only at a clean, fully drained checkpoint. Existing trace capacity, transaction
identity counters, session work and DMA checks are preserved. The previously
reported trace-limit failure is resolved by this tested refinement.
Canonical expected bytes come from a separate CS110
reference export. The test coordinator and deterministic authority/dependency
providers are trusted fixtures, not guest-controlled identities or production
credentials. Upload completion does not establish retrieval, authorized live
launch or reboot execution. See [DN-72 GA110](DESIGN_NOTES.md#guest-artifact-upload)
for commands, accounting and the acceptance boundary.



### SR110 stored retrieval and live-launch refinement

The SR110 contract is formalized in `anka110_stored_retrieval.kleis` and its hostile
pair: **92 positive witnesses passed and 78/78 hostile claims explicitly disproved**
locally on 2026-11-18. Select it with `--only-stored-retrieval` in the 10.9/10.10
gate runner. Those formal results are distinct from the subsequent accepted
SR110/GD110 runtime and RR110 restart evidence below.

SR110 separates charged private reception, complete validation, runnable child
custody and closing/reclamation. It pins the full immutable CS110 manifest and
accepts only contiguous bounded reads. Lost responses spend the same cumulative
work/deadline budget without advancing the cursor. Complete canonical reply and
EOF checks bind the current request/channel; current read authority is separate
from the execute grant consumed at launch. The final authority observation must
use the launch commit's current time, not a cached timestamp.

The CS110 envelope length includes its header, ordered dependencies and image;
it is not the code extent. Exact content, metadata, profile, entry geometry and
retained provenance/dependencies must be checked before an immutable private
image can enter fresh execution admission. Reconstruct new Fabric/frame/context
objects; never restore pointer kinds, live ObjectIds, saved event contexts or
runtime capabilities from stored bytes. Require sealed code and drained work.
The prior boot selection and independent peer remain unchanged.

Owned failure retains charges until local revocation, physical-work drainage
and scrubbing complete. Foreign or stale tickets cannot refund a new occupant.
A successful launch transfers custody and charge to the child rather than
reclaiming its backing. Fresh process incarnation zero remains valid when it
matches actual liveness; nonzero, nonwrapping retrieval tickets are separate.

Authority projections, byte/parser validation, monotonic time, measured charge,
fresh issuance, sealing and physical cleanup observations are explicit trusted
runtime obligations. This bounded transition theory does not prove a concrete
codec or cryptographic provider. The host backend already reads bounded file
ranges, but the AT110 wire enum still has no read operation. Start with charged
host retrieval and envelope validation; refine concrete read framing/disclosure
before transport implementation, then integrate live launch. Reboot acceptance
follows. See [DN-72 SR110](DESIGN_NOTES.md#stored-retrieval-launch) for scope,
witnesses and the bounded implementation sequence.


#### SR110 R1 — Private file retrieval (accepted 2026-11-18)

`ArtifactStore::read_published_into` receives a pinned published manifest into
already charged private storage, with current read checks before and after each
bounded copy. It checks the file checksum and trusted streaming inspection once
per retrieval, avoiding a full-file scan for every chunk. `StoredEnvelope`
validates the exact CS110 header, ordered dependency extents and image geometry.
`RetrievalPolicy::validate_retrieved` must independently establish current image,
metadata, dependencies and provenance; its default verdict denies admission.
Header identity equality and CRC alone are insufficient.

`Kernel::retrieve_stored_compiler_image` reserves shared host-storage capacity
before allocation. Its immutable borrowed result retains that charge and exclusive
Kernel custody. Drop, failure and unwinding scrub private bytes, destroy the
allocation and then refund only that reservation. No guest alias, DMA handle,
receipt, executable object or execute grant is issued. Network retry and physical
work drainage are not exercised by this synchronous host-only slice.

A cumulative scan/chunk budget and monotonic deadline bound cooperative work;
blocking host I/O and trusted callbacks are not preempted. AS110's private-directory,
honest-host and immutable-publication assumptions remain. Storage `Caller`
identities retain AS110's nonzero incarnation convention; these are not raw Kernel
process incarnations. Fresh runtime admission must still support live process
incarnation zero as specified by SR110.

Run `bash scripts/check-anka110-stored-retrieval.sh` for 20 focused tests without
CC2 bootstrap. The supplied macOS log records 20 passed, zero failed/ignored,
in 7.20s, with 19 nonfatal dead-code warnings. The injected validator panic is
expected and its unwind/refund test passed. This accepts the focused private
retrieval slice, not a new whole-suite regression. Reopening the file service is
tested, but guest reboot execution and stored-image launch are not implemented.


### AR110 — Bounded artifact read protocol (formal gate accepted)

`anka110_artifact_read.kleis` and its hostile pair refine SR110 retrieval and
AT110/AG110 framing/disclosure. Local Kleis validation on 2026-11-18 passed
**117 positive witnesses / 98 hostile claims explicitly disproved**. The wire
extension now has a separate Rust read decoder and dispatcher. The upload-only
decoder still accepts operations 1–6; the shared TCP service routes opcode 7 through
the read path. Existing upload byte representations and behavior are preserved.

Read uses operation **7**, the existing `ANKAUP01` version-1 header, exactly
**168 request bytes**, and no request payload. Header word 5 is the requested
count (1–4096); ticket, publication-request, expected-revision and reserved words
must be zero. Offset/count select a checked range in the complete pinned CS110
manifest. Role is checked at its full 64-bit wire width, preventing truncation
such as 258 becoming linked role 2.

The new `ANKARD01` reply comprises a 32-byte prefix (magic, version 1, echo length
168, data length), all 168 request bytes echoed exactly, and the requested data:
**200 + count bytes**, maximum **4296**. Real EOF is required; truncation, tails,
wrong channel/correlation or any substituted manifest/range reject. Read failure
closes without a success frame. No guessed CRC or identity word authenticates
content; independently validated exact immutable range evidence is mandatory.

Current storage-server/read evidence is checked before client request disclosure
and again at complete reply acceptance. The server checks current caller/read
scope before backend access and before every response write, including metadata.
The provider and I/O remain in AG110's serialized lane. Revocation suppresses the
remaining suffix; it cannot retract an earlier authorized prefix. A partial reply
never advances the SR110 private-image cursor. Execute authority remains separate.

Charge request/reply buffers including a one-byte overflow sentinel plus measured
metadata before allocation, separately from private-image custody and AS110 disk
charges. Reuse AG110's 32-KiB reservation only after measuring the concrete new
session layout. Retries retain exact manifest/range and the cumulative work and
deadline; a new bound stream and nonwrapping fresh correlation do not refill them.
Existing socket capacity and 64-byte disclosure steps stay independent of the
4-KiB artifact-range limit.

The theory uses trusted decoded fields, authority/content verdicts and current
channel binding; it does not prove Rust serialization, cryptography or arbitrary
host I/O liveness. The implementation below passed its focused runtime gate;
GD110 now specifies guest download, with fresh executable admission to follow. See
[DN-72 AR110](DESIGN_NOTES.md#artifact-read-protocol) for the exact field map.


#### AR110 Rust codec and guarded TCP read (focused acceptance passed)

`artifact/transfer/read.rs` implements the fixed read request and reply, exact
manifest/range binding, full-width role checks and default-deny server evidence.
The dispatcher uses actual published files, charges both checksum/inspection
scans to the existing cumulative dispatch budget, and retains response bytes in
the charged session buffer. It changes neither persistent selection nor ledger.
The backend's configured read window may be smaller than 4096; such oversized
requests are rejected rather than silently shortening the requested range.

AG110's TCP service now routes reads separately from upload decode. Read caller,
manifest, local backend ticket and current read/content scope are rechecked before
each response write under the existing serialized lane. Its 32-KiB slot reservation
and actual session-layout check remain in force. Reply buffers are scrubbed on
failure, cancellation and completion before slot refund. Full-file validation
occurs once per requested range, not per 64-byte response write; reading many
ranges still repeats those scans and is not yet a throughput optimization.

`read/client.rs` owns bounded request/reply buffers and one monotonic deadline and
work allowance. It checks authority before each exposed request fragment, requires
real EOF and exact current evidence for reply acceptance, and keeps private bytes
unavailable until completion. Lost-response retry changes only bound channel and
nonwrapping correlation; it retains the range, work and deadline and scrubs the
old partial response. This is an exchange helper: the embedding owns the socket,
actual stream binding, reservation and serialization of evidence with I/O. Passing
a channel number or scratch-size number is not authentication or a Kernel charge.
The helper does not claim to implement the guest download syscall or SR110 image
assembly; trusted integration must supply these retained obligations.

Run `bash scripts/check-anka110-artifact-read.sh`: 9 codec/dispatcher tests,
6 bounded-client tests, 8 actual localhost TCP/file tests, then the existing
12 AT110 and 12 AG110 compatibility tests. The supplied Mac log on 2026-11-18
confirms **23 + 12 + 12 passed**, in 1.65s, 0.46s and 0.47s respectively. The
printed provider panic is the deliberate unwind test, which passed. This is
focused acceptance; no new full regression, production authentication or
executable launch is claimed.


### GD110 — Guest download into private image custody

**Formal and focused runtime gates passed.** The 2026-11-18 Kleis/Z3 run
passed 174 positive witnesses, including a connected three-range trace and three
quantified arithmetic/work laws; all 149 hostile claims were explicitly disproved.
Run `scripts/check-anka109-gates.py --only-guest-download` with the normal Kleis
binary and standard-library options.

The refinement composes AR110's existing read protocol with SR110 private custody.
A local exchange is bound to the boot, retrieval ticket, owner/incarnation, actual
socket, monotone correlation, exact manifest and contiguous range. Request bytes
accepted by typed I/O and bytes actually sent are separate counters. Half-close
requires both to reach 168. Reply length alone cannot establish EOF. Only the
exact response with real EOF and current evidence can commit its range once.

All progress, including transient polls, new ranges and reconnects, consumes one
retained session work allowance and preserves the original deadline. Socket and
NIC scratch is reserved separately from the full private image. Cancellation
retains both charges; socket cleanup requires termination, revoked aliases, DMA
drain and scrubbed storage. It cannot refund retained image bytes or another
client's charge. SR110 remains responsible for private-image cleanup.

A complete canonical envelope with current byte, metadata and ordered-dependency
validation reaches only SR110 phase 2, privately validated and non-runnable.
Fresh objects, tags, frames and execution admission remain the separate SL110/SR110
launch boundary. There is no new upload wire format, execution authority,
publication, durable selection or reboot behavior. See [GD110 design and runtime
obligations](DESIGN_NOTES.md#guest-artifact-download).


The GD110 runtime uses a distinct `StorageRequest::Download` mode, default-deny
read/content/final-envelope verifier methods, and the compiled
`userspace/bin/storage_download.c` pump. `Kernel::download_stored_compiler_image`
reserves the complete private image and exchange scratch, runs each range in a
charged receipt application realm, and compares guest output against authenticated
AR110 bytes before contiguous assembly. The socket realm admits bounded private
output only for a complete download with current read authority. One shared budget
and deadline survive all ranges and reconnects; a validated range cannot retry.

The returned `RetrievedCompilerImage` guard keeps its image charge until drop.
All temporary child/driver/queue/report backing is destroyed and scrubbed before
refund, including provider unwind. The final canonical envelope and ordered
dependencies are checked under serialized current evidence. No stored program is
executed and no receipt, selection or execute grant is minted. Run
`bash scripts/check-anka110-guest-download.sh --real` for the focused gates and
actual CC2/typed-socket/NIC/guarded-TCP/reopened-file witness. See the
[GD110 runtime record](DESIGN_NOTES.md#guest-artifact-download) for evidence and
limits. Fresh executable admission is accepted under SR110 R2 below;
independent bounded guest/service restart is accepted under RR110.

The 2026-11-18 Linux acceptance passed **18 GD110 quick tests + the real witness
in 259.66s**, plus 10 plain-socket/binding regressions, AR110/AT110/AG110 (47),
GA110 quick (7) and SR110 (20).
The real witness retrieved 11,984 bytes and retained a page-rounded **45,056-byte**
private-image/decoder reservation after socket scratch release; dropping the
result or rejecting a hostile transfer restored the exact root ledger baseline.

Final broad rerun: **1,922 passed, 18 ignored, 2 filtered out (386.48s)**; production
`cargo check --release` passed. The existing arena test was SIGKILLed; the long
P107 rebuild witness passed in the preceding run and was not repeated for the
final ordinary-socket accounting fix. All **26 typed-socket tests** and both real
transfer witnesses pass after that fix. See the GD110 design record for exact
commands/exclusions; this is not an unfiltered full-suite pass.

#### Stored-image live admission — SR110 R2 accepted and merged

The charged private CS110 image now has a consuming live-launch adapter. Its
original retrieval budget/deadline and exact read origin survive into admission.
Current read/dependency/provenance evidence and an independent T1 execute grant
are checked at the staged child's first-dispatch boundary. A Kernel-owned,
nonwrapping ledger prevents challenge/revision replay. The adapter reconstructs
fresh sealed code, protected metadata and ordinary spawn state; it does not
compile stored bytes, restore capabilities or update durable selection.

Execution uses the existing synchronous isolated application realm charged to
the still-live service Kernel. Machine backing is scrubbed before refund; the
returned report retains image/output quota until drop. This does not implement
general concurrent application scheduling or reboot authority. Production
identity/content providers remain explicit integration obligations.

Developer Mac acceptance: 11 focused live-admission cases passed, and the real
CC2/typed-socket/NIC/file/live-launch witness passed separately in 84.35s with
exit 42, replay/revocation denial and preserved peer quota/durable state. The
user then reported the full release library suite: **1,935 passed, 0 failed,
19 ignored, 0 filtered out in 307.91s**, and confirmed merge to `main` on
2026-11-18. This supersedes earlier pending-validation labels and partial
regression snapshots for the current milestone; it does not establish reboot
admission or general concurrent peer execution.

The subsequent [RR110 restart task](DESIGN_NOTES.md#stored-restart-next) is now
accepted and merged below. [Xcode performance probing](DESIGN_NOTES.md#xcode-performance-probing)
has identified scalar payload allocation as the first bounded optimization.
SC110 formal, Rust and laptop performance evidence is accepted below; the user
has confirmed profiling/SC110 merged to `main`. Subsequent identity/bootstrap work remains in the
[agreed plan](#post-rr110-plan).


#### RR110 independent restart — accepted on the developer Mac

The [restart composition gate](DESIGN_NOTES.md#stored-restart-contract) passes
234 positive witnesses and 192/192 explicitly disproved hostile witnesses.
It composes T2 durable reservation/boot admission, GD110 authenticated EOF and
SR110/T1 ordinary launch. Service restart preserves the surviving guest and peer;
guest restart destroys volatile authority and requires fresh external boot evidence.
Local realm IDs, durable boot incarnations and authenticated service/channel
identities are distinct. Cleanup refunds only the retired realm's retained custody
after revocation, drain and scrub. Ordinary launch preserves the durable boot
record and selected bootstrap artifact.

The [bounded runtime adapter](DESIGN_NOTES.md#stored-restart-runtime) and real
CC2/socket/NIC/file restart witness passed on the developer Mac on 2026-11-19. `RestartGuest` owns a fresh accounted
Kernel and a file-retrieved precompiled download pump. It uses actual T2
reservation/BootLatch admission and an externally consumed fresh attempt, then
runs the retained pump through GD110 without recreating compiler receipts. One
shared authority mutex serializes current boot/service/read/dependency and T1
execute evidence through ordinary launch commit. Durable boot identity remains
separate from SR110's process-local realm label.

The real witness destroys the original compiler/lineage, independently restarts
service and guest, and checks target exit 42, stale-authority rejection, retained
files/selection and peer quota across a service-only restart. Fourteen focused
cases passed in 4.21s and the separately selected ignored witness passed in
92.13s. The full release library suite subsequently passed 1,949 tests, with
0 failures and 20 ignored, in 317.84s after the GD110 deadline-test correction.
This supersedes the earlier pending RR110 validation label, not the stated
scope limits. The user subsequently confirmed merge to `main` on 2026-11-19. Run
`bash scripts/check-anka110-stored-restart.sh --real` on the laptop. This bounded
adapter is not a whole-machine reboot or concurrent peer scheduler. Current
freshness/bootstrap/content verdicts remain trusted integration obligations;
a process-local counter or rolled-back file does not supply external nonrollback
freshness. The subsequent accepted SC110 comparison is recorded below.


<a id="scalar-read-refinement"></a>

#### SC110 — scalar Read/Fetch payload representation

**2026-11-22: formal, Rust and laptop performance acceptance complete. The user
subsequently confirmed merge to `main`.** The developer Mac passed 146 positive witnesses, 146/146 explicit hostile
disproofs, 15 focused cases, the 1,964-pass full suite and three separately selected
real CC2/socket/NIC/file witnesses. Median unprofiled rebuild fell 72.9326 → 58.4865 s
(19.8%); the whole restart workload fell 85.0476 → 70.1119 s (17.6%).
Allocator self sample weight fell 20.043 → 1.769 s / 20.828 → 1.849 s for
rebuild/restart; cleanup inclusive weight fell 16.159 → 6.352 s / 16.685 → 6.468 s.
Categories overlap and are not exact function durations. Preserve recording caveats
and the three-run, single-laptop scope in [PERFORMANCE.md](PERFORMANCE.md#sc110-accepted-results).

The accepted CPU path for Read/Fetch of exactly 1, 2, 4 or 8 bytes retains an inline
committed snapshot and returns scalar bytes without per-read payload allocation.
Representation eligibility is not authority. Keep the same request and the full
submit/authorize/translate/commit lifecycle, including fresh commit revalidation,
exact physical span, fault behavior and transaction identity. Retain the committed
observation for inspection; never replace it with a later physical-memory peek
or remove it when returning the scalar result. General/bulk and asynchronous
reads retain their existing contract and path.

`anka110_scalar_read.kleis` and its hostile counterpart model stage transitions,
little-endian byte observations, fallback, fault precedence, immutable delivery
and bounded cleanup. The model abstracts existing trusted check outcomes; it
does not prove capability lookup, the Rust implementation, host allocation counts,
FPGA timing or arbitrary-length DMA contents. The original authority and resource
contracts still apply.
The implementation uses `ReadPayload` (heap or inline) and an internal per-transaction
CPU selector. That selector changes representation only; it is not inferred from
AgentId and supplies no authority. `submit` defaults to the general path, including
NIC and small asynchronous reads. Private heap-pointer reads retain their existing
heap API. A compile-time record-size bound and a laptop footprint test constrain
the ledger representation; logical quotas are unchanged. The measured Transaction
size is 240 bytes (3.75 MiB for 16,384 records); reserved-capacity scalar-payload
allocation and differential checks passed. This does not claim an allocation-free
Kernel step. See [SC110 acceptance](DESIGN_NOTES.md#scalar-read-runtime).

<a id="post-rr110-plan"></a>

#### After RR110 — performance baseline, identity and native boot plan

**Agreed 2026-11-19; planned work, not new implementation acceptance.** Record
the boot/enrollment design now; measure the accepted runtime before introducing
identity-service costs. Measurement is a bounded task, not a requirement to finish
all optimization before progressing with identity integration.

| Order | Work | Completion boundary |
| --- | --- | --- |
| 1 | Host-independent boot and enrollment design | Separate installation identity, personal login, workload execution admission and one-use boot freshness; specify initial trust provisioning, recovery and online/offline policy. This note records the direction; detailed contracts and gates precede implementation. |
| 2 — accepted and merged | SC110 scalar Read/Fetch payload refinement | Formal, focused/full/real Rust tests and fresh laptop comparisons accepted. Median workload times reduced 19.8%/17.6%; original checks, retained snapshots and accounting preserved. User confirmed the profiling/SC110 checkpoint merged to `main`. |
| 3a — accepted and merged | Keycloak contract and bounded preflight | KC110 201/201 formal, 40 Python checks, Rust binary build and 14 real Keycloak cases passed on the laptop. Preflight grants no live/boot authority. |
| 3b — accepted and merged | Bounded serialized authority coordinator | SA110 185/185 formal and 33/33 focused Rust. Its original external-control assumption needs the refinement below before live integration. |
| 3c — accepted and merged | Administrative test harness | AC110 56/56 formal, 21 new Python checks plus 40 regressions, 15/15 focused Rust and real Podman probe passed; checkpoint full suite 2012/0/20. The coordinator stays closed/Unknown. |
| 3d — formal merged; runtime accepted and merged | External identity evidence and local grants | Developer confirmed 264 positive / 264 hostile disproofs and merge. The bounded LG110 owner/evidence interface passed 38/38 focused Rust and 33/33 SA110 regressions; the full suite passed 2050/0/20; runtime merged to main (user confirmation, 2026-11-27). LA110 hosted adapter is accepted and merged by user confirmation; LT110 hosted bridge laptop acceptance passed (11 focused tests, real guest witness, full suite 2080/0/21); LK110 real credential/CC2/socket/NIC/file integration passed all ten cases and is merged; production live admission remains open. No Keycloak administration. |
| 4 | Installation enrollment and boot authorization | Specify and test the trusted boot dependency/readiness plan; provision machine identity and implement externally recorded boot-attempt consumption under an explicit rollback threat model; exercise the platform-independent flow in the emulator. |
| 5 | Installation wizard and later native adapter | Expose tested enrollment/recovery operations through the wizard. Implement the hardware-specific bootstrap adapter when the native/FPGA target is concrete. |
| 6 — after boot completion | Guest compiler enrichment | Close the documented C compatibility gaps; improve diagnostics, explicit headers/libraries and measured generated code. Preserve CC2 fixed point and protected ABI. See the updated sequence below. |

A host OS is not an architectural requirement. The installation's trusted boot
environment owns its initial credential and configured trust anchor. The present
emulator may use a host-side adapter; native Anka64 needs an equivalent trusted
bootstrap and protected persistent state. Firmware, FPGA boot logic and secure
storage are platform choices, not implemented hardware claims.

Minimal trusted bootstrap execution precedes admission of the selected workload.
It must have sufficient provisioned authority and communication support to obtain
required evidence without depending on that unadmitted workload. Machine boot
authorization is distinct from user login: unattended services may start under
installation authority, while interactive users authenticate separately. Offline
boot and recovery require explicit policy; this plan does not silently require
an online Keycloak round trip for every possible deployment.

Keycloak is the intended first provider integration, not an ISA/Kernel dependency.
The trusted adapter validates external credentials and maps them to the existing
Anka evidence contracts; Kernel/Fabric retains enforcement. Permission to request
a boot and consumption of a particular boot attempt are separate checks. A
still-valid token, a new container, or a counter restored with the guest snapshot
does not establish one-use freshness. The consumption authority must survive or
detect rollback of the protected guest/storage state under the declared model.

Review existing Kleis coverage before every subtask. New authority, lifecycle,
format or ABI contracts require updated theories and passing gates before runtime
implementation. Observation alone requires no new architectural contract; an
optimization changing semantics must go through the same formal review.
See [the detailed plan](DESIGN_NOTES.md#post-rr110-plan) and the retained
[Xcode measurement note](DESIGN_NOTES.md#xcode-performance-probing).

<a id="guest-file-crud-plan"></a>

#### Future milestone — persistent file CRUD for guest C programs

**Goal recorded 2026-11-19; not implemented or accepted.** Guest C programs
should be able to create persistent files, read their contents, update them and
delete them through an explicitly authorized file service. This extends beyond
the existing immutable artifact upload, publication and authenticated download
operations. Mutable file data and namespace operations need their own contracts;
they must preserve the immutable artifact and executable-admission guarantees.

File access must use scoped authority, protected buffers and handles bound to the
caller and relevant incarnation. Logical names, service file identities and host
backend paths remain distinct; a guest pathname does not confer host filesystem
authority. The initial C interface need not imply a complete POSIX filesystem.

Before implementation, define and verify the Kleis contracts for operation
rights, namespace resolution, bounded I/O and accounting, concurrent updates,
retry/crash behavior, deletion and stale-handle rejection. The acceptance target
is a real CC2-compiled C program performing create/write/close/reopen/read,
update and delete through the accounted service path, with restart persistence
and hostile authority/resource cases checked separately.

This is a separate planned milestone, not added to RR110 acceptance. SC110 is accepted; exact CRUD implementation sequencing with the identity
and enrollment work remains to be decided. See the
[detailed CRUD plan](DESIGN_NOTES.md#guest-file-crud-plan).

<a id="guest-threads-plan"></a>

#### Future milestone — guest threads, shared memory and authority

**Literature reviewed 2026-11-19; proposed design, not implementation acceptance.**
Guest threading requires a separate Kleis-first milestone. Existing IPC, concurrent
service work and bounded restart acceptance do not establish a general guest C
thread API or an SMP memory model. The
[survey and source register](DESIGN_NOTES.md#threading-literature-survey) covers
2023–2026 research and current primary documentation, alongside older foundations.
It extends the [existing lifetime gates](DESIGN_NOTES.md#thread-lifetime-foundation)
rather than replacing their revocation and reclamation rules.

The survey motivates separating execution context, protection domain and resource
ownership. seL4 configures thread capability/address spaces and separately accounts
CPU supply through MCS scheduling contexts; CHERIoT distinguishes threads from
compartments. These are useful precedents, not a requirement to adopt either OS's
ABI. See [seL4 threads](https://docs.sel4.systems/Tutorials/threads.html),
[MCS](https://docs.sel4.systems/Tutorials/mcs.html) and
[CHERIoT concepts](https://cheriot.org/book/concepts.html).

The candidate first design is bounded threads within one process, private register
and protected stack/scope state, explicit shared objects, structured join/exit,
and process-funded reservations for thread memory, CPU work and pending I/O.
Creation must neither amplify authority nor refill budgets. Initial authority
should be explicitly selected within the creator's delegable rights and the
process policy. This is a proposal: whether threads share one protection domain
or support enforceable narrower domains remains a gate decision. A narrower
initial grant is not isolation if shared capability-bearing memory or confused
service delegation lets the thread recover greater authority.

Memory safety, data-race freedom and program correctness are separate obligations.
Define atomic widths/alignment, synchronization and publication ordering, including
coherent protected pointer payload/tag access and CC2 lowering. Locks cannot be
an authority boundary against a guest that bypasses them. A lifetime lease pins
backing only: current Fabric authority must still permit commit. Retire/reuse
requires drained CPU/DMA operations, safe cleanup and a fresh generation.
Cancellation or a timeout alone never proves that draining has finished.

**Multicore design boundary.** Define threading contracts with simultaneous cores
in mind even if the first runtime uses one core. They must cover cross-core memory
ordering, coherent pointer/tag publication, authority-cache validity and revocation,
CPU/DMA draining, and atomic shared-budget accounting. Thread migration must
preserve identity, authority, stack/scope ownership and charges; it must neither
leave the old core executing the same context nor create fresh grants. Disabling
local interrupts is not cross-core exclusion. SMP implementation and acceptance
remain a later refinement; shared-cache, memory and Fabric contention also require
separate performance and isolation analysis.

Start by specifying a small single-core interleaving model and bounded thread
lifecycle; evaluate static thread slots versus dynamic creation before freezing
the ABI. True SMP, unrestricted detached threads, lock-free reclamation and an
M:N user scheduler require separate refinements. Cooperative guest yielding alone
does not bound hostile CPU use. Structured lifetime rules also need a policy for
non-cooperative children, lock-owner death and resources awaiting cleanup.

The first acceptance target is real CC2-compiled producer/consumer threads with
explicit sharing, join, denial, revoke/free races and exact resource accounting.
Later SMP acceptance must cover weak-memory behavior, cache/metadata visibility
and DMA; emulator interleavings alone do not prove it. Profile context-switch,
contention, copying and reclamation costs separately from architectural operation
counts and target-specific hardware costs. SC110 is accepted; thread implementation
priority relative to CRUD and identity work is not yet set.


<a id="keycloak-adapter-boundary"></a>

#### KC110 — external identity observations and strict authority use

**2026-11-23: bounded preflight accepted and merged.** The developer confirmed
201 positive / 201 hostile formal witnesses, all 40 Python checks, the Rust binary
build and all 14 real Keycloak cases. Evidence includes actual certificate-bound
access tokens, exact rejection cases, realm-not-before inactivity, signing-key
rotation/withdrawal, expiry, outage and server restart persistence. The repaired
import is `anka-kc110-realm.json`; credentials and database were preserved.
A fresh full Rust suite was not reported. The separate lab uses pinned Keycloak
26.8.1 and resolved PostgreSQL images; see [lab instructions](scripts/keycloak/README.md).

The host-only binary entry invokes Python/OpenSSL outside provider callbacks and
publishes no capability. Diagnostic success always leaves current authority
unknown and live/boot admission false. The accepted CLI supplies no local grant. The original
[SA110 model](#serialized-current-authority) needs explicit refinement under the
[external identity decision](#external-identity-local-authority).

Keycloak remains an external service. The trusted adapter verifies a configured
signed access-token profile, exact issuer/resource audience/client, validity and
certificate holder binding. A trusted mapping connects the issuer-scoped subject
to an Anka principal and installation; usernames, OAuth roles and token subjects
are not automatically local capabilities. An explicit grant and a domain-separated
holder proof bind the exact artifact/generation, complete request and actual
runtime/channel/incarnation/challenge. Existing Fabric and operation gates remain.

The accepted model distinguishes diagnostic token preflight, a scope-bound
candidate, and strict effect admission. Introspection `active=true` is a bounded-age
observation, not proof that remote policy remains unchanged at a later effect.
The revised plan uses external identity evidence to support explicitly scoped local
grants; Anka64 serializes its own grant changes and effect submissions. Remote
changes become actionable through observation or evidence expiry under a specified
freshness contract. Existing KC110/SA110 current-authority predicates must be refined
and tested before this profile can supply live authority; the current CLI remains
Unknown. No global ordering of Keycloak administration and Anka effects is claimed.

The first implementation profile is certificate-bound access tokens with direct
TLS observations. The CLI pins the Keycloak 26.8.1 RS256/JWT/Bearer wire profile;
its real-server preflight acceptance has passed. Full-scope Anka proof encoding
and live authority integration remain obligations. Subsequent live local admission must repeat the
checks per use/fragment/final delivery, spends bounded work, retains the original
deadline and advances a nonwrapping use sequence. Denial preserves prior effects
and emits no new suffix. The first model covers E9/E11 operation tags; it does not
grant general file CRUD or execute/boot permission.

Machine boot still requires its own grant and externally recorded one-use attempt
consumption. Normal adapter use preserves boot state. Initial credentials belong
to trusted bootstrap, which may be host-side today and native later. Neither a
JWT, an introspection response nor a persistent Podman database alone establishes
rollback protection.

<a id="serialized-current-authority"></a>

#### SA110 — single-owner serialized current authority (2026-11-23)

The accepted formal pair is `anka110_serialized_authority.kleis` and its hostile
counterpart, selected by `--only-serialized-authority` and included in the default
Phase 10.9/10.10 gate sweep. It imports KC110 unchanged. This is a bounded semantic
contract, not an installed Keycloak control service or a distributed consensus proof.

Local validation and the developer laptop both passed **185 positive witnesses
and 185/185 explicit hostile disproofs**. The user confirmed 33/33 focused Rust
and an initial 1997/0/20 full suite. SA110 and AC110 are now merged; the subsequent
full suite passed 2012 tests, with 0 failures and 20 ignored.

**Model scope:** the following describes the accepted original contract. Its
all-writers mediation assumption is not an Anka64 deployment requirement. The
[revised plan](#external-identity-local-authority) retains local serialization but
requires explicit formal and implementation changes before live use.

One uniquely owned coordinator state orders a bounded operation stream and all
relevant authority changes. Every effect rechecks the entire KC110 candidate,
existing operation gate, configured policy/key set, complete artifact/request and
runtime/channel scope, coordinator incarnation/revision, use sequence and current
time. State validation, budget/sequence consumption and local effect submission
are one atomic critical section. A copied proposal or KC110 fence has no independent
permission. The same rule covers each disclosed fragment and final delivery.

A change barrier closes admission and advances the authority revision before the
external administrative action begins. Remote work runs outside the local guard.
Only a verified completion matching domain, incarnation, revision and pending
command may install its policy/key-set result; reopening additionally needs an
enabled result, established control and an unexpired owned budget. Failure or a
lost response leaves admission closed. If the effect was ordered first, its
completed prefix remains; if the barrier was first, no new effect is admitted.

Clock rollback, sequence/effect overflow or loss of coordinator integrity poisons
the operation. Revisions never wrap. Restart recovery clears established control
and closes admission, requiring independently verified incarnation non-reuse and
reconciliation before control can be established again. Work/deadline and completed
effects are never reset; all transitions preserve boot state. This is not boot
permission or durable exactly-once recovery.

**Revised trust boundary:** Keycloak is externally administered. Anka64 cannot
fence its administrators, automatic key changes or database writers, and must not
require administrator access to inspect policy. The original model's exclusive
mediation attestation therefore cannot be asserted for Keycloak. Its passing tests
remain evidence for that model under its assumptions, not proof of the revised
external-identity profile. Local ownership, trusted clocks and complete evidence
validation remain obligations for the next contract. Observed remote changes and
freshness expiry must be translated into local grant decisions explicitly.

See the [state machine, evidence and implementation obligations](DESIGN_NOTES.md#serialized-current-authority).
The Rust slice lives in `authority_persistence/evidence/serialized_authority.rs`,
with the complete KC110 candidate predicate in its `candidate.rs` submodule.
A private mutex owns state, the trusted evidence source and clock. There is no
restore-from-diagnostic-view API or escaped authorization receipt. Source methods
default to Unknown/absent. No production Keycloak source is supplied.

One attempt debits work and advances its sequence before invoking providers,
rechecks time after providers and the existing-operation gate, then retains the
guard through synchronous submission. A callback error retains the submission
count and poisons the operation; an unwind poisons the mutex permanently. The
counter measures authorized submissions, not bytes or durable commits. Busy means
no transition occurred; future polling integration must account for contention in
its outer ingress/work budget. All serialized denied attempts still spend work.

Administrative evidence callbacks are skipped once the original budget/deadline
is unusable. Barriers can still close, but unavailable freshness evidence makes
recovery poisoned. The process-local owner ID prevents cross-owner proposals;
restart uniqueness still requires trusted evidence. The existing control
attestation API must be refined for the local grant domain before live integration. None of this consumes a boot attempt or resets the operation budget.

The laptop gate `scripts/check-anka110-serialized-authority.sh` discovers exactly
33 tests before running them. They include complete scope/verdict mutations,
revocation/use ordering, stale/disabled completions, clocks, exhaustion, recovery,
prefix retention, callback errors/unwinds and two-thread exclusion. Source syntax
and the shell gate were checked without compiling or running Rust. Real CLI
current authority remains Unknown until the revised local-grant contract, its
implementation and actual CC2/socket/NIC/file acceptance have been completed.


<a id="keycloak-control-probe"></a>

#### AC110 — closed coordinator to Keycloak administration (2026-11-23)

`anka keycloak-control-lab --state ...` now owns a real SA110 coordinator and
closes a barrier before starting a fixed Python worker outside the mutex. The
worker uses the accepted localhost/mTLS Podman lab, temporarily advances realm
`notBefore`, observes the old token inactive, restores the original value and
observes a fresh token active. An 80-byte request and 120-byte reply bind action,
domain, incarnation, revision, command and a fresh 256-bit correlation nonce.
The supervisor requires exact bytes, true EOF and successful process exit under
the original 45-second deadline; oversized, stale, failed or late replies deny.

The source supplies only the verified completion of the pending lab command. It
never supplies a candidate, grant, holder proof, control attestation or restart
freshness. Completion clears pending state while remaining closed and Unknown.
This is an administrative test harness with disposable lab credentials. It
provides no live file authority and is not part of the ordinary runtime credential path. Token observations come from the configured TLS token and
introspection endpoints; they are not a replacement for KC110 signature preflight.

A private, fsynced journal precedes mutation. Interrupted operations leave the
journal and prevent another probe. Explicit recovery binds the recorded realm ID,
full input-content fingerprint, original and target values; it refuses conflicting
state instead of blindly restoring. The check-before-write is not an atomic CAS.
The advisory lock excludes other AC110 workers only; direct Keycloak, existing lab
administration, Podman/DB access and automatic changes are not fenced by it.
Trusted operator exclusion remains required for this disposable lab exercise.

Acceptance: 56 positive / 56 hostile Kleis disproofs, 21 new Python tests including
real local mTLS fixtures, and 40 existing preflight/lab regressions passed. The
user subsequently confirmed 15/15 AC110 and 33/33 SA110 Rust tests, the real Podman
probe (`control_probe_valid`, closed/Unknown, live/boot false), and the full suite:
**2012 passed, 0 failed, 20 ignored** (272.04s). SA110/AC110 are merged to main by
user confirmation. No new runtime test is claimed for this documentation update.
For commands, failure
reports and recovery, see [the lab guide](scripts/keycloak/README.md#ac110-control-probe).


<a id="external-identity-local-authority"></a>

#### External identity and local authority — revised plan (2026-11-23)

**Anka64 cannot control Keycloak.** Keycloak is an externally administered identity
service. Its administrators own its policies, users, clients and signing keys.
Anka64 selects what identity evidence it trusts and controls only the grants,
revocations and resource effects within its own authority domain. Exclusive
Keycloak administration is removed from the plan, including as an optional Anka64
runtime prerequisite.

| Boundary | Responsibility |
| --- | --- |
| Keycloak and its operators | Identity issuance, remote policy, signing keys and administration |
| Trusted Anka64 identity adapter | Validate configured token/issuer/audience/client/holder evidence and bounded freshness using ordinary client access; no Admin REST access or policy inspection |
| Anka64 local authority owner | Explicit principal mapping, scoped grants, local revocation and serialized checks at each effect, fragment and final delivery |
| AC110 disposable lab harness | Use separate privileged credentials to provoke remote changes and test observations; never supply production grants or runtime administrative credentials |

Local revocation is ordered with local effects. Remote revocation is only known
through new evidence or expiry of the permitted observation window; no immediate
global revocation guarantee follows from polling. Evidence cannot extend a grant
past its own validity or the token/grant expiry. Outage cannot create or refresh
permission. LG110 permits an existing grant only within its already bounded
validity, unless locally revoked. Retry never resets work, deadline or freshness.

**Formal gate accepted and merged:** LG110 below specifies external identity evidence and
local grant admission, including freshness, outages, observed invalidity and local revocation.
It explicitly separates local authority from the original KC110/SA110 external-
control assumption. No existing attestation or Unknown verdict becomes Valid.
The bounded local owner and default-denying evidence interface are now delivered,
with Rust acceptance complete and runtime merged to main (user confirmation, 2026-11-27). LA110 below implements the hosted ordinary-client verifier and holder-proof codec.
LT110/LK110 subsequently passed and merged hosted provider/transport integration
and the real credential/CC2/typed-socket/NIC/file path. Production live admission
remains a separate gate. The accepted SA110 coordinator supplies useful
local ordering machinery; AC110 supplies an administrative test fixture only.
Enrollment, one-use boot-attempt consumption, installation, guest CRUD and
threads/SMP remain separate tasks. See the [detailed contract plan](DESIGN_NOTES.md#external-identity-local-authority).


<a id="local-grant-contract"></a>

#### LG110 — external evidence and local grants (2026-11-23)

The new `anka110_local_grants.kleis` pair gives the revised boundary an explicit
contract. It imports KC110 unchanged and reuses token, observation, mapping, scope,
proof and grant checks. It does not call `kc110_ready`, issue its original remote-
current fence, or attest SA110's all-writers assumption. E9/E11 statement composition
uses a separately selected **local authority domain and local grant reference**;
the remote issuer/token remain identity evidence. The projection is allowed only
inside the current local effect guard and is never a reusable receipt.

One bounded owner keeps an immutable grant scope, original deadline and work
budget. The state starts unissued, can issue after a correlated positive response,
and can refresh the same token's evidence. Revoked or poisoned states never reopen.
A query records its start before IO; positive completion checks that original start,
exact query/domain/owner/grant/revision and evidence. Unknown/outage retains old
validity without extending it. A verified negative closes the dependent local grant,
even with exhausted work. Local revocation cancels pending refresh, advances the
local revision without wrapping and suppresses subsequent effects. An unobserved
remote policy change does not change local state; freshness expiry still denies.

Every effect checks token/grant wall-clock validity, monotonic evidence age, the
original operation deadline, exact holder/channel/scope, local revision/sequence,
and the existing operation gate. No wall/monotonic conversion is assumed; both
trusted clocks are sampled at use, with zero skew allowance and rollback denial.
Restart clears authority without restoring work or reopening the grant. This model
covers one token/grant per bounded operation and synchronous submissions; it does
not establish durable exactly-once execution, boot authority or token replacement.

Validation and commands are recorded in the [detailed LG110 contract](DESIGN_NOTES.md#local-grant-contract).
The developer confirmed all 264 positive / 264 hostile formal checks on the laptop
and merged them to main. The dedicated Rust owner/evidence interface is now
delivered, reusing SA110's local accounting patterns and KC110 field checks without
its remote-control attestation. **38 new focused Rust tests and 33 shared-validator
SA110 regressions passed on the laptop**. The full release suite passed **2050 tests,
0 failed, 20 ignored in 267.41s**; runtime is merged to main (user confirmation, 2026-11-27).
Existing SA110/KC110 formal contracts and live/boot defaults remain unchanged.
LA110 subsequently delivered accepted holder-proof encoding; LT110/LK110 passed
and merged the hosted local registration and real credential/file path. Production
trust provisioning and live/boot provider publication remain open.

#### LG110 runtime ownership boundary (2026-11-24)

`authority_persistence/evidence/local_grants.rs` owns one immutable configured
scope/grant, one token identity, one pending query and bounded retained accounting.
It exposes correlation/diagnostic copies but no provider escape, restore or regrant
API. Query start is recorded before remote IO. A trusted `Evidence` implementation
supplies privately staged, fully verified results; its defaults deny. Network and
cryptographic verification stay outside the owner guard. Source verdicts are
trusted integration inputs, never peer-supplied booleans.

Submission and local revocation share one guard. Each use checks the exact owner,
local domain/grant, incarnation/revision/sequence/tick and full scope, independent
holder/channel proof, both clocks, stored evidence and the existing operation gate.
An outage retains only the old bounded window; verified negative evidence closes
even after exhaustion. Callback uncertainty or unwind closes the owner and retains
submitted-effect accounting. Busy operations make no transition: the embedding must
charge outer ingress/polling and must not spin. No live E9/E11 provider is published
by this slice. Details and laptop commands: [LG110 runtime](DESIGN_NOTES.md#local-grant-runtime).

#### Boot dependency readiness (planned, 2026-11-24)

Boot's trusted implementation has dependencies even though it runs before guest C
programs. Today, Rust adapters and Python/OpenSSL helpers rely on a host for clocks,
network/TLS, entropy, credentials, files and process supervision. These functions
must have explicit suppliers in a native/FPGA installation; Rust and Python are
current implementation choices, not mandatory native execution environments.

Before workload admission, a trusted bootstrap must establish its own code/trust
basis, required platform services, installation credentials, identity verification
and separately retained boot-attempt consumption. It must not need an admitted
guest compiler or the very workload being authorized to obtain those prerequisites.
Keycloak may run in Podman on a separate service machine; it does not have to run
on the Anka64 machine, and its administration remains external.

The [dependency inventory](DESIGN_NOTES.md#boot-dependency-readiness) is refined by
[BR110's delivered formal contract](DESIGN_NOTES.md#boot-readiness-contract).
Its hosted readiness owner/diagnostic adapter is implemented and laptop-accepted
(20 focused Rust tests and five compiled CLI checks). Production supplier registration and native providers
remain obligations; there is no new executable boot path. Missing
prerequisites must prevent fresh admission. Neither a healthy Keycloak container,
a successful preflight nor an LG110 local grant supplies rollback protection.

#### LA110 hosted ordinary-client evidence adapter (2026-11-27)

LG110's bounded owner is accepted and merged (38 focused tests, 33 SA110
regressions and full suite 2050/0/20). LA110 supplies the concrete hosted verifier
and canonical holder-proof encoding in `evidence/local_grants/adapter.rs` and
`scripts/keycloak/adapter.py`. LA110 is now accepted and merged by user confirmation; see LT110/LK110 below for the accepted hosted composition.

The parent retains exact token bytes and explicitly provisioned identity handles,
principal mapping, local domain/grant and scope. A random 256-bit adapter session
separates signing records across instances. Remote JWKS/signature/introspection
verification occurs outside the local owner guard. Whole-record correlation,
immutable input commitments, bounded pipes, true EOF and successful child exit
precede staging into a private, single-use mailbox. A separate revocation handle
can close the grant while network work is outstanding.

Holder signatures use a domain-separated, versioned, length-delimited binary
record covering every LG110 proposal/scope field, full token, selected identity
strings, certificate fingerprint, actual transport binding, input commitment and
observation-age bound. Verifying that signature does not itself authenticate a
transport. `Channel::from_authenticated_transport` is a trusted integration entry;
only the transport implementation may supply its actual channel/certificate/scope
observation. Kernel/Fabric gates must still recheck liveness and resource authority
at submission. Caller-provided channel identifiers cannot be promoted through it.

This hosted profile uses monotonic seconds and UNIX wall-clock seconds, with a
1–5 second maximum evidence age, no larger than the verifier configuration. The
owner rechecks age from the original query start; helper completion does not reset
it. An independent, nonrenewable host deadline caps all adapter worker activity at
30 seconds or the shorter original operation allowance. Preparation and worker
budgets are finite, reserved and never refunded. Exact proposal tick equality can
reject a proof that completes in a later tick; no tolerance or hidden retry is added.

Ordinary-client identity checking is implemented; production trust registration,
actual TLS/NIC binding acquisition and live E9/E11 provider publication remain
integration obligations. LA110 supplies no boot grant, enrollment workflow, guest
file CRUD or native crypto implementation. The full boundary and commands are in
[LA110 runtime notes](DESIGN_NOTES.md#local-adapter-runtime).


#### LT110 hosted localhost read bridge and remote transport roadmap (2026-11-28)

LA110 is accepted and merged. LT110 delivers the first explicit local-domain/grant
registration and guarded artifact-read transport. The trusted hosted adapter owns
both TCP endpoints and pins their actual direction/descriptor; a fresh full-width
binding enters the holder transcript. Arbitrary loopback peers and guest-supplied
channel IDs are not authenticated by this constructor. A separate private hosted
holder signs bridge-created records; LA110 independently verifies them outside the
local effect guard. The hosted profile depends on trusted host credential custody.

A prepared proof is single-use and rechecked at submission. Exact socket framing
and EOF precede backend inspection; the read-only provider preserves independent
read/content/dependency policy. Buffered replies cannot be read through a public
accessor, and each nonblocking intake/disclosure fragment is an LG110-guarded effect.
No upload, execute or boot permission follows. Existing Kernel accounting is used
by the added ignored CC2/socket/NIC/file witness; authority inputs in that witness
are explicit test fixtures. Laptop acceptance now confirms 59 Python checks,
11 LT110 focused tests, 19/38/33 LA110/LG110/SA110 regressions, and the real guest
mechanics witness (103.82s). The exact N110 repair test passed (1/1, 0.01s), and
the final full suite passed 2080/0/21 in 409.66s. General E9/E11 live provider
registration remains closed.

The selected order is **hosted localhost first, remote TLS storage later**. Remote
TLS is now a planned separate formal-first task: authenticated server and holder,
actual session-derived channel binding, exact range/grant correlation, preserved
budgets/deadlines across reconnect, and hostile separate-process acceptance. Native
transport/crypto/clock/entropy/credential providers remain explicit prerequisites.
Anka64 neither controls Keycloak nor requires runtime administrator privileges.
See [LT110 acceptance and credential-chain scope](DESIGN_NOTES.md#local-transport-runtime)
and [remote TLS plan](DESIGN_NOTES.md#remote-storage-tls-plan).


#### LK110 combined hosted credential-chain acceptance (2026-11-28)

LT110 is now merged by user confirmation. LK110 adds a test-only trusted embedding
that connects real ordinary-client Keycloak observations and holder signatures to
the hosted read bridge and final guest-side E11 read/content/dependency callbacks.
The same local grant survives socket closure through final private-image validation;
all local policy changes use the same E11 lane. Introspection and administrative
fault coordination release that lane and the owner guard. The bounded hosted
holder subprocesses run before the local owner guard.

Independent, locally pinned artifact/dependency policy remains mandatory. Token
identity does not confer storage content trust, server-role registration, execution
or boot authority. The disposable parent lab driver alone changes Keycloak policy
for negative tests; the runtime worker uses ordinary-client credentials. Anka64
still cannot inspect or control external Keycloak policy.

The delivered ignored witness covers ten positive/hostile cases with real CC2,
typed sockets, NIC DMA, owned localhost TCP and reopened artifact files. The initial implementation compiled on the laptop; its full suite passed
2080/0/22. After certificate and delivery-refresh repairs, the real Podman witness passed
all ten cases on the laptop. This focused result does not replace a full-suite run. See [LK110 runbook](docs/ACCEPTANCE.md#lk110). Remote TLS, production provider
registration, native bootstrap and live/boot admission remain separate gates.


LK110 is accepted and merged by developer confirmation (2026-11-28). Recovery,
16 driver checks, release compilation and all ten real cases passed. The TLS and
refresh/recovery repair history is retained in [the runbook](docs/ACCEPTANCE.md#lk110).
No new full-suite or performance result is inferred from the focused real gate.

<a id="boot-then-compiler-plan"></a>
### Agreed sequence — finish boot, then enrich the guest compiler (2026-11-28)

The priority at this planning checkpoint was boot completion, now demonstrated
by the accepted hosted run: trusted bootstrap dependency readiness,
installation credential/trust provisioning and recovery, explicit local boot and
workload admission, separately retained one-use boot-attempt consumption, and
crash/retry/rollback acceptance. Keycloak supplies external identity evidence; local
Anka64 policy controls grants. Neither a valid token nor restarting a container
provides rollback protection. The trusted bootstrap must obtain required evidence
without depending on an unadmitted guest, its compiler or workload services.

Hosted/emulator boot acceptance and concrete native-provider acceptance are distinct.
The former now has real laptop evidence; the latter requires actual platform clock,
entropy, key custody, storage, crypto and communication suppliers. Native/FPGA work
remains target-dependent. Enrollment/recovery operations precede their installation
wizard. Remote TLS storage is separately planned; localhost acceptance does not
establish a remote secure transport.

After the boot milestone, the next major development focus is the guest compiler:
close the six compatibility gaps, improve diagnostics and explicit libraries/headers,
and improve generated code using measured guest workloads. Preserve CC2 fixed-point
closure, protected pointer/lifetime rules, module evidence and resource accounting.
Review or extend Kleis contracts before language/ABI/authority changes. General
file CRUD and threads/multicore remain separate OS features, not automatic compiler
capabilities. The canonical sequence and completion evidence are in
[DESIGN_NOTES.md](DESIGN_NOTES.md#boot-then-compiler-plan).


### BR110 bootstrap readiness contract delivered (2026-11-29)

The formal pair passed 239 positive and 239 explicitly disproved hostile witnesses
on the developer laptop through Linux AMD64 Podman, with nine gate-runner checks
(2026-11-29). It adds no axioms, boot authority or attempt-consumption mechanism.
It reuses T1 verdicts and keeps T2/RR110 boot admission and LG110 local grants
independent. The hosted runtime implementation below passed laptop Rust/CLI
acceptance and was subsequently merged to `main` by developer confirmation.

Readiness is a serialized, bounded scan of twelve fixed manifest roles: runtime,
helper supervision, crypto, clocks, entropy, credential custody, trust/local policy,
network/TLS, external identity, artifact transport, independent attempt service,
and persistent recovery facilities. Each trusted entry binds an exact supplier and
measurement to the current complete inventory. Guest-dependent prerequisites deny.
A slot is observed once in order, outside the owner lane, then correlated exactly
on completion. Every attempt spends finite work; changed input, clock rollback,
unknown/unavailable evidence, stale replies, exhaustion and replay close the owner.
The earliest expiry across the entire scan survives all later probes.

Only all twelve completed roles can produce one current diagnostic check, which
closes the candidate and preserves the original deadline, boot state and consumed
attempt marker. A report is not a permission receipt. Current hosted facilities
still have gaps, especially the independent nonrollback attempt provider. The
model's complete positive inventory is not a claim that those suppliers exist.
The bounded hosted readiness adapter is implemented below; production live/boot
admission remains disabled. See the
[inventory, semantic bounds and command](DESIGN_NOTES.md#boot-readiness-contract).
Boot completion remains ahead of broad guest compiler enrichment.


### BR110 hosted readiness implementation (2026-11-29)

`src/anka64/boot_readiness.rs` exposes only the `anka boot-readiness` diagnostic.
Its private non-Clone Rust owner serializes begin/complete/check/close transitions;
blocking measurements, crypto and network operations occur outside transitions.
It binds full manifest/entry/snapshot digests, nonwrapping process-local ownership,
fixed ordering, one original budget/deadline and the earliest observation expiry.
A final check consumes the candidate even on denial. Boot/consumed markers never
change, and there is no grant, persistence, restore or launch output.

The operator-authenticated manifest selects an explicit hosted online profile and
reviewed dependency closure. The host loader and Python startup are prerequisites,
not things the checker can establish by trusting its own output. Runtime/Python/
OpenSSL files, credential custody, trust/local policy, clocks and entropy have
concrete hosted observations. The embedded KC110 verifier uses ordinary client
TLS/RS256/introspection; Anka64 neither controls nor inspects administrative
Keycloak policy. Complete closure provenance remains an external trusted-installation
responsibility. Checks detect observed file changes and do not freeze host admins.

Private subprocess pipes require bounded exact replies, matching requests, real
EOF and successful exit. Twenty-six invocations maximum and fixed file/byte limits
supplement the transition budget. Original/earliest deadlines supervise descendants;
SIGINT/SIGTERM cancel the scan and reap the worker group. No secret or child error
text enters reports. The manifest cannot install arbitrary code or positive fixtures.

Production artifact-service readiness, independent nonrollback attempt readiness
and whole-installation recovery readiness providers are deliberately absent. The
shipped command reports `not_ready` and disabled live/boot admission for every
manifest. This does not retract accepted LT110/LK110/RR110 mechanics. Enrollment,
actual attempt consumption/reconciliation and final admission are separate gates;
remote TLS storage and native suppliers remain planned. See the [implementation
runbook](scripts/boot/README.md). Laptop acceptance passed twenty Python worker
checks, nine gate checks, twenty focused Rust tests and five compiled CLI checks.
The full library suite passed 2100/0/22 in 411.82s. No source or permission relaxation
was needed: the successful run selected the system Python instead of the initially
group-writable interpreter. See [BR110 acceptance](docs/ACCEPTANCE.md#br110).

### IE110 installation enrollment contract (2026-11-30)

The [IE110 formal slice](INSTALLATION_ENROLLMENT.md) refines T1 enrollment into
four exact operations: initial enrollment, machine-credential rotation,
authenticated trust rotation and credential recovery. A trusted bootstrap root
selects the installation configuration; neither an arbitrary manifest nor an
active external identity can select its own authority. Initial enrollment runs
the T1 recognition/permit predicate. Later approvals require separately scoped
local authority under the existing root and bind the complete proposed change.
Anka64 does not administer or inspect Keycloak policies.

A bounded owner captures the complete configuration, intent and correlation,
original deadline/work and clock high-water marks. Private staging precedes a
journal bound to the exact intent. Publication is modeled as one independently
retained, locally authorized compare-and-swap; it advances the exact revision
without wrapping. Conflicting writers, stale baselines, substitution and revocation
deny. Trust rotation preserves the credential; credential rotation/recovery
preserves trust. Combined rotation and person transfer are separate future scopes.

Lost replies fence the original owner. A distinct bounded reader classifies an
independently verified current outcome, with no store mutation, new authority or
automatic resubmission. Restoration of local files cannot establish current state.
Credential recovery requires an independent current baseline and recovery permit,
not the lost old key. Boot, attempt-consumption and grant markers remain unchanged.

The model adds no axioms. Delivery verification passed 258 positive and 258
explicitly disproved hostile assertions, plus nine new and nine existing runner
checks. Developer laptop confirmation passed all 258/258 through Podman and
PR #48 is merged. Authenticity, candidate/key custody, trusted clocks and the
independent provider are explicit refinement obligations. The native profile
is a modeled supplier contract only. No installer, production rollback-resistant
record provider or boot-attempt provider is added in this delivery. The hosted
owner/adapter below retains missing-provider denial. Complete the remaining boot
gates before broad guest compiler enrichment.


### IE110 hosted owner and candidate observations (2026-11-30)

The private Rust owner now implements the accepted enrollment/rotation/recovery
transitions, finite budgets/clocks, complete record bindings, initial T1 permit
requirements, reference CAS and read-only reconciliation. Trusted proof types and
reference provider state are inaccessible through the public JSON interface.
The reference CAS is in memory; it does not implement independent durable storage.
A future provider must serialize current local authority and durable CAS at one
linearization point without network/crypto callbacks inside the owner lane.

`anka installation-enrollment` embeds supervised Python workers and reuses BR110
file measurement, KC110 ordinary-client identity verification and the bounded
process-group supervisor. Complete candidate/inventory snapshots, exact private
framing/EOF, original deadlines, two-worker limits and cooperative cancellation
apply. Valid local RSA/mTLS identity/key observations do not supply enrollment
permission. The public command always reports `not_enrolled`, with absent local
root/entitlement and independent record providers; boot/live admission stays off.
No persistent journal, key generation or selected-record mutation occurs.

Laptop acceptance passed all 55 Python checks, 28 IE110 Rust tests, 20 BR110 Rust
regressions, six IE110 and five BR110 compiled CLI cases. The full release library
suite passed 2128/0/22 in 270.84s. The unchanged 258/258 Kleis contract is merged;
the hosted implementation is now merged by user confirmation (2026-12-01).
See the [implementation and exact scope](INSTALLATION_ENROLLMENT.md#hosted-implementation-and-laptop-acceptance).
The local RSA/mTLS fixtures are not fresh deployed Keycloak acceptance, and the
reference CAS/fault tests do not establish durable crash/rollback safety.
The EP110 contract below is now accepted and merged. Its hosted reference
provider supplies local TLS/durable-store/crash refinement; deployed composition,
independent-retention acceptance and Anka registration remain before publication. Independent boot attempts remain a separate service.


### EP110 independent enrollment provider (2026-12-02)

The [provider contract](ENROLLMENT_PROVIDER.md) chooses an online, separately
administered service outside the installation's restorable failure domain. Current
local authority and installation-record CAS share one serialized durable commit.
The trusted launcher selects the pinned endpoint, complete configuration and
service epoch. Keycloak remains external and supplies identity observations only.

A durable reservation binds an exact IE110 intent/caller and authority generation
to a monotonic, nonwrapping service serial. Commit rechecks authority and the full
baseline and persists record plus outcome atomically. Revocation fences earlier
authority. Recovery may durably abort a reservation; read-only reconciliation can
then distinguish exact commitment from fenced noncommitment. An unchanged baseline
without an abort fence remains unknown because delayed work could still commit.
Terminal-slot reuse advances the serial and requires a newer authority version,
new transaction and fresh owner/query, preventing reuse of an aborted request.
Old outcomes no longer retained are quarantined rather than guessed.

EP110 imports IE110 and adds no axioms. Authentication, durable atomic storage,
actual failure-domain separation and trusted management remain runtime obligations.
Provider compromise or undetected same-epoch rollback is outside the selected
profile, not solved by the model. Same-host fixtures prove mechanics only. The
formal contract adds no boot authority. The laptop confirmed 125 positive witnesses
and 125/125 hostile disproofs, then merge. The hosted reference refinement below
implements the next service boundary while retaining the production admission gap.

### EP110 hosted reference service and trusted adapter (2026-12-02)

The [hosted service](scripts/enrollment_provider/README.md) uses a separately pinned
mTLS endpoint and distinct local-root administrator, verifier, reader and caller
roles. Its SQLite lane serializes local grant/version changes, durable reservations,
full baseline CAS, record/outcome commit and recovery fencing. Initial enrollment
requires authenticated local person classification and an exact action grant;
ordinary-client Keycloak identity alone is insufficient. Recovery can authorize a
replacement holder without requiring the lost old key. Anka does not inspect or
control Keycloak administrative policy.

A private immutable client journal is flushed before network reservation. The
trusted adapter supervises IE110/BR110/KC110 file, holder, keypair and identity checks
before reserve and again before commit, under the original owner deadline. The
provider rechecks current authority and bound observation age/serial inside the
transaction. A failed or uncertain mutation closes the owner. Startup durably
fences pending reservations; a distinct authenticated reader may reconcile exact
retained outcomes without mutation. Record/outcome persistence precedes replies.

Delivery verification passed 104 Python checks, including 36 new real local
TLS/RSA/file/SQLite/process checks. These establish reference mechanics, not actual
independent retention, provider snapshot rollback detection or power-loss durability.
There is one installation per service, with finite request/connection/call/storage
bounds; filesystem flush completion is a trusted platform assumption. Boot/attempt/
grant markers remain unchanged and are not an implemented boot ledger.

No Rust source, Cargo dependencies or production supplier registration changed.
The Rust enrollment/readiness commands retain their explicit gaps. Next implement
the deployed ordinary-client Keycloak/EP110/IE110 acceptance harness and supervised
Rust boundary, including all four operations and independent-state recovery. Only
after that gate may publication be enabled. Independent boot-attempt consumption
and final boot/read/execute composition remain separate work before compiler enrichment.

### EP110 supervised integration and external Keycloak provisioning

The hosted provider's 104-check gate, including its repaired macOS crash tests, is
laptop-accepted and merged. [The next integration slice](ENROLLMENT_PROVIDER.md#supervised-integration)
adds an acceptance-only Rust supervisor, embedded IE110/KC110/client sources and a
runner for already provisioned identities. Its 116 Python checks passed in delivery;
the laptop subsequently passed eight Rust tests and four compiled CLI checks.
The separate EP110 three-holder existing-Keycloak acceptance remains pending. Production authority types/registration remain absent.

**Invariant:** boot, enrollment and the acceptance runner do not create Keycloak
realms, users, clients, policies or keys, and do not use Keycloak administrator
credentials. Those are externally administered prerequisites. The runner takes a
pinned bundle of ordinary-client person/holder credentials; the separate Anka
provider's local authority issues exact action grants. Machine boot is distinct
from initial person enrollment. Generating a disposable local provider's test TLS
keys is not Keycloak provisioning and does not install machine trust.

The compiled command binds actual runtime, manifest and nonce, requires exact
bounded replies, keeps nested workers in its supervised process group and never
converts JSON into production authority. It may change only the selected loopback
acceptance provider and its private client journal. Four-operation, revocation,
restart and lost-reply mechanics are covered by local fixture tests; the real gate
uses existing identity inputs without mutating them or administering Keycloak.

Reports explicitly deny independent retention and boot/live admission. A reviewed
independent deployment, actual installation rollback against separately retained
state, authenticated provider recovery/epochs and production registration remain
future gates. Independent one-use boot attempts and final boot/read/execute admission
follow; compiler enrichment still follows boot completion.

## EP110 identity-input checking before acceptance

The developer laptop passed all eight EP110 supervisor Rust tests and all four
compiled CLI checks, and built the release binary. No new full Rust-suite result
is claimed. The [existing-identity input workflow](ENROLLMENT_PROVIDER.md#identity-inputs) adds
private bundle preparation, local file/key/chain/token checks, and optional bounded
ordinary-client signature/introspection checks. Its 20 new Python tests and 116
regressions pass (136 total). This follow-up changes no Rust or formal authority
contract and runs no Rust compilation/tests in delivery.

No Keycloak realm, client, user, key or token is created or changed. Configuration
and identity provisioning remain external; a successful diagnostic never supplies
an enrollment grant, production registration or boot permission. The next acceptance
action is to supply the three existing recognized-person/holder configurations and
run the existing real gate. The separate EP110 three-holder Keycloak acceptance, independent provider
deployment and rollback/epoch recovery remain pending. SU116/HB117 subsequently
passed normal enrollment, boot-attempt consumption and final admission; broader
guest compiler work follows that accepted hosted gate.

## Integrated installation lifecycle: SU110 local preparation

**Correction to the user workflow:** the three-identity EP110 runner is developer
acceptance tooling, not an installation prerequisite. The public lifecycle belongs
in the Anka codebase: trusted distribution, `anka setup`, initial personal
authentication and local enrollment authorization, machine credential issuance and
independent record registration, then `anka boot`. Normal machine boot must not
repeat personal enrollment. Rotation/recovery are explicit later operations, not
three sets of credentials required at first installation.

The first [SU110 setup stage](SETUP.md) is implemented as a public Rust entry point
with embedded supervised Python. It checks hosted dependencies, creates exactly one
private RSA-3072 machine key/public key/CSR, flushes an exclusive pending draft, and
publishes only `prepared_not_enrolled`. Repeated setup verifies the same identity;
status is read-only. Partial, changed, foreign or runtime-mismatched state is refused
without replacement. Local JSON can never become enrollment/boot authority. A
first-class `anka boot` refusal consumes no attempt and starts no guest.

SU110 passed 20 Python checks with both OpenSSL 3.5.9 and LibreSSL 3.3.6,
including real crypto, corrupted CSR signatures and process crashes. The laptop
subsequently accepted those 20 checks, six focused Rust and three compiled CLI
checks. No new formal enrollment/boot transition, production registration or
independent-retention claim was introduced.

**SU111 implemented:** [Keycloak operator provisioning](KEYCLOAK_DEPLOYMENT.md)
now has an explicit client/profile guide and codebase staging/install helper.
`anka setup login` consumes only the root-installed profile, opens the system browser
with S256 PKCE, verifies correlated OIDC identity and rechecks exact installation/
profile inputs. A successful attempt reports `authenticated_not_enrolled` and
discards credentials; it never publishes a reusable login/authority receipt. The
private deployment binding pins the selected profile to this machine key. Existing
SU110 preparation/status behavior and all false authority flags remain intact.

**SU112 formal contract now supplied:** the [setup authorization contract](SETUP.md#setup-enrollment-contract)
binds live verified login, exact action and machine key custody to separate local
permission and an exact credential-issuer outcome. The hosted reference continuation is accepted and merged; the real existing-Keycloak/issuer gate has now passed; next connect the exact candidate to IE110/EP110 production registration
and independently retained current-state/recovery evidence. The ordinary ID token
cannot substitute for a KC110 certificate-bound access token. Root-owned hosted
selection is not native secure boot, an independent provider or rollback protection.
A public login success or self-selected manifest pin cannot create a grant.

The preceding SU110 repair passed the laptop's 20 Python, six Rust and three CLI
checks. SU111 supplies 20 new Python checks (40 setup checks total), eight focused
Rust tests and four compiled CLI checks. All passed on the developer laptop,
followed by a successful real personal sign-in through the local Podman Keycloak
profile. See [accepted scope](docs/ACCEPTANCE.md#su111-real-login). Real negative
deployment/cancellation cases were not separately reported; no new full-suite
acceptance is claimed.

The installer must package or check the trusted runtime dependencies. Current setup
checks the hosted Python/OpenSSL path; it does not yet ship a standalone installer
bundle. Native/FPGA bootstrap must supply equivalent trusted functions without a
host OS or guest-compiled bootstrap code. Neither setup nor boot administers
Keycloak. An existing realm/client is an external deployment prerequisite; Keycloak
is not assumed to issue the machine certificate. Person identity and installation
key custody remain separate. Independent one-use boot-attempt consumption and final
boot/read/execute admission still follow production enrollment; broad guest compiler
enrichment stays after boot completion.

<a id="setup-credential-binding"></a>
## SU112 setup credential binding — 2026-12-04

The user confirmed hosted setup/login, enrollment integration and consolidated docs
merged to `main`. The next formal slice is implemented in
`theories/anka110_setup_enrollment.kleis` and its hostile counterpart. The complete
[contract and runtime obligations](SETUP.md#setup-enrollment-contract) live in the
existing setup guide. This adds no new root-level guide or runtime authority.

Login observation, local permission, issuer effect and installation publication are
four separate boundaries. The issuer reserves one exact action durably, rechecks
current permission and captured version, retains its outcome before disclosure,
and permits one fresh private handoff of proposed IE110 data. Failed/uncertain
owners close. A separately authorized reader distinguishes exact issuance, durable
fencing and unknown state without mutation or credential disclosure. Revocation
never rolls back an already-issued credential. Full installation/boot/attempt/grant
state is framed through every transition; the existing IE110/EP110 publication
checks still apply afterward.

This initial hosted profile excludes rotation/recovery issuance, slot recycling,
issuer migration and native bootstrap. Those need separate refinements of the
already accepted lifecycle contracts. Formal proof assumes trusted complete-value
verification, unique owner state, serialized authority and honest durable issuer
behavior; real service/crypto/retention acceptance remains mandatory. Neither
setup nor boot administers Keycloak, and the credential issuer is not assumed to
be Keycloak. The hosted continuation now keeps login evidence private and live inside a fresh setup attempt; it cannot resume from SU111's discarded token or public success message.
See [validation status](docs/ACCEPTANCE.md#su112-contract). Broad guest compiler
work still follows production enrollment and boot completion.


### SU112 hosted issuer refinement — 2026-12-04

The laptop accepted the formal pair (267 positive, 267/267 hostile disproofs) and
15 runner checks. `anka setup enroll` now starts fresh PKCE login, correlates the
signed nonce with the selected action/key/CSR and owner, proves machine-key custody,
and contacts a separately selected localhost TLS issuer. The issuer independently
checks the ID-token signature and exact full issuer/subject mapping. Its operator
provisions a separate exact local permission; Keycloak roles and public login flags
supply no Anka authority. No Keycloak administrative operation is called.

The one-slot SQLite reference issuer retains reserve/issue/take state, finite ingress
work, policy-version and wall-clock high-water marks. A five-second observation
window is captured before login verification I/O and cannot refresh across steps;
the original 300-second attempt deadline and earliest token/permission/certificate
expiry also remain binding. Current local permission, selected inputs and actual
certificate/key/chain/usage are checked before private handoff. A process restart
fences a pending reservation and closes old owners while preserving issued effects.
Fresh reconciliation returns issued/fenced/unknown without a certificate or candidate.
Only ingress accounting and authority high-water metadata change during a query.

This is a hosted **certificate-candidate** slice, not a completed refinement of
SU112's final IE110 intent/publication boundary. The selected provider is pinned but
not contacted; no independent empty baseline, holder-bound Keycloak access token,
final IE110 authorization, EP110 publication, rollback protection or boot grant is
claimed. The candidate cannot enable an existing production supplier. A same-account
localhost lab does not establish separation of issuer authority from the installer.
Production requires protected issuer custody/administration and independent retention.
The operator runbook and concrete remaining work are in [SETUP.md](SETUP.md#hosted-issuance).
No Rust compilation or tests were run in delivery. The developer subsequently
passed all 91 Python, nine focused Rust and six compiled CLI checks plus the release
build, and confirmed the core merge. The follow-up 125 Python checks and all nine
real existing-Keycloak/issuer cases subsequently passed; see the
[real acceptance record](docs/ACCEPTANCE.md#su112-real-acceptance). The next boundary
is exact holder-bound evidence and IE110/EP110 publication, not another issuance run.
Existing performance results are unchanged.

## SU113 private setup-to-enrollment handoff

The [formal contract](SETUP.md#setup-handoff-contract) passed the complete native
laptop selector: 124 positive witnesses and 124 explicit hostile disproofs.
The [runtime adapter](SETUP.md#setup-handoff-runtime) connects a trusted in-process
continuation to SU112's one-use take. It independently verifies a supplied live
holder-bound access token with RS256 and correlated mTLS introspection, maps the
complete issuer/person and selected provider configuration, and creates an exact
initial IE110-shaped proposal using the existing EP110 record validator.

The proposal lease retains the original binding, clocks and remaining work, narrows
expiry, and closes when its private consumer returns or fails. It is neither a
public/serializable approval nor a provider publication. Its input bundle commits
the exact runtime/tool, installation, deployment, issuer, provider, local policy,
certificate and token snapshot; it is not a BR110 boot-readiness manifest.

The developer accepted the original runtime (183 Python checks, ten focused Rust
checks, release build, six compiled CLI checks) and confirmed merge to main.
The ordinary-client refinement now registers a fixed supplier and phase-zero
consumer via `anka setup handoff`; details and operator tooling are in
[SETUP.md](SETUP.md#hosted-holder-acquisition). There is one interactive personal
sign-in. A noninteractive SSO code is obtained before issuance and redeemed with
the exact new certificate after take. No repeated password prompt, refresh flow,
Keycloak administration or extension of the original clocks/work is introduced.
Current introspection and local authorization checks, not repeated logins, address
revocation. Normal boot is planned to use enrolled machine identity; personal
sign-in belongs to setup/recovery or an explicit user-presence policy.

The private Rust continuation now imports the actual IE110 owner with all four
full-width bindings, original clock bounds and remaining work. Both ends charge
work and recheck the live source; cancellation or malformed framing closes the
owner. Missing local approval invokes IE110's real denial transition, without
staging or publishing. The public result remains `handoff_checked_not_enrolled`.

Next connect the signed local permit to provider-current approval, an independent
checkpoint and durable journal for EP110 publication, and derive BR110's inventory.
Then finish independent rollback/epoch recovery, one-use boot attempts and final
executable admission to a running guest. These are still substantive implementation
and acceptance tasks; this delivery does not complete enrollment. Preserve the
completed/revoked SU112 instance; no automatic trust rotation or state reset.

Hosted boot must work on Linux and macOS. Unix process supervision, Python,
OpenSSL, host files and desktop browser routing belong to the hosted adapter.
A future native FPGA boot must instead provide authenticated bootstrap code and
trust selection, protected key custody, entropy, trustworthy time/rollback bounds,
network/TLS and identity verification, independent durable enrollment/attempt
services, and final capability-fabric admission before guest execution. It must
not depend on the guest compiler, a Unix filesystem or a host Python interpreter.
The private pipe format is a local transport, not an authenticated network protocol.
Direct network/FPGA deployment needs an authenticated bounded transport and native
suppliers preserving the same authority, expiry, replay and crash invariants.
No deployment gives Anka64 Keycloak administrator rights or control over its policy.
See [platform boundaries](SETUP.md#hosted-and-native-platforms).


## SU114 signed local enrollment permission — merged baseline

The [local-permit adapter](SETUP.md#local-enrollment-permit) verifies an explicit
operator signature against the root credential already selected by EP110. Scope
includes installation, person, machine public key, runtime, issuer, provider and
provider selection/epoch, trust, policy, hosted platform, initial-enrollment action,
expiry and expected provider generation. Identity, issuance permission and a
policy-file hash cannot supply it. The signer key is used only by explicit operator
signing and is never installed in the user's route.

The root-installed permit is read before login, bound into the live input bundle
and rechecked throughout handoff. Revocation adds a preserved tombstone; removal,
replacement, unknown files or expiry deny. Rust checks the existing IE110 initial
permit predicate against the original owner and charges work, then closes without a full action Approval. SU115 below supplies the checkpoint
and exact intent journal; neither alone authorizes publication. Integration must verify the selected root/current
epoch, exact expected generation, action grant and independent baseline at the
effect boundary. Restoring a local permit or deleting a tombstone cannot bypass
those remaining gates; local files do not prove current provider authority.

This is a hosted Linux/macOS adapter of the existing IE110 initial-permit contract;
Kleis files are unchanged. Native FPGA/network boot must supply equivalent trusted
observations and custody without a host filesystem or Python. No Keycloak
administration or additional interactive login is introduced.

## SU115 provider checkpoint, exact journal and full-width owner integration

[The implementation](SETUP.md#provider-checkpoint) uses the selected independent
provider's pinned mTLS endpoint and dedicated reader role. A serialized checkpoint
returns the actual record, root, epoch, authority generation and reservation state.
Reads change no database bytes, grant, slot, counters or quotas. Empty state is
not proof that an earlier request did not commit. A pending reservation refuses
the initial setup continuation. Nonce/request echoes, EOF, observation age and the
original caller budget/deadline are checked; three fresh reads surround the
private Rust import and completion, without another browser sign-in.

The actual proposal's `enrollment.intent` is written exclusively, fsynced with its
parent and bound to both private frames. It retains exact intent, full owner,
provider selection and proposed successor serial/generation. These are proposals,
not successful grant or commit receipts. A failed/uncertain write is preserved;
status cannot resume it or promote it to enrollment. Rust checks typed checkpoint
and journal evidence against the same owner but closes without full action Approval.

EP110 now accepts a disjoint full-width setup binding grammar alongside its legacy
numeric grammar. All 256 bits of the current identifiers survive grant, observe,
reserve, commit, persistent reopen and separate-reader reconciliation. Mixed
representations, booleans and high-bit substitution are rejected. No numeric
conversion, identity hash-down or lossy map is used. Bitvectors are not intrinsically
64-bit: future formats can declare other widths; wire lengths must remain bounded.
An ordinary counter's numeric bound is separate from an identity's representation.

The engineering objective at this checkpoint was **completed hosted boot**,
subsequently accepted as recorded above, with the dependencies
and acceptance criteria in [the critical path](SETUP.md#hosted-boot-critical-path).
Do not count another non-enrolled status as completion. No Keycloak administration
or additional interactive login is introduced. SU115 adds a dedicated Kleis refinement
using actual `BitVec(256)` identities: high-bit substitution, exact checkpoint/journal
bindings, time and budget limits, state preservation and denial of enrollment/boot
authority. Its 68 positive and 68 hostile witnesses pass in delivery. Earlier abstract
contracts remain, but their smaller opaque values alone did not cover this wire refinement.

## Hosted boot implementation — SU116 / HB117 (2026-12-05)

The public hosted path now composes existing mechanisms rather than restoring a
saved runtime. SU116 derives current local enrollment approval from the exact
signed permit, live person/holder evidence and provider generation; machine mTLS
then reserves and commits the exact journaled enrollment. Private Rust owner
confirmation is required for public success. Saved receipts remain caches.

HB117 uses a distinct serialized boot lane in the independent provider. Its grant
binds the complete enrollment, runtime SHA-256, bootstrap and target manifests and
hashes, and root-selected policy. Reserve/consume/current operations check the
actual machine peer, current generation, original expiry and durable finite budgets.
Reserved attempts are fenced across provider restart; consumed effects are retained.

The Rust authority core is generic over identity representation. The hosted boot
profile uses `[u8; 32]` for external identity, policy, selected content, challenge,
caller and incarnation. New full-width file records reject the old numeric wire
format. Counters and local artifact coordinates remain u64 and do not represent
external principals. Tests cover high-bit substitution and 1024-bit identities.

`anka boot-image` explicitly compiles/export images ahead of boot. Root installation
pins complete envelopes, ledgers and actual module bytes. The boot process opens
settled published artifacts read-only, builds a fresh Kernel, validates/charges the
bootstrap, consumes the independent attempt, and runs the real guest download path.
The loopback storage bridge binds its exact paired connection and rechecks current
machine authority. Final image/custody and execution checks precede first execution.
SHA-256 establishes selected content equality; it is not itself an execution grant.

The private Python worker is embedded in Rust and supervised with fixed source,
bounded frames, nonce/sequence echoes, original deadlines and process-group cleanup.
Its machine TLS credential does not require another personal browser login. Current
observations have at most 250 ms local caching; final admission forces fresh checks.
Host interruption never refunds a consumed attempt. This is a trusted-host reference,
not protection from host-root compromise or full provider-database rollback.

The operator/user workflow and exact acceptance commands are centralized in
[SETUP.md](SETUP.md#hosted-boot-runbook). The laptop regression gate passed and the
implementation is merged; [current evidence](docs/ACCEPTANCE.md#hb117-delivery)
records exact results. The bounded initial guest must exit 42 in the real public
boot run. Interactive services and native/FPGA implementations are separate. Python
models and the passing full library suite do not establish this real execution;
complete hosted boot requires the actual boot, fresh-process restart and denial evidence.


### Existing hosted operator selection and provider trust (2026-12-05)

The operator connection binds the already prepared installation, exact runtime,
issuer selection, person, provider roles and retained Keycloak upgrade inputs. It
packages the issuer/handoff/reader/verifier routes as one public selection. Private
keys and the ordinary introspection secret remain in their existing owner-private
files. The provider's new client trust bundle contains both the provider role CA
and machine credential issuer CA; server validation still uses the provider CA and
exact endpoint pin. TLS acceptance is distinct from role/grant authorization.

A differing installed selection requires its exact observed tree fingerprint.
Activation retains the old tree and writes the new tree before switching fixed
paths; an interruption between renames leaves an absent path and fails closed.
Matching selections preserve permit and revocation state. This is explicit host
configuration selection, not IE110 identity rotation, re-enrollment, restoration
of authority or whole-provider rollback protection. Run it without active clients.

The live operator runner uses the pinned executable for offline image preparation,
then one public live handoff, explicit boot-image selection and boot grant, and
actual public boot/restart acceptance. It never administers Keycloak, compiles Rust,
recreates identities or retries an uncertain mutation. Ordinary boot remains the
existing browser-free machine path and needs no issuer service. These operator
modules are not embedded runtime suppliers; no runtime or Kleis transition changed.
[Commands and failure handling](SETUP.md#existing-02-live-workflow).


This operator workflow merged to `main` (`4587867`). Subsequently the laptop
passed 28 operator checks, installed the reviewed connection and committed public
enrollment. First boot stopped at reserved attempt 1, before consumption. Two
explicit RM118 migrations preserved that history and the consumed serial 2 failure.
The repaired runtime then passed actual boot/restart/revocation; backup restore
remains untested. See [accepted evidence](docs/ACCEPTANCE.md#hb117-live-accepted).


### Read-only selection review before first live run (2026-12-05)

The laptop reconfirmed the staged/installed selection mismatch and absence of the
live-run report directory. The operator connection now provides `review`: a
read-only comparison of file paths, hashes and sizes, including explicit handling
of installed permit/revocation files. A matching selection preserves them; a
reviewed replacement retains the old tree and does not migrate its permission
files into the new active selection. No file contents or secrets are printed.

The report rechecks its inputs but is not an approval token; activation retains its
existing exact-fingerprint check. It creates no identities, changes no selections,
contacts no services and grants no authority. This is operator tooling only: no
new Kernel, embedded worker or Kleis transition. See the
[runbook](SETUP.md#existing-02-live-workflow) and
[delivery evidence](docs/ACCEPTANCE.md#selection-review). Public boot/restart/revocation subsequently passed; the full backup
restore drill remains untested.

<a id="runtime-migration"></a>
### RM118: runtime succession without replacing enrollment (2026-12-05)

The enrollment draft's runtime digest is an immutable origin. A migrated root-owned
Boot descriptor optionally carries `runtime_migration`: the origin and immediate
predecessor/successor digests, exact enrolled-record/policy/lane/tree hashes, and
expected authority version, serial and consumed count. Legacy descriptors still
require the original runtime. Migrated descriptors require the same enrollment
origin/record and the actual candidate digest, then current provider authorization
for the full new descriptor. A mutable draft or saved migration receipt is never
an authorization source.

The provider's root-authenticated `boot-migrate` transition requires the exact
active predecessor at its current version, unchanged images/record and no reserved
slot. Provider startup must explicitly fence a pending slot first. One SQLite
commit retains the old lane and migration binding, advances the version, and
installs the fresh finite grant without resetting serials or consumed counters.
A revoked predecessor is refused. An expired unrevoked predecessor still requires
explicit new authority. Plain `boot-grant` cannot change an existing runtime and
bypass migration history. Retired nonces/incarnations cannot be reused.

The host helper stages a private plan and snapshots; the existing privileged
installer requires the observed Boot-tree hash and retains the old tree. A separate
owner invocation authorizes the reviewed plan once. Durable started/completed
journals prevent automatic replay after missing replies or failed boot acceptance.
History is bounded to 16 entries, never silently pruned. Whole-provider rollback,
identity/credential rotation and automatic uncertain-outcome recovery remain outside
this contract. The grant has a fresh explicit budget; spent predecessor work and
attempt history remain retained.

`runtime_policy.py` is embedded alongside the supervised boot worker. IPC framing,
full-width identity and Kernel admission remain unchanged. The ordinary command
now reports bounded, escaped failure detail with phase context where available.
The host helper and administrative action do not run during ordinary boot. Use
[the runbook](SETUP.md#runtime-migration) and
[validation evidence](docs/ACCEPTANCE.md#runtime-migration).

### Hosted observation expiry: separate wall-clock authority and monotonic cache

The provider's observation expiry is an absolute authority bound. The local 250 ms
cache is a separate reuse bound. Clamping the wire expiry to the next integer
second introduced an accidental race at serialization/IPC delivery; it did not
represent the provider's actual deadline. Preserve the original provider expiry
without sliding it on cache reuse; enforce the monotonic cache and original
attempt limits independently. Final encoding must refuse true expiry. Existing
Rust validation continues to reject stale, future, uncorrelated and overlong proofs.

The repair changed the embedded worker and was built separately, validated on
the laptop and explicitly installed/authorized as the version-4 successor. It then
passed real target execution, fresh-process restart and revoked-run denial.
Consumed serial 2 stays consumed; its failed report is not a retry token. The
accepted run leaves boot permission revoked. See [accepted evidence](docs/ACCEPTANCE.md#hb117-live-accepted)
and [post-acceptance operation](SETUP.md#hosted-boot-accepted). Commit/review/merge
of this repair are complete by developer confirmation; no whole-provider rollback protection or new enrollment
authority is implied.

### CF119: compiler evolution foundation (2026-12-06)

The initial formal models establish overflow-safe layout/access checks, exact
tagged-value transport with finite local-copy accounting, the separation of live
pointers from persistent references, and exact artifact profile/feature selection.
Artifact/cache compatibility remains separate from current execution authority.
They preserve full-width identities and add no axioms. They do not freeze new C
type widths, implement a general memcpy or CRUD API, change AOM, or prove runtime
refinement. At the CF119 checkpoint all six TC compatibility gaps remained open; TC120 below
subsequently closed TC-1 within its stated lexical profile.

Trusted snapshot, layout, current-authority and dependency-closure inputs are
explicit assumptions to discharge in later compiler/library/loader work. The
existing pointer, typed-module and execution contracts remain authoritative.
See the [complete roadmap and model boundaries](DESIGN_NOTES.md#compiler-evolution-plan)
and [CF119 evidence](docs/ACCEPTANCE.md#compiler-foundations).

### TC120: comments remain source syntax, not authority (2026-12-06)

Both direct guest lexers consume block/line comments without rewriting source
bytes. The bundle preprocessor masks each comment byte with a space, preserving
CR/LF and shielding quoted bytes; only a normal-state `#` at logical line start
can introduce an include. Each included member must finish its own lexical state.
Unterminated blocks, NUL and unsupported backslash-newline splicing fail; partial
output on failure never becomes an admitted compiler input or published artifact.
Include expansion still uses exact bundle names, active-cycle/depth checks and
existing output/work budgets. It supplies no host file fallback or authority.

TC120 passed laptop guest acceptance, including the real CC2 fixed point,
protected producer, include growth and concurrent service. Its original inline
comment implementation fit 64 functions. BT121 below extracts a shared transition
helper and removes that construction constraint. Historical TC120 binary sizes
are not measurements of the BT121 candidate.
See [TC120 scope and tests](DESIGN_NOTES.md#compiler-comments).

### BT121: bounded tables for compiler construction (2026-12-06)

System boot starts selected precompiled images. Compiler bootstrapping constructs
and validates tool binaries through seed → CC_B → CC2_0 → CC2_1 → CC2_2. These are
separate operations; running a compiler later as a guest does not make compiler
construction part of ordinary boot. Development acceptance may prepare images
immediately before testing boot, but installation can retain those images.

Active CC_B and Stage-3 require the BT121 descriptor. A missing or malformed
mapped descriptor reports diagnostic 29; an inaccessible descriptor fails through
the memory-access checks. There is no zero-descriptor or 64-slot fallback.
The initial policy reserves 128 functions, 1,024 deferred calls and 128 frame
records. Checked counts (1–4,096 each), byte quota (at most 1 MiB), page rounding
and virtual placement precede allocation. Exhaustion reports diagnostic 28; the
bridge does not silently retry with larger counts. Source, output, locals, types
and work have their own unchanged limits.

The transient allocation has a read-only 128-byte header followed by writable
function/fixup/frame storage; none is executable. Both launcher and child receive
only the required ranges. Adapter profile version 2 binds table policy as well
as output policy. Exact header/control checks and existing sealed-output validation
precede publication. This changes compiler construction storage, not the ISA,
AOM format, protected value semantics or execution authority.

The frozen AST/canonical sources remain construction/regression witnesses; they
are not a selectable legacy profile for the active compiler. The seed only builds
the small CC_B constructor. Stage-3 now has 66 definitions and the protected
producer 65. The latter retains its existing checked workspace-growth protocol.
Actual fixed-point, protected producer and service acceptance for these changed
sources passed on the laptop. CC2_1 and CC2_2 are byte-identical at 200,264 bytes
with entry 197,368; the full suite passed 2,213 tests with no failures and 22
ignored. The three selected long witnesses passed separately in the focused gate. See [BT121 contract and commands](DESIGN_NOTES.md#compiler-bootstrap-capacity)
and [evidence](docs/ACCEPTANCE.md#bootstrap-tables).


### FT131: bounded guest file tools (2026-12-08)

GF130-R1's final laptop gate passed and the developer confirmed merge to main:
2,304 release library tests passed, zero failed, 24 ignored; the actual guest
lifecycle and fresh-process readback passed. Earlier pending-delivery labels
are historical. [Acceptance](docs/ACCEPTANCE.md#guest-files-runtime-accepted).

[FT131](docs/FILE_TOOLS.md) specifies the next clients of that existing boundary:
single supplied-capability `cat` and byte/newline `wc`. The new theory imports
GF130/FS129 rather than creating another handle, file service or memory allocator.
A read-only snapshot, one bounded plain-byte window and separately authorized
typed output suffice. `cat` drains each exact prefix before the next read; `wc`
emits `<newlines> <bytes>\n` only after verified EOF. Counters and work are bounded;
request/sink incarnations and output offsets prevent substitution/replay.
Close and scrubbed scratch release precede success; errors/cancellation cannot
be converted into success by cleanup.

The formal gate is now laptop accepted. [FT131-R1](docs/FILE_TOOLS_RUNTIME.md)
implements the two guest C clients with a shared 256-byte reader, fixed decimal
scratch and existing atomic `write_bytes`. The GF130 runner supplies a read-only
file binding and emits exact tool output. Focused laptop runtime acceptance passed
and FT131 is merged; no terminal or stream syscall was added. DR132 directory
runtime acceptance also passed. Shell navigation/redirection and the recorded
browser-console proposal remain open.


### DR132: directory trees and serialized namespace publication

[Directory contracts](docs/DIRECTORIES.md) distinguish immutable object identity
from a parent/name binding. Protected directory capabilities compose GF130 carrier
and actor checks; data snapshots retain FS129 ownership. A subtree move changes
one parent binding and preserves descendant identities. Cycles, implicit parent
traversal, forged references and stale directory sessions are refused.

The first concurrency policy is one authoritative namespace owner with expected
revision checks. Cross-directory rename checks both grants and publishes one
atomic candidate. Enumeration is bounded and revision-bound. Uncertain publication
retains reservations and blocks new namespace operations until exact recovery.
Unlink does not destroy an independently authorized open file snapshot; physical
teardown and quiescence precede metadata refund. This is a finite formal model,
not arbitrary-depth tree verification. DR132-R1 below separately implements storage.

## DR132-R1 durable directory namespace

The laptop-accepted DR132 contracts now have a runtime implementation. A distinct
namespace custodian owns a versioned atomic catalog and fixed-ID FS129 objects.
Parent relationships and exact component bytes form bounded trees; full candidate
validation and revision-checked publication prevent cyclic moves, including
opposing concurrent moves. Open snapshots retain file identity across rename or
unlink. The parent ledger reserves each child file's whole configured budget.

The protected guest bridge reuses typed file traps and Fabric byte-buffer checks.
It provides bounded opaque scopes, lookup, creation, stat, enumeration, moves and
removal, plus existing file I/O. No new compiler opcode or disk migration is added.
[Implementation, ABI and acceptance](docs/DIRECTORIES_RUNTIME.md). Focused Rust/runtime
acceptance passed; production hosted-boot delegation remains separate.

## TC133: division/remainder toward nano 9.3 (2026-12-09)

The [short compiler gap list](docs/NANO_COMPILER_TARGET.md#short-list-of-c-gaps)
selects division/remainder first, then string literals, with further work driven by
actual nano source. [TC133](docs/DIVISION_REMAINDER.md) formalizes signed 64-bit
int and promoted char, truncation toward zero, dividend-signed remainder, checked
zero/MIN-overflow faults, protected operand rejection and short-circuit suppression.

Laptop language-formal acceptance confirmed 41 runner checks, 225 positive witnesses
and 225/225 explicit hostile disproofs. The implementation adds checked R-format CPU
`DIV` (0x0C) and `REM` (0x0D); both compilers emit them directly. The CPU captures
scalar operands before committing the destination. Zero divisors, MIN/-1 and tagged
operands fault without register, kind, flags or PC mutation. The kernel uses its
existing architectural fault/cleanup path; no arithmetic syscall is introduced.

The laptop passed 142 Python/native checks, the 225-pair language and 127-pair
CPU contracts, release build, ISA/CPU tests and the shared Stage-3 guest test.
After the first fixture-lifetime repair, the complete TC133 ABI-2 service test
passed in 143.06s with unchanged default limits and no remaining transient charge.
The final laptop continuation passed seven native file checks, both GF130
dispatcher tests, complete C5 concurrency/language/file regressions (246.67s),
and TC126's retained suites in one explicit-profile service (99.51s).
C5 uses bounded default-profile lifetimes; GF130 checks all three unbound traps
independently; TC126 reports zero transient usage. Focused acceptance is complete.
The subsequent developer-reported full release suite passed **2,339 tests, zero failed, 25 ignored (513.04s)**, and merge to main is confirmed.
[Diagnosis, resume commands and FPGA contract](docs/DIVISION_REMAINDER_RUNTIME.md).
An FPGA divider may be multi-cycle, but must preserve precise faults and commit
only for the live issuing context. These contracts do not implement or verify RTL.
Installed identities, binaries and stores are unchanged.


## Operation design review and next string work (2026-12-09)

Before implementing CPU-facing operations, review Apple Silicon's approach and
relevant alternatives, then define the protected Anka contract and FPGA
implications. The [standing rule](DESIGN_NOTES.md#apple-first-operation-review)
separates ISA, compiler, library and hardware decisions.

Phase 7 string support remains implemented: explicit byte lengths, UTF-8
validation in canonical CC_B, READ-only literal storage and guest-output tests.
TC134 extends that foundation into protected Stage-3/ABI-2 with a new C
token path and C-compatible literal/pointer semantics while preserving the
earlier text profile. Runtime implementation is supplied for laptop validation. See [existing evidence and the CPU
review](docs/STRINGS_CPU_REVIEW.md). No new string implementation or acceptance
is claimed by this documentation update.

## TC134: C byte strings and protected literal views

The [TC134 contract](docs/STRINGS.md) preserves Phase 7's length-based text profile
while specifying a separate C payload pointer and trailing-zero literal layout.
No new CPU string instruction is required by this foundation. Decoded bytes,
object extent and first-NUL length are distinct; exact-fit character-array
initializers may omit the implicit terminator. The compiler/lowerer remains a
refinement obligation in both profiles.

The first task adds an exact nano source inventory and 113/113 Kleis checks for
layout, nonwrapping bounds, current lifetime, read-only literal authority and
plain-byte spans. Protected cells remain outside untyped string copying.
Per-access guarantees do not imply whole-call atomicity. See the contract for
trusted runtime premises. The added [semantic contracts](docs/STRINGS_SEMANTICS.md)
cover decoding/lowering, byte-library content, overlap direction and returned
views, bringing delivery to 536/536 checks. `memmove` copies plain bytes within
existing storage; it cannot transport protected cells or relocate an object.
Read/write rights are distinct, and a later fault retains completed writes.
Source UTF-8 validation is separate from arbitrary decoded bytes. Runtime
refinement and guest acceptance were completed in the same strings PR, #80.
This does not introduce concurrent whole-call atomicity or synchronization.


## TC134 runtime implementation checkpoint (2026-12-11)

The [runtime ledger](docs/STRINGS_RUNTIME.md) records protected C literal decoding,
initialization and `sizeof`, guest implementation of all 28 functions, version-3
literal manifests and independent linker/admission validation. Literal views are
read-only and process scoped; automatic arrays and owned duplicates retain their
existing lifetimes. Calls transport up to eight scalar lanes/four logical
parameters, preserving aligned pointer pairs. Three narrow byte/state services
revalidate protected spans and perform byte accesses atomically with their checks.
No string CPU opcode, object relocation or bytewise pointer copy was added.

Native diagnostics passed at this delivery checkpoint. Rust, both real string
guest suites and the full release library subsequently passed; TC134 merged
through PR #80. See [final runtime evidence](docs/STRINGS_RUNTIME.md). The
earlier checkpoint itself did not change the previously accepted TC133 result.
