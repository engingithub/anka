# TC140 final implementation acceptance — 2026-12-16

TC140 globals, static storage and linkage have passed both dedicated guest paths.
The developer's final Stage-3 run cleared the last known test blocker.
**Merge follow-up, 2026-12-16:** the developer confirmed TC140 merged into `main`.
This confirmation adds no new test run or inferred commit identifier; the
machine-readable acceptance record retains its original pre-merge scope.

The [complete latest laptop log](STATIC_STORAGE_ACCEPTANCE.log) and
[machine-readable evidence](STATIC_STORAGE_ACCEPTANCE.json) preserve the result.
The stored transcript removes trailing line whitespace only; original and stored
checksums are recorded.
The final documentation update changes no compiler, runtime, test or configuration
bytes. Rust builds and tests were run by the developer on macOS.

## Evidence by run

| Selection | Result | Rust elapsed / scope |
|---|---|---|
| Previously verified TC140 Kleis packet | 301 positive witnesses; 301 explicit hostile disproofs; 73 gate checks | Unchanged formal evidence |
| Latest native regression selection | 280 tests across 21 suites passed | Compiler/native diagnostics |
| Latest runner, linker-memory and watchdog Python checks | 8, 5 and 14 passed respectively | Separate suites |
| Latest resource preflight and incremental Rust build | Passed; build exit 0 | 0.168 s build watchdog |
| Latest protected-entry tests | 2 passed | 5.09 s; includes 40 execution cases across both compiler profiles |
| Latest Stage-3 guest suite | 1 passed; 21 source cases and four access controls | 288.34 s |
| Earlier ABI-2 service suite | 1 passed; 21 source cases and four access controls | 3,547.45 s |
| Earlier ordinary library sweep | 2,453 passed, six failed, 40 ignored | 2,339.93 s |
| Subsequent exact regression tests | Eight passed, closing all six failures and checking two adjacent consumers | 7.35 s, sum of focused Rust timings |

These are separate runs. The earlier ordinary suite was not rerun in full after
the six corrections; no new single-run full-suite pass is claimed. The
[focused regression record](STATIC_STORAGE_REGRESSION_ACCEPTANCE.md) identifies
every closed failure and the inspected source hashes. Relative to the ABI-2-passing
archive, runtime/compiler/configuration comparison found only three existing
Rust test-module changes; production code and selected policy were unchanged.
The latest supplied log is not treated as an embedded commit attestation.

## Final Stage-3 result

The selected `tc140_static_storage_stage3_guest` test passes all source contracts,
including external sharing, repeated static-local calls, escaping static-local
addresses, internal names, tentative definitions, constant aggregates, forward
references and self/mutual references. Invalid or unresolved definitions and
dynamic static initialization are rejected as required.

The four access controls admit literal reading and a one-past pointer returning
in bounds. They reject writes to read-only literal backing and dereferences of
one-past static pointers. The Rights and Bounds faults in those two negative
cases are expected acceptance results, not failing tests.

The exact compiler fixed point is preserved: CC2_1 and CC2_2 each have 764,936
code/backing bytes and entry 445,832. The test reports one passed, zero failed
and zero ignored, with watchdog exit 0.

## Scope after acceptance

Both compiler paths, AOM transport, guest linking, validation, publication and
protected per-instance loading implement the [TC140 scope](STATIC_STORAGE_RUNTIME.md).
Mutable static storage is private to an instance; typed references are initialized
under authority checks and retire with that instance. Selected linker-memory
geometry is checked and charged consistently through reservation and execution.

Nano remains a separate milestone. The [native audit](STATIC_STORAGE_NANO_AUDIT.md)
accepts 39/45 paired compiler probes; all 16 complete source units still stop at
missing `regex.h`. Continue pinned, AnkaCC-built target dependencies and measured
remaining C/runtime gaps. No complete nano build is claimed.
