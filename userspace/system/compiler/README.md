# Anka64 guest toolchain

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
See [accepted evidence](../../../docs/ACCEPTANCE.md#hb117-live-accepted) and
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

## Supported language and module boundary

The current protected subset includes functions/prototypes, scalar types,
protected pointers, fixed local arrays, supported structs and member operations,
forward/self/mutual struct-pointer declarations, typed byte I/O and supported
`malloc/free`. Protected pointer pairs carry authenticated kind/lifetime state;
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
accepted; merge is not yet recorded. Three items remain unimplemented: array subscripting expressions,
unary minus, and `>`/`>=`. Fixed array
declarations do not imply subscripting support. Current probes use pointer
arithmetic, `(0-2)` and reversed `<` comparisons; these workarounds are not
implementation of the missing language features.

## Source bundles and preprocessing

`ankapp` supports exact quoted inclusion from an explicit immutable bundle.
There is no ambient `-I` search, host fallback, macro expansion, conditional
preprocessing, token pasting or stringizing. Active include cycles and depth
beyond 32 reject. The CLI names members by basename; the source-bundle API can
supply other exact logical names. Missing includes fail before compilation.

Preprocessor codes retain these meanings:

| Code | Meaning |
|---|---|
| 1 | Invalid manifest/root |
| 2 | Missing include target |
| 3 | Duplicate/ambiguous target |
| 4 | Active include cycle |
| 5 | Include-depth bound |
| 6 | Unsupported directive/profile |
| 7 | Output capacity exhausted; retry only after validated normal completion |
| 8 | Malformed include directive |
| 9 | Lexical failure: unterminated comment/literal, NUL or unsupported line splice |

Source growth beyond 64 KiB and real preprocessor capacity retry are accepted.
The original fixed `SOURCE_SIZE - 8` transport remains a legacy entry point; it
is not the ordinary protected service's universal source limit.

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
passed. See [current evidence](../../../docs/ACCEPTANCE.md#hb117-live-accepted).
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
