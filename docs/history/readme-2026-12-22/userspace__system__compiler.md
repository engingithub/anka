> **Historical snapshot (2026-12-22).** Former `userspace/system/compiler/README.md`. This preserves the pre-refresh explanation and checkpoint history; status claims and commands may be superseded. Relative Markdown links have been rebased. See the [live README](../../../userspace/system/compiler/README.md) and [acceptance records](../../ACCEPTANCE.md) for current guidance.

# Anka64 guest toolchain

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

**TC144 functional acceptance complete, 2026-12-21:** protected function pointers,
extended fixed arguments and typed variadics pass the exact compiler fixed point,
Stage-3 and ABI-2 guest construction, fresh launches and cleanup. The dedicated
guest witness passed in **584.28s**; the full ordinary suite passed **2,525 tests,
zero failed, 46 ignored in 2,916.32s**. All 47 focused prerequisites, P107 and four
frame-loader checks passed. The [acceptance record](../../CALLS_ACCEPTANCE.md) keeps
these evidence scopes separate. TC144 was subsequently merged to main; TC145 is based on the merged formal packet.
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

**TH141 continuation, 2026-12-17:** [integer limits and package headers](../../DEPENDENCY_HEADERS.md)
reuse both compiler profiles and PP136 unchanged. Native checks compile/link
the expanded header probe; the existing guest acceptance runs it through both
profiles using one compiler lineage. Pinned package generation has cumulative
configurable budgets and explicit unresolved slots. The [laptop continuation](../../DEPENDENCY_HEADERS_LAPTOP_ACCEPTANCE.md)
passes the exact fixed point and both guest profiles in 498.57 seconds.

**TH141 implementation checkpoint, 2026-12-16:** [target headers and line control](../../TARGET_HEADERS_RUNTIME.md)
add real partial headers, protected errno, generated facts and PP136 logical maps.
Current manifest version 141 uses a 96-byte result and separate map/name buffers;
the bundle identity includes all 21 policy words. CC_B compiles the exact updated
preprocessor natively. Both AnkaCC profiles compile/link the native probe. The
laptop build, 37 focused checks, exact fixed point and ABI-2 continuation pass.
Stage-3 passed in the preceding run. [Acceptance](../../TARGET_HEADERS_ACCEPTANCE.md)
records the 478.52-second continuation. Full ordinary regression passed on
2026-12-17: 2,468 passed, zero failed, 42 ignored in 2,714.86 seconds.

**TC140 accepted, 2026-12-16:** [static storage/linkage](../../STATIC_STORAGE_RUNTIME.md)
adds file-scope objects, static locals/functions, extern resolution, tentative
completion and protected initialization. AOM v3/manifest v4, guest linking and
both loaders are updated together. The laptop confirms the exact fixed point
and ABI-2 service acceptance. [Linker memory profiles](../../STATIC_STORAGE_LINKER_MEMORY_FIX.md)
make RAM, placement, virtual space and stack configurable; their focused Rust
checks pass. The producer has 32 MiB RAM and 24 MiB placement. The ordinary suite
reported six failures from stale test assumptions. All six now pass the
[eight focused checks](../../STATIC_STORAGE_REGRESSION_ACCEPTANCE.md).
The dedicated Stage-3 suite also passes in 288.34 seconds.
[Final acceptance](../../STATIC_STORAGE_ACCEPTANCE.md) records both guest paths. The [dependency plan](../../THIRD_PARTY_LIBRARIES.md)
continues to require AnkaCC-built target libraries with pinned provenance.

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

**TC138 acceptance, 2026-12-14:** Stage-3 and ABI-2 now support `for`, `do/while`, `switch`, `break`, `continue`, `?:`, `++/--`, compound assignments and comma expressions. [Implementation and acceptance](../../CONTROL_FLOW_RUNTIME.md) describe lexical lifetimes, selected control/workspace/bootstrap budgets and request profile 4 (1,216 bytes). Both guest suites and the exact fixed point passed; the sole reported library failure passed a focused P107 rerun. [Acceptance by run](../../CONTROL_FLOW_ACCEPTANCE.md) distinguishes the earlier full sweep from that continuation.

**Historical TC137 acceptance, 2026-12-13:** [scope, formats, resources and evidence](../../TYPES_INTEGERS_RUNTIME.md) cover both compiler paths. At that revision, `compiler-run.conf` version 3 selected four source roles and output/table/work budgets, ABI-2 requests used profile 3/1152 bytes, and type evidence used ATY1 version 2. TC138 supersedes the run-policy and request formats above; TC139 supersedes ATY1 with version 3. Native and dedicated guest checks passed; all six reported library regressions passed focused reruns. TC139 implements the listed array/public-record forms; both dedicated guest suites and the final P107 continuation passed. TC137 is merged into `main`, verified at `e7de939ef085e3f3a5a2b82ffddf8baebc55ba7f`.

