# TC145 adapter geometry and application trace handoff correction

**Accepted follow-up, 2026-12-22:** the final fixture, close-lifetime and workspace
corrections passed the focused, guest and ordinary regression selections. See
[TC145 acceptance](STDIO_FORMATTING_ACCEPTANCE.md). The results and continuation
commands below describe the earlier trace-handoff correction.

Follow-up: the next supplied laptop run built successfully and passed all trace
handoff, accounting and cleanup checks. Its sole remaining focused failure was
inside `fclose`, after the application starts. See `STDIO_FORMATTING_CLOSE_FIX.md`
for the subsequent library correction. The record below describes the preceding
trace patch and its original validation boundary.

## What the laptop run established

The supplied source archive exactly matches the preceding publication-fixture
correction. Cargo built successfully; twelve of fourteen focused cases passed.
The previous `CompilerImageTooLarge` failure is gone: every fixture has 360
code bytes plus its exact module payload, and the real guest linker accepted
all six modules in 20.847 seconds. The runner correctly withheld the expensive
fixed-point witness after collecting two independent failures.

| Failure | Concrete cause | Correction |
| --- | --- | --- |
| `tc145_publication_fixture_copies_literal_tails_and_preserves_return_authority`: `AdapterStateChanged` | The guest copied nine bytes correctly, but a nine-byte output is not an admissible AOM-sized, eight-byte-aligned prefix. | Use a genuine small AOM and the largest stdio AOM for positive protected tests. Keep nine-byte, undersized and misaligned output as explicit rejection cases. The native diagnostic still exercises byte-copy tails. |
| `tc145_native_modules_link_and_execute_with_fresh_protected_file_grants`: `Run(ResourceEnvelope)` | The linker completed with a transaction vector previously holding at least 150,323 records. Clearing a vector retains its allocation, so the old application reservation could not satisfy its 16,384-record bound. | Introduce a checked application phase handoff that replaces the completed history allocation with the selected application trace capacity. |

The second diagnosis follows the actual early-return path from the protected
runner through `prepare_application_run` to trace preparation. The log records
retained lengths, not vector capacity; it establishes a lower bound on that
capacity. This was a handoff refusal before the stdio probe executed, not an
observed stdio loop. The new diagnostic reports both old capacity and the
selected application record count.

## Policy and lifecycle

`trace_records` is an operator policy in `config/application-run.conf`, selected
through `ANKA_APPLICATION_RUN_CONFIG`. Its default remains 16,384. An omitted
optional key uses that documented default; zero, duplicate, malformed or
unrepresentable explicit values refuse. No budget is silently raised.

| Stage | Enforcement |
| --- | --- |
| Configuration and direct run preparation | Checked nonzero count and checked storage arithmetic before artifact placement. |
| Accounted publication and stored execution | Add the selected trace charge to the machine reservation before constructing the isolated realm; the existing owner/transient/global limits remain authoritative. |
| Application handoff | Require a quiescent CPU-only realm, no timer, no retained faults and no installed immutable compiler trace profile. Allocate replacement vectors before changing existing evidence. |
| Dispatch | Store the selected count in `ApplicationRunEnvelope`; use it for every trace collection and capacity check. |
| Failure | Preserve live work, fault evidence and transaction IDs on handoff refusal. Reclaim the transient supervisor/control placement and dynamic region if application admission fails. |

The additional charge is checked as
`trace_records * (size_of::<Transaction>() + 32) + size_of::<FaultRecord>()`.
The 32 bytes retain the existing conservative CPU payload allowance. The single
fault slot belongs to the existing stop-on-first-fault protocol. These layout
and protocol quantities are distinct from the configurable record count.
No host RSS claim is made. The existing nonheap allowance remains reserved for
other process and output staging.

The handoff does not alter memory contents, grants, generations, protected
pointer metadata or the monotonic transaction-ID counter. It refuses to
replace a compiler service's installed trace profile. It is not a general
purpose device-trace reset. The existing preprocessor path is unchanged.

The shared syscall tests and application-envelope fixtures now provide the
selected trace value. The job-integration source check uses the current call
signature. The runner preserves explicit configuration and Cargo-cache choices,
builds once, and checks all 21 exact focused names before the slow guest witness.

## Verification boundary

Executed for this correction:

- Five native publication-fixture diagnostics: passed.
- Ten acceptance-runner tests: passed.
- Job-integration source anchors: passed; these are source checks, not execution.
- Read-only stdio fixture freshness: passed. Both AnkaCC paths still emit the
  same six module byte sequences, and both native link orders pass.
- Existing application-run Kleis theory: 29 positive examples passed and all
  19 hostile examples explicitly disproved with the updated Kleis binary.
- Static checks: all 21 focused function names exist exactly once; all changed
  application-envelope callers and literals are updated; changed Python scripts
  parse with Python 3.9 grammar.

The application-run theory was not changed; its result verifies the existing
contract, not a Rust refinement proof for this patch. **No corrected Rust build,
focused Rust execution, exact guest compiler fixed point or full regression has
been run remotely. Those remain laptop acceptance requirements.**

No AnkaCC compiler, linker or preprocessor C source, generated AOM fixture,
ISA/metadata format or fixed-point comparator changed in this correction.
Exact `CC2_1 == CC2_2` AOM and image comparisons remain mandatory. The guest
witness must still compile all six modules using both guest compiler paths,
run fresh protected directory-backed launches, return 42 and release transient
storage.

The JSON companion records input hashes, changed source hashes, commands and
pending checks. The full supplied failure log and the local verification log
are retained alongside it. A passing result from an earlier overlay does not
certify these source bytes.

## Continue on the laptop

Apply this focused ZIP over the existing TC145 work, including the preceding
publication-fixture correction:

```bash
cd /Users/enginatik/git/cee/anka &&
unzip -o "$HOME/Downloads/anka110-stdio-trace-handoff-fix.zip" -d . &&
python3 scripts/test_anka110_stdio_runner.py &&
bash scripts/check-anka110-stdio-runtime.sh --guest-only
```

The runner refreshes compilation inputs for ZIP overlays; no manual `touch` is
needed. It stops before the slow guest witness if the build or any focused
prerequisite fails. After the complete guest witness succeeds, run
`bash scripts/check-anka110-stdio-runtime.sh --full-regression` once and retain
both result JSON files with this source revision.
