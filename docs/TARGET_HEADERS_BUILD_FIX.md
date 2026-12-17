# TH141 source-map Rust typing correction

Recorded 2026-12-16, America/Chicago, from the supplied
`test-output-anka110-target-headers-runtime.txt.zip` and
`Archive(20261217-023522).zip`.

The laptop passed all **101 native tests**. The next command,
`cargo test --release --lib --no-run`, failed with two E0271 diagnostics at
`src/anka64/source_bundle/locations.rs:22` and `:61`. No focused Rust test,
fixed-point build or protected guest test ran. The watchdog preserved exit 101
after 6.172 seconds. The unused-import messages were warnings, not these errors.

Both local word-reader closures left their record index untyped. Rust inferred
`i32` from their integer arguments, while `word` requires a `usize` byte offset.
The correction explicitly types both closure parameters as `usize`, matching
slice indexing. It changes two annotations; it does not change the 64-byte
record, its eight u64 fields, resource policy or source-map validation behavior.

The supplied source archive matches all 1,485 comparable workspace files.
A search across `src/anka64` found exactly these two untyped word-reader
closures. Both sites and their adjacent accesses were reviewed. The retained
[laptop failure log](TARGET_HEADERS_BUILD_FAILURE.log) and
[correction record](TARGET_HEADERS_BUILD_FIX.json) pin the evidence and before/
after source identities. This correction has **not been Rust-compiled here**;
the following build check is the required confirmation on the laptop.

## Resume without repeating the passed native prefix

After applying the correction ZIP in the repository:

```sh
bash scripts/check-anka110-target-headers-runtime.sh --focused-only &&
bash scripts/check-anka110-target-headers-runtime.sh --guest-only
```

The first command builds every Rust test, then runs the focused source-map,
errno, service-memory, ingress and service checks. The second uses the same
build cache and runs the exact ignored guest integration. Its repeated
`--no-run` is an incremental build check, not a clean rebuild. Neither command
repeats the 101 already-passed Python/native tests. No native source or test
harness changed in this patch.

After those pass, retain their logs and run the separately selected ordinary
regression suite:

```sh
bash scripts/check-anka110-target-headers-runtime.sh --full-regression
```

The lesson here is to make host slice/index types explicit in decoding helpers.
Native C diagnostics cannot establish Rust type correctness. The runner's
compile-all-tests-before-guests ordering caught this before any slow guest work.
