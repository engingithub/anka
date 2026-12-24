# TC156 — protected scalar bit-fields

2026-12-24. The formal checkpoint below remains the contract for the nano milestone. It did not change compiler, loader, kernel, ISA, target-header or default-policy implementation. See [the separate TC156 runtime candidate](BIT_FIELDS_RUNTIME.md) for implementation, diagnostics, limitations and laptop acceptance.

## Why this is next

The [PP136 workspace investigation](PP136_WORKSPACE_INVESTIGATION.md) has
already distinguished resource refusal from a language blocker. At explicitly
selected 64 MiB workspace, 393,216 TH141 map records and a separate 2 MiB
source diagnostic envelope, PP136 emits the complete 1,111,669-byte GNU regex
translation unit. Both existing AnkaCC paths stop at status 10 on
`unsigned can_be_null : 1;` (pinned nano-9.3 `lib/regex.h:446`, macro name
`__REPB_PREFIX(can_be_null)` before preprocessing). The original smaller
policies remain unchanged. The enlarged profiles are diagnostic choices,
not new mandatory defaults or proof of guest admission.

The [archive inventory](BIT_FIELDS_SOURCE_INVENTORY.json) verifies the exact
locked nano/gettext/libiconv archives before scanning selected C source and
header prefixes. It is a lexical candidate inventory across inactive as
well as active branches; it is not a C parser, an exhaustive bit-field
inventory or a replacement for the fresh effective-source audit. Important
pinned examples:

| Source | Representative fields |
| --- | --- |
| nano `lib/regex.h:446–475` | Seven flags: widths 1, 2, 1, 1, 1, 1, 1 |
| nano `lib/regex_internal.h:334,367–374,536,673` | Unsigned widths 1, 10, 4, flags beside an existing union and protected pointers |
| libiconv `lib/vietcomb.h:260` | `unsigned int base : 12; int comb1 : 4;` |
| libiconv `lib/cp1255.h:98` | `int comb1 : 8; signed int comb2 : 8;` |
| gettext Unicode header templates | Narrow flag/code fields; exact-width aliases only if the selected TC152 target actually provides them |

The `re_token_type_t type : 8` enum-typed GNU/Clang extension at
`regex_internal.h:363` is guarded by a GNU/Clang non-strict-ANSI condition;
the alternate declaration is an ordinary enum field. Do not emulate a
host compiler identity to select an unsupported extension. The TC156
contract does not invent an exact `uint32_t` on an ABI without that kind.
Constant-width macros require PP136 and the existing TC137 checked
integer-constant-expression evaluator.

## Selected Anka C23 profile

TC156 extends TC135 aggregate layouts and TC137 integer semantics; it
does not replace them. The following implementation-defined choices are
explicit Anka target policy, not GNU, LP64, SysV or host C layout promises.

- Allowed base kinds are TC137 canonical integer types: `_Bool`, char
  variants, short, int, long, long long and their unsigned peers; typedefs
  resolve to the canonical type. Plain int is signed. The existing plain
  char unsignedness, integer widths, ranks and representations are unchanged.
  Qualifiers are const/volatile as already normalized by TC137. Atomic,
  pointer, enum-extension, floating, aggregate and unsupported bit-precise
  types are refused.
- Width is a checked nonnegative integral constant expression of at most
  the base type's **value width**. Zero is legal only when unnamed.
  Named fields are unique under the existing member-name checks.
  A bit-field is not a separately addressable object: direct address-of,
  sizeof, offsetof and typeof of a bit-field are refused. The enclosing
  aggregate remains addressable, and its sizeof, arrays and pointer
  strides use its checked complete layout.
- Allocation unit size/alignment is the existing scalar storage byte
  size: 1 for char/bool, 2 for short, 8 for int/long/long long.
  Low-order to high-order bits in little-endian storage. A complete unit
  is reserved once. Adjacent fields with the same integer rank and
  storage size (including signed/unsigned peers) share it when all bits fit.
  No crossing or coalescing across a different rank, ordinary member,
  zero-width barrier or aggregate boundary. Unnamed nonzero fields
  consume space but are not values. An unnamed zero-width field closes
  the pack and aligns the next offset to its base alignment. It creates
  no unit or value. The existing aggregate finish rule additionally
  requires a named member; a record consisting entirely of unnamed
  fields is not admitted. All alignment and tail padding are checked.
