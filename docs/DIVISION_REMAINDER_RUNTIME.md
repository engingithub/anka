# TC133: checked CPU division/remainder and guest C

Status, 2026-12-09 (America/Chicago). **Laptop acceptance passed; merged to main by developer confirmation.**
Earlier logs establish native/formal checks, the release build, ISA/CPU tests,
shared Stage-3 execution and the TC133 ABI-2 service test (143.06s). The final
`test-output-division.txt.zip` confirms seven native file checks, both GF130
dispatcher tests, complete C5/TC123/TC124/TC125/GF130 execution (246.67s), and
TC126's explicit-profile retained-suite test (99.51s). The developer subsequently
reported the full release suite: **2,339 passed, zero failed, 25 ignored in
513.04s**, and confirmed merge to main. This later evidence completes acceptance;
it is separate from the focused logs.
[Acceptance record](ACCEPTANCE.md#division-remainder-runtime).

## Instruction contract

| Instruction | Opcode | Meaning |
|---|---|---|
| `DIV rd, rs1, rs2` | `0x0C` | Signed 64-bit quotient, truncated toward zero |
| `REM rd, rs1, rs2` | `0x0D` | Signed 64-bit remainder, zero or dividend-signed |

Both use the existing R format: opcode bits 31–26, destination 25–22, first source
21–18, second source 17–14. Bits 13–0 must be zero; other encodings fault as
`IllegalInstruction`. All sixteen register field values are representable.
The assembler checks register arguments instead of masking out-of-range inputs.

`desc.rs` is the instruction-table source for decoder, assembler, disassembler
and generated Kleis opcode/memory-effect definitions. `Sem::CheckedDiv` and
`Sem::CheckedRem` distinguish these faulting operations from total ALU operations.
There are now 42 described instructions.

The CPU snapshots both source values before writing `rd`, so source/destination
aliasing is valid. Values use the existing two's-complement signed-64 profile.
Both instructions preserve flags and have no memory effect. A successful ordinary
register write clears the destination pair's pointer kind; it never creates one.
Other register words and kinds remain unchanged.

Validation precedes the destination write:

1. Reject noncanonical instruction encodings.
2. Reject either source if it is either lane of a tagged pointer pair, including
   stale tags: `ArithmeticOperandKind`.
3. Reject a zero divisor: `DivideByZero`.
4. Reject `INT64_MIN, -1` for **both instructions**: `ArithmeticOverflow`.
5. Commit the scalar result and advance PC by four bytes.

On failure, register words, pointer kinds, flags and the faulting PC remain intact.
The instruction does not halt normally, return a placeholder, or push a syscall
frame. The kernel's existing architectural-fault path terminates the process as
`ProcessResult::ProtectionFault`, performs ordinary cleanup, and does not tick
or deliver interrupts for the failed instruction. Prior instructions' effects
are not rolled back. The fault record retains the specific CPU reason.

The Rust CPU model uses checked signed arithmetic. This is execution of Anka64
instruction semantics in the emulator; it does not insert host calls into guest
code or rely on host divide-by-zero behavior. No arithmetic syscall is added.

## Guest compiler integration

Stage-3 and ABI-2 recognize `/` and `%` as tokens 51 and 52, at the same precedence
as multiplication, with left association. Comment scanning remains intact;
compound `/=` and `%=` are rejected. Operands are evaluated once, left to right,
using existing scalar loads, spills and argument handling. Only int and promoted
char are accepted. Pointers, handles, aggregates and void remain invalid even in
a short-circuited RHS. Results are int rvalues without literal-null provenance.

Each operator emits `DIV r4, r5, r4` or `REM r4, r5, r4`: one four-byte instruction
plus the compiler's existing padding NOP. No division helper or guest loop is
emitted. Short-circuit branches skip the instruction naturally. Existing bounded
output emission and publication checks still apply on exhaustion.

ABI-2 precedence tests are written separately to keep the recursive parser within
its existing 128-local limit (observed 127). Function count remains 73. These source
changes do not raise compiler storage or frame limits. Current file-tool decimal
formatting remains intact until the new instructions pass runtime acceptance.

New division-bearing programs require a runtime with these opcodes. Earlier
runtimes reject them as illegal instructions; no existing opcode is reassigned.
The call ABI, file/directory interfaces and installed runtime selection are unchanged.

## FPGA refinement

`DIV` and `REM` are architectural instructions. A future FPGA implementation can
use a shared quotient/remainder divider datapath with a selectable result. The
ISA does not prescribe an iterative, unrolled or pipelined implementation, nor
promise single-cycle latency.

A multi-cycle implementation must capture the operands and issuing context,
retain the destination and faulting PC, and defer architectural writeback until
completion. Zero/overflow/type checks must prevent result retirement. Cancellation,
reset or a changed execution context must prevent a late result from writing into
another context. Retirement advances one instruction exactly once and preserves
flags. Resource, timing, interrupt-boundary and hardware protocol acceptance must
be established for the selected implementation. No RTL is delivered here.

The `cd_retire` predicate records the necessary live-issue/ready/context/cancellation
condition. Its witnesses do not prove a concrete divider, scheduler or pipeline.

## Formal evidence and validation

The original 225 positive/225 hostile language witnesses remain unchanged.
The added `anka110_cpu_division` pair contains 127 positive/127 hostile witnesses:
21 concrete signed operand pairs checked against the language model; opcode and
reserved-bit rules; exception priority; quantified state-preservation laws;
alias snapshots and retirement conditions. `anka64_checked_arithmetic.kleis`
contains guarded value definitions shared with the generated ISA theory.

Concrete arithmetic correspondence is not a universal proof of the Rust CPU,
compiler, divider circuit or instruction pipeline. Encoding/kind/status observations
must be supplied by the actual machine. Total internal semantic functions return
placeholders outside their domain; those values must never be retired.
Unknown, missing, import/parse failure and timeout fail the paired gate.

The delivery wrapper passed **142 Python/native checks**, plus **225/225** language
and **127/127** CPU positive/hostile pairs. The native adapters exercise the actual
compiler C sources and emitted arithmetic words; their diagnostic interpreter
is not Fabric execution. The subsequent laptop log confirms the CPU and Stage-3
gates passed; the second laptop log confirms the repaired TC133 ABI-2 test too.
The final continuation confirms C5/GF130/TC126 too, as recorded below.
These are complementary focused runs, not a new full-library pass.

```bash
# Native compiler regressions and both Kleis pairs; no Rust build.
bash scripts/check-anka110-division-remainder-runtime.sh

# Laptop: build, ISA/CPU tests, Stage-3 fixed point and ABI-2 service execution.
bash scripts/check-anka110-division-remainder-runtime.sh --rust

# After the focused gate passes, full library regression on the same build.
CARGO_TARGET_DIR="$PWD/target/compiler-division-build" \
  cargo test --release --lib -- --test-threads=1
```

The focused Rust gate includes table/decoder tests, precise CPU exception tests,
the shared p107 Stage-3 raw/protected suite, dedicated real ABI-2 division cases,
the GF130 runner's binding gate, and existing C5 concurrency and TC126
storage/language regressions. Repeated
service execution checks receipts, cleanup and transient refunds. It uses a
candidate build directory and does not install binaries or change boot identities,
provider selections or existing file stores.


## Laptop failure and bounded test lifetimes

The failure and delivery-status notes below are historical. The final focused
acceptance section supersedes their pending rerun labels.

The supplied `test-output-anka110-division-remainder-cpu-1.txt.zip` shows the
release build, 7 description tests, 12 ISA tests, the 6-test CPU filter (including
one repeated ISA test), and the shared p107 guest test passing. ABI-2 cases 0–13
passed both executions. Case 14 published and linked, then failed before guest
execution with `StorageDenied(OwnerBytes)`.

The default service custodian already held 168,587,264 charged bytes; the next
execution needed a page-rounded reservation of 100,683,776 bytes. Their sum
exceeded its 268,435,456-byte ceiling by 835,584 bytes. The refused reservation
was not allocated. The runner reserves 96 MiB plus image-dependent staging for
an isolated guest; this is conservative accounted capacity, not measured host RSS.
Completed publications retain their artifact/provenance charges for receipt
validation. Transient execution/report storage is refunded after each run.

The acceptance test now uses two bounded service lifetimes, sharing only the
fixed-point lineage. Each runs the complete arithmetic probe and eight additional
cases; all 16 additional cases and all 17 source-rejection cases remain covered.
Every accepted/faulting program still executes twice. Each service checks intact
receipts, refunded transients, no active jobs and its unchanged 256-MiB ceiling,
then is destroyed before the next is constructed. This follows the existing
TC124/TC125 fixture boundary. There is no quota-failure retry or new production
retirement policy. The CPU, compiler sources and storage defaults are unchanged.

Storage ceilings are already configurable through [TC126](COMPILER_STORAGE_PROFILES.md).
`custodian_owner_bytes` is the relevant shared-owner limit; the larger example
selects 512 MiB for it and 1 GiB globally. Production rebuild selects a profile
with `--storage-profile config/compiler-storage-large.conf`. This regression
intentionally exercises the default profile.

Only the test and documentation changed in the repair. The 13 native TC133
checks passed again during diagnosis. Rust builds/tests were not run for this
repair. The original wrapper did not reach C5 or TC126 after the ABI-2 failure.
The subsequent result and remaining resume commands follow.

## Second laptop run: TC133 passed, C5 boundary repaired

`test-output-anka110-division-remainder-cpu-2.txt.zip` confirms the repaired TC133
service test passed in 143.06s. Both batches completed all executions and source
rejections; each retained its 268,435,456-byte owner ceiling and finished with
zero transient usage. Retained usage was 141,209,600 and 141,156,352 bytes.
The arithmetic test and its fixtures are unchanged in this second repair.

The resumed C5 test passed concurrent B/C execution, A exhaustion, backing reuse,
stale-pointer rejection, and TC123's two module orders/repeated execution. It then
reused that service for TC124. Cases 0–9 passed twice; case 10 published and linked
but could not reserve the guest execution machine. The 100,687,872-byte request
exceeded remaining owner headroom of 100,171,776 bytes by 516,096 bytes (504 KiB).
This is another conservative live-storage refusal, before the guest was run.

The C5 fixture now finishes the completed C5/TC123 realm before constructing a
fresh TC124 service. TC124, TC125 and GF130 each keep their full existing suite
and their own default-profile lifetime. At every boundary the fixture requires
no active jobs, zero transient storage and the unchanged owner ceiling; it then
destroys the owned realm, including its retained publications. Adjacent realms
must have different identities. All repeated execution, receipt validation and
source-rejection checks remain in place. No CPU, compiler, production storage or
configuration code changed.

The separate TC126 witness deliberately retains both language suites in one
512-MiB service selected by its explicit profile. That test remains unchanged;
the shell stopped before reaching it in the second run. That fixture repair was
not Rust-built or run in the delivery environment. Its laptop outcome follows.

## Fourth laptop run: unbound file probe corrected

`test-output-anka110-division-remainder-cpu-4.txt.zip` confirms the C5 repair is
installed. C5 concurrency and TC123 pass, followed by all TC124 and TC125 valid,
faulting and source-rejection cases. Their boundary checks confirm zero remaining
transient storage under the unchanged default quota. The test then stops at
GF130 with `ProtectionFault` where the old probe expected `Exited(0)`; elapsed
time for the entire failed test is 238.28s. TC126 was not reached.

The ordinary receipt runner deliberately supplies no file or directory binding.
`application_run_syscall_allowed` admits syscalls 26/27/28 only with an exact live
binding; `handle_syscall` faults otherwise, before entering the file bridge.
The bridge's null/-1 fallback applies only after dispatch admission. The old
combined probe mistakenly expected that fallback from an unbound bounded runner.
The [existing GF130 contract](GUEST_FILE_RUNTIME.md#scope-and-authority) already
requires this refusal. No compiler or dispatcher defect was identified here.

The corrected ABI-2 test keeps a normal-exit control and runs three independent
programs for file reference, I/O and result calls, each expecting `ProtectionFault`.
Each runs twice with the existing receipt and storage-refund assertions. Separating
them prevents the first fault from hiding missing enforcement on the other calls.
A small Rust regression drives all three through the actual outer dispatcher;
the existing bound-file admission/revocation test remains in place. The focused
wrapper runs those dispatcher tests before the long C5 acceptance test.

All seven native guest-file compiler/preprocessor tests passed, including the
exact three new source fixtures in both protected compiler profiles and their
file-trap emission checks. These are parser/emitter evidence, not guest execution.
Rust builds/tests were not run here. CPU, compiler, dispatch policy, quota defaults,
the passing TC133 test, and the explicit-profile TC126 test are unchanged.

The following continuation passed on the laptop:

```bash
export CARGO_TARGET_DIR="$PWD/target/compiler-division-build"
export ANKA_PRODUCER_TIMEOUT_SECS="${ANKA_PRODUCER_TIMEOUT_SECS:-900}"
python3 scripts/test_anka110_guest_files_compiler.py &&
cargo test --release --lib gf130_bounded_runner_ -- --nocapture --test-threads=1 &&
cargo test --release --lib c5_service_real_concurrent_rebuild -- --ignored --nocapture --test-threads=1 &&
cargo test --release --lib tc126_storage_profile_real_service -- --ignored --nocapture --test-threads=1
```

## Final focused laptop acceptance

`test-output-division.txt.zip` records the exact GF130 repair application and:

| Check | Result |
|---|---|
| Native guest-file compiler/preprocessor | 7 passed, 0 failed |
| Exact-binding admission and each unbound file syscall | 2 Rust tests passed, 0 failed, 0.08s |
| Complete C5 service regression | 1 passed, 0 failed, 246.67s; concurrency, TC123, TC124, TC125, GF130 control and all three unbound calls |
| TC126 explicit storage profile | 1 passed, 0 failed, 99.51s; both language suites retained in the same service |

The C5 language cases and GF130 control/refusals all passed both executions.
Source rejection, retained receipt validity, default quotas and transient refunds
remain checked. TC126 finished with 182,185,984 retained owner bytes, zero
transient bytes and its explicit 536,870,912-byte owner limit. No quota increase
or weakening of the file-binding gate was needed for C5. Filtered tests are not
passes; these focused runs must not be added to historical full-suite totals.

The uploaded source archive matches the tested GF130 patch. This follow-up
changes documentation only. The complete focused wrapper remains available for
repeat acceptance; there is no need to repeat passed checks solely for these
status edits. The developer subsequently ran the full-library command:

```bash
CARGO_TARGET_DIR="$PWD/target/compiler-division-build" \
  cargo test --release --lib -- --test-threads=1
```

The reported result was **2,339 passed, zero failed, 25 ignored, zero measured,
zero filtered out, 513.04s**. The developer confirmed merge to main. This supersedes
the earlier unconfirmed status; it does not count ignored tests as passes. The
next compiler slice was [TC134 strings](STRINGS.md), subsequently accepted and
merged in one PR. TC135, PP136 and TC137 have also merged; follow the
[current nano gap list](NANO_GAPS.md) for remaining work.
