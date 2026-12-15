# TC137 implementation and local acceptance

2026-12-13. The compiler/transport implementation has passed its dedicated
guest acceptance on the developer's laptop. All six reported failures from the
completed library sweep now pass focused reruns. TC137 is merged into `main`, verified at `e7de939ef085e3f3a5a2b82ffddf8baebc55ba7f`.
**No Cargo build or Rust/guest test was run in the delivery environment.**
The native checks are diagnostic execution of the actual C compiler sources,
plus scalar instruction interpretation and actual C linker execution. They do
not substitute for the protected Anka CPU, fabric, fixed point or service tests.

Recorded laptop acceptance: **guest preprocessing, complete Stage-3 acceptance
and real ABI-2 service acceptance all passed**, including 65,560-byte and
1,048,600-byte source payloads. The typed-linker correction passed five focused
tests (one ignored), and the full library sweep recorded **2,409 passed,
six failed, 34 ignored** in 1421.79 seconds. Five failures passed the first focused
continuation. The final P107 rerun passed in **329.04 seconds**, watchdog exit 0,
after correcting its remaining source expectations. These runs close the reported
regressions; they are not a new single-run full-suite result.

## Final P107 acceptance

`test-output-anka110-tc137-p107-fixtures-fix.txt.zip` records:

| Check | Result | Duration |
|---|---|---:|
| Native types and actual P107 fixtures | 14 passed | 1.115 s |
| Host watchdog self-checks | 14 passed | 3.833 s |
| Exact P107 guest test | 1 passed, 0 failed, 2448 filtered out | 329.04 s |
| Host watchdog | Exit 0 | 345.554 s including build/startup |

P107 rebuilt the real compiler lineage: CC2_0 code/backing was 380,720 bytes;
CC2_1 and CC2_2 each had 469,248 code/backing bytes and entry 377,576. The complete
test passed, including retained language suites, protected pointer faults, the
corrected signed-minimum and block-local fixtures, typed I/O and publication
identity checks. The latest source archive matches all eight files in the P107
correction exactly. [Transcript hashes and exact excerpts](TYPES_INTEGERS_ACCEPTANCE.log).

The 34 ignored tests from the full sweep are not all claimed as executed. The
three explicitly selected TC137 guest tests passed in the earlier dedicated run.
No implementation change accompanies this acceptance update, and no new Kleis
contract is required. Earlier pending statements below are delivery checkpoints;
this section supersedes their acceptance status.

## Implemented behavior

Both Stage-3 and ABI-2 now implement the integer profile in
[TYPES_INTEGERS.md](TYPES_INTEGERS.md): distinct signed/unsigned character,
16-bit short, 64-bit int/long/long long ranks, and canonical one-byte `_Bool`.
Conversions occur at stores, calls and returns. Narrow objects retain their
actual storage size. Inline tagged structures/enums, local anonymous structures,
lexical typedef/object/enumerator scopes, multiple local declarators, qualifiers,
checked enum/array-bound expressions and fixed-array parameter adjustment extend
the existing TC135 implementation.

The lexer consumes complete decimal/octal/hex/binary integer tokens, separators
and U/L/LL suffixes. `0644` evaluates to 420; `09` is rejected. Promotions, mixed
signedness, unsigned comparisons/wraparound, bitwise complement, logical not,
checked signed arithmetic and checked shifts share the selected type model.
Invalid evaluated constants produce diagnostic 33; dynamic failures are precise
CPU faults. Unevaluated `sizeof` and short-circuited operands do not perform the
invalid operation. Invalid tokens remain invalid even in an unevaluated operand.

Const removal and unsafe nested pointer qualification are rejected. Volatile
accesses are emitted as evaluated loads/stores; volatility grants no authority
or synchronization. Pointer truth uses the existing protected null/truth path.
The four-fixed-argument convention remains; this does not add callbacks/varargs.

ATY1 version 2 carries distinct integer types and two qualifier bits at every
pointer level. References are 96 bytes, fields 176 bytes and functions 560 bytes.
Even scalar-only public signatures carry canonical evidence. Old version-1
metadata is refused. Eight argument lanes accommodate the already-supported
four protected pairs; the separate four-argument bound remains enforced.

