# AnkaCC C23 conformance audit

**Decision — start an independent diagnostic baseline alongside nano.**
The first deliverable is a pinned inventory and a laptop report showing which
requirements AnkaCC can exercise, where each case first stops and whether
Stage-3 and ABI-2 agree. The harness and measurements are planned. No
external-suite pass rate or ISO conformance claim has been established.

GNU nano 9.3 on **both MCPUR2 and standalone QEMU** remains the
[delivery priority](NANO_MILESTONE_ROADMAP.md#nano-milestone-acceptance).
The audit feeds the existing [compiler gap inventory](C_COMPILER_CONVERGENCE.md#gap-inventory).
It has no separate TC number and adds no prerequisite to the nano milestone.

## First baseline

| Order | Work | Evidence needed to close the step |
|---|---|---|
| 1 | Pin GCC and winspool/stdtests. Inventory the C cases, their prerequisites and the relevant Anka headers. | Revisions, input hashes, license notes, selection rules, complete counts and explicit reasons for exclusions. |
| 2 | Review a small batch of positive and negative cases. Exercise preprocessing, compilation and header availability on the developer laptop. | For every selected case, an expected outcome, earliest failing stage, result from each applicable path and a replay command. |
| 3 | Expand to the remaining eligible cases. Link selected programs with ankald. | Counts by feature, stage and outcome, a list of unassessed cases, measured cost and reduced examples for discrepancies. |
| 4 | Promote representative runnable programs and confirmed defects to protected guest checks. | Observed behavior for runnable cases, rejection evidence for invalid cases and a regression for each implemented fix. |
| 5 | Add independent sources and port selected checks to each delivery machine. | Separate results for each suite and execution profile, with exact inputs and a comparison to the preceding baseline. |

Rerun affected groups when their compiler, headers, providers or policy
change. Refresh the wider baseline at compiler milestones. Keep the old and
new corpus revisions separate when updating a pin.

## Sources and pilot cases

Start with [GCC gcc.dg](https://github.com/gcc-mirror/gcc/tree/master/gcc/testsuite/gcc.dg).
Inventory `c23-*` and `c2x-*` at the selected revision, including referenced
files. Count what is present at that revision. Add selected C99, C11 and C17
controls so earlier language coverage remains visible. Record the intended
edition and dialect. An older-edition rejection expectation may no longer
apply to C23.

Use [winspool/stdtests](https://github.com/winspool/stdtests) for its
[header inventory](https://github.com/winspool/stdtests/blob/master/configure.ac).
Probe the C and POSIX lists separately through authorized Anka headers.
Report four distinct observations where applicable — a header resolves, its
declarations compile, its provider links and its functions behave as required.
The first observation alone establishes availability. Never let the laptop's
system headers or libraries supply a missing target dependency.

| Pilot | What to learn | Anka gap rows |
|---|---|---|
| GCC `c23-bool-1.c` and `c23-bool-2.c` | Can ankapp handle the Boolean conditions and macro checks? Can the rest of each program compile, link and execute? | CCG-02, 04, 11, 12, 15 |
| GCC `c23-static-assert-1.c` through `-4.c` | Pair valid and failed assertions for both spellings. Check the diagnostic reason and source location. | CCG-01, 05, 15 |
| GCC `c23-binary-constants-1.c` | Resolve its included C fixture and distinguish literal handling from the fixture's GNU type checks. | CCG-02, 03, 15 |
| Earlier C controls | Check promotions, qualifiers, tag compatibility, aggregate initialization, function pointers, inline linkage and control flow. | CCG-03 through 09 |
| stdtests C headers | Begin with `stdbool.h`, `stdint.h`, `stdckdint.h`, `uchar.h` and `wctype.h`. Track missing dependencies and absent declarations separately. | CCG-11, 15 |

**Example of a misleading failure.** GCC's
[Boolean keyword test](https://github.com/gcc-mirror/gcc/blob/master/gcc/testsuite/gcc.dg/c23-bool-2.c)
also uses `_Static_assert`, `_Generic`, `abort` and `exit`. If preprocessing
succeeds and compilation stops at a static assertion, record that stop.
Leave the later generic selection and execution unassessed. A smaller
Boolean probe can isolate the issue. Give it a separate identity and retain
the original result.

Next inventory `constexpr`, `typeof`, `typeof_unqual`, `nullptr`, `#embed`,
`_BitInt`, C23 tag rules and empty initialization. Map floating-point and
concurrency cases to CCG-10 and CCG-13. Track translation limits under
CCG-14. These are questions for the baseline. Prior Anka acceptance and
unmeasured feature predictions stay separate from upstream outcomes.

Later, add selected [Clang C tests](https://github.com/llvm/llvm-project/tree/main/clang/test/C)
and small [c-testsuite](https://github.com/c-testsuite/c-testsuite) programs.
The upstream links here are for discovery. Pin the exact commits before
measuring and cite immutable source links in each report.

## Harness and evidence

1. **Freeze the inputs.** Record the upstream commit, relative path, content
   digest, included fixtures, requested dialect and flags, target predicates,
   expected diagnostics and required stage. Review GCC's DejaGNU directives
   as data, including `dg-do`, `dg-options`, `dg-error`, `dg-warning`,
   skips and expected failures. Preserve conditional expectations. Route
   unsupported harness directives to review. Keep upstream inputs intact.
2. **Preprocess once per input identity.** Use the existing
   [ankapp adapter](../scripts/anka_preprocessing_native.py) with explicit
   bindings and predefines. Preserve the effective bytes, origin map and
   target header receipt. Record a preprocessing failure once and mark
   downstream stages unreached.
3. **Compare both AnkaCC paths.** Feed identical effective bytes to the
   [Stage-3 and ABI-2 adapters](../scripts/anka_regex_audit.py). Compare status,
   diagnostic class and origin, emitted size and full AOM bytes for the
   same target profile. Record the first differing byte and both digests.
   Preserve unexplained differences. Identical results can still be wrong.
4. **Link only applicable cases.** Use ankald with the selected target
   providers and entry contract. A compile-only unit can omit `main`.
   For link refusals check the reason and absence of a published image.
   An upstream run test remains open until its behavior is observed.
5. **Separate execution evidence.** Exercise selected programs in the
   hosted Anka guest. Keep MCPUR2 and standalone QEMU results independent
   under the [portability audit](ACCEPTANCE_PORTABILITY_AUDIT.md). Record
   actual exit status, output and faults against the case's expectation.
   Preserve the original oracle even when a separate Anka adapter is needed.

Keep compilation and tests on the developer laptop. The initial inventory
and native diagnostics require neither a Rust build nor a guest bootstrap.
Reuse native adapters across inputs with fresh per-case state. Replay
suspect differences in isolation. Record configurable source, workspace,
output, work, timeout and concurrency limits, plus observed time and peak
usage where available. Keep refusals visible. A larger-budget retry is a
separate result. Follow the [regression audit](REGRESSION_DEPENDENCY_AUDIT.md)
when scheduling expensive checks.

## Interpreting results

Record one outcome per applicable path and stage. Mark unattempted stages
explicitly. Track cross-path divergence separately so it cannot conceal
a defect common to both paths.

| Result | Required interpretation |
|---|---|
| `PASS` | All expectations for the reported scope were observed. |
| `EXPECTED_REJECTION` | The expected refusal occurred for the reviewed reason at the intended construct. |
| `FALSE_ACCEPTANCE` | A required diagnostic was confirmed absent, or an invalid operation was accepted contrary to the applicable contract. |
| `FALSE_REJECTION` | A supported, valid case was rejected after ruling out harness, target and budget issues. |
| `UNSUPPORTED_FEATURE` | A reduced example identifies a missing language or library capability. |
| `MISSING_DEPENDENCY` | A required header, fixture or provider is unavailable. |
| `PROTECTION_RESTRICTION` | A documented protection rule accounts for the departure. Keep any unmet ISO requirement visible. |
| `RESOURCE_LIMIT` | A named policy or representation bound stopped the case. Record the request and available capacity. |
| `HARNESS_INCOMPATIBLE` | The adapter cannot reproduce a required directive, compiler extension or observation. |
| `EXECUTION_PENDING` | A runnable case has reached compilation or linking and still needs execution. |
| `BEHAVIOR_MISMATCH` | The observed output, exit or fault differs from the defined expectation. |
| `REVIEW_REQUIRED` | The evidence cannot establish a verdict, including an ambiguous diagnostic, crash or timeout. |
| `COMPILER_DIVERGENCE` | Flag differing observations on equivalent inputs in addition to the individual results. |

A diagnostic requirement can be satisfied even if translation continues.
Record diagnostics independently from acceptance. A generic parser error
or an unrelated refusal cannot satisfy a negative test. If Anka exposes
too little information to establish the reason, retain the case for review.
Separate GCC-specific message wording from the standard's diagnostic duty.
Document target assumptions such as integer width, pointer representation,
hosted facilities and implementation-defined behavior.

## Reporting and priority

Publish a machine-readable case ledger and a short Markdown summary.
Record Anka revision and local changes, upstream revisions, tool identities,
profiles, input and artifact hashes, expected and observed outcomes, physical
source locations, timings and the exact replay invocation. Report inventory,
eligible, attempted, assessed and pending counts per stage. List skipped
cases and reasons, new failures, resolved failures and changed inputs.
Avoid a single conformance percentage across heterogeneous tests.

Review incorrect acceptance, miscompilation and path divergence first.
Reduce the example and identify the affected contract. A finding advances
the nano queue when the pinned GNU workload reproduces it. Other gaps
remain in the compiler roadmap. For example, the TC164 laptop native
replay reached `goto offsets_needed;` at `lib/regex_internal.c` line 328
on both paths. Isolate that construct before assigning a compiler change.
This observation alone leaves guest and delivery acceptance open.

The diagnostic inventory needs no new language semantics. A resulting
compiler or runtime change follows the [development methodology](DEVELOPMENT_METHODOLOGY.md),
including Kleis contracts before implementation, protected call and storage
invariants, both compiler paths and the exact compiler fixed point where
applicable. Keep the two generations' effective input, AOM bytes, linked
image, code size, literal boundary, entry and fresh publication evidence
intact. Never relax protection or normalize artifacts to improve a score.
