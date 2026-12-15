# TC138 control flow and expressions: implementation and acceptance

2026-12-14. Both guest compilers implement this language group. All 14 Stage-3
cases and all 14 protected ABI-2 service cases passed, as did the exact CC2 fixed
point (637,312 code/backing bytes; entry 438,288). The earlier release-library
sweep recorded 2,428 passes, one P107 failure and 36 ignored. The corrected P107
now passes separately in 456.64 seconds, watchdog exit 0, and the selected wrapper
completed successfully. These separate runs close the reported regression; they
are not a new full-suite pass. [Final evidence and supplied excerpt](CONTROL_FLOW_ACCEPTANCE.md).

The delivery's expanded native harness recorded 142 checks in 14 suites; the
final fixture correction passed 23 relevant native checks. The initialization,
byte-register assertion and scope corrections are preserved as historical notes.
Their final accepted scope is summarized below. No Rust build/test was run in
the delivery environment. TC138 is ready for commit and PR. Nano's historical
26/45 probe result and 16 blocked full units have not yet been remeasured.
[Formal acceptance](CONTROL_FLOW.md) remains separate evidence.

## Implemented language behavior

Stage-3 and ABI-2 recognize `for`, `do/while`, `switch`, `break`, `continue`,
`?:`, prefix/postfix `++` and `--`, all ten compound assignments, and comma
expressions. Existing `if`, `while`, logical short circuit, comparisons,
subscripts and TC137 arithmetic remain in the same parser/lowering path.

- `for` supports declaration or expression initializers and omitted clauses.
  Continue runs its step; do/while continue runs its test; break skips both.
- Switch captures its promoted controller once, checks duplicate cases after
  conversion, supports default in any position and preserves fallthrough.
  Break, continue and case ownership have independent enclosing contexts.
- Conditional expressions type-check both arms and execute only the chosen arm.
  Integer conversions, qualified pointer/null choices, void and compatible
  structure snapshots use the existing type and protected-copy mechanisms.
- Updates cache the destination across calls, load once, apply TC137 arithmetic,
  convert to the destination type and store once. Postfix returns the old value.
  Pointer updates use complete pointee sizes, checked scaling and existing
  pointer instructions. An unsigned displacement above signed offset range
  cannot silently become a negative displacement.
- Comma and the conditional middle operand are sequenced full expressions;
  assignment remains right associative. `sizeof` and skipped conditional arms
  retain static checking without executing their updates.

The implementation chooses a deterministic operand order where C permits a
choice. A named-scalar effect summary diagnoses direct unsequenced conflicts,
including `i++ + i`, `i = i++`, `i += i++` and `f(i++, i++)`. It is **not a
complete pointer-alias or interprocedural effect analysis**: indirect aliases
and effects inside callees are not all diagnosed, and conservative summaries
can reject some otherwise sequenced nested assignments. Do not infer complete
C undefined-behavior detection from these checks. Dynamic memory accesses still
require current protection authority. General globals, indirect calls,
variadics, `goto`, VLAs and C atomics remain outside this delivery.

## Lexical lifetimes and initialization

Function frames still reserve their local slots once. A compiler-generated
block-entry prologue activates the locals declared in that block, advances each
slot's generation, removes old typed cells and resets initialization tracking.
Block exit retires those slots. Re-entry reuses the storage with new identities;
an escaped prior-iteration pointer never becomes current again. For-initializer
locals survive continue and retire when the loop exits. Return retains existing
whole-frame retirement. The outer function declaration list is compiled directly
and does not itself run this block-activation prologue: root scalar/pointer locals
retain R1 zero-fill behavior unless separately tracked. Arrays/structures use
aggregate registration as well. Do not infer universal uninitialized-read
detection from the nested-block checks.

The lowering uses syscall 33 modes 4 (activate) and 5 (retire). Its argument is a
local index in the suspended caller's validated frame manifest. The kernel checks
the exact saved syscall image, context, domain, call depth, scope, slot generation,
stack backing and authority. A raw guest address cannot select the storage.
The transition refuses generation exhaustion, insufficient selected tracking
budgets and overlapping pending memory transactions before changing the local
identity, payload or pointer cells. No ISA opcode is added.

The same generated calls occur inside the protected ABI-2 compiler. Its restricted
dispatcher admits precisely modes 4/5 and uses this existing handler; it does not
enter the general application syscall dispatcher. Unsupported compiler syscall
diagnostics retain the syscall number, mode and selector before termination.

Switch dispatch emits activation for scopes bypassed by jumping to a case label.
It does not run skipped initializers. Reads of a tracked but uninitialized local
are refused at Fabric precommit, including scalar and atomic reads. Physical zero
fill prevents disclosure; it does not constitute a C initializer. Break/continue
cleanup stubs are resolved after all declarations in their scopes are known.

Function finalization emits a terminal epilogue before recording the exclusive
frame end. Deferred block and switch branches therefore land inside the function.
Protected epilogues use the existing PUNFRAME/RET pair; bootstrap epilogues use
the existing stack/return restoration. Explicit return statements keep their own
epilogues. The validator still checks unreachable code, forbids branches to frame
entry/end, and requires RET as the last non-NOP instruction. The existing source
return check is retained; this does not prove that every source path returns a
value or define C's undefined non-void fallthrough behavior.