**Declaration coverage is not yet universal.** General multidimensional and
parenthesized array declarators, typedefs of array types, and publishing anonymous
structure types across modules remain open. Local anonymous structures work;
exported structure interfaces still require named tags. Global/static/extern
object storage and static-function linkage remain G06; function declarators and
callbacks remain G07. These open forms are not counted as implemented merely
because the Kleis type model can represent them. Explicit casts do not add a
protected-pointer-to-integer route.

## CPU operations and Apple/Arm review

Apple documents its arm64 platform in
[Writing ARM64 code for Apple platforms](https://developer.apple.com/documentation/xcode/writing-arm64-code-for-apple-platforms).
Arm's [A64 base instruction reference](https://support.arm.com/documentation/ddi0602/2024-12/Base-Instructions)
provides ordinary arithmetic, flag-setting arithmetic, unsigned division,
variable shifts and halfword memory access. This informed the choice to use CPU
operations instead of compiler-emitted iterative arithmetic. Anka's checked
fault behavior is its own TC137 requirement, not a claim about Apple instructions.

| Anka opcode | Operation |
|---:|---|
| 14, 15 | `udiv`, `urem`: unsigned division/remainder, zero divisor faults |
| 24, 25, 26 | `addv`, `subv`, `mulv`: checked signed arithmetic |
| 27, 28 | `shlv`, `lslv`: signed/unsigned left shifts with checked counts |
| 29, 30 | `asrv`, `lsrv`: signed/unsigned right shifts with checked counts |
| 23, 31 | `ldh`, `sth`: raw halfword memory access for construction code |

Checked arithmetic rejects tagged operands and commits its destination only
when successful; failure preserves destination, flags, PC and memory. Signed
left shifts also reject negative operands or unrepresentable results. Existing
unsigned wrapping instructions remain available. Protected programs use typed
`pread`/`pwrite`; raw halfword accesses are denied by both manifest validation
and CPU context enforcement. The ISA effect classification was updated.
TC137 proves the language arithmetic contracts. The second laptop run passed
the four focused integer CPU tests and all 91 core tests. The latest laptop run
also passed fixed-point rebuilding and the dedicated guest service acceptance.

Construction profiles 1 and 3 preserve the bootstrap compiler's explicit word
arithmetic. Profile 3 emits a protected compiler producer; it does not authorize
raw memory instructions. Ordinary application profile 2 uses TC137 arithmetic.
Forward helper declarations are accepted by extended CC_B, and ABI-2 `main`
remains its first definition and frame entry.

## Resource selection through the complete path

TC137 introduced version 3; TC138 now requires the complete version-4 file
documented in [CONTROL_FLOW_RUNTIME.md](CONTROL_FLOW_RUNTIME.md).
`ANKA_COMPILER_RUN_CONFIG` selects that policy; the checked-in
`config/compiler-run.conf` supplies the default. Missing/duplicate/unknown keys,
invalid numbers and obsolete versions reject. No partial-file fallback applies.

| Key | Default | Unit / role |
|---|---:|---|
| `bootstrap_source_bytes` | 262144 | CC_A/CC_B and Stage-3 construction, including 8-byte envelope |
| `producer_source_bytes` | 262144 | ABI-2 producer construction, including envelope |
| `application_source_bytes` | 1048576 | Development/strict adapter source, including envelope |
| `service_source_bytes` | 4194304 | ABI-2 service source, including envelope |
| `bootstrap_output_bytes` | 1048576 | Construction output arena |
| `producer_output_bytes` | 4194304 | Producer arena and module/image admission |
| `application_output_bytes` | 1048576 | Application arena/module bound and service retry ceiling |
| `bootstrap_functions` | 256 | Bootstrap function records |
| `bootstrap_fixups` | 4096 | Bootstrap relocation records |
| `quantum` | 100000 | Instructions per dispatch slice |
| `compile_dispatches` | 4000000000 | Total compiler instruction allowance; selected in the TC138 execution-budget correction |
| `link_dispatches` | 4000000000 | Total linker instruction allowance |

Every role's payload ceiling must fit the selected PP136 `output_bytes`; an
incoherent selection is rejected, not silently clamped. Source allocation uses
checked actual payload-plus-envelope and page rounding, not the full selected
ceiling. PP136 work/output limits, owner/global quotas, placement pools, stack,
frame, identifier and representation bounds remain separate constraints.
`config/structures.conf` supplies the existing stack, frame and lifetime limits.
Increasing source admission does not promise that every program will fit these
other resources.

TC137's ABI-2 request was profile **3**, **1152 bytes**; TC138 requires profile
**4**, **1216 bytes**, as documented in the link above. In TC137, words 128–132 hold
the TC135 compiler policy; 133–135 are zero. Words 136–141 hold
`[137,1,bootstrap,producer,application,service]`; 142–143 are zero. The immutable
loader checks all fields against its selected policy before publication. Old
1088-byte/profile-2 requests are invalid. Input custody, loaded attempts, frozen
publication and receipt rechecks retain policy identity. The complete profile
also binds output/table/work selections; changing them cannot reuse a receipt.
The linker receives explicit module/image capacities in its trusted control
object. Tool ingress and producer admission use the same selected capacities.

Native preflight measured the complete ABI-2 producer at **1,181,520 AOM bytes**,
**1,079,848 linked image bytes**, and **141 frames**. Its old one-MiB downstream
module/image ceilings would reject it. The selected producer capacity therefore
propagates through compilation, validation, linking, tool custody and admission.
The native link consumed 3,567,980 instrumented memory accesses. These are native
measurements, not guest instruction counts or measured Rust heap usage.

## First laptop build correction

The 2026-12-13 laptop run passed all 102 native regressions and 14 watchdog
checks, then stopped during Rust test compilation (exit 101). No Rust test ran.
Two test-only errors were corrected: the reserved-bit encoding test now obtains
its instruction through the public assembler, and the output-size assertion
converts the positive byte-capacity constant to `usize`. The private encoder
remains private; production compiler, CPU and policy behavior are unchanged.
Rust/guest acceptance was pending at this checkpoint and subsequently passed as
recorded above.

## Second laptop run: request-loader fixture correction

The second 2026-12-13 laptop run compiled successfully. It passed all 102 native
regressions, 14 watchdog checks, seven selected TC137 tests (two guest tests
ignored), 91 core tests, six compiler-run configuration tests, 15 interface
tests and three immutable compiler-loader tests. These groups overlap; their
counts are not a total of distinct tests.

The request-loader group then passed 11 tests and failed two:

- `c23_exact_five_region_directory_and_authentic_self_reference` expected request
  profile 2, although the loader correctly emitted profile 3. Its expected header
  now uses 3; the separate resource ABI version remains 2.
- `c23_empty_and_limit_source_preserve_exact_bytes_and_bound` increased the owner
  quota but inherited a 2-MiB physical pool and 2-MiB virtual window. Its selected
  source payload ceiling is 4,194,296 bytes. Physical placement refused that
  request before reaching the equally undersized virtual window. This was a
  fixture capacity mismatch, not cumulative source consumption.

The success fixture now derives all backing from the five simultaneously live,
individually page-rounded regions. With the checked-in policy this is 4,194,304
source bytes + 61,440 workspace bytes + three 4,096-byte output/request/reply
regions = **4,268,032 heap bytes**. Owner quota, physical pool, virtual window
and containing Fabric memory are sized together. The global allowance includes
the workload's backing and pointer-shadow storage, plus the existing fixed-table
allowance. Other fixtures retain their deliberately small capacities.

The boundary test covers empty, one byte below, at, and one byte above the
selected source ceiling; verifies exact bytes, zero word padding and page
charges; and requires an oversized request to fail before owner admission or
charge changes. Adjacent input custody uses charged host storage, so it does not
need a larger placement pool. Its tests and the existing retry/exhaustion tests
run before the expensive guest gates in the continuation below.

The Rust correction has been source-reviewed, but has **not** been built or run
here. The continuation's command order and stop-on-failure behavior were checked
with command stubs. Publication, Stage-3, ABI-2 service and full-suite acceptance
were still pending at that checkpoint; the failed run did not reach those stages.

## Publication continuation and archive freshness

The first loader-correction archive accidentally stored its four entries with
1980 timestamps. The next uploaded source contained the fixes, but Cargo reused
the earlier binary: the log still showed the old assertion and failure line,
with no recompilation. Refreshing the changed Rust files with `touch` made the
continuation reach publication. Future correction archives use current file
timestamps; the application command also refreshes changed Rust sources before
resuming, without deleting the build cache.

The subsequent publication group passed **20 tests and failed two**. Both failures
were stale fixtures left by the TC137 migration:

- The shared `capture::tests::typed_aom` helper emitted ATY1 version 1, 80-byte
  type references and 480-byte function records. It now uses the canonical
  version/size constants, includes both qualifier words, and emits the current
  560-byte function records. Its capture, publication and consumer tests all use
  the same corrected helper. Version-1 acceptance has not been added.
- The oversized-publication test assumed the default module limit was still
  256 KiB. It now checks admission against the selected application capacity,
  and separately requires refusal at one byte below the module's size and
  success at its exact size. The other default-capacity assertions in pointer
  validation and compiler-producer linking already derive their fixtures from
  the selected policy.

Native wire diagnostics reconstructed the helper's 1,272-byte trailer and found
it byte-identical to actual C compiler output for the same declarations. The
actual C linker accepted that version-2 trailer and rejected version 1,
truncation and invalid qualifiers. This validates the intended wire bytes, not
execution of the Rust helper. No Rust build/test was run here. The next laptop
continuation passed the corrected capture/publication/consumer checks, as
recorded below.

## TC137 integer tokens across preprocessing

The next laptop log reports **14 capture tests, 22 publication tests and one
shared typed consumer test passed**. The Stage-3 rebuild reached
`CC2_2 linked (code=469248 backing=469248 entry=377576)`. The first application
probe then stopped with PP136 status 9 at physical byte 875, after 178.27 seconds
for the test. That offset is the apostrophe in `1'024` in `types_probe.c`.
Neither the application probe nor the Stage-3 acceptance test had passed.

TC137's C lexers already accepted C23 digit separators and binary literals.
PP136 still split the separator from the preprocessing number and treated it
as a character-literal opener. The earlier native compiler probe entered after
preprocessing and missed this boundary. `ankapp.c` now preserves separators
inside preprocessing numbers through expansion, stringizing, pasting and
serialization. Its controlling-expression decoder accepts binary integers and
validates separators between digits of the selected base. Invalid integer
spellings, suffixes and overflow still reject; ordinary malformed character
literals remain errors. No host source rewriting is used.

The same path audit found nine small TC137 guest fixtures and both large-source
fixtures without terminal newlines. Those source literals now include their
required newline. PP136's EOF rule is unchanged. A native preflight reads the
actual Rust literals, checks their exact preprocessed bytes, and confirms that
removing a newline still fails. The exact complete probe now also passes through
preprocessing before either native compiler diagnostic runs.

The older comment check imposed a fixed 128-function ceiling on the compiler
sources, although TC137's selected bootstrap budget defaults to 256. It now reads
`bootstrap_functions` from `ANKA_COMPILER_RUN_CONFIG` or the checked-in default.
An explicit 128-function selection still refuses the 135-function Stage-3 source;
duplicate settings reject. This changes a stale test assumption, not the selected
production capacity.

All **140 native checks passed** after this correction, including 21 preprocessing,
15 comment, 13 TC137 and five complete bootstrap-source checks. The remaining
groups cover tables, output bounds, division, short circuit, subscripts,
structures, strings and entry/linking. All 30 existing PP136 fixture oracles are
unchanged. [Correction native log](TYPES_INTEGERS_PREPROCESSING_NATIVE.log).
These results do not substitute for guest execution.

The new ignored `tc137_preprocessing_integer_tokens_guest` test builds the real
preprocessor with extended CC_B and checks the exact TC137 cases plus conditional
integer acceptance/refusal before rebuilding the full fixed point. Its literal
output oracles were checked with the native preprocessor. **No Rust build or
test was run here.**

## Large-source launcher correction and service budget audit

The fifth laptop transcript records the preprocessing preflight passing in
**5.82 seconds**. Stage-3 completed the fixed-point rebuild and all ten `CASES`
assertions, including the complete type probe, pointer truth, expected arithmetic
faults and narrow pointed storage. The following **65,560-byte** source passed
preprocessing, compilation and linking. Its execution then faulted at `pc=0x38`,
and the whole Stage-3 test failed after 197.29 seconds. These case assertions are
not ten separately passed Rust tests; the enclosing test still failed.

The large-source fixture called `RebuiltApplication::run`, which selects direct
process entry. Its ordinary C `main` ends with `RET`, requiring authority minted
by a preceding `CALL`. The CPU correctly rejected that return. The fixture now
uses `run_accounted_c_application` with the already-selected run configuration,
exactly as the preceding ten cases do. The service's ordinary `run` already
reaches that callable runner through publication execution. CPU return authority,
direct-entry semantics and compiler output are unchanged.

The existing fast `tc134_strings_stage3_main_return_uses_callable_entry` test is
now run before the guest preprocessing/fixed-point gates. It requires direct
entry to fault and callable entry to return 42 on repeated fresh executions.
Native checks now compare the complete modules produced from each actual padded
guest fixture against its unpadded source. Both Stage-3 and ABI-2 modules are
byte-identical; both link, and Stage-3 retains `RET`. **13 TC137 and 21
preprocessing native checks passed.** Rust acceptance remains a laptop task.

The adjacent service-source audit found another resource consideration before
that expensive gate. The **1,048,600-byte** fixture is preprocessed from an
initial 64-KiB output reservation. The real C engine, run natively with the same
capacity progression and cumulative semantic allowance, produces:

| Attempt | Output capacity | Status | Semantic work used |
|---:|---:|---|---:|
| 1 | 65,536 | Output full | 2,162,808 |
| 2 | 131,072 | Output full | 2,228,344 |
| 3 | 262,144 | Output full | 2,359,416 |
| 4 | 524,288 | Output full | 2,621,560 |
| 5 | 1,048,576 | Output full | 3,145,848 |
| 6 | 2,097,152 | Exact source accepted | 3,145,880 |

Total semantic work is **15,663,856**, below the selected 100,000,000 allowance;
peak arena use is **9,514,336 bytes**, below 33,554,432. Six attempts fit the
existing eight-attempt policy, and the final reservation fits the selected
4-MiB service-source envelope. Those values are native engine measurements,
not Anka instruction counts.

The laptop trace spent at least **193,200,000 dispatched instructions** on the
smaller 65,560-byte input before its preprocessing finished. Scaling that work
to the one-MiB input and its repeated full-input processing indicates that the
old 2,000,000,000 cumulative instruction allowance is insufficient. This is an
inference from the measured trace and retry path, not an observed ABI-2 failure.
The checked-in `config/preprocessing.conf` now selects **32,000,000,000** dispatch
steps for this workload with headroom. A complete `ANKA_PREPROCESSING_CONFIG`
selection or explicit `ANKA_PP_DISPATCH_STEPS` override remains authoritative.
Fuel is still finite and shared across retries; it is never reset or silently
raised inside the runner. Larger source admission alone does not guarantee a
program will fit its independently selected work policy.

Test diagnostics report dispatched instructions and remaining fuel alongside
semantic work and peak workspace on each completed attempt. The subsequent
laptop run provides the actual instruction cost in the next section.
The larger allowance does not speed up these repeated passes. Phase/silence
watchdogs remain active under their selected settings.

See [the focused native record](TYPES_INTEGERS_ENTRY_NATIVE.log). The continuation
order and failure stops were checked with command stubs; **no Cargo, rustc or
Rust tests were run for this correction**.

## Dedicated guest acceptance passed; full-suite fixture correction

The earlier dedicated-acceptance laptop transcript records:

| Test | Result | Duration |
|---|---|---:|
| Existing callable-entry regression | 1 passed | 0.01 s |
| `tc137_preprocessing_integer_tokens_guest` | 1 passed | 5.83 s |
| `tc137_types_stage3_guest` | 1 passed | 197.86 s |
| `tc137_types_real_service` | 1 passed | 1512.56 s |

Stage-3 completed its fixed point, all ten cases and the 65,560-byte input. The
service completed all cases and the 1,048,600-byte input. That large input used
six preprocessing output reservations, with measured guest dispatch costs:

| Output capacity | Status | Dispatched instructions |
|---:|---|---:|
| 65,536 | Output full | 2,964,300,000 |
| 131,072 | Output full | 3,053,500,000 |
| 262,144 | Output full | 3,231,900,000 |
| 524,288 | Output full | 3,588,600,000 |
| 1,048,576 | Output full | 4,302,200,000 |
| 2,097,152 | Accepted | 4,302,300,000 |

The total is **21,442,800,000 dispatched instructions**, leaving 10,557,200,000
of the selected 32-billion cumulative allowance. Even its first attempt exceeded
the old two-billion allowance. This supersedes the earlier cost inference with
measured guest evidence. Semantic work totaled 15,663,850 and peak workspace was
9,514,336 bytes; these are separate quantities from dispatched instructions.
The six repeated passes explain much of the service test's duration. This
correction does not change the preprocessing retry policy or execution budgets.

The subsequent full suite reported four `ankald_tests::typed::c35_*` failures.
Their shared serializer still emitted ATY1 version 1, 80-byte references,
160-byte fields and 480-byte functions. It now uses the current version and
record-size constants, writes both qualifier words, checks record strides and
updates the malformed-field offset. Host and guest tests explicitly reject
version 1. The other Rust interface-fixture serializers were checked against
the current schema; the previously corrected capture helper already matches.

The full-suite command also omitted `--nocapture`, so libtest hid the real debug
progress of `p106_concrete_cc2_generation_chain_closes_fixed_point`. The external
watchdog stopped it after 60.1 seconds of silence (exit 124); the transcript has
no final suite summary or captured panic details for the four failures. Every
Rust command in this acceptance script now exposes test output. The silence and
phase watchdogs remain active at their selected limits.

All **11 native entry/linker checks passed**. A separate wire diagnostic found
the revised consumer/provider trailers byte-identical to actual C compiler
output (1,832 and 1,448 bytes). The actual C linker accepted the valid pair and
rejected the old format, tag/layout conflicts and all four malformed-count
mutations. This checks the intended bytes, not execution of the Rust serializer.
[Native verification record](TYPES_INTEGERS_LINKER_FIX_NATIVE.log).

This delivery changes a Rust test fixture, the acceptance script and evidence
documents. Compiler, CPU, fabric, production admission and policy are unchanged.
**No Rust build/test was run in the delivery environment.** The focused typed
linker group and complete release-library suite still require the laptop rerun.

## Evidence and commands

### Completed full suite: six remaining regression expectations

The uploaded `test-output-aanka110-tc137-regression-fixtures-fix.txt.zip` records
watchdog exit 101 from test failures, with live progress throughout. The previous
four typed-linker failures are gone. The six remaining failures are:

| Test | Cause | Correction |
|---|---|---|
| `exact_prefix_uses_bounded_consecutive_fabric_reads` | A selected one-MiB output prefix plus sentinel tail exceeded the fixture's 512-KiB placement pool and one-MiB containing RAM. | Derive object bytes, page-rounded pool and containing RAM together from the tested prefix. |
| `real_bridge_checks_source_controls_completion_and_return_status` | Still expected refusal at 65,529 payload bytes. | Test below/at/above the selected application source ceiling minus its eight-byte envelope (default payload limit 1,048,568). |
| `tc133_generated_isa_theory_is_current` | The checked-in generated file retained old format lists, ordering and instruction count. | Restore the exact generator output captured by the laptop assertion: 53 instructions. |
| `extended_ccb_preserves_forward_resolution_and_rejects_arity_mismatch` | Assumed 1,025 deferred calls exhaust a 1,024-entry default; the selected default is now 4,096. | Use explicit per-invocation reservations of 2 and 1,025; check exact capacity and one above each, retaining forward resolution and arity refusal. |
| `protected_module_public_type_validation_is_bounded_for_large_tags` | Still expected an almost-u64-max pointer depth to be admitted. | Accept depths through 63 and reject 64 and huge tags. ATY1 v2's two qualifier words represent 64 levels including the base type; this is a representation bound. |
| P107, in `check_unary_minus` | Expected signed `-INT64_MIN` to wrap. TC137 correctly faulted. | Keep the successful probe within signed range; separately require dynamic negation overflow to fault in both application paths, constant overflow to reject, skipped/`sizeof` operands to succeed, and unsigned negation to wrap. |

At the default output capacity, the prefix fixture now reserves 1,048,592 object
bytes, a 1,052,672-byte physical pool and 1,056,768 containing RAM bytes. Its grant
still covers only the exact prefix, excluding the sentinel. No production budget,
compiler lowering, admission check or CPU fault behavior changes in this patch.

The adjacent native unary/comparison readers also needed to decode the Rust byte
literal escapes: they were passing two characters `\\n` instead of a newline.
The acceptance wrapper now includes both suites. The unary checks preprocess the
actual guest fixtures, execute the scalar probe and check the new overflow/skip/
unsigned cases. Native CC_B executes both explicit fixup-capacity boundaries.

**65 native tests passed:** unary minus 11, comparisons 12, division/remainder 13,
bootstrap tables 10, complete bootstrap source 6, and TC137 types 13. The generated
theory's opcode values/order, all format and memory-effect groups and shared
arithmetic text also match the current descriptor. These are native/static
checks; **no Cargo, rustc or Rust tests ran in the delivery environment**.
[Verification log](TYPES_INTEGERS_REGRESSION_NATIVE.log).

The migration lesson is to update dependent fixtures and generated artifacts
when a selected limit or semantic contract changes. Check existing native suites
against the exact Rust fixtures before the long integration run. In particular,
separate signed-overflow rejection from unsigned wrapping instead of retaining
an older scalar-word expectation in an ordinary C application test.

For this completed-suite continuation:

```bash
touch src/anka64/compiler_adapter.rs \
      src/anka64/guest_compiler/canonical_source.rs \
      src/anka64/pointer_frames.rs \
      src/anka64/userspace_rebuild/unary_minus_tests.rs \
      theories/anka64_isa_semantics.kleis &&
bash scripts/check-anka110-types-runtime.sh --resume-failures
```

The wrapper runs native preflight, watchdog checks and the six exact failed Rust
tests, with P107 last. It preserves the build directory, live output and failure
status. It skips the 2,409 earlier passing tests and the dedicated TC137 guest
acceptance; a successful continuation is separate evidence, not a new full-suite
pass. `--resume-regressions` remains available for a fresh full-library sweep.
The subsequent continuation results are recorded next.

### Five focused regressions passed; P107 tail correction

`test-output-anka110-tc137-six-regressions-fix.txt.zip` records 52 native preflight
checks and 14 watchdog checks passing, followed by successful exact Rust reruns
of the prefix-copy, source-bridge, generated-ISA, forward-fixup and pointer-depth
tests. Their durations were 0.00, 0.01, 0.00, 2.51 and 0.00 seconds respectively;
all five watchdog exits were zero.

P107 completed the corrected TC125 unary tests, TC127 comparisons and TC133
division/remainder checks, then failed after 321.21 seconds at a later pointer
fault fixture. The compiler reported status 3 at byte 69 of its 78-byte source:
`p-9223372036854775808` contains an unsuffixed positive decimal above INT64_MAX.
TC137 rejects that token before the intended runtime subtraction can execute.

The runtime fixture now initializes a signed local with
`0-9223372036854775807-1` and subtracts that local from the pointer. It must still
fault during protected execution. A separate compile-rejection assertion retains
the original invalid decimal and requires status 3. The following stale assertion
also expected a block-local `char` declaration to be rejected; TC137 admits it,
so the fixture now compiles and requires exit zero. Compiler and CPU behavior,
resource policies and protection checks are unchanged.

The new native preflight reads all **20 inline C fixtures** and **six included
programs** from the P107 test. It checks preprocessing and exact asserted
compiler statuses in Stage-3 and ABI-2, links accepted programs with the actual C
linker, and executes the block-local scalar probe. The complete native type suite
passes **14 tests**. This checks the rest of P107's source expectations before
the next expensive bootstrap; protected runtime and I/O remain laptop checks.
[Native record](TYPES_INTEGERS_P107_NATIVE.log).

```bash
touch src/anka64/userspace_rebuild.rs &&
bash scripts/check-anka110-types-runtime.sh --p107-only
```

This runs the updated native preflight, watchdog checks and exactly P107 with
live output, using the existing build directory. It does not repeat the five
passing focused tests, the full-library sweep or the accepted dedicated TC137
guest gates. P107 still rebuilds its verified compiler lineage; there is no
unverified compiler cache. **The final laptop rerun passed P107 in 329.04 seconds;
no Rust build/test ran in the delivery environment.** Keep the full sweep and each continuation as distinct
evidence, rather than reporting their combined passes as a fresh full run.

### Earlier evidence and complete-run options

- New Kleis build: 338 positive / 338 explicitly disproved witnesses, plus 61
  runner tests. [Current formal log](TYPES_INTEGERS_KLEIS_CURRENT.log).
- Original nested-match reproducer and distinct-binder control both return one
  true pass and one explicit false disproof with the corrected build.
  [Regression log](TYPES_INTEGERS_KLEIS_REGRESSION.log).
- **102 native regression tests passed**, including the exact producer link,
  narrow types, previous strings/structures/division/subscript behavior, source
  above 64 KiB and ABI-2 source above one MiB, and explicit small-limit refusals.
  [Native log](TYPES_INTEGERS_NATIVE.log).
- Refreshed nano diagnostic audit: **26/45 paired probes accepted**, all recorded
  statuses match. All 16 complete source units still stop at missing `dirent.h`.
  [Exact results and compiler hashes](NANO_TARGET_AUDIT_RESULTS.json).
- Laptop Rust CPU/configuration/interface/immutable-loader, loader/input,
  capture/publication and shared consumer checks passed as recorded above.
  Guest preprocessing, complete Stage-3 and real ABI-2 service acceptance now
  also passed. All six failures from the completed library sweep now pass their
  exact focused reruns, including the final P107 continuation.

For an optional fresh library sweep after these accepted corrections:

```bash
touch src/anka64/ankald_tests/typed.rs &&
bash scripts/check-anka110-types-runtime.sh --resume-regressions
```

This runs native entry/linker checks, watchdog checks, the focused typed-linker
Rust group and the complete release-library suite with `--nocapture`. It reuses
the selected `CARGO_TARGET_DIR` and stops on the first failure. It does not rerun
the already-passed ignored TC137 guest tests or claim they ran again. Use the
following command for a fresh acceptance run instead:

```bash
bash scripts/check-anka110-types-runtime.sh --rust
```

This first runs native diagnostics, then the existing watchdog around focused
Rust checks, the ignored guest preprocessing preflight, the ignored Stage-3
fixed-point acceptance, the ignored real ABI-2
service acceptance, and the full release library suite, single-threaded. The
guest cases include narrow pointed storage, null/live pointer truth, dynamic
arithmetic faults, and source above the former ceilings. Logs retain the current
phase and guest state. This gate selects 900 seconds per guest phase (override
`ANKA_DEBUG_TIMEOUT_SECS`) and retains the 60-second silence watchdog. Debug/watchdog settings remain
configurable; a timeout is a failure, never acceptance.

To run only native checks, omit `--rust`. To isolate an already-built guest
acceptance failure use `--stage3-only` or `--abi2-only`. Do not infer closure from
these smaller selections. After applying the request-loader correction to the
second laptop run's source, continue with:

```bash
bash scripts/check-anka110-types-runtime.sh --resume-loader
```

This reuses the selected `CARGO_TARGET_DIR`, skips the already-passed prefix,
and runs retry, request-loader, input-custody and publication checks, both ignored
guest acceptances, then the full release library suite. It does not report the
skipped prefix as newly executed. Use `--rust` for a fresh full acceptance run.

After the publication correction, refresh its changed Rust files and continue:

```bash
touch src/anka64/os/compiler_retry/capture/tests.rs \
      src/anka64/os/compiler_retry/publication/oversized_tests.rs &&
bash scripts/check-anka110-types-runtime.sh --resume-publication
```

This runs capture and publication checks plus the consumer test using the shared
typed fixture, then both guest acceptances and the full suite. It skips the
already-passed loader/input prefix and preserves the selected build directory.

After applying the preprocessing correction to the latest laptop source, use:

```bash
touch userspace/system/compiler/ankapp.c \
      src/anka64/source_bundle/pp136_tests.rs \
      src/anka64/userspace_rebuild/types_tests.rs \
      src/anka64/os/compiler_retry/service/tests.rs &&
bash scripts/check-anka110-types-runtime.sh --resume-guest
```

This runs the cheap preprocessing/comment/type/bootstrap-source checks, watchdog
checks, the existing callable-entry regression, the actual-guest preprocessing
preflight, Stage-3 and ABI-2 acceptance,
then the full release library suite. Capture/publication results are retained as
earlier evidence, not reported as newly run. All modes stop on the first failure
and preserve the selected build directory. Even `--stage3-only` and `--abi2-only`
now run the cheap boundary checks and guest preprocessing preflight first.

After the large-source launcher correction, refresh its Rust inputs and continue
with the same mode:

```bash
touch src/anka64/userspace_rebuild/types_tests.rs \
      src/anka64/source_bundle.rs \
      config/preprocessing.conf &&
bash scripts/check-anka110-types-runtime.sh --resume-guest
```

That earlier launcher correction required repeating Stage-3 and service
acceptance. Both and the subsequent focused regression continuations have now
passed. No persistent compiler cache or unverified saved lineage is introduced.

Run the nano audit separately with the pinned archive:

```bash
python3 scripts/audit-anka110-nano-target.py --archive "$HOME/Downloads/nano-9.3.tar.xz"
```

The completed full-library sweep and successful focused continuations close the
reported regressions. Keep them as separate evidence. Remaining declarator and
interface gaps above remain open; this acceptance does not establish a nano build.
