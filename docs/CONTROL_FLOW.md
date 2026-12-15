# TC138: remaining C control flow and expressions

**Laptop formal acceptance confirmed, 2026-12-14.**
Both compiler implementations have now passed the dedicated guest paths and exact
fixed point; the sole reported library failure passed a focused P107 rerun.
[Runtime scope](CONTROL_FLOW_RUNTIME.md) and [acceptance by run](CONTROL_FLOW_ACCEPTANCE.md)
are separate from the formal evidence below.
Eight positive/hostile pairs pass: **261 positive witnesses and 261 explicit
disproofs**, with **65 gate-runner tests**. The developer's
[laptop result](CONTROL_FLOW_LAPTOP_ACCEPTANCE.log) confirms the same counts,
with the gate-runner tests completing in 1.044 seconds. See also the original
[verification log](CONTROL_FLOW_KLEIS.log) and [case manifest](CONTROL_FLOW_CASES.json). No Rust build or guest test
was run in the delivery environment; runtime evidence comes from the developer's
laptop. Nano's measured status remains 26/45 paired probes
accepted and all 16 full units blocked by the missing target `dirent.h`.

The inspected source is `engingithub/anka` main
`c619a33cd300d0ad5f8407b94592b8598946f35b`, after the TC137 documentation audit.
This is one feature covering `for`, `do/while`, `switch`, `break`, `continue`,
`?:`, prefix/postfix `++` and `--`, and all ten compound assignments:
`+= -= *= /= %= <<= >>= &= ^= |=`. Comma-expression sequencing is included
because it is needed in ordinary loop clauses and conditional middle operands.
This does not introduce globals, callbacks, variadics, `goto`, nonlocal jumps,
VLAs, floating point, or C atomics.

## Contract groups

| Pair | Positive / hostile | What is checked |
|---|---:|---|
| `anka110_control_targets` | 35 / 35 | Nested break/continue destinations, independent switch-label ownership, function-local edges, scope exit, retired generations |
| `anka110_control_loops` | 34 / 34 | Small-step loop phases, omitted clauses, continue destinations, break/return/fault propagation, initializer scope |
| `anka110_control_switch` | 25 / 25 | Promotions, converted case collisions, default selection, dispatch, source-order fall-through, skipped initialization |
| `anka110_control_conditional` | 29 / 29 | Common types, selected-arm effects/faults, pointer/structure identity, null constants, comma sequencing |
| `anka110_control_updates` | 40 / 40 | Every compound operator, prefix/postfix values, narrowing, checked failures, exactly-once lvalue access, unsequenced conflicts |
| `anka110_control_pointers` | 29 / 29 | Typed scaled updates, negative counts, complete pointees, bounds, metadata, lifetime, one-past formation versus access |
| `anka110_control_resources` | 35 / 35 | Selected capacities, overflow-free admission, cumulative work, owner footprint, policy binding, publication refusal |
| `anka110_control_parsing` | 34 / 34 | Precedence and associativity, conditional-arm grammar, scalar conditions, integer switch types, modifiable update operands |

All definitions are axiom-free. Each positive assertion has a named hostile
negation. The gate requires every positive to pass and every hostile to receive
an explicit Z3 disproof. Unknown, timeout, import/parse error, missing evidence,
empty/duplicate witness sets and generic nonzero exits cannot count as success.

## Existing work reused

TC137 supplies integer widths/ranks, promotions, usual conversions, signed
checked arithmetic, unsigned wrapping and assignment conversion. TC138 calls
those definitions, including their PP136 arithmetic foundation. No second
division, shift, narrowing or overflow implementation is introduced.

CF119 supplies protected pointer values and access checks. TC134 and TC135
remain authoritative for object/view lifetime, typed cells, initialization and
aggregate copying. TC138 selects an existing pointer or typed structure snapshot;
selection cannot create authority. TC122 short-circuit behavior and existing
`if`/`while` must survive the later parser changes.

Current compiler integration points are `q47` (expressions), `q50` (statements),
`qtlocal` (declarations), `qvalue` and typed spill/load/store helpers in both
`userspace/system/compiler/ankacc2_stage3.c` and `ankacc2_abi2.c`. These were
the integration points used by the delivered implementation. Native bootstrap
and producer emission pass; real fixed-point and protected service execution
remain acceptance obligations.

