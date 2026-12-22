# Nano dependency audit: laptop verification after TC144

Verified 2026-12-21. The user supplied `results.json` from
`target/regex-audit/run-q236eb6b` in `results.json.zip` after running the refreshed
harness and pinned dependency audit on `main`.

**The laptop reproduces the recorded baseline.** All 191 input hashes, archive
pins, effective policies, package selections, preprocessing diagnostics, compiler
statuses/cursors, accepted artifact lengths/hashes, and compiler/preprocessor
resource counters agree. No unexpected semantic or resource difference remains.

## Evidence and scope

| Check | Result |
|---|---|
| Base commit on both hosts | `796765f53f39982bf286288305ea723692c2d913` |
| Source stability during each audit | True on both hosts |
| Recorded compiler/configuration/audit input hashes | 191/191 match |
| Selected policy hashes after normalizing repository roots | 5/5 match |
| Complete source inventory | 207 units; 143 stopped in PP136; 61 complete nonempty outputs; 3 empty under partial configuration |
| Reduced probes | 20 |
| Attempts through each native compiler | 81; statuses match between paths and hosts |
| Accepted complete units | 25 in each compiler |
| Accepted reduced probes | 10 in each compiler |
| Accepted artifact equality | All 35 pairs have identical lengths and SHA-256 values between paths and hosts |
| Resource refusals in the pinned source sweep | 0 |
| Harness checks, user-reported terminal transcript | 17 passed, 0 failed, 2.701 seconds |

The attachment contains the audit report; the harness count and elapsed time come
from the separate terminal transcript supplied by the user. This verification
compares existing evidence; it does not rerun the harness, native compilers,
Rust regression, guest execution or compiler fixed point.

The compared source revision and production-change inventory match. The laptop's
tracked changes additionally list the six README/roadmap files delivered with the
audit. That documentation-only difference is accounted for separately. No compiler,
Rust, ISA, fabric, dependency pin or resource-policy change was needed.

## Remaining blockers

| Source group | First concrete blocker |
|---|---|
| GNU regex from nano 9.3 | Missing authorized `<stdio.h>` in `lib/regex_internal.h:24` |
| All 16 nano editor units | Missing authorized `<signal.h>` in `src/definitions.h:64` |
| libiconv 1.19.1 | Generated `iconv.h` remains unresolved at the `USE_MBSTATE_T` choice |
| Gettext 1.0 / conditional support | Missing runtime/generated interfaces and the compiler diagnostics retained in the baseline ledger |

The five-fixed-argument, protected callback and variadic-declaration probes pass
on the laptop. Existing Unicode 17.0.0 port modules still compile through both
paths. Aggregate calls, selected remaining C forms, same-object pointer
operations and actual `realloc`/sorting/stdio services remain distinct work.
The full diagnostic ledger is unchanged; see
[NANO_DEPENDENCY_AUDIT.md](NANO_DEPENDENCY_AUDIT.md) and
[NANO_DEPENDENCY_AUDIT_RESULTS.md](NANO_DEPENDENCY_AUDIT_RESULTS.md).

The command's successful exit means diagnostics completed. Its `library builds
blocked` status remains accurate. This is native-adapter verification and does
not claim a complete dependency link or a guest-built nano.

## Laptop resource observations

The entire per-unit resource summary exactly matches the baseline. In particular:

| Resource | Observed maximum | Selected allowance |
|---|---:|---:|
| Expanded gettext archive | 247,291,870 bytes | 268,435,456 bytes (92.1% used) |
| Source bundle including predefines | 5,730,941 bytes | 8,388,608 bytes |
| PP136 workspace peak | 7,942,344 bytes | 33,554,432 bytes |
| PP136 work steps | 984,890 | 100,000,000 |
| Compiler input envelope | 54,769 bytes | 1,048,576 bytes |
| Accepted artifact, either compiler | 58,208 bytes | 1,048,576 bytes |
| Call validation steps, either compiler | 1,710 | 1,000,000 |

These observations end at each unit's first blocker. Backing reservations are
separate from live use, and final compiler output/scratch counters are not peaks.
No limit increase or resource-refusal workaround is required for this run.

The reported laptop environment is macOS 27.0.1 ARM64, Python 3.9.6 and Apple clang
21.0.0. Per-worker process observations are:

| Worker | Wall seconds | Reported high-water RSS bytes |
|---|---:|---:|
| gnu-gettext | 4.824 | 577,241,088 |
| gnu-libiconv | 1.560 | 150,994,944 |
| gnu-regex | 1.458 | 133,201,920 |
| gnu-unicode | 1.753 | 200,146,944 |
| nano-with-regex-header | 0.436 | 185,597,952 |
| probes | 0.856 | 103,153,664 |

The sum of worker wall times is **10.886 seconds**, with no worker approaching the
configured 180-second deadline. The largest reported process RSS is
**577,241,088 bytes** (gettext). Host RSS includes archive and process overhead and
may retain inherited pre-exec high-water values; it is not the compiler workspace
or a guest owner quota. It cannot be compared directly to the 16-MiB native
Stage-3 backing reservation. The worker-time sum excludes parent archive
validation and other orchestration. Differences from Linux host costs are
observations from different environments, not an Anka execution speedup claim.

## Comparison method and retained records

The comparison retains every source, policy, diagnostic, artifact and resource
field. It excludes only host platform/Python/compiler version, per-unit/per-compiler
elapsed time, the four recorded worker process-cost fields, and the separately
checked tracked-document list. Policy-file roots are normalized to `config/name`;
all five contents hashes must match. The resulting canonical JSON is identical.
The original reports remain intact so that host measurements are not lost.

[Raw laptop report](NANO_DEPENDENCY_AUDIT_LAPTOP_RESULTS.json) is the exact uploaded
JSON bytes. [Verification record](NANO_DEPENDENCY_AUDIT_LAPTOP_VERIFICATION.json)
records both raw report hashes, the normalization rules and the common canonical
hash. The earlier baseline verification remains the record of the original
refresh package; this documentation continuation adds the laptop record and a
link from the main audit summary.

No rerun is required for these documentation-only additions. The audit/harness
work is ready for its commit and PR. The next implementation target remains
protected stdio, checked formatting and truthful package configuration, with
Kleis contracts for new behavior and reuse of TC144 and GF130/DR132/FS129.
