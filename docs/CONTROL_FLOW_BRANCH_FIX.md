# TC138 B-format branch correction

> Historical correction checkpoint. [Final TC138 acceptance, 2026-12-14](CONTROL_FLOW_ACCEPTANCE.md) records both guest suites and the successful focused P107 rerun. Pending results below describe the delivery stage of this correction.

The latest supplied run confirms the branch/seal fixes and closes the fixed point.
Its subsequent application-manifest failure and correction are recorded in
[CONTROL_FLOW_FRAME_EXIT_FIX.md](CONTROL_FLOW_FRAME_EXIT_FIX.md). Pending statuses
below describe the earlier runs.

2026-12-14. Based on `Archive(20261214-214940).zip` and
`test-output-aanka110-control-flow-request-fix-2.txt`.

## Follow-up: compiler-probe seal argument corrected

The next supplied run, from `Archive(20261214-220221).zip`, builds Rust in
16.06 seconds. The focused test compiles and links the control-flow probe, passes
its checks against the actual Rust ISA decoder, and returns from guest execution
without the earlier fetch fault. It then fails with `OutputNotSealed`.

This second error was in the newly added test source: `syscall(5,0,0,0)` selected
virtual address zero, which is the launcher, rather than the output object.
`Kernel::handle_seal` reads the target address from R1 and requires SEAL authority
covering the object. The refusal was correct. The test discarded that failure
and returned zero, so the runner reported the later missing-seal postcondition.

The fixture now uses `return syscall(5,73728,0,0)`: it selects the output address
and propagates the syscall's return status. The existing output bytes must still
equal 42 and only one process may run. Both production compiler C sources are
byte-identical to the preceding branch correction; no resource limit or protection
check changed.

A new native test extracts the exact Rust fixture source, compiles and links it,
executes the emitted control flow, checks the syscall registers and output words,
and injects both successful and denied seal results. Success must return zero;
denial must return -1. The diagnostic interpreter admits only the two eight-byte
fixture spans in addition to its stack and uses an explicit syscall callback.
This is fixture verification, not Fabric enforcement evidence. The full native
runner now passes **141 tests in 14 suites**. Rust remains a laptop check.

Input archive SHA-256:
`81af733b25405481c7c026e2f15962035bcb3b49a0e171adf0227c845a185411`.
The extracted laptop transcript SHA-256 is
`bca34e7484e8f7851b31419bf0d20dafb15e0217add86ae46e56a5a1ba56e0fd`.

Apply the follow-up ZIP, then run:

```bash
touch src/anka64/dev_compiler.rs
bash scripts/check-anka110-control-flow-runtime.sh --rust
```

The complete fixed-point, protected guest/service and full regression tests were
not reached in this supplied run. Their acceptance remains pending.

## What the rebuilt laptop run establishes

The 15.99-second Rust build includes the new request/plan regression. All 10
focused TC138 checks pass (two long guest tests are ignored in this filter),
as do all 3 request, 13 loader and 23 publication checks. This confirms the
previous request-profile correction. The earlier repeated loader failure used a
stale binary because the delivered ZIP's source timestamps preceded the existing
build. Explicitly touching the changed Rust files caused this rebuild.

The Stage-3 test successfully emits and links CC2_1:
`code=629888 backing=629888 entry=434488`. Execution of that image on the next
self-compilation edge faults immediately:

```text
CC2 fixed-point: compiling exact source with CC2_1
Process 0 faulted: TranslationFault obj=ObjectId(0) off=0x5dc250 kind=Fetch pc=0x5dc250
Compile { generation: 2, error: CompilerFault(1) }
```

This is an instruction encoding defect. It is not a quota failure or timeout.

## Cause and correction

Anka64 B format has opcode bits 31–26, condition bits 25–22 and a signed
22-bit word displacement in bits 21–0. `qcfpatch` in both guest compilers instead
masked to 20 bits. A negative displacement consequently lost its top two sign
bits and became a positive displacement in the actual CPU. Its destination is
4 MiB beyond the intended destination. For example, -2 words must encode as
`0x3ffffe`; the wrong emitter produced `0x0ffffe`.

The native integer diagnostic interpreter also decoded only 20 bits. That shared
mistake made its backward branches appear correct and allowed native execution
checks to pass. Its decoder now obtains the width from the actual Rust ISA
constant, while boundary tests independently require the documented encoding.

Both emitters now mask all 22 bits and check the actual signed range, -8,388,608
to +8,388,604 bytes. Before reading a patch slot they check alignment, the emitted
extent and the selected output bounds. Rejected patches leave the slot unchanged.
The adjacent short-circuit helper's old 20-bit range and independent 16 MiB
end-position clamp are also removed; selected output capacity remains enforced
by the shared patch operation. Its Kleis contract and boundary witnesses follow
the corrected ISA range. The range is an architectural constraint, not a
configurable resource policy. No resource defaults are increased.

## Verification

- The new emitter boundary test failed against the supplied source, exposing the
  backward-offset and boundary failures in both compiler paths; it passes after
  correction. It covers positive/negative representable endpoints, overflow,
  all used conditions, alignment, emitted bounds and rejection without mutation.
- All **140 native tests in 14 suites** pass with the corrected decoder. The full
  control-flow probe's branches are checked against their function bounds for
  both Stage-3 and ABI-2 output.
- All **65 gate-harness tests** pass. The updated short-circuit theory passes
  **56 positive and 56 explicitly disproved hostile witnesses** with the supplied
  Kleis executable. TC138's abstract semantics were unchanged.
- `preflight-anka110-control-flow.py` compiles the complete bootstrap/producer
  sources and checks every emitted branch against the code bounds using the
  Rust ISA displacement width. Updated hashes and measurements are in
  `CONTROL_FLOW_RESOURCE_PREFLIGHT.json`.
- The exact source of the new focused Rust compiler-stub regression passes native
  compilation/linking: 1,416 code bytes, 9 backward branches and 23 forward branches.
  This check does not execute Rust or establish protected guest acceptance.
- The new Rust test `tc138_compiled_backward_branches_follow_the_real_isa` emits
  that stub with the actual guest Stage-3 compiler, decodes it with the actual
  Rust decoder, links it, and executes it through CPU/Fabric before requiring
  the sentinel 42. It runs in the existing early `tc138_` test selection.

Rust builds/tests remain on the developer laptop. The corrected fixed-point,
protected guest/service and full regression outcomes are not yet established.

## Apply and run

After extracting the changed-files ZIP into the checkout, explicitly refresh
source timestamps once so Cargo cannot reuse the old binary:

```bash
touch src/anka64/dev_compiler.rs \
  userspace/system/compiler/ankacc2_stage3.c \
  userspace/system/compiler/ankacc2_abi2.c
bash scripts/check-anka110-control-flow-runtime.sh --rust
```

The wrapper uses the existing build directory, runs the cheap regression first,
then fixed point, Stage-3 guest cases, ABI-2 service cases and full library tests.
Logs remain under `target/control-flow-acceptance/`. The already passed loader
and publication checks are a short prefix; no completed long guest run is being
repeated. No timestamp invalidation was added to the permanent test runner.

## Input identity

- Archive SHA-256:
  `6c254b95d8141a00354a314beaf212af59e127a2629d44464d62066de2d21c84`.
- Transcript SHA-256:
  `7982de560c33b59239e1b97207cd98a24015c0a45c245d64ca3d0069dda98915`.
