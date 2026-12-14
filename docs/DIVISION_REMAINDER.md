# TC133: signed integer division and remainder

TC133, 2026-12-09 (America/Chicago), is the first selected compiler slice toward
[nano 9.3](NANO_COMPILER_TARGET.md#short-list-of-c-gaps). **Laptop formal acceptance
is confirmed:** 41 runner checks, 225 positive witnesses and 225/225 explicit
hostile disproofs. Stage-3 and ABI-2 now emit checked CPU `DIV` and `REM`
instructions. [Implementation and runtime gate](DIVISION_REMAINDER_RUNTIME.md):
native/formal checks, including the 127-pair CPU refinement, release build,
ISA/CPU tests, Stage-3/ABI-2 execution and the complete focused C5/GF130/TC126
regressions passed on the laptop. The subsequent full release suite passed
**2,339 tests, zero failed, 25 ignored (513.04s)**. The developer confirmed merge
to main. TC134 strings, TC135 structures, PP136 preprocessing and TC137
types/integers have since merged. Follow the [current nano gaps](NANO_GAPS.md).
The scope below is the original TC133 signed-integer contract; TC137 adds the
current integer model and unsigned division/remainder.

## Scope and decisions

This slice supports binary `/` and `%` on the existing signed 64-bit `int` and
zero-extended eight-bit `char` promoted to `int`, in both Stage-3 and ABI-2.
The result is an `int` rvalue. Both operands must be supported integer scalars;
pointers, handles, aggregates and void are rejected even in skipped expressions.
No conversion through raw pointer bits or removal of protected metadata is allowed.
This does not establish the broader ISO C integer data model, unsigned arithmetic,
floating division, compound `/=` or `%=` assignment, or the `div` library family.

For valid operands, the quotient truncates toward zero. The remainder has smaller
magnitude than the divisor and is zero or has the dividend's sign. In mathematical
integers, `a = q*b + r`. Examples:

| a | b | a / b | a % b |
|---:|---:|---:|---:|
| 7 | 3 | 2 | 1 |
| -7 | 3 | -2 | -1 |
| 7 | -3 | -2 | 1 |
| -7 | -3 | 2 | -1 |
| -1 | 2 | 0 | -1 |
| INT64_MIN | 1 | INT64_MIN | 0 |
| INT64_MIN | INT64_MIN | 1 | 0 |

The reference for C semantics is [WG14 N3096, §6.5.5](https://www.open-std.org/jtc1/sc22/wg14/www/docs/n3096.pdf#page=102),
a public C23 working draft, not a claim to have audited the final ISO publication.
It specifies truncation toward zero and leaves zero-divisor and unrepresentable-
quotient behavior undefined. **Anka chooses a checked arithmetic fault** for those
cases: neither operator produces a usable result. In this signed profile the
only nonzero-divisor overflow pair is `INT64_MIN, -1`; `%` faults too, even though
a mathematical remainder of zero could be computed.

## Evaluation, faults and publication

`*`, `/` and `%` share multiplicative precedence and associate left to right;
parentheses can override grouping. Unary operators bind more tightly and addition
less tightly. Thus `20/3/2` gives 3, `20/(3/2)` gives 20, and `2+9/2` gives 6.
This packet specifies these outcomes; it does not contain a parser proof.

On a successfully evaluated operation, each operand is evaluated once, left then
right, following the existing Anka profile. C itself does not impose this general
operand order. An operand fault stops evaluation through the existing failure path;
a division guard cannot duplicate/reorder calls, stores or protected loads.
Checks use the actual promoted operand values, before issuing an arithmetic result.

Short-circuit selection controls runtime evaluation, not syntax/type validation.
`0 && (7/0)` and `1 || (7/0)` do not execute or fault in the RHS; the corresponding
selected RHS faults. The same applies to overflow and remainder. A skipped pointer
operand remains a type error. Constant folding must retain these distinctions;
it cannot execute a faulting dead RHS or replace an evaluated fault with zero.

A fault, skipped operation, invalid operand or exhausted work leaves the arithmetic
result destination unchanged. This is an operation-local property: side effects
already completed while evaluating operands are **not rolled back**. The formal
status labels are specification labels, not proposed trap numbers or a C error ABI.
The CPU now reports `DivideByZero`, `ArithmeticOverflow` or `ArithmeticOperandKind`
through the existing architectural fault path. The kernel terminates the process
as `ProtectionFault`. Failed instructions preserve all register words and kinds,
flags and the faulting PC; no usable result is committed. The Rust CPU model uses
checked signed arithmetic to avoid host panics. There is no arithmetic syscall.

Arithmetic zero does not acquire literal-null provenance in the current restricted
profile. Division cannot fabricate a pointer, refresh a handle, widen rights or
change allocation ownership. Existing trusted scalar loads and output validation
remain required. Candidate code publication requires valid syntax/types, admitted
capacity and sealed output. A failed compilation publishes no executable candidate.

## Mathematical model and proof boundary

`anka110_division_remainder_core.kleis` imports the existing unary-minus scalar
profile and short-circuit definitions. It introduces **no axioms**. Signed results
are defined by unsigned magnitude division/remainder plus sign restoration using
existing bit-vector primitives. `INT64_MIN` has unsigned magnitude 2^63; the model
never requires a representable signed `abs(INT64_MIN)`.

Internal quotient/remainder functions are total, returning a placeholder outside
the valid domain. The status/destination functions prevent that placeholder from
being observed as an arithmetic result. Callers cannot treat a raw internal value
as evidence of success. Type tags and loaded/work/sealed observations are trusted
refinement inputs, not values a guest may assert to gain permission.

The paired files contain 225 positive/hostile witnesses, including:

- 34 concrete operand pairs covering all signs, exact/inexact division, zero,
  magnitude-smaller dividends, decimal cases, MIN/MAX and MIN as divisor.
- Exact quotient/remainder, recomposition, remainder magnitude and sign for each pair.
- Both operators' scalar type matrices, protected-type rejection and char promotion.
- Zero and overflow faults, unchanged destinations, work/load failure and skipped RHS.
- Composition with the existing logical `&&`/`||` selection model.
- Selected quantified laws for domain exclusion, promotions and destination
  preservation; once-only ordered evaluation and publication requirements.

The arithmetic witnesses are concrete full-width cases, **not a universal proof
of a division algorithm**. Their recomposition checks use bit-vector arithmetic;
they do not alone establish an unbounded integer identity. The mathematical
specification above defines the intended result. This packet does not prove
parser correspondence, compiler lowering, machine exception delivery, physical
custody, arbitrary program traces or nano compilation. Negated companions must be
explicitly disproved; unknown, import/parse failure and timeout are never success.

## Checked CPU implementation

The machine description now defines R-format `DIV` (`0x0C`) and `REM` (`0x0D`).
Both operate on signed 64-bit scalar source registers, preserve flags and have no
memory effect. Source values are captured before the destination write, including
aliased registers. Either lane of a tagged operand faults. Reserved function bits
must be zero. Failed decoding or arithmetic commits no result.

Both compilers recognize tokens 51/52 at multiplicative precedence and emit the
corresponding instruction directly. Each uses one existing emission slot
(instruction plus padding NOP). Pointer/void/aggregate rejection, null provenance,
output limits, once-only operand evaluation and short-circuit behavior remain
part of the compiler contract. There is no guest division loop or helper function.

The original 225-pair language contract is unchanged. The added CPU contract tests
encoding, arithmetic correspondence on concrete full-width cases, precise faults,
register/kind/PC preservation and future divider retirement conditions. See
[runtime details](DIVISION_REMAINDER_RUNTIME.md) for proof limits, FPGA obligations
and the separate Stage-3/ABI-2 real guest acceptance command.

After full release regression and merge, simplify the existing file-tool decimal formatter while
preserving its bounded output/count contract. String literals remain the next
selected compiler slice toward nano.

## Run the formal gate

```bash
bash scripts/check-anka110-division-remainder.sh
```

The wrapper runs the shared Python gate-runner tests and only the new positive/
hostile pair through `--only-division-remainder`. `KLEIS_BIN` and `KLEIS_ROOT`
override the existing local installation. The pair is also registered once in
the default sweep. This language-only formal wrapper still refuses `--rust`.
Use `check-anka110-division-remainder-runtime.sh` for native plus both formal pairs,
and add `--rust` for laptop CPU/guest acceptance. The language-only formal command
performs no Rust build, provider operation, store migration or live boot. [Acceptance record](ACCEPTANCE.md#division-remainder).
