# Checked addressing: Rust build correction

**Subsequent laptop result:** the corrected build and all 129 focused tests
[pass](CHECKED_ADDRESSING_FOCUSED_ACCEPTANCE.md). The original failure and
correction below are retained as history. The later
[full ordinary regression](CHECKED_ADDRESSING_ACCEPTANCE.md) also passes:
2,476 passed, zero failed, 42 ignored.

Recorded 2026-12-17 from `Archive(20261217-211406).zip` and
`test-output-anka110-checked-addressing.txt.zip`. All 33 files named by the
previous correction's hash manifest match the supplied archive.

The laptop passed 85 gate checks, five runner checks, and all 104 positive /
104 explicitly disproved hostile Kleis witnesses. The subsequent
`cargo test --release --lib --no-run` failed with 13 diagnostics in 6.010
watchdog seconds. No focused Rust test executed.

Two source mistakes caused those diagnostics:

| Cause | Correction |
|---|---|
| Eleven E0624 errors: `scalar_request` was defined privately in `core::addressing`, but called by the parent core and sibling test module. | Use `pub(super)` so it is visible within `core` and its descendants. It remains inaccessible outside the core module. |
| Two E0369 errors: comparing complete `Result` values required `PointerMachineError: PartialEq`, which the error type does not implement. | Match the exact `Unmapped` error variant with `matches!`; unwrap the successful result and compare its `(ObjectId, offset)` tuple. |

The earlier reference inspection missed the Rust module boundary and the trait
bound introduced by `assert_eq!`. Future movement of an inherent method into a
child module must review visibility from each caller's module, even when the
receiver type is unchanged. Result assertions must check the intended variant
or success payload without demanding unrelated traits on the entire error type.

Existing Kleis contracts cover this correction: effective-address arithmetic,
mapping, permissions, state preservation and resource policy are unchanged.
There is no new architectural contract requiring additional formalization.
The eight Rust test cases retain their intended assertions. No error-type
derives, public API, runtime budget, guest ABI or compiler changes are added.

[Supplied transcript](CHECKED_ADDRESSING_BUILD_FAILURE.log) has trailing
whitespace normalized for Git; original and normalized hashes are recorded in
[the correction receipt](CHECKED_ADDRESSING_BUILD_FIX.json). The receipt also
binds the changed files to the supplied source archive.

**Rust compilation and tests have not been rerun in the delivery workspace.**
Resume only the focused gate; the unchanged formal gate already passed:

```sh
touch src/lib.rs
bash scripts/check-anka110-checked-addressing-runtime.sh --focused
```

It compiles all library tests first, then runs the core and mapping regressions.
After that passes, run `--full-regression` before merging. Neither Rust result
is claimed by this build correction.
