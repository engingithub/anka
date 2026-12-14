# TC137: C types, declarations, integers and compiler source policy

Status: dedicated guest acceptance passed; all six reported full-suite regressions
passed focused reruns, 2026-12-13. TC137 is merged into `main`, verified at `e7de939ef085e3f3a5a2b82ffddf8baebc55ba7f`.
[Runtime scope, remaining declaration forms, current wire/configuration choices
and test commands](TYPES_INTEGERS_RUNTIME.md) are authoritative for implementation.
This document retains the approved semantic contracts and original preflight.

The seven pairs contain **338 positive witnesses and 338 matched false claims**.
The gate requires every false claim to be explicitly disproved; unknown, timeout,
missing examples and parser/import errors cannot pass. The
[case inventory](TYPES_INTEGERS_CASES.json) maps every witness ID to its claim;
[the verification log](TYPES_INTEGERS_KLEIS.log) records the actual run.
Compiler lowering, dedicated guest acceptance, the full library sweep and its
successful focused continuations are recorded as separate evidence.

## Selected integer and type profile

These are the selected target decisions. The runtime record states exact parser
and execution coverage. Preserve the established 64-bit `int`, unsigned
byte `char`, and 16-byte protected pointer representation. Extend them as follows:

| C type | Value bits / storage bytes | Rank | Selected representation |
|---|---:|---:|---|
| `_Bool` | 1 / 1 | 0 | Canonical 0 or 1 |
| `char` | 8 / 1 | 1 | Unsigned, distinct from both signed/unsigned char |
| `signed char`, `unsigned char` | 8 / 1 | 1 | Signed two's complement / unsigned |
| `short`, `unsigned short` | 16 / 2 | 2 | Signed two's complement / unsigned |
| `int`, `unsigned int` | 64 / 8 | 3 | Signed two's complement / unsigned |
| `long`, `unsigned long` | 64 / 8 | 4 | Distinct types despite equal widths |
| `long long`, `unsigned long long` | 64 / 8 | 5 | Distinct types despite equal widths |

`size_t` is selected as `unsigned long`, `ptrdiff_t` as `long`. These aliases do
not implement standard headers or authorize pointer-to-integer conversions.
Enum definitions in this slice have a signed-int64 compatible type; positive
unsigned values exceeding INT64_MAX are diagnosed. General C23 enum underlying
types, `_BitInt`, floating types, unions and bitfields remain explicit later work.
Type identity, qualifiers at each pointer level and full-width tag identities
are preserved. Integer storage layout must use the existing checked CF119/TC135
layout machinery; equal size is not type compatibility. No wire type IDs are
assigned by this proof package.