**PP136 preprocessing, 2026-12-13:** [implementation and acceptance evidence](../../PREPROCESSING_RUNTIME.md) cover conditionals, macros, continuations and authorized headers. The 235 positive/235 hostile Kleis witnesses and original 142 native checks passed; the added fixture check also passes. The reported library regression is closed: 2407 tests passed in the full run, and corrected P107 passed separately. The original baseline stops at missing Anka `config.h`; the later [target audit](../../NANO_TARGET_AUDIT_RESULTS.md) supplies a partial diagnostic config and advances all 16 units to missing `dirent.h`. The two dedicated PP136 guest witnesses have separate acceptance records.

> **TC135 acceptance, 2026-12-12:** the structures baseline is merged. The integration/current-request follow-up passed 157 native checks, 14 watchdog checks, 73 positive and 73 hostile integration witnesses, the full release library (2,400 passed, zero failed, 29 ignored), and all ten explicitly selected guest tests. The developer confirmed this follow-up merged into `main`. [Correction and verification](../../STRUCTURES_INTEGRATION_IMPLEMENTATION.md).

## Historical TC135 protected compiler request (2026-12-12)

TC135 accepted only the 1,088-byte profile-2 request, with explicit workspace and
structures policy. TC138 now requires the profile-4 request described above;
obsolete profiles are rejection cases. Producers, loaders, publication and retry
fixtures use the current request; see the
[correction, resource effects and acceptance command](../../COMPILER_REQUEST_CURRENT.md).
Revised Kleis, native and full laptop Rust/guest acceptance passed. The
current-request follow-up is accepted and merged. The
[nano milestone roadmap](../../NANO_MILESTONE_ROADMAP.md) records the next
compiler, storage, call and runtime stages.

## Current integration status (2026-12-06)

The explicit `anka boot-image` command uses the existing CC2 fixed-point/rebuild path ahead of boot and retains artifact and dependency bytes. Normal `anka boot` requires those selected images and does not invoke the compiler.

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

These are executable Anka64 userspace tools. The host transports and validates
artifacts; it does not replace guest C preprocessing, compilation or linking.

| Source | Current role |
|---|---|
| `ankacc2_stage1.c` | Preserved Phase 10.1 bootstrap checkpoint |
| `ankacc2_stage2.c` | Preserved Phase 10.2 declarations/type/ABI checkpoint |
| `ankacc2_stage3.c` | Accepted self-hosting compiler lineage and AOM producer |
| `ankacc2_abi2.c` | Protected producer with admitted source/workspace/output regions and checked growth replies |
| `ankapp.c` | Explicit-bundle, include-only guest preprocessor |
| `ankald.c` | Guest static linker, including protected frame and typed-module evidence |

## Lineage and ordinary invocation

Phase 10.6 established the concrete `CC2_0 → CC2_1 → CC2_2` fixed-point witness.
The protected ABI-2 producer is built from the accepted lineage; it is not itself
asserted byte-identical to the legacy compiler. `ankapp` and `ankald` retain their
explicit bootstrap/tool bindings. The old Stage 1/2 grammar and resource limits
are historical checkpoints, not the current protected language specification.

```sh
cargo run --release -- rebuild --include shared.h --run main.c helper.c
```

The service freezes source/tool/plan provenance before execution. Checked output
and workspace retries retain source identity and cumulative work, wait for actual
cleanup and admit a fresh producer. Successful compilation yields an exact,
READ-only relocatable artifact/receipt; guest linking and separately authorized
execution follow. A failed attempt cannot overwrite an earlier publication.

The ordinary coordinator supports two independent active jobs. Its acceptance
passed with A exhausted, B still correct, C reusing released backing, and stale A
aliases rejected. The command currently compiles module roots sequentially and
links in argument order. It accepts up to eight roots and 256 bundle members;
canonical bundle size is at most 1 MiB. These and the finite work/quota limits
are stated service policies. Resource growth is checked, not unlimited.

## TC135 structures implementation

[Runtime scope and acceptance](../../STRUCTURES_RUNTIME.md) extend existing
C3.3–C3.5. Both protected compilers now lower local/nested structures, explicit
initializers, typed assignment and bounded member views. Stage-3 uses the existing
wide private type encoding and canonical module evidence. Struct-pointer calls
remain distinct from deferred aggregate-by-value calls. Geometry and compiler
stack policy are selected through `ANKA_STRUCTURES_CONFIG`; native preflight
passes. Both structures guest paths and 23 focused Rust checks passed on the
laptop. Full regressions and integration review remain before merge.

## Supported language and module boundary

The protected toolchain includes functions/prototypes, scalar types, protected
pointers, fixed local arrays, typed byte I/O and supported `malloc/free`. TC135
brings forward/self/mutual struct-pointer declarations and typed member operations
to both protected paths, with local aggregate objects and typed assignment. Protected pointer pairs carry authenticated kind/lifetime state;
integer bit patterns cannot mint them. Frame and heap retirement reject stale
aliases. No host-native C ABI is assumed.

Separate protected modules carry complete/opaque type evidence. Compatible
struct-pointer interfaces can link; conflicting definitions/signatures reject.
Module-local numeric tag indices are not cross-module type identity. By-value
recursive/incomplete layouts remain invalid. This is a C subset, not a claim of
full ISO C, a GCC-compatible object format, aggregate-by-value ABI, arbitrary
mutable globals or a complete libc. Consult current compiler code and DN-71 for
profile-specific limits instead of extrapolating Stage 1/2 limits.

