# TC139 laptop acceptance — 2026-12-15

**The reported TC139 regression blockers are closed.** The final P107 run passed
in **510.11 seconds**, with one test passed, zero failed and watchdog exit 0.
The supplied source archive matches the delivered fixture correction byte for
byte. [Evidence hashes](NANO_ADAPTERS_ACCEPTANCE.json) pin that source and the
uploaded log; [retained excerpts](NANO_ADAPTERS_ACCEPTANCE.log) record milestones
with original line numbers.

## Results by run

| Run | Result |
|---|---|
| Original focused Rust groups | TC139 10, interfaces 18, directories 13, linker 27, loader 13, publication 23 passed |
| Original TC139 Stage-3 guest suite | Passed in 279.41 s |
| Original TC139 ABI-2 service suite | Passed in 1527.63 s |
| Original full release library | 2,438 passed, 1 failed, 38 ignored in 1920.32 s |
| First P107 correction run | Passed the output-retry stage; stopped at obsolete TC124 array rejection in 471.87 s |
| Final native preflight on laptop | 262 tests in 19 suites passed |
| Final watchdog tests | 14 passed |
| Final Rust test compilation | Passed |
| Final P107 continuation | **1 passed, 0 failed in 510.11 s** |

The last row closes the sole test that failed in the earlier full-library run.
These are separate executions. The complete release-library suite was not
rerun after the corrections, and the dedicated TC139 guest suites belong to
their earlier recorded source revision. No merge is claimed here.

## What the successful P107 run checked

- The exact self-hosting fixed point: CC2_1 and CC2_2 both reported code/backing
  670792 and entry 440144.
- Three authorized output retries, cleanup and backing reuse, rejection of the
  old token, independent concurrent B progress, exact published AOM bytes and
  read-only receipts.
- The corrected TC124 matrix probe, legitimate malformed/type refusals, bounds,
  lifetime and repeated retained-image execution, followed by the remaining
  P107 arithmetic, pointer and typed-I/O checks.

The source-rejection diagnostics near the end are expected negative-test
results. The final test summary and watchdog exit establish the successful run.

## Corrections retained

The [output-scratch repair](NANO_ADAPTERS_OUTPUT_RETRY_FIX.md) preserves the
intentional 4 KiB initial output arena and asks the existing coordinator for
checked growth. The [fixture repair](NANO_ADAPTERS_ARRAY_FIX.md) accepts the
newly supported multidimensional declaration and retains a zero-inner-bound
negative case. Native preflight now reads all 54 shared rejection fixtures and
11 later P107 refusals directly from the Rust tests.

Both implementation fixes and their guards remain in the accepted source.
This acceptance packet changes documentation/evidence only; it does not change
compiler code, tests, policies, ISA, Fabric or directory/file operations.

## Scope and next work

The accepted implementation covers array declarators/public record compatibility
and protected path/directory streams through the existing DR132/GF130/FS129
operations. It does not complete every adapter described by the broader TC139
formal packet or establish a working nano build.

The current audit accepts 35/45 paired compiler probes and all 16 full nano
translation units stop at missing `regex.h`. Continue the real target-header and
runtime dependency work, with global/static storage and linkage on the compiler
roadmap. File streams, seek/metadata/error integration, callbacks, variadics and
the browser terminal remain open. **Truncation, atomic append and replacement
rename remain three distinct backend gaps.**
