# PP136 preprocessing implementation

**TH141 transport update:** [line control and retained source maps](TARGET_HEADERS_RUNTIME.md)
are now implemented and pass native checks. The current manifest is version 141,
result size 96 bytes and canonical bundle `TH141B1` with 21 policy fields. New
map/name buffers and retained copies are charged. Rust/guest acceptance for this
update remains pending; older accepted results below describe PP136.

2026-12-13: implementation supplied; native validation and the remaining P107
guest regression passed. The accepted Kleis contracts remain 235 positive
witnesses and 235 explicitly disproved hostile witnesses. Dedicated PP136
conformance/integration acceptance is recorded separately from these results.

The laptop rerun passed all 142 native checks and compiled the Rust library,
then refused the first CC_A bootstrap input with `SourceTooLarge` before guest
execution. The correction is recorded below; the subsequent P107 run executes
the corrected bootstrap and real self-hosted compiler lineage successfully.

The subsequent laptop library run reported **2407 passed, 1 failed, 31 ignored**
in 1156.41 seconds. The remaining test was
`p107_concrete_cc2_rebuild_runs_typed_pointer_and_rejects_raw_address`.
Source review found that its heap-return helper module lacked the required final
newline. Native execution of the actual preprocessing engine reproduces status 9
at byte 33 for the 34-byte helper. Adding the newline produces status 0 and
preserves all 35 source bytes. Only that fixture is corrected; the preprocessing
EOF rule and production ingestion remain unchanged. The focused laptop rerun
passed: **1 passed, 0 failed, 2438 filtered out, 262.86 seconds**, watchdog exit 0.
The supplied current archive contains exactly the four-file fixture correction
relative to the preceding archive; production code did not change between these
two regression runs. This closes the reported library regression failure across
two runs. It is not a new single-run result of 2408 passing tests; the original
31 ignored tests remain outside the default library sweep.