The [compatibility backlog](../../../DESIGN_NOTES.md#toolchain-compatibility-backlog)
tracks six acceptance items. TC-1 comments are accepted and merged. TC122
implements TC-2 short-circuit `&&`/`||`, now laptop accepted after formal/native,
real fixed-point/guest/workspace/service and full-suite checks. Merge to main is confirmed by the developer. TC123 now implements source/module-order-independent `main` and is laptop
accepted and merged by developer confirmation. TC124 implements TC-4 array
subscripting, accepted and merged. TC125 unary minus is accepted and merged; TC127 implements scalar `>`/`>=`; formal/native and laptop Rust acceptance passed; merge to main is confirmed by the developer. Existing `(0-2)` and reversed `<` workarounds are retained in historical probes;
TC125 acceptance is tracked separately. Array-expression support does not add new declaration forms or remove
protected pointer-array allocation restrictions.

## Compatibility direction and accepted TC125 work

The [C compatibility gap matrix](../../C_COMPILER_CONVERGENCE.md) is part
of the compiler enhancement plan. C23 is the published reference; the compiler
remains a subset. Protection is mandatory. Document any required-behavior conflicts
as departures, with explicit protected alternatives informed by Rust library
patterns. Such alternatives do not establish ISO conformance or Rust ownership
checking. Full preprocessing, data-model semantics, object copying, declarations,
standard headers and library coverage remain tracked work.

[TC125](../../../DESIGN_NOTES.md#compiler-unary-minus) implements unary `-` on
existing `int`/`char` values, producing an `int` rvalue. It evaluates the operand
once, binds above multiplication, preserves postfix access and literal-zero
provenance, and rejects pointer/aggregate/void operands. Dereferencing before
negation retains the protected load. TC125 originally used wrapping SUB, including
at signed minimum. [TC137](../../TYPES_INTEGERS.md) supersedes that ordinary
C behavior: signed negation overflow rejects at compile time for evaluated
constants and faults dynamically; unsigned negation still wraps. The raw SUB
instruction and its finite-word Kleis model are unchanged.
`--` is unsupported decrement and rejects; `- -x` is nested negation. ABI-2 `->`
is unchanged. No slot/frame limit, protection rule or installed artifact changes.

Native/formal and laptop p107 checks passed. The repaired C5 test passed in
112.94s, followed by 2,236 full-suite passes, zero failures and 22 ignored tests
(290.08s). TC125 is accepted and merged. The repair uses a fresh accounted test
service after TC124 and does not change production quotas.

[TC126 configurable storage profiles](../../COMPILER_STORAGE_PROFILES.md)
now add `anka rebuild --storage-profile FILE` with immutable, charged ceilings.
Default owner/global allowances remain 256/512 MiB. The supplied larger profile
provides a 512 MiB custodian ceiling under a 1 GiB global ceiling, with retained
and transient sublimits. The physical pool, source, image, stack, frame and
registry-slot bounds remain separate. TC126 formal, production-build, focused Rust
and both real-service gates passed on the laptop. The full release suite passed
2,250 tests, zero failed, 23 ignored (320.07s). Merge to main is confirmed by the developer. Reproduce with
`bash scripts/check-anka110-storage-profiles.sh --rust`, then the full release
library suite with `CARGO_TARGET_DIR="$PWD/target/compiler-storage-build"`.
TC127 implements TC-6 scalar `>`/`>=`; laptop Rust acceptance passed; merge to main is confirmed by the developer. General constant expressions and the
complete integer conversion model are separate tasks.

## Source bundles and preprocessing

`ankapp` implements the PP136 profile: conditional directives, object/function/
variadic macros, argument prescan and rescanning, stringizing, token pasting,
line continuations, and checked controlling expressions. Header resolution uses
exact authorized `(requester, delimiter, spelling)` bindings from the immutable
bundle. There is no ambient `-I` search or host preprocessing fallback.

Include guards may stop recursive inclusion; remaining recursion spends the
selected include-depth/work budgets. Each nonempty source member must finish
with a valid final newline and balanced lexical/conditional state. Missing or
unauthorized headers and malformed files fail before compilation/publication.

`config/preprocessing.conf` selects all preprocessing capacities and work limits;
the default include depth is 128. `config/compiler-run.conf` version 2 separately
selects the CC_A constructor's `bootstrap_source_bytes` ceiling (default 262144,
including its eight-byte envelope). The active seed reads the actual mapped
source controls. Frozen historical construction witnesses retain their old
layout; they are not an active compatibility profile. Downstream Stage-3/ABI-2
compiler request envelopes remain separate bounds.

The [runtime specification](../../PREPROCESSING_RUNTIME.md) records the
current diagnostic codes, all policy fields, exact-source publication rules,
retry accounting and laptop acceptance evidence. Full ISO preprocessing and
dynamic standard predefines remain outside this selected profile.

## AOM, linking and authority

AOM v1's base geometry remains a 112-byte header, 160-byte function symbols,
48-byte relocations and eight-byte code alignment. Protected/typed profiles add
validated frame and type evidence. Unsupported profile mixing and malformed
metadata reject before execution. Current emitters can carry literal data;
mutable data is not silently placed into executable storage.

Guest `ankald` resolves ordered inputs and applies validated relocations. The
host validates exact output and publishes its receipt; it does not substitute a
host linker. Publication is READ-only. Code loading and C startup require
separate execution authority and the charged isolated-run profile.

## Acceptance and current persistence work

Phase 10.8 C2–C5 and the protected network-service rebuild are closed within their
stated profiles. The final evidence is in [DN-71](../../../DESIGN_NOTES.md#phase-108-final-evidence).
CC2 lineage confirmed again in the RR110 restart witness: CC2_0 is 168840 bytes;
CC2_1 and CC2_2 are byte-identical at 191576 bytes, entry 188888. These are lineage
artifacts, not the separately compiled protected producer image.

The accepted GA110 witness compiles a target C program and the uploader once,
exports the current linked receipt's canonical reference envelope, and sends the
actual target store all 11984 bytes through guest typed I/O, the virtual NIC and
real guarded TCP. It verifies the file bytes and recovers the original publication
after reply loss. This is focused acceptance, not a full-regression result or
stored-image execution. The host coordinates requests and supplies trusted test
evidence; no host C compilation/linking replaces guest tool execution.

```bash
bash scripts/check-anka110-guest-artifact.sh --real
```

Use focused checks during development. Ignored real witnesses must be selected
explicitly; do not count filtered or ignored tests as passes. Charged retrieval,
fresh live launch and [RR110 bounded restart](../../../DESIGN_NOTES.md#stored-restart-runtime)
are now accepted. The RR110 witness compiles and persists the pump and target once,
then drops the original compiler/lineage before independently restarting guest and
service. No compiler producer runs or publication receipt is recreated after that
boundary. The retained target exits 42 through the real socket/NIC/file path.

Run `bash scripts/check-anka110-stored-restart.sh --real` from the repository root.
The historical RR110 checkpoint passed 14 focused cases, its real witness (92.13s)
and a full release suite of 1,949 tests, with 0 failures and 20 ignored, in 317.84s.
RR110 and LK110 are accepted and merged. Their guest/file witnesses are historical
foundations for the merged SU116/HB117 public boot implementation. The current
laptop regression gates and actual public boot/restart/revocation acceptance
passed. See [current evidence](../../ACCEPTANCE.md#hb117-live-accepted).
These host-side changes add no guest compiler language features. Existing rebuild
and HTTP scripts remain regression entry points.

## Development sequence — compiler evolution after accepted boot

The trusted hosted boot milestone and CF119 are accepted and merged. TC120 / TC-1
comments are accepted and merged. Accepted compiler construction uses
[BT121 compiler-build tables](../../../DESIGN_NOTES.md#compiler-bootstrap-capacity),
with laptop acceptance passed: 33 focused Rust tests, including the real fixed
point and protected workspace/service witnesses; full suite 2,213 passed, zero
failed, 22 ignored. The developer confirmed BT121 merged to main. The next accepted milestone
is [TC122 short-circuit logic](../../../DESIGN_NOTES.md#compiler-short-circuit),
laptop accepted: 53 Python/native, 53/53 formal, 17 focused Rust and 2,218
full-suite passes (zero failed, 22 ignored). Merge to main is confirmed by the developer. The accepted
[CF119 foundations](../../../DESIGN_NOTES.md#compiler-evolution-plan) cover
checked-layout, protected-copy/persistence and ABI compatibility. Close the
remaining compatibility acceptance gates next, improve source diagnostics and explicit
headers/reusable libraries, and grow a storage-backed guest application.
Bootstrap verification and credential access remain independent of compiling or
admitting that workload. Use measured guest workloads for code-generation changes.
Preserve the real CC2 fixed point and both compiler profiles' protected ABI,
pointer/lifetime, module evidence and resource accounting. Extend the affected
Kleis contracts before semantic changes and run the corresponding hostile and
service witnesses. See [the canonical plan](../../../DESIGN_NOTES.md#boot-then-compiler-plan).
General file CRUD and thread APIs also need separately implemented OS support.

CF119 is formal-only: 107 positive witnesses, 107 explicit hostile disproofs and
11 Python gate checks passed both in delivery and on the developer laptop
(2026-12-06). Formal acceptance is confirmed; runtime refinement remains open.
Run `--only-compiler-foundations` in
`check-anka109-gates.py`; [commands and exact scope](../../../DESIGN_NOTES.md#compiler-evolution-plan).
CF119 itself enabled no compiler/runtime feature. TC120 changes compiler sources,
so use the isolated laptop test build; no pinned binary should be overwritten.
Normal boot uses precompiled images and does not admit a compiler producer.
This compiler source tree supplies no enrollment authority.

TC120 implements block/line comments in both direct lexers (diagnostic 27 for
unterminated blocks or unsupported splices inside comments). `ankapp` masks comments
with spaces, preserves CR/LF and literal bytes, and recognizes directives only
outside comments/literals. Include names stay exact; no escape interpretation or
line-splicing is added. Original source bytes remain immutable. Masking preserves
member offsets; expansion is not a complete original-file source map.

BT121 replaces active CC_B/Stage-3 fixed tables with a mandatory descriptor and
explicit reservation: initially 128 functions, 1,024 deferred calls and 128 frame
records. Diagnostic 28 means exhaustion; 29 means invalid/missing descriptor.
There is no fallback to the former 64-slot layout. Counts are bounded at 4,096
and allocation at 1 MiB; other compiler/work limits still apply. Protected ABI-2
retains its existing checked workspace-growth mechanism. At BT121 acceptance it
had 65 definitions and Stage-3 had 66; accepted real builds crossed the old boundary.
TC122 adds truth/patch helpers and separates protected eager emission from the
recursive parser (68 protected / 68 Stage-3 definitions after repair).
The BT121 laptop run records CC2_0 code/backing 175,848 bytes, byte-identical
CC2_1/CC2_2 code/backing 200,264 bytes (entry 197,368), and protected producer
code 418,608 / backing 617,136 bytes (entry 0).

Compiler bootstrapping is the toolchain build chain, not system boot. The frozen
seed constructs CC_B; it need not compile the complete protected compiler itself.
Installed images can be launched without reconstructing their compilers. Our
current development tools may construct tool binaries when explicitly compiling;
packaging retained compiler binaries is separate future work.

Run `bash scripts/check-anka110-bootstrap-tables.sh --rust` from the checkout
to reproduce acceptance, using isolated `target/compiler-capacity-build`.
[Exact contract, geometry and limits](../../../DESIGN_NOTES.md#compiler-bootstrap-capacity).

## TC122 short-circuit logic — laptop accepted, 2026-12-06

Both compiler paths now recognize adjacent `&&` and `||`, with C precedence,
left-to-right evaluation and integer 0/1 results. A right operand executes only
when needed, but always has to parse, resolve, type-check and fit compiler budgets.
Existing bitwise operators remain eager. Whitespace/comments cannot join separate
operator characters. Scalar and pointer truth are supported; testing a protected
pointer for nonzero inspects both lanes and grants no access authority.

The delivery gate passed 53 Python/native checks and 53 positive / 53 explicit
hostile Kleis results. Laptop acceptance passed 17 focused Rust tests, including
real fixed point, guest execution, workspace retry and concurrent service. The
full release library suite passed 2,218 tests, zero failed, 22 ignored (310.82s).
Run `bash scripts/check-anka110-short-circuit.sh --rust`, then the full release
library suite with `CARGO_TARGET_DIR="$PWD/target/compiler-logical-build"`.
No provider or issuer terminal is needed; no installed boot image is replaced.
[Contract, limits and evidence](../../../DESIGN_NOTES.md#compiler-short-circuit).

The first TC122 laptop run reached the fixed point but exhausted the direct
compiler's 4,096-slot registry while compiling the probe. The repair separates
eager lowering from recursive parsing: `q47` uses 118 locals instead of 419 in
the native Stage-3-produced manifest. Defaults stay unchanged. Trusted runtime
construction can now select registry slots, scopes and accounted bytes; laptop
overrides use `ANKA_COMPILER_REGISTRY_{SLOTS,SCOPES,BYTES}` and the corresponding
`ANKA_SERVICE_REGISTRY_` names. Values are bounded and storage remains charged.
These are live registry limits, distinct from BT121 function/fixup capacities.
The final laptop gate passed with these default registry limits.

### Entry contract for execution probes

Returning 42 from `main` and exiting with status 42 are distinct operations.
The hosted C-application path supplies a validated CALL/return-to-exit launcher.
`run_registered_artifact` is a direct process-entry runner and supplies no caller
for main. TC122's three standalone probes now use `syscall(0, status, 0, 0)` for
both success and diagnostic exits; their called `bump` helper still returns.
The native regression compiles those exact sources in both Stage-3 profiles and
checks all main exits. It does not replace real laptop execution.

The second laptop run passed 14 focused Rust checks, rebuilt the fixed point,
and compiled the direct ABI-2 logical probe twice under the default 4,096-slot
registry. Execution stopped at the RET following the value 42. The corrected
fixture subsequently passed laptop acceptance; the compiler and registry policy
were unchanged by this fix. The full gate now has 53 Python/native checks and the
unchanged 53/53 Kleis pair.


## TC123 main entry — laptop accepted, 2026-12-06

Both compilers already emit function definitions and symbols in source order.
The common guest linker now accepts a correctly typed protected application
`main` at a nonzero offset, including in a later module. It rejects missing,
duplicate, import-only and invalid-signature entry symbols. The host verifies
the guest-selected export and exact relocated code/manifest, without choosing an
alternative address or rewriting the image. Ordered dependency receipts remain
order-sensitive even when either module order produces the same result.

The application registry retains the selected entry with object/generation and
image geometry. Callable execution checks a real protected frame entry and uses
CALL main followed by SYS_EXIT. Direct process APIs keep explicit-exit semantics
and do not acquire return authority. Neither entry mode grants execution merely
because linking succeeded. Existing stored envelopes already bind an entry field;
retrieval and restart now permit bounded nonzero entries. No installed image or
identity is changed by this compiler update.

The compiler producer's separate two-pointer ABI still starts at zero. This is a
tool-loader contract, not a requirement that application `main` come first. This
change adds no argc/argv ABI, C runtime initialization or constructor support.

Run `bash scripts/check-anka110-main-entry.sh --rust`, then the full release
library suite with `CARGO_TARGET_DIR="$PWD/target/compiler-entry-build"`.
The laptop log confirms 62 Python/native tests and 51 positive / 51 explicitly
disproved hostile Kleis witnesses, all focused Rust gates and the full release
suite: 2,226 passed, zero failed, 22 ignored (311.79s). Both compiler paths,
fixed point, service, storage and restart passed. CC2_0 remains 182,264 bytes;
CC2_1 and CC2_2 remain byte-identical at 207,632 bytes (entry 204,736).
The protected ABI-2 producer remains 431,808 code / 636,576 backing bytes
(entry zero). These are build/test results; installed hosted images are unchanged.

## TC124 array subscripting — accepted and merged

Both compiler sources accept `a[i]` and `i[a]` when exactly one operand is a
pointer and the other is an `int`/`char` index, with a complete element type.
The written left operand is evaluated before the index, once each; this is the
compiler's chosen order, not a general C sequencing guarantee. Postfix precedence
supports `*p[i]`, `(*p)[i]`, calls returning pointers and parenthesized bases.
Protected profiles also support `(p+1)[i]` through existing pointer arithmetic.
Reads, assignments and `&a[i]` retain distinct value/address behavior. Pointer
cells use PLOAD/PSTORE; scalar cells retain byte/word widths. Negative indexes
use existing signed pointer displacement. TC125 adds accepted `-1` syntax; its laptop
Rust acceptance and merge are complete. The accepted TC124 fixtures retain their original `0-1`.
ABI-2's existing struct-field paths compose with subscripts.

Malformed or ill-typed subscripts, unsupported declarations and exhausted output
fail before reporting an image. A skipped logical operand still gets parsed and
typechecked. One-past address formation does not imply permission to read/write.
Those forms were outside TC124: later TC135 adds aggregate/pointer-array
storage and TC139 adds multidimensional and pointer-to-array declarations.
VLAs remain unsupported.
The raw development profile retains its existing unprotected memory semantics;
protected bounds/lifetime claims apply to protected execution only.

The delivery gate passed **76 Python/native checks** and **40 positive / 40
explicit hostile Kleis results**. The native ABI-2 adapter executes the actual C
parser/emitter; it is not evidence of VM/Fabric execution. The laptop gate extends
the existing p107 and concurrent-service witnesses with matching source fixtures,
real bounds/lifetime faults and repeated execution. Both real paths now pass,
along with trace repair, entry/storage/restart checks and the full release suite:
2,236 passed, zero failed, 22 ignored (320.51s). No Rust build/test was run
in delivery. Existing compiler sizes above belong to earlier accepted revisions.

```bash
bash scripts/check-anka110-subscript.sh --rust
CARGO_TARGET_DIR="$PWD/target/compiler-subscript-build" \
  cargo test --release --lib -- --test-threads=1
```

The recursive parser's **128-local test budget** remains a regression check,
not a C or OS-wide limit. The native-emitted `q47` manifest currently uses 128
locals. A [separate resource-profile task](../../../DESIGN_NOTES.md#compiler-resource-profiles)
will cover configurable stack, frame, live-local and registry quotas together.

### TC124 byte-probe repair after the first laptop run

The new Stage-3 TC124 execution/fault fixtures and real fixed point passed. The
p107 test then failed an older prohibition of `LD r4,[r4]` anywhere in the byte
probe. Loading a raw pointer local legitimately uses that instruction. The repair
keeps byte-opcode checks and executes an unaligned char target between adjacent
sentinel bytes, with exact exit 365. Native checks also reject deliberate widened
load/store mutations. Both compiler sources are unchanged by this repair.

Repair delivery: 77 Python/native checks and 40 positive / 40 hostile Kleis
results passed. That first failed laptop run did not reach the actual ABI-2 service
gate or full suite. The second run passed the repaired p107 test completely, then
stopped during ABI-2 service compilation with `ExecutionFailure`. Overall TC124
acceptance was still pending at that second-run checkpoint. The fourth/fifth
runs below passed; TC124 is now accepted and merged.

### TC124 second laptop run — ABI-2 diagnostic checkpoint

The C5 concurrent-service and TC123 module-order portions passed before a TC124
compilation failed. The old log does not identify which fixture or execution
boundary failed. Case labels and test-only pre-retirement diagnostics now report
PC/instruction, active and pending frames, stack state, trace capacity/faults and
the last pre-slice workspace cursor/error/token snapshot. The workspace is read
through its loader-issued token, before a fault can close its heap. These are
observations, not a retry or resource-policy change. Existing TC124 Kleis contracts
still apply; compiler sources and all quotas are unchanged.

Run only the failed integration test to collect the missing evidence:

```bash
CARGO_TARGET_DIR="$PWD/target/compiler-subscript-build" \
  cargo test --release --lib c5_service_real_concurrent_rebuild \
  -- --ignored --nocapture --test-threads=1
```

The third laptop run compiled these diagnostics and located the failure before
case 0 entered: 6,688 completed trace records had grown capacity to 8,192, above
the 4,096 bound. The following repair addresses that accumulation. The fourth
laptop run passed the repaired real ABI-2 service at the default capacity.

<a id="compiler-trace-configuration"></a>
### Compiler trace configuration and provenance-read repair

Repeated source/tool provenance checks now retire only their own synchronous
READ record. Earlier FETCH/fault evidence, live work and monotonic transaction
IDs are preserved. Raising capacity is not required to fix this accumulation.

| Setting | Policy |
|---|---|
| Transaction records | Default 4,096; validated range 4,096..262,144 |
| Fault records | Fixed at 128 in this profile |
| Production selection | `CompilerTraceConfig::new(records)` passed to `RebuildService::new_with_resources` or `configure_compiler_admission_with_trace` |
| Laptop test selection | `ANKA_SERVICE_TRACE_RECORDS`; strict unsigned decimal, no silent fallback |
| Storage | Charged before exact allocation; retained until the arena is destroyed |
| Changes | A fresh arena is required; no in-place growth or automatic quota increase |

The fourth laptop run passed this command at the unchanged default:

```bash
ANKA_SERVICE_TRACE_RECORDS=4096 bash scripts/check-anka110-compiler-trace.sh --rust
```

The successful run passed 23 gate-runner checks, 35 positive / 35 hostile Kleis
witnesses, ten trace Rust tests, eight admission tests, 11 publication tests and
the real C5 integration test (83.31s). All 11 ABI-2 execution cases ran twice;
all nine invalid-source cases were rejected. Expected bounds/null/stale faults
are passing negative cases, not failures.

The fifth laptop run also passed the remaining integration checks and full
suite (2,236/0/22; 320.51s). The [finishing commands](../../ACCEPTANCE.md#compiler-subscript-remaining)
are retained for reproducibility. The trace script alone does not run them. The complete
`scripts/check-anka110-subscript.sh --rust` gate remains available for a fresh
end-to-end focused run; all scripts share `target/compiler-subscript-build`.

An optional separate profile check uses:

```bash
ANKA_SERVICE_TRACE_RECORDS=8192 bash scripts/check-anka110-compiler-trace.sh --rust
```

A larger setting must fit the existing owner/global storage quota. It grants no
extra compiler work, heap identities or boot authority. Stack, frame and live-local
configuration remain separate planned work. The C sources are unchanged by this
repair. Delivery passed 79 Python/native checks and the 40/40 subscript plus 35/35
trace Kleis pairs. Laptop Rust trace-repair and ABI-2 service acceptance now pass
at 4,096, and the fifth run completes overall TC124 laptop acceptance with all
remaining focused checks and the full release suite. Merge to main is confirmed by the developer. The optional 8,192 end-to-end service run is not claimed by these logs.
See [acceptance evidence](../../ACCEPTANCE.md#compiler-subscript).

## TC127 / TC-6 greater-than comparisons

TC127 / TC-6 implements scalar `>` and `>=` in Stage-3 and ABI-2. The current
signed 64-bit `int` model and zero-extended `char` promotion produce an `int`
rvalue of 0 or 1. Both operands are evaluated once in written left-to-right order;
this is an Anka choice, not a general ISO C sequencing guarantee. Relational
precedence and left associativity match `<`/`<=`; `>>` and ABI-2 `->` retain their
existing tokenization. Pointer ordering, pointer/integer comparisons, void and
aggregate operands remain rejected, including in a skipped short-circuit branch.
No protected pointer metadata is converted or compared as an address.

The lexer selects tokens 46 (`>`) and 47 (`>=`), preserving token 32 (`>>`).
Lowering compares the original left operand with the right operand and skips the
true result on signed `<=` for `>`, or signed `<` for `>=`. It does not subtract
operands, which would mishandle signed extremes. Comparison results are not
lvalues or literal null-pointer constants.

Removing a duplicated error-state read in ABI-2's recursive parser keeps its
measured `q47` manifest at 128 locals. At that TC125 checkpoint there were 70 ABI-2 functions; this
feature adds no capacity or storage-profile increase. These are diagnostic
measurements, not substitutes for the real fixed-point witness.

Run `bash scripts/check-anka110-comparisons.sh` for native and Kleis checks;
append `--rust` on the laptop for the build, real fixed point, protected guest,
fresh default-profile TC127 service and existing C5/TC126 service regressions.
Then run the full release library suite using `target/compiler-comparison-build`.
Formal/native and laptop Rust checks passed: p107, TC127/C5/TC126 real services and
the full release suite (2,250 passed, zero failed, 24 ignored). Merge to main is confirmed by the developer.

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

## TC133 checked CPU division/remainder

Both compiler paths now implement binary `/` and `%` with signed 64-bit int and
char promotion. Tokens 51/52 share multiplicative precedence and emit one CPU
`DIV`/`REM` instruction plus the existing padding NOP. Zero and MIN/-1 fault in
the CPU; there is no software division loop or arithmetic syscall. The CPU also
rejects tagged source lanes and preserves destination/flags/PC on faults.
Compound `/=` and `%=` remain unsupported.

The language formal gate is laptop accepted. Local native and CPU-formal checks
pass, including compiler self-source diagnostics. The ABI-2 producer remains at
73 functions; its recursive parser uses 127 locals within the existing 128-local
bound. [Focused real guest/Rust acceptance passed](../../DIVISION_REMAINDER_RUNTIME.md#final-focused-laptop-acceptance):
ISA/CPU, shared Stage-3, TC133 ABI-2, both GF130 dispatcher tests, complete C5
regressions and TC126 retained-suite execution. The developer subsequently
reported the full release suite (2,339 passed, zero failed, 25 ignored; 513.04s)
and confirmed merge to main. The `check-anka110-division-remainder-runtime.sh --rust`
wrapper remains the command for repeating focused acceptance.

## TC134 strings: one integrated PR

[TC134 scope](../../STRINGS.md) retains Phase 7's text profile and adds
C literals, local character-array initialization, `sizeof` and all 28 named
byte-string/memory functions in protected Stage-3 and ABI-2. The complete formal
gate (536 positive / 536 hostile, 48 runner and six inventory tests) is laptop
confirmed. The second laptop run passed all 132 native/Python checks, the release
build and eleven TC134 Rust tests, including the three actual CC_B regressions.

Active CC_B now accepts all six scalar comparisons (`<`, `<=`, `>`, `>=`, `==`,
`!=`), with signed 0/1 results and C precedence relative to shifts and bitwise
AND/OR. The missing `>` previously rejected Stage-3's new array initializer.
The frozen construction seed is unchanged. CC_B now builds Stage-3 successfully.

The next self-compilation edge exceeded its former 256-KiB output arena, and
unguarded parser cleanup tried to patch the adjacent source. Output patches now
require fully emitted slots and stop after an error in both compiler paths.
Compiler construction selects 512 KiB of output; ABI-2 producer construction
selects 128 KiB of source admission. At the TC134 checkpoint application limits were 64 KiB source /
256 KiB output; the producer's transient 1.5-MiB arena and 1-MiB published limit
remain unchanged. All 150 repaired native/Python checks pass. The new Rust
regressions passed in the third laptop run (13 TC134 Rust tests). Both fixed points
now complete with identical CC2_1/CC2_2 images of 296,632 bytes. That run then
exposed a v3 literal-pool capture rejection and the old 10,000-round execution
policy. Capture now accepts the bounded literal tail; dispatch budgets are
operator-configurable with `ANKA_APPLICATION_RUN_CONFIG` and
`config/application-run.conf`. Defaults allow 40,000 turns at the same two-billion
aggregate ceiling. New small Rust checks and the repaired guest suites await
laptop acceptance at that checkpoint. The fifth laptop run now passes all 18
small checks and the complete ABI-2 strings suite. Stage-3 reached its final
`return 0` but its test selected direct process entry; it now uses the existing
C CALL/return-to-exit launcher. Its subsequent execution slowdown came from
retaining all transactions in the generic development runner. Selecting the
same bounded application realm as ABI-2 resolved it: the latest laptop run
passed 23 small Rust checks, 14 watchdog tests and all 18 Stage-3 cases twice.
The full probe returned 0 in 2.339s and 2.289s; the whole Stage-3 test took 118.55s.
The sixth full-wrapper run repeats both complete string guest suites successfully,
then passes 297 bootstrap tests and fails P107 at the direct producer's registry:
the nested TC122 source needs 4,328 identities, exceeding its selected 4,096-slot
application profile. The direct producer and publication fixtures now select a
single-compiler profile (20,480 slots by default), honoring the existing
`ANKA_COMPILER_REGISTRY_SLOTS`, `_SCOPES` and `_BYTES` overrides and charging the
retained metadata. Ordinary application limits and the two-job service profile
are unchanged. The seventh laptop run accepts this repair and all P107, C5,
TC133 and TC126 continuation checks. The formerly failing nested compile takes
0.26s. The eighth run also passes the full release library suite: 2,364 passed,
zero failed, 27 ignored, 586.26s. TC134 is accepted and merged into `main` in
[PR #80](https://github.com/engingithub/anka/pull/80), confirmed on 2026-12-12.

[Runtime layout, ABI, limits and commands](../../STRINGS_RUNTIME.md)
describe version-3 literal manifests, eight argument lanes, typed byte services,
process-lifetime literal views and the bounded bootstrap workspace. Link the
explicit `userspace/lib/string.c` module; include `string.h` and `strings.h`.
Use `bash scripts/check-anka110-strings-runtime.sh --rust` to repeat focused
acceptance and the ordinary release-library command to repeat the full suite.
Keep formalization and implementation in
this one PR. Broad userspace cleanup follows the documented capability checkpoint.
