# TC143 regression correction after the successful guest run

Recorded: **2026-12-18, America/Chicago**.

**Acceptance update:** the corrected 33-test focused continuation and P107 now
pass, followed by the developer-reported full suite: 2,503 passed, zero failed,
45 ignored in 1,726.00 seconds. [Final evidence](COMPACT_EMISSION_ACCEPTANCE.md)
supersedes the pending statements below, which retain the original failure and
correction history. No merge is asserted.

The supplied `test-output-aanka110-compact-runtime.txt.zip` establishes successful
compact guest compilation and execution. The ordinary Rust suite still has
15 failures. This correction addresses their fixture causes; a corrected Rust
run is required before accepting or merging TC143.

## Evidence already obtained on the laptop

| Check | Observed result |
| --- | --- |
| Rust test-binary build and original focused group | Passed; all 16 focused tests ran |
| Actual active seed bootstrap | Passed; seed 31,464 bytes, generated CC_B 45,592 bytes |
| Exact CC2 fixed point | Passed; both generations have code/backing 417,824 bytes and entry 249,856 |
| Combined TC142 guest selection under compact emission | Stage-3 and ABI-2 passed; 2,917.36 seconds |
| Full ordinary suite | 2,486 passed, 15 failed, 45 ignored; 1,634.94 seconds |
| Protected compiler built before the P107 failure | Code 637,240 bytes, complete image 1,260,976 bytes; failure at fixture admission |

The failed full-suite duration is not a controlled performance comparison with
TC142. Repeat the original three instruction-count benchmarks after acceptance.
The supplied archive and log hashes, exact failing names and local validation
results are recorded in [the verification record](COMPACT_EMISSION_REGRESSION_FIX.json).

## Causes and corrections

| Cause | Failed tests | Correction |
| --- | ---: | --- |
| Producer and malloc test loaders mapped/copied only code | 8 | Allocate, copy and map the complete sealed image, including the authenticated static/literal trailer. Put the producer trap after the complete image. |
| Lifetime probes appended 64-bit metadata directly after an odd number of instructions | 2 | Keep the executable length exact; insert a zero gap to `align8(code_size)` and set `lit_start` to that aligned offset. |
| Launcher test still treated 4 modulo 8 as invalid | 1 | Accept every representable four-byte target. Reject misalignment, the first word beyond OFF22 and address overflow. |
| CALL/capture tests treated a neighboring instruction as mandatory NOP padding | 3 | Check exact four-byte patching and neighbor preservation. Use a forged frame entry or wrong PFRAME index as hostile controls; retain bad literal site, terminator and data-padding checks. |
| Publication fixture expected the older manifest length | 1 | Expect 360 bytes, including the current static trailer, while retaining code/entry, receipt, dependency and read-only checks. |

The producer loader previously allocated 638,976 bytes for the real P107 image,
although its complete immutable image occupies 1,260,976 bytes. The corrected
allocation is 1,261,568 bytes including trap space and page alignment. The small
producer probe also places its trailer beyond the old code-only page, exposing
the same failure without a compiler bootstrap. A new test loads that probe with
both even and odd instruction counts. The malloc trace test now covers both
alignments as well.

Tracing P107 beyond its first panic found the same code-only mapping in its later
publication helper. That helper now loads and revalidates the complete sealed
image on reuse. Its stack base is derived after the image extent: the current
producer crosses the former fixed 1-MiB stack start, so merely copying more bytes
would create an overlap. The provenance arena remains at 12 MiB. A second cheap
check admits two fresh cores against the same sealed image, including a valid
large fixture crossing that old boundary, and verifies disjoint stacks and
separate domains. This latent failure was not reached in the supplied log.

This is not solved by raising a quota. The existing selected producer-output
allowance remains authoritative; the test loader checks the full image against
it before copying. It also checks overlap with its existing stack placement.
The fixed test layout is not a new production resource policy. No compiler,
owner, service, output, dispatch or timeout default changes.

## Protection and fixed-point boundaries

All Rust edits are within test modules or test functions. There are no changes
to the C compiler emitters, C linker, ISA, CPU/Fabric admission, production Rust
link validation, Kleis contracts, configuration or producer identity. In
particular, `src/anka64/cc2_fixed_point.rs` remains byte-for-byte unchanged.

The real guest C linker is replayed natively against the exact small Rust fixture
instructions, metadata and signatures. The diagnostic reads those definitions
and all eight hostile word mutations from Rust source, rather than maintaining
an independent stale copy. It also exercises the duplicate relocation, missing
relocation and large type-tag cases that followed the original failing assertion.
All eleven refusals pass. A valid non-NOP neighbor is accepted and preserved.
This does not substitute for Rust protected-module admission or guest execution.

The literal-capture test still requires full validation after bounded geometry
checks. A changed PFRAME index must fail; a valid MOVI in a neighboring ordinary
instruction slot must pass. Literal terminator/data padding and truncated inputs
remain hostile. Genuine NOP instructions remain legal; removed compiler padding
must not be confused with required alignment bytes outside executable code.

## Validation and continuation

Local checks: **34 passed** across the new source-bound linker replay (2), runner
contracts (6), compact producer/linker tests (9), entry/linker tests (11) and
output-retry checks (6). The latter replay the actual later P107 publication
sources through the current preprocessor and both compilers, retaining exhaustion,
retry and capacity-independence checks.
See [native output](COMPACT_EMISSION_REGRESSION_NATIVE.log). Rust compilation and
execution were left for the developer's Mac; these results do not claim a Rust
pass for the correction.

After extracting the correction into the current repository:

```sh
touch src/lib.rs
bash scripts/check-anka110-compact-runtime.sh --regression-fixes-only
```

The timestamp refresh makes Cargo reconsider sources restored from a ZIP. The
runner first performs native checks and resource preflight, builds the test
binary, then runs 33 short exact tests: the 16 original checks plus all 14 cheap
failing cases, a successful lifetime control and two complete-image loader/reuse
checks. It collects all failures in that independent regression group. If any
check fails, P107 is not started. A zero-test invocation cannot count as a pass.

Only after those checks pass does it run P107, including its real producer
construction, protected compilation and raw-address rejection. It skips the
separate seed, fixed-point-only, TC142 guest-only and full-suite selections;
P107 still performs its own required exact producer lineage checks.

Then run:

```sh
bash scripts/check-anka110-compact-runtime.sh --full-regression
```

Retain the new `result-regression-fixes-only.json`, `result-full-regression.json`
and logs with this source revision, alongside the earlier successful guest log.
Do not rerun the long separate guest suite solely to rediscover a fixture failure.
Changes to compiler production code would require reassessing that decision.

## Integration lesson

A format change must update the tests that construct or load its bytes, including
code-only fixtures with an otherwise empty current metadata trailer. Audit both
sides of every alignment distinction: four-byte instructions and relocations,
eight-byte data/metadata, sixteen-byte protected cells. Check all hostile cases
after the first failing assertion. A test that corrupts former padding can now
produce a valid instruction, so name and exercise the intended protection failure
instead of retaining an obsolete layout assumption.