- Extraction sign-extends signed fields from their field width, not the
  base storage width; unsigned extraction zero-extends. Store truncates
  to the low width bits, with two's-complement narrow signed conversion
  (selected implementation-defined conversion); bool converts nonzero
  to 1. Integer promotions follow TC137 with a narrow unsigned int
  promoted to int when representable; full-width unsigned int remains
  unsigned. The formal expression-result projection is the resulting
  integer value in its promoted kind for consuming arithmetic. It does
  not decide additional C type-introspection rules on expressions.
  Arithmetic is evaluated in the promoted/common type before narrowing.
  Signed arithmetic overflow, invalid shifts and divide-by-zero are
  still refused. Small signed narrow conversion does not authorize
  signed arithmetic overflow.

## Protected access and effects

A descriptor gives kind, whole-unit offset, shift, width and qualifiers.
It is never an address, independent lifetime, capability, or grant.
A compiler-private unit view is checked using the existing TC135
`sg_member` / CF119 `cp_live`. It binds the full 256-bit backing identity,
generation, scope, extent, parent bounds, rights, current authority and
verified typed layout. Both base and final unit alignment must be
provided by a valid aggregate layout; the final unit start is checked.
The full unit, not just the bit range touched, must be plain storage:
no overlapping live, stale, inactive or partially intersecting protected
pointer cell or reference. This classification is trusted runtime/loader
evidence, not a bit-field guest assertion. Do not create public pointer
views or use an integer cast or byte copy to circumvent those checks.

A read requires read authority, a masked write requires both read and
write authority, even for width 64. A write merges with the current
unit: `(old & ~mask) | ((new << shift) & mask)`, using the special
full-width mask. No adjacent field, unnamed bit, padding bit or protected
cell is modified by a bit-field store. Const fields are not modifiable
except through a trusted authorized fresh-object initialization path;
the initialization flag is not user-forgeable. Read-only containing
authority cannot be bypassed. A union read requires current alternative
or the validated TC142 common-initial-sequence condition (including member
widths); writes require the current typed alternative. Switching an
alternative must use TC142's typed invalidation/transition machinery,
never an overlapping plain write. Direct union bit-field alternatives,
packing pragmas/attributes, enum bit-field extensions, atomic bit-fields,
and new by-value aggregate ABI support remain separate, source-driven
work. Nested **struct** fields in active union alternatives are covered.

The semantic `BFWord` initialization mask distinguishes an initialized
field from raw storage bits. It is an abstract proof observation, not a
proposal for a new pointer tag, guest-visible bitmap or a requirement to
add hardware state. Reading an uninitialized field cannot yield a valid
C value; neighboring initializedness cannot be inferred from a write.
A simple assignment may initialize an uninitialized field without
interpreting the other bits as C values. Compound and post-update must
obtain a valid old field value before arithmetic.

At the expression boundary the base and RHS are evaluated at most once;
the selected witness form counts one base and one already evaluated RHS
for an assignment/update, one base and no RHS for a read. This is a
contract on allowed completed operand evaluations, not a new forced
evaluation order for C operands. One validated allocation-unit load
(for preservation) and one checked store on success; a read has one
load and no store. Volatile uses the same exact count; deriving the
result from the committed word is not a second load. Before a store
the exact unit and current authority must be revalidated and serialized
custody must hold across the RMW. The observed source word must remain
current under that custody. A denied preflight has no load or store;
arithmetic/late-commit refusal has no store or committed destination
change, retaining already completed operand effects. No promise of
arbitrary C concurrent atomicity or rollback of effects completed
outside this boundary. Runtime must demonstrate this with the existing
protected operations or explicitly establish a missing contract before
requesting any architecture change.

## Aggregate, loader and fixed-point contract

Use the existing TC135 declaration order, named-leaf rules and checked
copy ranges, typed initialization and assignment. Omitted named
bit-fields are zero in a brace initializer; an automatic uninitialized
object is not implicitly initialized. A validated plain-unit copy
selects only named-field masks and requires their source bits
initialized. Padding and unnamed bits in the destination are retained.
A source with an indeterminate named leaf is refused under the existing
TC135 typed-copy requirement. The whole typed plan requires TC135
compatible types, valid source and destination, same-backing overlap
rules, reserved resources and serialized commit: pointer leaves use
the existing typed transfer, including original pointee identity,
generation and lifetime. Equal total sizeof is not type equivalence.
TC142 union active state and switch rules are unchanged.

