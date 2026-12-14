# Kleis: nested-match binding correctness discrepancy

**Corrected build verified, 2026-12-13.** SHA-256
`6f497a7d08aa0567e0dfa17a70c5b60bd40b09e9df2d31e1a1688bf370b089a3`
produces one true pass and one explicit false disproof for both files (exit 1).
The complete TC137 gate also passes: 338 positive/338 hostile and 61 runner tests.
See [regression output](TYPES_INTEGERS_KLEIS_REGRESSION.log) and
[current gate output](TYPES_INTEGERS_KLEIS_CURRENT.log). The original failure below
is retained as historical diagnostic evidence, not the status of the new build.


Recorded 2026-12-13 while verifying Anka TC137. This is a separate Kleis issue,
not an Anka compiler implementation failure. The standalone download is
`kleis-tc137-match-binding-reproducer.zip`. It contains the original example,
the distinct-binding control and exact output.

Observed with the supplied Linux Kleis build, 2026-12-13:

```text
kleis 1.0.0
SHA256 fe1aebfd8b905cdfe9578a3f06006673ffe4589c5acf7040ad32a7642a481039
```

`original.kleis` contains two opposite assertions about a closed expression.
The second must fail. This build instead reports both passed and exits zero.
`distinct-binder.kleis` differs only by renaming the unused inner pattern variable
`v` to `previous`. It reports the first passed and the second explicitly disproved,
exiting one. The exact observed output is also reproduced below.

```bash
unzip -o "$HOME/Downloads/kleis-tc137-match-binding-reproducer.zip" -d "$HOME/Downloads"
cd "$HOME/Downloads/kleis-tc137-match-binding-reproducer"
kleis test original.kleis
kleis test distinct-binder.kleis
```

Both commands should ultimately report **one passed, one explicitly disproved**
and exit one, because each intentionally contains a false assertion. These files
are diagnostics, not positive acceptance theories or default-sweep entries.

The example has no axioms, quantifiers, arithmetic, imports or uncertain result.
It passes a match-bound value into a function whose own pattern uses the same
variable name. The unused inner binding must not capture the argument. The
behavior is consistent with capture during expansion/substitution; this session
has not inspected the current Kleis backend, so that mechanism is a diagnosis
to investigate, not a verified source-code finding.

The corresponding TC137 enum-expression positive assertion passed, but its
negation also passed. The gate rejected the hostile suite (69 of 70 claims were
explicitly disproved), rather than treating its nonzero exit code as sufficient.
The contract now uses `prior_value` in the inner state match, distinct from the
outer expression value. This changes no intended equation. It also adds a
quantified witness over arbitrary old/new bit patterns. Both that witness and
its paired negation meet their required outcomes with this build.

This is a correctness discrepancy, distinct from the earlier UTF-8 translation
cost problem. The final TC137 log records results with the distinct binding;
it does not assert that Kleis itself has been repaired or that other formulas
are immune. Keep this reproducer when testing the next Kleis build.

## Minimal original

```kleis
data KMExpr = KMExpr(bits : BitVec64)
data KMState = KMState(bits : BitVec64)
define km_u(n : ℕ) = bvconst(n,64)
define km_inner(s : KMState,x : BitVec64) : KMState = match s { KMState(v) => KMState(x) }
define km_outer(s : KMState,e : KMExpr) : KMState = match e { KMExpr(v) => km_inner(s,v) }
example "correct value" { assert(km_outer(KMState(km_u(1)),KMExpr(km_u(2)))=KMState(km_u(2))) }
example "opposite value must fail" { assert(¬(km_outer(KMState(km_u(1)),KMExpr(km_u(2)))=KMState(km_u(2)))) }
```

The control changes only `KMState(v)` to `KMState(previous)` in `km_inner`.

## Exact output

```text
Supplied Kleis build SHA256: fe1aebfd8b905cdfe9578a3f06006673ffe4589c5acf7040ad32a7642a481039

original.kleis: exit=0
✅ correct value
✅ opposite value must fail

✅ 2 examples passed

distinct-binder.kleis: exit=1
✅ correct value
❌ opposite value must fail
   Assertion disproved by Z3. Counterexample:

❌ 1/2 examples passed (1 failed)
```
