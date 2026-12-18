# TC143 seed encoding and placement correction

Date: 2026-12-18, America/Chicago.

## Observed failure

The supplied `test-output-anka110-compact-emission-implementation.txt.zip` records
a successful Rust build, nine successful focused Rust tests, then a panic in
`pp136_bootstrap_selected_source_preflight`:

```text
constant -2097152 does not fit signed 18-bit immediate
(valid: -131072..=131071)
```

This happened while the host compiler constructed CC_A, before any guest seed
execution, compiler fixed-point rebuild or full regression. The earlier focused
checks and native C diagnostics cannot establish that this Rust AST is encodable.

## Correction and adjacent constraints

| Constraint | Problem | Correction |
| --- | --- | --- |
| MOVI: signed 18-bit literal | Both OFF22 bounds were inserted as direct literals in the seed | Construct the bounds using `-1 << 21` and `(1 << 21) - 1`, deriving the shift from `OFF22_BITS` |
| Seed backend: three scratch registers | The combined relocation guard nested comparisons and repeated the displacement beyond that depth | Separate geometry checks, reuse the displacement local, and share the small range predicate with backward loops |
| Seed code placement | Development layout rejected every seed above the old 28 KiB window, regardless of selected image capacity | Keep small seeds at zero; allocate larger seed code after output/source/tables through the existing placement manager |
| Selected image ceiling | Removing a placement assumption must not remove admission | Continue checking `bootstrap_output_bytes` before allocation/execution, and test explicit insufficient policy |

The CALL/BCC offset remains a signed 22-bit count of four-byte instructions.
No mask, register count, instruction width or default budget is enlarged.
Invalid patch requests set the existing error and return before writing output.
Positive and negative aligned byte positions are checked before displacement
calculation; branch displacement is computed by subtracting the divided,
nonnegative positions.

The seed already uses PC-relative CALL/BCC and register-based returns. Only its
data addresses are fixed by the bootstrap ABI. The old comment claiming absolute
seed code addresses was incorrect. Moving the executable mapping therefore uses
the same loader/launcher layout support already used by CC_B/CC2. Workspace,
output, source selection, grants, sealing and placement overflow checks remain
in force. The profile flag is now named `bootstrap_seed` to identify its role
without asserting that its code must start at zero.

The 28 KiB value remains the historical zero-base window, not an active maximum
seed size. Actual backing and virtual placement can still refuse a selection
that does not fit the development machine. This correction does not claim
unlimited memory or make architectural instruction fields configurable.

## Fast checks before rebuilding compilers

The focused runner now starts its Rust checks with:

1. An audit of every actual seed AST literal, expression scratch depth, call
   arity and frame displacement, followed by compiling that AST. Mutation checks
   require it to report both illegal bound literals and excessive expression
   depth together.
2. Execution of the actual seed CALL/BCC patch functions at code bases zero and
   2 MiB. The cases cover exact OFF22 endpoints, the next word outside each,
   misalignment, negative positions, insufficient written prefixes and
   preservation of every output byte outside an admitted four-byte patch.
3. Layout at the old window boundary, just above it, and above the fixed
   workspace base, with both fixed and relocated source mappings. It also tests
   rejection of an image that cannot fit the development virtual extent.
4. Selected image-capacity refusal before an invalid instruction image executes.

These precede the existing exact-source seed preflight. No expensive bootstrap
or fixed-point check is needed to discover these encoding/layout failures.
The patch-function fixture has a deliberately bounded 10,000-instruction test
run; it does not modify a production dispatch budget.

## Validation status

On the corrected source, 20 local Python/native checks passed: nine compact
producer/linker checks, six bootstrap-source checks and five runner checks.
Complete-tool native resource preflight also passed. Their output and source
identities are recorded in `COMPACT_EMISSION_SEED_FIX_NATIVE.log` and
`COMPACT_EMISSION_SEED_FIX.json`.

**The corrected Rust build, new Rust tests, actual seed execution, exact compiler
fixed point and full regression have not run here.** The supplied laptop passes
belong to the earlier source revision. No updated seed byte count or runtime
speedup is claimed from native C measurements.

`src/anka64/cc2_fixed_point.rs` and all C producer/linker sources are unchanged
by this correction. CC2_1 and CC2_2 must still be rebuilt and compare exactly in
bytes, code size, literal offset and entry. Formal TC143 semantics are unchanged;
this fixes implementation conformance and placement, without weakening a gate.

## Apply and continue

```sh
unzip -o "$HOME/Downloads/anka110-compact-seed-fix.zip" \
  -d /Users/enginatik/git/cee/anka &&
cd /Users/enginatik/git/cee/anka &&
touch src/lib.rs &&
bash scripts/check-anka110-compact-runtime.sh --focused-only
```

The touch ensures that Cargo notices the extracted replacement files. After
the focused sequence succeeds, continue with the previously required checks:

```sh
bash scripts/check-anka110-compact-runtime.sh --guest-only &&
bash scripts/check-anka110-compact-runtime.sh --full-regression
```

Retain `target/compact-acceptance/result-*.json` and logs with this source.
Do not mark TC143 accepted from the focused selection alone.