The supplied P107 transcript is
`test-output-anka110-preprocessing-p107-fixture-fix.txt`, SHA-256
`fa8632daa294a57fb86abf47ea88aad3f035400aca739f6d5aed6016a34c8b0a`.
It also records the new fixture preflight passing. The separate PP136 results were subsequently supplied by the developer from
`target/preprocessing-acceptance/guest.log` and `integration.log`: guest conformance
passed in **23.57 seconds**, and rebuild integration passed in **187.20 seconds**,
each with one test passed, zero failed and watchdog exit 0. Integration reports
an unchanged fixed point, Stage-3 = 42, ABI-2 = 42 and denied-header refusal.
These log tails establish the two dedicated results separately from P107;
no full transcript hash is inferred. PP136 was merged through
[PR #83](https://github.com/engingithub/anka/pull/83).

A new native check reads both module literals directly from the Rust fixture,
validates the exact source bundles, and confirms that removing either final
newline remains an error. It failed on the archived helper and passed after the
correction. All 18 checks in `test_anka110_preprocessing.py` pass after the fix.

## Implemented path

TC137 extends preprocessing-number tokenization to retain C23 digit separators,
including through macro expansion, stringizing and token pasting. The `#if`
integer decoder accepts binary literals and validates separators between digits
of the selected base. Tokenization does not authorize a malformed integer: the
expression or C decoder still rejects it. The native checks now preprocess the
exact TC137 guest sources before invoking either C compiler. A separate guest
preflight exercises this boundary before the full compiler fixed point; it
passed on the laptop in 5.83 seconds. The dedicated Stage-3/service runs and final
P107 continuation also passed. See
[the TC137 correction record](TYPES_INTEGERS_RUNTIME.md#tc137-integer-tokens-across-preprocessing).
EOF, header authority, resource policy and failure-publication rules are unchanged.

`userspace/system/compiler/ankapp.c` now implements the selected profile in
[PREPROCESSING.md](PREPROCESSING.md). The host supplies immutable bytes, explicit
header bindings and resource policy. All source interpretation remains in the
guest C program. There is no host preprocessing fallback.

1. Normalize LF/CRLF and remove backslash-newline pairs before the existing
   TC120 comment DFA. Retain physical source offsets for first-error diagnostics.
   Reject bare CR, NUL, incomplete tokens and missing terminal newline.
2. Tokenize once per member and process original directives. Implement
   `if`, `ifdef`, `ifndef`, `elif`, `else`, `endif`, `define`, `undef`, `include`
   and `error`. Each included file must balance its own conditional frames.
3. Expand object/function/variadic macros with argument prescan, token-local hide
   sets, rescanning across replacement boundaries, stringizing, token pasting
   and placemarkers. Serialization preserves token boundaries. Generated `#`
   tokens cannot become directives.
4. Evaluate controlling expressions with signed/unsigned 64-bit values,
   precedence, `defined`, short-circuit selection and checked signed arithmetic.
   Unevaluated arithmetic cannot fault, but malformed syntax is still rejected.
5. Resolve only exact `(requester, delimiter, spelling)` bindings. Macro-produced
   header names acquire no authority. Spaces inside angle names are preserved;
   there is no path normalization, host directory lookup or ambient system include.
6. Publish effective source only after ordinary successful exit, valid result
   geometry and unchanged sealed inputs. Failed attempts return no source/AOM.

The active extended CC_B now parses `/` and `%` and emits the existing checked
CPU instructions (opcodes 12/13). The frozen bootstrap construction source is
unchanged. Unsigned preprocessing division uses signed hardware division with
a bounded correction for high-bit operands; it is not a software long divider.

The enlarged preprocessor is built with the existing extended output arena.
Its immutable manifest ABI anchor moves to `0x100000`; host transport, guest C
and hand-written transport probes agree. This is a layout boundary, not an
operational source/output budget. Image overlap is rejected before boot.

## CC_A bootstrap source correction

The generated extended CC_B source is 20,601 bytes. The old seed admitted only
20,472 payload bytes (`SOURCE_SIZE=20480`, less its eight-byte length envelope).
The native checks had entered at CC_B and missed this preceding CC_A edge.
Both the host admission guard and the active seed's source setup now use the
selected controls. Increasing a host guard alone would have left the seed
reading the old address and enforcing the old size.

The PP136 correction introduced version 2 of `config/compiler-run.conf`, with
five required keys and a 128-KiB bootstrap input ceiling. TC137 has since replaced
that profile with version 3 and thirteen required keys, including source limits
for each compiler role. Current defaults and migration requirements are in
[TYPES_INTEGERS_RUNTIME.md](TYPES_INTEGERS_RUNTIME.md).
`ANKA_COMPILER_RUN_CONFIG` selects a complete file. Admission reports the required
bytes and selected ceiling before constructing CC_A.

The backing reservation is page-rounded from actual input length. Larger input
is placed after the output arena, independently of code, tables, stack and trap
regions, and both parent and child receive that same mapping. Workspace words
68488/68496 carry its base and bounded payload size to the active seed, including
when a small source stays at the original address. The frozen historical AST
and canonical source witnesses retain their original construction. Existing
downstream compiler profiles and physical/virtual placement checks still apply;
the new ceiling is not an automatic memory grant or a change to those profiles.

The `pp136_bootstrap_` preflight validates the actual generated constructor and
selected policy, executes the real seed on a small program at the old boundary
and beyond 64 KiB, compares emitted bytes, and checks refusal of an undersized
ceiling before execution. It runs before both long guest witnesses.

After this correction, 32 focused native checks passed: bootstrap comparisons
(6), complete-source parser/emitter (5), symbols (3), tables (10), and output
bounds (8). No Rust build or guest test was run in the delivery environment.

## One selected policy

[config/preprocessing.conf](../config/preprocessing.conf) supplies defaults.
`ANKA_PREPROCESSING_CONFIG` selects a complete replacement policy file.
`ANKA_PP_<UPPERCASE_KEY>` overrides an individual field. The native diagnostic
adapter and Rust bundle construction use the same keys and validation rules.
Invalid, missing, duplicate, zero and unrepresentable settings are refused.
The selected values are frozen in the immutable bundle, not reread mid-job.

| Key | Default | Resource |
|---|---:|---|
| `source_bytes` | 8388608 | Aggregate immutable source bytes per bundle |
| `output_bytes` | 8388608 | Maximum effective-source reservation |
| `workspace_bytes` | 33554432 | Per-TU arena for normalized bytes, offsets, tokens and macros |
| `token_bytes` | 1048576 | Maximum single token spelling |
| `macro_count` | 4096 | Simultaneously active macro definitions |
| `parameter_count` | 256 | Parameters per function macro |
| `include_depth` | 128 | Active file frames, including the root |
| `conditional_depth` | 256 | Conditional frames per file |
| `expansion_depth` | 128 | Macro expansion/prescan depth |
| `work_steps` | 100000000 | Cumulative semantic work across output retries |
| `member_count` | 1024 | Bundle members |
| `binding_count` | 16384 | Explicit authorized header bindings |
| `name_bytes` | 4096 | Member/binding spelling bytes |
| `stack_bytes` | 262144 | Guest stack backing |
| `virtual_bytes` | 268435456 | Transport address/physical reservation ceiling |
| `quantum` | 100000 | Maximum dispatched instructions charged per round |
| `dispatch_steps` | 32000000000 | Shared instruction budget across output retries |
| `call_depth` | 4096 | Restricted CPU return-stack capacity |
| `trace_slice` | 256 | CPU steps before bounded trace disposal |

TC137 increases the default instruction allowance for its one-MiB service-source
witness, which needs six preprocessing attempts as the output reservation grows.
The smaller laptop trace and native retry measurements motivating that selection
are recorded in [TYPES_INTEGERS_RUNTIME.md](TYPES_INTEGERS_RUNTIME.md#large-source-launcher-correction-and-service-budget-audit).
The estimate is not guest acceptance. Explicit policy/environment selections
still apply, and retries share their remaining fuel. Test diagnostics report
per-attempt dispatched instructions, semantic work and peak arena use separately.

Memory is reserved from checked actual geometry before constructing the guest
machine: image, manifest, members, output, workspace, stack and trap region.
Accounted compiler-service preprocessing reserves a conservative shared quota
covering the machine, call/trace capacity, metadata and staging copies before
allocation. That charge survives retries and is released after transport teardown.
The effective-source input obtains its own charge before staging is released.

Live arena bytes and cumulative work are distinct. Normal-text expansion scratch
is reclaimed after emission; cached member tokens and macro records remain in
the bounded per-TU arena until teardown. `undef` reduces active definition count
but does not refund the arena record. Both instruction fuel and semantic work
remain spent when an output-capacity retry starts. Syntax, authority and other
resource failures never authorize retry. Word backing is padded independently of
the exact selected output-byte capacity.

`SourceBundle::authorized` accepts a selected policy, exact binding list and an
optional predefines member. Predefines are processed first and protected against
redefinition/undefinition. `SourceBundle::new` materializes the established quoted
exact-member-name interface for every requester; it grants no angle headers.
Large/restricted bundles should supply explicit bindings rather than an all-pairs
list. Duplicate binding keys are rejected. Canonical publication bytes now include
all 21 policy fields, bindings and the predefines selection (`TH141B1`). Stage-3
receipts retain the complete immutable bundle; ordinary ABI-2 publication seals
its canonical bytes.

The service also reserves the exact canonical-bundle staging size before
serialization and refunds that reservation after sealing or failure. Larger
binding manifests are not hidden inside the old fixed 1-MiB staging allowance.

These limits cover preprocessing. TC137 migrated the downstream Stage-3 adapter
and ABI-2 source directory from their fixed 64-KiB/one-MiB envelopes to the
role-specific source ceilings in `config/compiler-run.conf`. The complete selected
source policy travels through loading and publication. A larger preprocessing
policy alone does not enlarge those consumers; coherent compiler selections are
also required. There is no truncation or implicit host repair.

## Diagnostics and deliberate exclusions

| Status | Meaning |
|---:|---|
| 1 | Invalid manifest |
| 2 / 3 | Missing/unauthorized binding / ambiguous binding |
| 5 / 6 | Include depth / unsupported directive |
| 7 / 8 / 9 | Output capacity / header syntax / lexical or EOF error |
| 10 / 11 / 12 / 13 | Conditional / expression / macro / paste error |
| 14 / 15 / 16 | Workspace / semantic work / token spelling exhausted |
| 17 / 18 / 19 / 20 | Macro count / parameters / conditionals / expansion depth |
| 22 | Active `#error` |
| 24 | TH141 malformed active `#line` |
| 25 / 26 / 27 | Location-record budget / logical-name budget / location overflow |

The result records first-error member and physical byte offset, output length,
semantic work and arena peak. Partial output is diagnostic only. The existing
execution watchdog records phase, process state and PC, with configurable silence,
startup and phase deadlines. A timeout is not itself evidence of an infinite loop.

This selected profile does not claim complete ISO preprocessing. Dynamic standard
date/time predefines, pragmas, trigraphs,
digraphs, UCN identifiers, GNU variadic extensions and C23 `__VA_OPT__` are not
implemented. Selected predefined names must be supplied explicitly. Controlling
character constants use the selected ASCII escape profile; ordinary UTF-8 string
bytes are retained for the later C literal decoder.

Existing complete in-memory test programs and the hosted boot source generator
now include their required final newline. Negative EOF fixtures remain negative.
No production ingestion path appends missing bytes to user source.

## Evidence and laptop acceptance

[Native validation record](PREPROCESSING_NATIVE.log): 142 Python checks pass,
including all 30 independently specified source cases, arithmetic boundaries,
authority/refusal cases, configured resource failures and complete compiler-source
byte equality. The actual extended CC_B parser/emitter compiles the complete
preprocessor source natively. These checks do not execute the emitted Anka code.
The generated Rust case table compares guest output with native byte oracles;
its generator first checks the independent token/error expectations.

The rerun of all 16 unmodified nano 9.3 editor units advances past
`#ifdef HAVE_CONFIG_H`. With explicit build intent `HAVE_CONFIG_H=1`, the first
blocker is now `src/definitions.h:23`, `#include <config.h>` (status 2): no Anka
target configuration header has been supplied. No host config or stub was used.
[Per-unit report](NANO_BUILD_BASELINE_RESULTS.md).

Run the default native checks without Rust:

```bash
bash scripts/check-anka110-preprocessing-runtime.sh
```

Complete laptop acceptance runs native checks, both ignored guest witnesses,
and the release library regressions once:

```bash
bash scripts/check-anka110-preprocessing-runtime.sh --rust
```

`--guest-only` runs the actual CC_B-to-ankapp 30-case conformance witness;
`--integration-only` runs the complete fixed point, protected Stage-3 exit 42,
ordinary ABI-2 publication/link/exit 42, and unauthorized-header refusal.
After the reported 2407-pass library run, rerun just the remaining P107 test:

```bash
bash scripts/check-anka110-preprocessing-runtime.sh --p107-only
```

This first runs the fast two-module fixture check, then the exact P107 guest
regression under the watchdog. It retains the selected Cargo build directory,
records `target/preprocessing-acceptance/p107-regression.log`, and does not
repeat the separate conformance/integration witnesses or full library suite.
P107 still constructs and verifies its own real compiler lineage.

If the 142 native checks already passed, continue at the new seed preflight,
then run both guest witnesses and the release library regressions without
repeating the native prefix:

```bash
bash scripts/check-anka110-preprocessing-runtime.sh --resume
```

Logs are written under `target/preprocessing-acceptance/`. Existing
`ANKA_DEBUG_*`, compiler-run and application-run settings remain selectable.
`CARGO_TARGET_DIR` is preserved when already set; otherwise it defaults to
`target/preprocessing-build`. The seed preflight has its own
`bootstrap-source.log`, followed by the existing guest/integration/regression logs.
The accepted Kleis gate is `bash scripts/check-anka110-preprocessing.sh`.

No Rust build/test was run in the delivery environment. The laptop evidence above
closes the P107 regression. Keep the two explicitly selected PP136 guest results
with the acceptance record before declaring the complete feature accepted.