Both AnkaCC paths must produce exact canonical descriptors distinguishing
ordinary members and bit-fields, type identity, member identity/order,
offset, bit shift, width, qualifiers and the selected packing order.
Unit shape and overlap with protected cells must be validated before
publication. Unnamed fields/barriers contribute to geometry, not named
leaf value count. Complete cross-module definitions must match exactly
with the existing opaque-type and pairwise closure rules. No wire
identifier, type number or metadata record size is allocated by Kleis.
At runtime choose and document a compatible versioned extension or fail
closed; unknown feature/version, incomplete plan, mismatched descriptors,
bad relocation, or embedded live grant must refuse via existing
publication mechanisms. Preserve all existing ordinary scalar, pointer,
aggregate and by-value call restrictions; no ABI migration by accident.
Exact compiler fixed-point acceptance requires byte-for-byte equality
of producer AOM and linked image through the current convergence route,
not equivalence by hash alone. It is pending until runtime work.

## Resource policy

Every operational ceiling is selected: declaration/field count, object
bytes, output and descriptor bytes, source/PP136 workspace/location
records, compiler/loader limits, staging/live peak, job count, work and
acceptance timeout. Existing wire/representation ceilings are independent
of operational policy; larger policy cannot enlarge a representation.
Check arithmetic before addition/alignment/multiplication, reserve
before modifying, reject without publication on refusal, release
exactly owned reservation at teardown. One physical allocation unit is
not one allocation per field. Witness values (e.g. 128 bytes) are
fixtures, not defaults. The 64-bit unit size is a consequence of the
existing integer ABI, not an operational resource budget.

## Gate and next acceptance

Run `bash scripts/check-anka110-bit-fields.sh` using the corrected
exact-integer Kleis CLI. Independent Python oracles and generated paired
assertions cover eight families. Solver evidence must be complete and
hostile witnesses explicitly disproved; no axioms or assumptions or
uncertain results count as accepted. [Transitive predecessor and immutable
source pins](BIT_FIELDS_PREDECESSORS.json) distinguish exact formal
dependencies from historical production observations.

The formal checkpoint specified the next step: implement the checked declaration/layout/value/access paths in both
AnkaCC producers and loader as required, without altering predecessor
schemas silently. Use focused native tests of layout against the selected
profile (not host layout), mixed struct/union/pointer fixtures, both guest
paths, hostile protection tests, resource refusals and reclaimed storage,
and the exact compiler fixed point. Because layout/pointer checking is a
broad-impact change, decide full regression under the documented
change-impact methodology. Then rerun the pinned dependency audit with
explicit configurable diagnostic policy; do not forecast a blocker that
the actual compiler has not reached. Actual dependency linking, NLS,
curses and interactive nano remain separate.

### Formal results

| Family | Positive | Hostile explicitly disproved |
| --- | ---: | ---: |
| Types and declarations | 97 | 97 |
| Layout | 123 | 123 |
| Values and masks | 44 | 44 |
| Whole-unit authority | 53 | 53 |
| Expression effects | 10 | 10 |
| Aggregates and initialization | 32 | 32 |
| Module metadata | 22 | 22 |
| Resources | 28 | 28 |
| **Total** | **409** | **409** |

The final [Kleis log](BIT_FIELDS_KLEIS.log) contains the complete matched
verdict counts; the [final Python recheck](BIT_FIELDS_PYTHON_RECHECK.log)
also verifies the corrected lexical scan (no type-prefix splitting of
labels) and all immutable source observations. An early generator
experiment exceeded the solver process's practical expression-expansion
capacity on deeply nested layout expressions; the final gate instead
checks every successive layout transition against independent oracle
states. A subsequent intermediate generator encoded a Python boolean
as a bitvector width/count literal; this was corrected to an integer
before the final gate. Neither intermediate run is counted as acceptance.
No Kleis source change, new axiom, suppressed disagreement, resource
policy increase, or Rust build/test was used to obtain the final result.

### Unchanged predecessor revalidation

| Gate | Positive | Hostile explicitly disproved |
| --- | ---: | ---: |
| TC137 integer types | 338 | 338 |
| TC135 structures | 240 | 240 |
| TC142 unions and locale | 311 | 311 |
| TC138 control flow | 261 | 261 |
| PP136 preprocessing | 235 | 235 |
| BA155 protected byte access | 243 | 243 |
| **Total** | **1,628** | **1,628** |

All six selected gates exited zero with the same corrected Kleis binary
as the TC156 gate. See [predecessor recheck](BIT_FIELDS_PREDECESSOR_KLEIS.log).
This is formal regression evidence, not a Rust or guest regression run.
