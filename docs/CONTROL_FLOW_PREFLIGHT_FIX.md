# TC138 complete-source fixtures and preprocessing preflight

> Historical correction checkpoint. [Final TC138 acceptance, 2026-12-14](CONTROL_FLOW_ACCEPTANCE.md) records both guest suites and the successful focused P107 rerun. Pending results below describe the delivery stage of this correction.

> Subsequent laptop run, 2026-12-14: the expanded preflight and all 14 Stage-3
> guest cases pass. The pending results below describe the original delivery.
> ABI-2 now reaches compiler construction and exhausts its selected execution
> allowance; see [the current budget correction](CONTROL_FLOW_EXECUTION_BUDGET.md).

2026-12-14. Source: `Archive(20261214-222959).zip`. Laptop evidence:
`test-output-aanka110-control-flow-frame-exit-fix.txt.zip`.

## What passed and what failed

The laptop run passes 11 focused TC138 tests (2 ignored), 3 request checks,
13 loader checks and 23 publication checks. CC2_1 and CC2_2 are identical:
637,312 code/backing bytes, entry 438,288. The complete control-flow application
compiles, links, executes and returns the expected 42. The prior frame-exit
correction is therefore confirmed for that program.

The second case, `old iteration pointer`, fails before C compilation:
`PreprocessorRejected(9)`, member 0, physical offset 94, semantic work 101,
workspace peak 66,960, no output. The test ends after 231.91 seconds. It has not
yet exercised that case's expected stale-pointer fault. The remaining cases,
ABI-2 service acceptance and full regressions were not reached.

## Cause and correction

All 13 inline byte-string fixtures in
`src/anka64/userspace_rebuild/control_flow_tests.rs` omit their final newline.
They are complete source-bundle members, so PP136's documented terminal-newline
rule applies. The shared `bundle` helper preserves their exact bytes. The main
`userspace/bin/control_flow_probe.c` file already has its newline.

Native execution of the actual `ankapp.c` reproduces the first failure exactly:
status 9, physical offset 94. It accepts the complete probe and rejects all 13
inline fixtures with status 9. Adding a final LF to each inline fixture resolves
that preprocessing refusal. Stage-3 and ABI-2 service tests share these fixtures.
No ingestion helper silently repairs source, and missing-newline input remains
an error. Production C sources, protection checks and configured limits do not
change in this patch.

## The missed verification boundary

The earlier preflight passed fixtures straight to the C parser and protected
manifest validator. That established compiler admission but omitted the preceding
source-bundle/preprocessor stage used by the actual rebuild. The missing EOF
requirement was already documented in `PREPROCESSING.md` and in the earlier P107
fixture correction in `PREPROCESSING_RUNTIME.md`. This was a missed integration
check, not an undocumented restriction or a resource-limit problem.

The native check now reads every shared fixture from the Rust case table,
verifies that none were omitted, and passes its unmodified bytes to the actual
preprocessing engine with the selected application source capacity. It then
compiles the returned bytes through both guest compiler C bodies, checks their
protected frame structure, and links each module. For each fixture it also removes
the terminal newline and requires status 9 with empty output.

The short Rust preflight now builds `ankapp` with its existing CC_B instance,
runs the exact source bundles through it, compiles the effective source with the
Stage-3 seed, validates the protected module, links it with the guest linker, and
validates the linked manifest. Stage failures identify their case and operation.
It runs before the expensive fixed-point acceptance. These checks do not bypass
or replace the later self-hosted lineage, publication and runtime fault tests.

Preprocessed bytes need not equal raw bytes: the complete probe contains a
comment that PP136 correctly masks. Compile the engine's output; do not invent a
raw-byte equality requirement or normalize the input to make a fixture pass.

## Verification and remaining acceptance

All **141 native tests in 14 suites pass**, including the strengthened exact
fixture pipeline and negative EOF checks. The log is
[CONTROL_FLOW_NATIVE.log](CONTROL_FLOW_NATIVE.log). Rust was not compiled or run
in delivery. The updated Rust preflight, remaining guest lifetime/arithmetic
cases, ABI-2 service and full regression suite still require the laptop run.

After applying the changed-files ZIP:

```bash
touch src/anka64/dev_compiler.rs src/anka64/userspace_rebuild/control_flow_tests.rs
bash scripts/check-anka110-control-flow-runtime.sh --rust
```

Input archive SHA-256:
`9844da9bac49f1b6900254152ca23c7ebcce0b5c008d4f104fb4d471ad6f4d16`.
Extracted laptop transcript SHA-256:
`fa9c01799bd305b3ae148d33b4569e1b732a39b883fe6a0e64cd2bb8a11d7bc8`.
