# TC138 P107 byte-access assertion correction

> Historical correction checkpoint. [Final TC138 acceptance, 2026-12-14](CONTROL_FLOW_ACCEPTANCE.md) records both guest suites and the successful focused P107 rerun. Pending results below describe the delivery stage of this correction.

2026-12-14, America/Chicago. Source: `Archive(20261215-020617).zip`.
Laptop evidence: `test-output-anka110-control-flow-local-init-fix.txt.zip`.

## Observed progress and failure

The focused P107 run reaches the byte-pointer probe after passing the corrected
local-initialization probe, malloc/free, TC122 short circuit (including explicit
null initialization), TC123 entry handling, TC124 subscripts, TC125 unary minus,
TC127 comparisons and TC133 division/remainder. The earlier fixture correction
therefore has direct guest evidence; it did not stop at the same assertion.

The run fails at `src/anka64/userspace_rebuild.rs:360`, before executing the
301-byte `byte_pointer_probe.c` program. Compilation and linking succeed, but the
test demands a `StoreByte` using value register r4 and address register r5.
P107 reports one failure in 448.69 s. This is not a resource-budget failure.

TC138's `qcfstore` saves the assignment destination and reloads it into r6 before
emitting the store. The native-built current Stage-3 compiler reproduces byte
stores through r6, and its exact probe executes to the expected 365 in the existing
diagnostic interpreter. That interpreter is not the Rust CPU/Fabric oracle.

## Correction and checks

Require emitted byte-load and byte-store semantics without prescribing scratch
registers. Keep the real published-image execution assertion `Exited(365)` and
the unchanged program: 511 must truncate to 255, a copied byte must truncate 298
to 42, and adjacent sentinels 17 and 51 must survive. Loads/stores of the raw
pointer local itself may legitimately be word-sized.

Remove the analogous scratch-register assumption from the existing native byte
probe. Its mutation checks still replace byte loads and stores with word accesses;
each wrong-width variant must fail the behavioral probe or fault on alignment.
Add a successful byte-probe progress line and the exact source to any later
protected-rejection assertion failure. No compiler, ISA, Fabric, policy, fixed-point
comparison, expected program result or protection rule changes.

Delivery validation passes **27 native checks**: 13 subscript checks and 14 type
checks. The latter preprocess, compile and link all 23 P107 inline sources and six
included programs, covering the sources after the failing assertion as well.
A search of P107 and its userspace-rebuild helpers finds no remaining assertions
requiring specific decoded rd/rs1/rs2 scratch registers. This does not prohibit
register assertions in ISA/ABI tests where a register assignment is the contract.

Rust builds/tests remain laptop-run. The corrected byte probe and subsequent
protected-pointer, rejection and typed-I/O checks still require guest acceptance
at this delivery checkpoint. The next supplied run passes the byte and protected-pointer
probes, then exposes a newly added rejection fixture's wrong scope assumption;
see the [scope correction](CONTROL_FLOW_P107_REJECTION_SCOPE.md).
The previous full-library result remains 2,428 passed, one failed, 36 ignored;
the focused failed run is separate evidence, not a new full-suite result.

## Focused rerun

```bash
cd /Users/enginatik/git/cee/anka &&
touch src/anka64/userspace_rebuild.rs &&
bash scripts/check-anka110-control-flow-runtime.sh --p107-only
```

The existing wrapper retains the selected policies, build cache, watchdog,
authenticated fixed-point lineage and complete P107 body. Output is retained in
`target/control-flow-acceptance/p107.log`. No unrelated ABI-2 rerun is requested.
The [post-nano optimizer plan](NATIVE_COMPILER_OPTIMIZATION.md) remains future work.
