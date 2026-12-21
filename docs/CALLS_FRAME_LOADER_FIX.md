# TC144 frame-only loader version correction

**Developer acceptance:** all four optional-loader tests passed. The subsequent
ordinary suite passed 2,525 tests with zero failures and 46 ignored. See the
[final acceptance record](CALLS_ACCEPTANCE.md); the original
pre-verification scope below is retained as history.

2026-12-21. This follows the accepted producer-output correction in the same TC144 PR.

## Evidence and defect

The latest uploaded archive matches the producer-output overlay. Its log records
**47 focused Rust checks passing and P107 passing in 694.46 seconds**. This closes
the earlier 65-function output-capacity failure. P107 includes the unchanged exact
compiler fixed-point witness. The ordinary full regression remains pending.

`Anka64Core::admit_frame_image` separately required manifest version 6, while
`ValidatedPointerProgram::from_image` requires current version 7. Consequently a
current image failed the loader guard and an old image failed the parser. No
protected image could complete this admission path. The method was compiled only
with `qemu-frames` (also enabled by `qemu-kernel`); the default regression suite
could pass without exercising it.

## Correction

The loader delegates version, geometry and complete metadata consumption to the
canonical parser. It retains its process-entry checks, literal/static exclusions,
and the sealed-code, metadata, permission and stack checks in normal admission.
There is no compatibility exception for version 6 and no second version constant
that can drift again. The parser, compiler/linker sources and exact fixed-point
comparison are unchanged. No limits or configuration defaults change.

The same public entry is compiled under `cfg(test)` so default Rust regression
runs can exercise it without enabling optional production APIs. Non-test builds
still expose it only with `qemu-frames`.

Four tests cover:

- Current version 7 admission, with absent or explicit empty call metadata,
  protected local read/write and local-pointer retirement.
- Old/unknown versions, every truncated prefix and trailing/malformed metadata;
  rejection must leave a valid subsequent load possible.
- Initial process state, sealed image identity, execute authority, aligned stack,
  retained call-table bytes and duplicate admission.
- Valid full-program literal/static manifests remaining refused by the narrower
  frame-only entry.

These tests are **added but not run here**; Rust execution is left to the developer
machine. Source review, archive comparison and packaging checks are not runtime
acceptance. This correction does not claim anka-qemu integration or benchmark
acceptance. Its bridge must be rebuilt against the corrected Anka library and
its own frame regressions rerun.

## Apply and check

Wait for any current regression run to finish before changing source files.

```bash
unzip -o "$HOME/Downloads/anka110-tc144-frame-loader-fix.zip" \
  -d /Users/enginatik/git/cee/anka &&
cd /Users/enginatik/git/cee/anka &&
touch src/lib.rs &&
python3 scripts/run-anka-debug.py \
  --log target/calls-acceptance/frame-loader.log -- \
  cargo test --release --lib --features qemu-frames \
  anka64::core::tests::frame_image:: -- --nocapture --test-threads=1
```

The `touch` refreshes the compilation root for this direct Cargo command; it
changes no source bytes. Unlike the TC144 acceptance runner, this focused command
does not otherwise refresh ZIP timestamps.

The filtered run must report **4 passed, 0 failed**. It exercises the optional
feature and does not repeat the compiler bootstrap/P107. All four tests also run
in the next ordinary full regression, through `cfg(test)`. Keep the earlier
47-check/P107 evidence with its source revision; this follow-up needs its own
frame-loader result.

See [verification and input identities](CALLS_FRAME_LOADER_FIX.json).
