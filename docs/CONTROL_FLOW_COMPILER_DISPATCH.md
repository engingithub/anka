# TC138 protected compiler lifetime dispatch

> Historical correction checkpoint. [Final TC138 acceptance, 2026-12-14](CONTROL_FLOW_ACCEPTANCE.md) records both guest suites and the successful focused P107 rerun. Pending results below describe the delivery stage of this correction.

2026-12-14. Source: `Archive(20261214-230648).zip`. Evidence:
`test-output-anka110-control-flow-execution-budget-fix.txt.zip`.

## Latest laptop result

The subsequent `test-output-anka110-control-flow-workspace-budget-fix.txt.zip`
passes all three dispatcher tests and the full 14-case ABI-2 suite. The ordinary
library run records 2,428 passes, one P107 failure and 36 ignored. The remaining
[local-initialization fixture correction](CONTROL_FLOW_LOCAL_INITIALIZATION.md)
is separate; the dispatcher and missed-caller failures described below are closed
by that supplied run. The earlier pending statements below are historical.

## Failure and cause

The budget correction succeeds. The ABI-2 producer's construction consumes
1,175,000,000 charged dispatches and emits a 1,600,496-byte module; its linker
consumes 431,600,000. Both complete with exit zero. The first service source
preprocesses successfully, then the protected compiler terminates at PC
`0xf2ff0` with one saved event and no Fabric fault record. This is its trap gate,
not a compiler source location. The service reports `ExecutionFailure` after
328.38 seconds, before completing its first guest case.

TC138's Stage-3 lowering inserts syscall 33 modes 4/5 to activate/retire block
locals. Those instructions occur in the protected compiler itself when Stage-3
compiles `ankacc2_abi2.c`. The application syscall path already handles them,
which is consistent with all 14 Stage-3 applications passing. The separate
`run_process_with_exit_stop(..., compiler=true)` dispatcher admits only exit,
malloc and free and faults on every other call. Valid compiler-generated
lifetime calls are therefore rejected before the existing handler sees them.

Native emission of the exact producer gives the same module length as the
laptop. Its code is 994,888 bytes; the loader's page-rounded code/trap allocation
puts the trap gate at `0xf2ff0`, matching the failure. Preflight records the actual
emitted calls in [CONTROL_FLOW_RESOURCE_PREFLIGHT.json](CONTROL_FLOW_RESOURCE_PREFLIGHT.json):

| Call category | Static sites | Restricted compiler route after correction |
|---|---:|---|
| Source exit calls | 13 | Existing exit-stop/capture path |
| Generated local activation, syscall 33 mode 4 | 5 | Existing checked saved-frame lifetime handler |
| Generated local retirement, syscall 33 mode 5 | 5 | Existing checked saved-frame lifetime handler |

Preflight checks each generated selector against its owning frame, including
the zero high word. This is static native evidence, not execution of the Rust
dispatcher. The supplied log did not record the rejected syscall's registers;
the dispatcher source and emitted calls establish the missing integration path.
Unsupported syscall diagnostics now print the number, mode and selector.

## Correction and protection boundary

The compiler dispatcher adds one guarded arm for `SYS_AGGREGATE` modes 4/5.
It calls the existing `handle_guest_aggregate`, which requires the authentic
suspended syscall image and invokes `change_local_lifetime`. That operation
checks scalar selector lanes, saved context/domain, call depth, frame manifest,
slot identity, backing authority, overlapping transactions and configured
tracking budgets before committing the lifetime change.

Other aggregate modes remain excluded from compiler execution. The compiler
does not acquire application I/O, device, process or raw-memory operations.
The ordinary application dispatcher and lifetime enforcement are unchanged.
No guest compiler source, byte encoding, request version or resource default
changes in this patch. This connects the existing TC138 lifetime operation to
its protected compiler consumer; it introduces no new language semantics.

The adjacent direct-producer test helpers still had their own one-billion work
constant and a fixed cleanup-round loop. They now use the selected compiler
work and cleanup policy too. A final short execution slice spends only its
remaining allowance. Deliberately small exhaustion fixtures remain small.

## Verification and next run

The subsequent `test-output-aanka110-control-flow-compiler-dispatch-fix.txt.zip`
run passed all 141 native checks and 14 watchdog checks, then stopped at Rust
compilation with E0425: `workspace_producer_tests.rs` still referred to the
removed `PRODUCER_WORK_LIMIT`. No dispatcher or guest test ran. This was a
missed caller in the previous correction.

The follow-up, based on `Archive(20261214-232454).zip`, changes that workspace
retry loop to the existing `producer_work_limit()` helper and handles a final
partial quantum, matching the direct-producer observer. Its two cleanup loops
also use `service_cleanup_rounds` from the selected policy. A whole-source-tree
reference check finds no remaining use of the removed constant. Rust compilation
and execution still require the laptop run below; the reference check alone is
not a passing Rust build.

All 141 native tests in 14 suites pass. The full producer resource preflight,
including all emitted runtime-call sites, passes. Neither guest compiler C
source changed; the supplied successful fixed point and Stage-3 cases remain
the accepted preceding checkpoints.

Three new non-ignored Rust tests use the real compiler-admission loader and
restricted dispatcher with tiny protected programs:

- Activate, write, retire and reactivate a local; check generation changes,
  zeroing, dead prior identities, saved-frame resumption and exit capture.
- Refuse both a stale identity read and an uninitialized fresh-local read.
- Refuse out-of-frame indices, nonzero high words and tagged selectors;
  also refuse a mode-0 request that would be valid on the application route.

These hand-assembled inputs exercise the production dispatcher, not compiler
bootstrap. The tests have not been run here: Rust builds/tests remain on the
developer's laptop. `--abi2-only` runs them before the expensive service test
and stops if they fail. `--rust` includes them in its focused TC138 sweep.

After applying the ZIP:

```bash
touch src/anka64/os.rs src/anka64/os/compiler_retry/admission/tests.rs \
  src/anka64/os/compiler_retry/admission/tests/lifetime.rs \
  src/anka64/os/compiler_retry/producer_tests.rs \
  src/anka64/os/compiler_retry/producer_publication_tests.rs \
  src/anka64/os/compiler_retry/workspace_producer_tests.rs
bash scripts/check-anka110-control-flow-runtime.sh --abi2-only &&
bash scripts/check-anka110-control-flow-runtime.sh --regressions-only
```

ABI-2 still constructs its own authenticated lineage; no cache or provenance
bypass is added. Service execution and the full regression remain pending.

Source archive SHA-256:
`4d0db624844ac5247818a1e3168cb764e2e6b6884e16659da047d29dd609dc29`.
Input log ZIP SHA-256:
`e22fb3ebbecadacb5dd5b24cc1461e8eb66b22ddee20954701d3a2d9f7f13d32`.
Extracted transcript SHA-256:
`8cd15e2e02e59577aa36b5a2f3f844032f25fafe967c9e96f8239bf3e7b06084`.
