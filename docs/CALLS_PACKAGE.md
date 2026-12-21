# Applying the TC144 package

**Accepted on the developer machine, 2026-12-21.** See
[CALLS_ACCEPTANCE.md](CALLS_ACCEPTANCE.md) for the full regression and dedicated
guest results. The closing `anka110-tc144-accepted-docs.zip` is documentation only;
no test rerun is needed. The original installation/reproduction instructions below
are historical package guidance. Keep all TC144 work in one PR.

This is a changed-file overlay for main `1251412f5cb0dda221c3d966429eeabf4d9d75f7`.
It includes both the TC144 formal work and implementation. The separate arguments
branch was reference only. Keep this work in one TC144 PR.

Check your worktree before overlaying files; preserve unrelated local edits. Do
not merge until the Rust and guest acceptance below passes. Nothing in this ZIP
commits, pushes, changes an installed identity, or changes anka-qemu.

```bash
unzip -o "$HOME/Downloads/anka110-tc144-implementation.zip" \
  -d /Users/enginatik/git/cee/anka &&
cd /Users/enginatik/git/cee/anka &&
bash scripts/check-anka110-calls-runtime.sh --rust
```

Then run `bash scripts/check-anka110-calls-runtime.sh --full-regression` on the
same revision. The runner defaults to an isolated `target/calls-build`, so no
`touch src/lib.rs` is necessary. It preserves explicit CARGO_TARGET_DIR and all
explicit policy selections. Logs/results live in `target/calls-acceptance/`.
The formal runner is `bash scripts/check-anka110-calls.sh`.

Native and formal checks passed here. Rust build/tests and exact guest fixed
point have not run here. The fixed-point comparator itself is byte-identical to
pinned main. [CALLS_RUNTIME.md](CALLS_RUNTIME.md) gives scope, measurements and
remaining acceptance. [CALLS_IMPLEMENTATION_VERIFICATION.json](CALLS_IMPLEMENTATION_VERIFICATION.json)
binds the observed checks to source bytes.

The package manifest lists every overlaid file, its main-base hash where present,
and delivered hash. It includes regenerated existing AOM test fixtures because
the AOM/ATY1/protected-manifest formats migrate together. No target directory,
Archive.zip, scratch build products or dependency downloads are included.
