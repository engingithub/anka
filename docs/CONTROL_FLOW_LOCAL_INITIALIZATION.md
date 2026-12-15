# TC138 P107 local-initialization fixture correction

> Historical correction checkpoint. [Final TC138 acceptance, 2026-12-14](CONTROL_FLOW_ACCEPTANCE.md) records both guest suites and the successful focused P107 rerun. Pending results below describe the delivery stage of this correction.

2026-12-14, America/Chicago. Source: `Archive(20261215-001220).zip`.
Supplied evidence: `test-output-anka110-control-flow-workspace-budget-fix.txt.zip`.

## What passed and what failed

The laptop run passes 141 native checks, 14 watchdog checks, all three compiler
lifetime-dispatch tests (0.02 s) and all 14 ABI-2 control-flow cases (677.49 s).
The ordinary release library records 2,428 passed, one failed and 36 ignored
in 1,822.59 s. Earlier Stage-3 acceptance is a separate supplied run.

The single failure is
`p107_concrete_cc2_rebuild_runs_typed_pointer_and_rejects_raw_address` at the
local-initialization probe's expected `Exited(0)` result. Its protected
application faults at PC `0xd8`, reading one byte at stack offset `0x3ff8`.
The 1,344-byte source compiles and links successfully before the access is denied.
Producer retry/publication checks earlier in P107 also complete successfully.

The probe declares `char parent[4];` and immediately reads its first element.
Its callees similarly read uninitialized `secret`, `marker`, `empty` and `spare`.
Those checks predate TC138's block-local initialization tracking. Lexical
activation still zeros the backing storage but marks semantic values
uninitialized until an initializer or write supplies them. The denial is the
required current behavior, not a resource exhaustion or missing dispatch route.

## Correction and retained coverage

Initialize the three character arrays with empty string initializers, `marker`
with zero and `empty` with a typed null initializer. Keep the complete nested
call, parent-value preservation, dirtying and repeated-frame reuse scenario and
the expected successful exit. Empty strings use the existing supported character
array initialization path, including zero-filled tails.

The same audit finds a later TC122 null-truth fixture inside P107 declaring
`int *p;` before testing it as null. Give that positive fixture `int *p=0;` too,
so the continuation does not encounter the same obsolete assumption after the
first probe passes. Its null/non-null truth expectations are unchanged.

Add byte, scalar and pointer uninitialized-read programs to P107's existing
protected rejection loop. Leave compiler, core, Fabric, configurations and formal
contracts unchanged. In particular, do not mark zeroed storage initialized merely
to satisfy the old probe.

The existing core/Fabric tests continue to check physical scrubbing independently:
`r1_fresh_local_reads_zero_and_retired_register_alias_stays_dead`,
`r1_nested_entry_preserves_register_arguments_kinds_and_parent_storage`,
`r1_full_frame_clears_padding_and_tags_preserving_caller_cells`, and the TC138
renewal/uninitialized-read tests. They passed in the supplied ordinary run and
are not weakened by this fixture update. Low-level frame issuance and the later
compiler-generated lexical activation are distinct stages.

Native preflight preprocesses the exact positive probe, the TC122 null-truth
fixture and the P107 hostile sources, then compiles/links each through both
native-built guest C compilers and
checks protected control-flow geometry. That does not execute the protected guest
or establish runtime success. Rust builds/tests remain laptop-run.

## Delivery validation

All **142 native checks in 14 suites pass**; the [native log](CONTROL_FLOW_LOCAL_INITIALIZATION_NATIVE.log)
is retained. This includes 23 P107 inline sources, six included programs, and the
exact TC122 null-truth fixture. Its native check now follows the protected profile
used by the Rust launcher; shared logical probes still cover both profiles.
Python syntax and shell syntax checks pass. No Rust build or test ran here.
The compiler sources, core, Fabric and fixed-point witness are byte-identical
to the supplied archive.

## Focused continuation

Apply the patch, then:

```bash
cd /Users/enginatik/git/cee/anka &&
touch src/anka64/userspace_rebuild.rs \
  src/anka64/userspace_rebuild/short_circuit_tests.rs &&
bash scripts/check-anka110-control-flow-runtime.sh --p107-only
```

This retains the selected compiler/structures/application policies, existing
Cargo cache, watchdog and full P107 body. It constructs the required authenticated
lineage; it does not bypass bootstrap or skip the checks after the formerly failing
probe. The log is `target/control-flow-acceptance/p107.log`. There is no reason to
rerun the unchanged dedicated ABI-2 suite for this fixture correction.

The next supplied focused run passes both corrected positive probes and the
subsequent malloc/control/arithmetic checks. It then stops at a stale byte-store
register assertion; see the [follow-up](CONTROL_FLOW_BYTE_PROBE.md). The three new
uninitialized-read rejection cases lie after that assertion and remain unrun in
that guest continuation. The following run passes the byte assertion and exposes
an incorrect root-scalar expectation in those new cases. The
[scope correction](CONTROL_FLOW_P107_REJECTION_SCOPE.md) documents the distinction
and puts the three fixtures in explicitly activated blocks. Complete P107 acceptance remains pending. Record any
later focused pass separately, not as a new full-suite pass. The unrelated
[post-nano optimization plan](NATIVE_COMPILER_OPTIMIZATION.md) in this delivery
does not implement or enable optimization.
