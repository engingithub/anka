# TC144 module declaration correction

2026-12-21. The supplied laptop source archive matches all 279 files in the
implementation ZIP. The laptop passed all 97 native/Python checks, exact fixture
regeneration and native resource preflight. Cargo then stopped before any tests
with E0583 at `src/anka64/core.rs:1582`.

An accidental second `mod calls;` inside `mod tests` told Rust to load
`src/anka64/core/tests/calls.rs`, which does not exist. The real runtime module
`src/anka64/core/calls.rs` already has its correct top-level declaration. This
correction removes only the stray test-module declaration. The call contract,
protected execution and guest acceptance tests remain in their existing modules.
No compiler source, ABI, limits, generated AOM fixture or fixed-point criterion
changes in this correction.

The correction is verified as an exact one-line deletion from the supplied source.
A lexical inventory found all 332 default-path and 73 explicit-path Rust module
files present. This inventory is not a Rust build; compilation and guest acceptance
of the correction remain pending on the developer machine.
[Source hashes and evidence](CALLS_MODULE_FIX.json) and the
[original build failure](CALLS_MODULE_BUILD_FAILURE.log) are retained. The original
package manifest describes the preceding package; the correction JSON records its
one changed source hash.

After extracting the correction in the same TC144 checkout, resume with:

```bash
bash scripts/check-anka110-calls-runtime.sh --guest-only
```

This selector still builds first and runs all ten focused prerequisites before
the guest fixed point. It skips the native checks already passed with identical
compiler/fixture bytes. After it succeeds, run:

```bash
bash scripts/check-anka110-calls-runtime.sh --full-regression
```

No touch or clean command is needed: the previous Rust build failed, and the
runner rebuilds before selecting any guest tests.