Initialization maps reuse TC135's configured object, tracked-byte, object-count
and scratch budgets. The active frame updates its retained slot identity; no
slot is allocated per iteration. Hidden compiler spills remain frame-local.
Structure conditional results use typed snapshots and cannot be assigned to or
addressed as source lvalues.

## Selected limits and the complete request

`config/compiler-run.conf` is now version 4, with 27 required keys. Select another
complete file with `ANKA_COMPILER_RUN_CONFIG`. Missing, duplicate, unknown,
nonpositive or unrepresentable selections fail admission. Existing source,
output, dispatch and bootstrap function/fixup selections remain independent.

| Key | Checked-in selection | Meaning |
|---|---:|---|
| `compile_dispatches` | 4,000,000,000 | Finite compiler execution allowance per construction; service job submissions remain separately bounded by this selection |
| `link_dispatches` | 4,000,000,000 | Independent linker execution allowance |
| `control_depth` | 256 | Live recursive statement/control depth |
| `expression_depth` | 256 | Live expression and integer-constant-expression depth |
| `case_labels` | 8,192 | Cumulative case records in one translation unit |
| `control_fixups` | 32,768 | Cumulative emitted control branch/fixup records |
| `control_work` | 10,000,000 | Cumulative case/effect comparison work; failed searches also spend it |
| `bootstrap_table_bytes` | 1,048,576 | Bootstrap table byte ceiling, within its mapped window |
| `bootstrap_aliases` / `bootstrap_locals` / `bootstrap_enums` | 256 / 2,048 / 1,024 | Selected bootstrap table counts |
| `workspace_bytes` | 1,048,576 | ABI-2 table workspace ceiling; the previous fixed 1 MiB ceiling is removed |
| `service_jobs` | 2 | Concurrent jobs; registry and retained job-table reservations follow the selection |
| `service_retries` | 8 | Selected service retry/attempt allowance |
| `service_cleanup_rounds` | 65,536 | Bounded cleanup/coordinator allowance |
| `service_provenance_objects` | 256 | Retained provenance-object admission |

The service's former independent one-billion-instruction ceiling now uses
`compile_dispatches`; its test submissions also read the selected realm's policy
instead of retaining a separate fixed `WORK` constant. Explicit small-work
refusal tests retain their small allowances. The older direct-producer/publication
test helpers also select compiler work from the configured policy and use its
cleanup-round allowance. Their final dispatch slice is shortened to the remaining
work. Allocation still needs actual owner/global funding.
Preprocessing, application execution, compiler execution and cleanup retain their
separate accounts; changing one selection does not grant the others.

The current protected compiler request is profile **4**, exactly **1,216 bytes**.
Older profiles are rejection fixtures, with no compatibility fallback. The
workspace-directory binding schema is version **2**. Its last word now carries
the selected directory byte ceiling; retries preserve that value instead of
resetting it to 1 MiB. Explicit callers can choose smaller directories/ceilings.
The loader and guest require the directory ceiling to fit the selected run policy.

| Request words | Contents |
|---|---|
| 96–127 | Canonical workspace directory; word 127 is its frozen byte ceiling |
| 128–132 | Existing structure geometry selection |
| 133–135 | Zero reserved words |
| 136–141 | Existing TC137 source-policy marker, version and four role ceilings |
| 142–143 | Zero reserved words |
| 144–145 | TC138 marker 138 and extension version 1 |
| 146–150 | Control depth, expression depth, case labels, fixups and work |
| 151 | Selected run-policy `workspace_bytes` |

Both C paths use the five control selections. Stage-3 receives trusted workspace
controls; ABI-2 reads them from the protected request. Fabric validates the exact
request against the host's selection. Publication binds the full run profile,
including bootstrap and service budgets, and the complete directory. Policy
substitution before execution, commit or receipt consumption is refused.

Statement/expression depth is live usage with a high-water mark. Case/fixup/work
usage is cumulative per translation unit. Metadata and spills consume the existing
bounded compiler arena in addition to emitted code. Error 34 means selected
control-resource exhaustion; 35 means an unencodable branch; 36 means an invalid
control/label; 37 means a diagnosed unsequenced named-object conflict. Existing
capacity/error protocols still refuse partial success and publication.

The B-format displacement is a signed **22-bit word offset**, relative to the
branch instruction, spanning -8,388,608 through +8,388,604 bytes. Compiler slots
remain eight bytes; actual emitted targets obey their slot alignment. Branch
patching validates emitted bounds and the selected output reservation before
reading or changing the patch slot. The older short-circuit helper now uses the
same ISA range and no independent 16 MiB end-position clamp.

Instruction displacements, frame immediates, packed type/count widths and actual
mapped address windows remain representation constraints. They are not enlarged
by selecting a larger budget. The service provenance arena still occupies its
existing mapped address window. Fixed scheduling/copy chunk sizes are not total
source or artifact limits. This is an audit of the changed compiler path, not a
claim that every unrelated resource constant in Anka has been removed.