## Decisions for lowering

Maintain independent destinations for break, continue and case ownership. A
switch within a loop replaces the break destination but retains the loop's
continue destination. A loop within a switch changes break/continue while
leaving case ownership with the enclosing switch. Save and restore complete
contexts at nesting boundaries.

Represent a loop as initializer, test, body and step blocks as applicable.
`continue` reaches the for-step or the while/do-test; break skips both.
The transition model describes one iteration step and composes without claiming
that an arbitrary C loop terminates. For-initializer locals survive continue
and retire on loop exit. Re-entered body objects need a fresh lifetime;
an earlier iteration's pointer must remain stale.

Switch dispatch uses one captured controller value. Duplicate labels must be
checked after conversion to the promoted controller type. Dispatch can enter
a deeper lexical body at a case label: that is distinct from a break/continue
edge that unwinds scopes. Entering at a label does not initialize declarations
whose initializers were skipped. Nested switches own separate case/default sets.

Cache the evaluated lvalue for an update, preserving its protected identity
across RHS calls and spills. Apply TC137 arithmetic, then destination conversion,
then one typed store. Postfix returns the saved old value; prefix and compound
assignment return the stored value. The result is not an assignable lvalue.
For a valid volatile update there is one observable load and one store, without
an atomic read-modify-write promise. C does not mandate left-to-right evaluation
between assignment operands; the eventual implementation may choose an order
but must preserve sequencing requirements and reject or otherwise diagnose
the selected protected profile's invalid/unsequenced cases.

On arithmetic or access failure, no target store is committed. Effects already
performed while evaluating operands remain performed. This contract does not
make an entire expression, loop body, or shared-memory operation transactional.

For pointer updates, the destination pointer cell and its pointee have separate
checks. A writable pointer variable may point to read-only objects. Addition
and subtraction preserve object identity, generation, bounds and rights. The
bounds must describe the authorized originating array/subobject, not a wider
allocation substituted by the compiler. Actual complete pointee size supplies
the stride, including structures larger than 16 bytes. Checked scaling and
offset arithmetic prevent wrap. One-past formation grants no dereference right.

Both conditional arms participate in static type checking. Runtime evaluation
selects only one; faults/effects in the other arm do not occur. Pointer results
retain the selected protected value with the permitted qualifier combination.
Structure results retain an existing typed snapshot subject to TC135
materialization. Null-pointer conversion requires the compiler's checked null
constant judgment, not merely an integer that happens to be zero at runtime.

## Resource preflight for implementation