The reference for the language rules is the public
[WG14 N3096 working draft](https://www9.open-std.org/JTC1/SC22/WG14/www/docs/n3096.pdf),
particularly 6.3, 6.4.4.1 and 6.7. It supplies the rank/conversion and lexical
requirements; it does not select Anka's widths or capability rules. Out-of-range
signed conversions and negative signed right shifts are explicitly selected
Anka behavior, not universal guarantees about all C implementations.

## Declarations and constant expressions

The declaration model checks complete integer specifier sequences, including
implicit `int` from `signed`/`unsigned`/`short`/`long`, while rejecting an absent
specifier sequence, conflicting signs, `short long`, and duplicate type words.
Aliases resolve to canonical types. Inline tagged `typedef struct` and
`typedef enum` use the same tag identity as separate declarations. Anonymous
aggregate definitions must receive distinct declaration identities from the
existing type builder. The formal model consumes that canonical identity; it
is not a proof of a token parser.

Ordinary identifiers and tags occupy separate namespaces. Nearest visible
bindings win; a closed inner scope cannot leak. Same-scope identical typedefs
may repeat; changing the aliased type or colliding with an object/enumerator
rejects. Multiple declarators apply modifiers independently: `int *a, b` does
not make `b` a pointer. Array/pointer nesting and parameter array adjustment are
represented explicitly. Array bounds use checked integer expressions and the
existing checked count-times-stride operation; zero, negative, overflowing and
nonconstant bounds reject in this fixed-array slice.

Enum initializers use the same typed arithmetic evaluator as ordinary integer
expressions. First implicit value is zero, subsequent values increment, and an
explicit expression resets the sequence. Duplicate values are legal; duplicate
names, invalid/nonconstant expressions, unsigned out-of-range results and
INT64_MAX increment are refused. Failure is sticky.

`const` permits initialization once and prevents later stores; access still
requires current write authority. Aggregate qualifiers propagate to members.
`volatile` retains evaluated observable accesses and grants no synchronization
or additional authority. Qualifiers must not simply be erased in preprocessing.
Adding pointee `const` is allowed; discarding it or converting `T **` to
`const T **` is refused. A valid protected view retains identity, epoch, bounds,
position and rights. Cast syntax for deliberate qualifier removal is outside
this protected implicit-conversion slice.

Object declaration contracts also classify automatic/static duration,
internal/external linkage, inherited linkage on `extern`, compatible repeated
object declarations, and tentative versus initialized definitions. One
translation unit may coalesce tentative definitions; two initialized definitions
or incompatible types reject. An `extern` declaration alone allocates nothing.
**This does not close global/static storage:** per-instance allocation, typed
zero/null initialization, cross-module definitions, isolation, retirement and
publication still require the G06 runtime/lifetime contracts. Function types,
callbacks and variadic/extended argument transport remain G07.

## Literal decoding and integer evaluation

The literal model consumes every byte of a complete integer preprocessing token.
It tracks prefix, base, accumulated value, digit separators, suffix order/case
and sticky failure. Every multiply/add accumulation checks UINT64_MAX first.
No accepted prefix can silently discard trailing junk.

Witnesses include `0644 == 420`, rejection of `09`, hex and binary forms,
separators between digits, `U`, `L`, `LL` in either legal order, mixed-case `lL`
rejection, missing digits and decimal/unsigned boundary values. Unsuffixed
out-of-range decimal tokens reject; nondecimal tokens can select unsigned
candidates. The minus sign is a separate operator: spelling INT64_MIN requires
an expression such as `(-9223372036854775807 - 1)`, not an exception allowing an
invalid positive decimal token. Character/string literals continue to use TC134.

Small integer types promote to int64. Mixed signed/unsigned operations use rank
and range, not width alone: `unsigned int + long` produces `unsigned long` in
this profile. Conversion to an unsigned narrow type keeps its low bits; signed
narrow conversion uses the selected congruent two's-complement result with sign
extension; conversion to `_Bool` tests the original value for zero. Conversion
is distinct from arithmetic overflow.

The arithmetic layer reuses PP136's checked integer definitions after applying
these C promotions. It covers add/subtract/multiply, divide/remainder, bitwise
operations, comparisons, shifts, unary plus/minus/complement/not and assignment
conversion. Signed overflow, zero division, INT64_MIN divided or remaindered by
-1, negative/out-of-width shifts and invalid signed left shifts reject. Unsigned
arithmetic wraps modulo 2^64 after promotion. Signed right shift is arithmetic.
Shift result type follows the promoted left operand. Comparisons and `!` produce
`int` zero/one. TC122 still governs short-circuit evaluation.

A rejected constant expression is a compile-time diagnostic. A dynamic checked
failure preserves the destination, flags, PC and stores at this operation's
commit boundary. It does not roll back side effects from earlier operand
execution. Neither an invalid expression nor a protected pointer becomes an
ordinary integer through a narrowing cast. New compiler lowering must implement
these checks; existing bare ADD/SUB behavior is not claimed to do so already.
The runtime record documents the Apple/Arm review and selected CPU operations.
These contracts remain independent of their concrete instruction encodings.

## Source limits: one explicit selection through the whole path

The audit found several independent consumers. The following are **pre-TC137 audit findings** retained to explain the change.
The runtime record lists their implemented replacements:

| Path | Current source admission | Required TC137 refinement |
|---|---|---|
| PP136 bundle / expanded output | Configurable `config/preprocessing.conf` budgets | Preserve authorized members and complete expanded TU bytes; bind the selected PP policy |
| CC_A to extended CC_B | `bootstrap_source_bytes=131072` in `compiler-run.conf`, including 8-byte envelope | Preserve configurable bootstrap admission and carry it through actual construction |
| ABI-2 producer construction | `BOOTSTRAP_PRODUCER_SOURCE_SIZE=0x20000` | Independently configurable producer-source ceiling |
| Development / Stage-3 application | `DEVELOPMENT_COMPILER_SOURCE_SIZE=0x10000` | Configurable application-source ceiling, replacing named-size allowlists |
| Strict adapter / publication | Repeats development ceiling minus 8 | Carry the same selected descriptor; no second hardcoded refusal |
| ABI-2 service directory loader | `DIRECTORY_SOURCE_LIMIT=1024*1024-8` payload bytes | Configurable service-source ceiling with explicit envelope units |

`TDSPolicy` models four role-specific **envelope-inclusive** ceilings, PP output
payload capacity, page size, owner quota and cumulative work budget. These fields
are semantic roles; final configuration key names and wire placement must be
chosen together with both compiler paths. The existing files are not silently
reinterpreted. The coherent selected profile requires each role's payload ceiling
to fit the PP output budget; inconsistent selections reject, rather than silently
clamping a larger compiler limit. This is a configuration validation decision,
not a claim that every bootstrap source passes through preprocessing.

Limits are validated before allocation/copy: nonzero capacities, valid page
alignment, checked payload-plus-eight and page rounding, and a fitting address
range. Actual input length determines backing; selecting a large ceiling does
not preallocate it. Empty transport is allowed, but empty source need not be a
valid C program. The complete expanded TU, rather than raw `.c` file length,
determines source admission.

The reservation accounts for all simultaneously live source backing,
preprocessed copies, metadata, tables, output and stack/scratch capacity. Existing
owner usage remains charged. Wrong-owner, insufficient-quota and duplicate
reservation attempts fail without mutation. Storage stays charged until actual
reclamation; release cannot refund twice or reset cumulative work. Copying also
requires the matching live reservation bound to the complete request, and measured source backing. These are
serialized-account transitions, not a new proof of concurrent allocator locking.

A request binds the full source identity and length, role, policy, language/layout
profiles, preprocessing lineage, authority, toolchain and execution plan.
Preprocessing evidence, producer, loader and publication must agree exactly.
This represents their common resolved request after preprocessing; it does not
claim raw source and expanded source have identical bytes. Toolchain/plan IDs
stand for validated complete descriptors including the other existing resource
and ABI selections. Changed limits, tools, profiles, headers or authority cannot
reuse an old receipt. Partial/duplicate/unknown configuration fields and invalid
numbers reject. No legacy fallback accepts an incomplete selection.

Copy checks compare the wire length, complete available payload and actual
page-rounded backing before copying. Publication additionally requires successful
compilation, valid output, matching receipt and live authority. Refusal preserves
the old artifact; success does not grant execution authority. This does not relax
existing quotas, table limits, output limits, address widths or the four-fixed-
argument ABI. Those bounds have their own explicit policy/ABI contracts.

## Proof scope and implementation acceptance

| Pair | Positive / explicitly disproved false witnesses |
|---|---:|
| `anka110_types_model` | 35 / 35 |
| `anka110_types_declarations` | 71 / 71 |
| `anka110_types_literals` | 57 / 57 |
| `anka110_types_conversions` | 35 / 35 |
| `anka110_types_arithmetic` | 45 / 45 |
| `anka110_compiler_source_limits` | 43 / 43 |
| `anka110_compiler_source_transport` | 52 / 52 |

These are finite typed semantic models, symbolic invariants and boundary
witnesses, without new axioms. They are not a proof of an arbitrary C parser,
all source programs, a cryptographic hash, actual allocator RSS, or Rust/C
conformance. Scope resolution, canonical tag assignment, ICE recognition,
complete config decoding, source hashing and measured allocation evidence must
be established by the implementation. A Boolean validator premise is not a
field the guest may assert on its own behalf.

Multi-byte literal witnesses use sequential symbolic `let` bindings under an
initial-state constraint. Every byte transition is computed. Intermediate
results are not assumed; sharing avoids the earlier Kleis expansion explosion.
The paired hostile file negates each named claim; explicit disproof is required.
The gate also exposed a nested-match binding correctness discrepancy in this
supplied build. The [minimal reproducer and distinct-binding control](TYPES_INTEGERS_KLEIS_NOTES.md)
are included. The contract uses distinct bindings and adds an independent
symbolic enum-expression witness; no assertion was weakened. Kleis itself is
not changed by this package.

The recorded Kleis binary hash identifies the supplied build more precisely than
its `kleis 1.0.0` version string.

Implementation must then demonstrate:

1. Both Stage-3 and ABI-2 accept the required declaration forms with matching
   type/rank, layout, diagnostic and emitted behavior; existing TC135 stays intact.
2. Native and guest probes reproduce correct octal/invalid-token behavior,
   conversions, unsigned comparisons and boundary failures. Constant folding
   and dynamic execution agree, including assignment and enum/array expressions.
3. Every source consumer uses the selected policy. Exercise exact limit, one byte
   over, envelope/page overflow, a valid TU beyond the old 64 KiB ceiling, and a
   service input beyond its former one-MiB ceiling. Measure effective source,
   output, tables, stack, live and retained capacity; do not shrink fixtures.
4. Admission/refusal leaves protected metadata and old published artifacts
   intact; repeated jobs do not leak reservations or replenish work. Fixed-point
   rebuilding and request/receipt/cache identity cover the complete selection.
5. Rerun the pinned nano target audit and record actual progress. Required headers,
   global storage, callbacks, libraries and terminal integration remain visible;
   a passing TC137 proof does not mean nano compiles.

Run the formal gate:

```bash
bash scripts/check-anka110-types.sh
```

Optional selectors are `KLEIS_BIN`, `KLEIS_ROOT` and `KLEIS_TIMEOUT_SECS` (default
120 seconds per theory file). Invalid deadlines reject. The wrapper runs the
61 gate-runner checks and only these seven proof pairs. There is no Cargo command
in this formal package; Rust/guest acceptance belongs to the implementation step.