## Evidence and laptop acceptance

The original [native log](CONTROL_FLOW_NATIVE.log) records **141 passing tests in 14 suites**.
The later [expanded harness](CONTROL_FLOW_LOCAL_INITIALIZATION_NATIVE.log) records
142; the final [scope correction](CONTROL_FLOW_P107_SCOPE_NATIVE.log) separately
records 23 relevant checks. The [final acceptance record](CONTROL_FLOW_ACCEPTANCE.md)
identifies the successful guest runs and regression continuation.
These run the actual compiler/linker C bodies in host diagnostic adapters, execute
scalar emitted-code probes, check both module paths, and compile/link every
shared guest acceptance source after passing its exact source-bundle bytes
through the actual preprocessing engine. Removing each fixture's final newline
is checked as a rejection, with no output. Exact and one-below-budget cases cover all five
control resources. A 4,096-record-per-table workspace crosses the former 1 MiB
cap under a larger selection and is rejected under the smaller selection.

[Resource preflight](CONTROL_FLOW_RESOURCE_PREFLIGHT.json) records source hashes,
source lengths, emitted module sizes, static frame counts and control usage for
the actual bootstrap/producer sources. A native call trace weighted by the actual
producer manifests measures 4,873 live frame-local identities for the complete
control-flow probe, plus five ABI identities; the selected compiler allowance is
16,384. This is diagnostic headroom, not a protected guest runtime measurement.
Reproduce it with
`python3 scripts/preflight-anka110-control-flow.py`. Static frame locals are not a measurement
of simultaneous runtime locals. Runtime dispatch counts, peak retained memory and
wall time require the real guest runs. The latest laptop transcript establishes
successful producer construction and linking after the
[budget correction](CONTROL_FLOW_EXECUTION_BUDGET.md). Preflight also inventories
the actual producer's emitted syscall sites and validates each literal lifetime
selector against its owning frame. This is not guest dispatcher execution.
Native self-source emission is not the self-hosted fixed-point proof.

The shared `userspace/bin/control_flow_probe.c` and dedicated Rust cases cover
combined syntax, pointer/structure values, skipped initialization, stale loop/body
pointers, checked update faults and one-past behavior. Focused Rust tests cover
slot generation exhaustion, initialization reset, denied transition preservation,
request geometry, workspace ceilings and policy substitution through publication.
A new non-ignored `tc138_compiled_backward_branches_follow_the_real_isa` test uses
the current guest compiler to emit a small compiler stub, decodes its branches
with Rust's actual ISA decoder, then executes it through the linked compiler
launcher. Its seal call selects the output object and propagates refusal. A native
fixture test executes that exact emitted source and checks syscall arguments,
the sentinel and both success/failure returns. The same Rust preflight now uses
that seed together with a CC_B-built preprocessor to preprocess all 14 exact
shared guest source bundles, compile the resulting bytes as protected
applications, validate the modules, link them and validate the closed programs.
It does not require preprocessed bytes to equal raw source: comment masking and
other authorized preprocessing transformations are legitimate.
It precedes the long fixed-point run under `--rust`. The native decoder
also reads the displacement width from `src/anka64/isa.rs`. Native preflight now
inspects all branches in the emitted Stage-3 self-source and ABI-2 producer code.
Strict per-frame branch and return checks cover both compilers' native application
output, all 175 producer frames and all 40 frames of the complete application.
Rust has not been compiled or executed in the delivery environment.

To reproduce the full acceptance from a checkout:

```bash
bash scripts/check-anka110-control-flow-runtime.sh --rust
```

It runs native preflight, watchdog tests, affected Rust components, the actual
Stage-3 fixed point and guest cases, the actual ABI-2 service cases, then the full
release library regression. It stops at the first failure. Logs are retained under
`target/control-flow-acceptance/`. Stage names, case progress and selected policies
are printed before lengthy work; existing watchdog/guest diagnostics remain active.
`ANKA_DEBUG_TIMEOUT_SECS` and `ANKA_PRODUCER_TIMEOUT_SECS` are configurable; this
acceptance wrapper defaults each phase to 900 seconds without changing production
instruction budgets.

`--stage3-only`, `--abi2-only` and `--regressions-only` select continuations; they
still run native preflight. Run without arguments for native checks only.
`--p107-only` runs the short Fabric lifetime test and the complete P107 regression.
The accepted continuations are recorded above; these commands are for reproduction,
not an outstanding acceptance request. ABI-2 builds its own authenticated lineage;
this continuation does not introduce a compiler cache or bypass it.
With the dispatcher correction, `--abi2-only` first runs the three
`tc138_compiler_lifetime_dispatch_` tests and stops immediately if one fails.
Terminal debug records include the compiler/linker allowance spent. These are
charged scheduler slices; the last slice can finish early, so they are not an
exact count of retired instructions. Compiler exhaustion also reports source
and output cursors, function count and compiler error state.

The previously accepted formal gate is `bash scripts/check-anka110-control-flow.sh`.
Guest acceptance is complete. Refresh the nano target audit and update G03 with its
actual measurements. Required headers, globals/static storage and callbacks remain
separate milestones.