The equations accept selected limits. Numbers in witnesses, such as nesting
256 and 1024, are test selections, **not hardcoded production defaults**.
The later implementation adds selected configuration keys and current request
transport; see [the exact policy and geometry](CONTROL_FLOW_RUNTIME.md#selected-limits-and-the-complete-request).

| Boundary | Existing policy / required accounting |
|---|---|
| Source producer and consumer | Preserve TC137 role-specific limits from `config/compiler-run.conf`, including the eight-byte envelope and actual page-rounded backing. Carry the same effective selection through bootstrap, Stage-3, ABI-2, loaders and service requests. |
| Control-context and expression stacks | Add explicit selected capacities and admission before growth. Do not hide recursion/stack limits in parser constants. Track the live nesting high-water mark. |
| Case tables and branch fixups | Charge complete TU allocations and all case-comparison work. Bind cases to their switch owner. Check signed instruction displacement range/alignment before encoding; a larger policy cannot enlarge an ISA field. |
| Output and temporary storage | Reserve emitted output, saved lvalues, typed spills, control metadata and scratch concurrently. Existing output limits remain independent of source limits. |
| Owner memory | Reuse TC137 footprint accounting. A released scope can reduce live storage, but does not refund work already spent. Report selected versus measured peak use. |
| Run budget and diagnostics | Preserve configured compile/link dispatch allowances and watchdogs. Exhaustion reports failure with phase/cursor/usage; it is not successful loop termination. |
| Publication | Unresolved labels, semantic failures, exhausted policy or policy substitution leave the previous published artifact intact. |

Representation bounds (bit width, instruction encoding, typed metadata), safety
conditions (authenticity, bounds, lifetime) and operator policy (source, nesting,
cases, fixups, output, work) are different classes. Configuration cannot waive
a safety condition or change an instruction's representation. Implementation
must measure bootstrap output, peak workspace and dispatches; native emission measurements
are recorded in the runtime preflight. Successful guest runs now record charged
scheduler dispatches and wall time; comprehensive peak-retained-memory profiling
remains future measurement. The formal evidence alone does not supply those results.

## Proof boundary and runtime acceptance obligations

The models operate on validated types, integer values, protected identities,
label targets and evaluation summaries. They do not parse C bytes or prove the
Rust/C compiler, machine decoder or fabric implementation correct. Trusted
inputs such as current authority, modifiable-lvalue evidence, type checking,
case uniqueness and resolved fixups must be computed by the relevant validator,
never accepted as unverified claims from guest C. `unique` in the switch fold
requires checking the new converted value against every previous case of that
switch. Labels must be unique and bound to real blocks in the same function.

Loop and case models use local transitions/folds, with concrete compositions
and several quantified laws. This is not a proof over every possible source
program or every arbitrarily long label sequence. The natural-number effect
counts are semantic observations; actual implementation storage and work remain
bounded by selected policy. Structure snapshot identities abstract TC135 values;
they are not a new serialized ABI or a license to copy pointer bits as bytes.

The implementation acceptance obligations cover both compiler paths and the
self-hosted fixed point. The accepted runtime suites are described separately
in the linked evidence; retain these concrete source behaviors as regression obligations:

- `for (int i=0; i<3; ++i) { if (i==1) continue; sum+=i; }` produces `sum=2`;
  a continue inside a nested switch still runs the for-step once.
- `do { ++i; continue; } while (i<3);` starting at zero finishes with three;
  a break before the test skips any test side effects.
- A default before a matching case does not override that case. Matching
  executes subsequent labels in source order until an actual control transfer.
  Converted duplicate values reject, including signed `-1` versus unsigned max.
- `a[i++] += f()` preserves the destination across the call, increments `i`
  once, and stores once. Prefix/postfix return values differ as specified.
- Every compound operator exercises mixed signedness, narrowing and its failure
  boundaries. Failure retains the destination and earlier operand effects.
- `0 ? 1/0 : 42` returns 42. An ill-typed dead arm still refuses compilation.
  Cover nested conditional/assignment/comma grouping and pointer results.
- Update a pointer to a structure larger than 16 bytes; form one-past, reject
  its dereference, move back, and reject updates with stale authority.
- Run exact-limit and deliberately undersized policies through actual
  producer/consumer paths, including large source and deep nesting. No silent
  retries with larger budgets or partial artifact publication.

Implementation acceptance and the reported regression closure are now recorded.
Refresh the nano audit next; advance its measurements only from actual results.
Required target headers, remaining declarators, globals/static storage,
callbacks/variadics and terminal/library integration remain separate work.

## Run the formal gate

```bash
bash scripts/check-anka110-control-flow.sh
```

Optional existing overrides are `KLEIS_BIN`, `KLEIS_ROOT` and
`KLEIS_TIMEOUT_SECS` (positive seconds per theory process). Default is 120 seconds
per file; no unlimited solver run is required. The gate runs Python tests and
Kleis only, with no Rust compilation.

An encountered direct-match evaluation diagnostic is retained separately in
[CONTROL_FLOW_KLEIS_NOTES.md](CONTROL_FLOW_KLEIS_NOTES.md). The failing diagnostic
is not included in the acceptance selector or default sweep.

Reference reviewed: WG14 [N3096](https://www.open-std.org/jtc1/sc22/wg14/www/docs/n3096.pdf),
sections 6.5.2.4, 6.5.3.1, 6.5.15–17, 6.8.4.2, 6.8.5 and 6.8.6. Anka's
checked integer and protected-pointer choices remain those already documented
in TC137 and the earlier protection contracts.
