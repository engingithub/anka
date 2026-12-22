# TC145 publication fixture correction

**Accepted follow-up, 2026-12-22:** the final fixture, close-lifetime and workspace
corrections passed the focused, guest and ordinary regression selections. See
[TC145 acceptance](STDIO_FORMATTING_ACCEPTANCE.md). This document preserves the
earlier failure and correction sequence; its rerun commands are historical.

Follow-up: the supplied laptop rerun confirms that this image-size correction
worked and all six modules linked. Its nine-byte positive adapter case was
invalid, and the following application handoff exposed retained linker trace
capacity. See `STDIO_FORMATTING_TRACE_HANDOFF_FIX.md` for the next correction
and continuation. The results below describe the earlier patch.

The uploaded laptop log shows a successful Rust build and ten successful
focused checks. The eleventh focused case failed in `prepared()` at
`compiler_adapter.rs:466` with `CompilerImageTooLarge`, before linking or running
stdio. The runner correctly stopped before the expensive guest fixed point.
Two repeated focused runs have the same failure. This is not a stdio loop.

## Cause and correction

The shared publication test producer emitted MOVI/STB for every payload byte,
using eight instruction bytes per source byte plus its control code. Both stdio
and format exceeded the selected 2,097,152-byte `bootstrap_output_bytes` policy.
The output arena itself was not exhausted.

The producer now copies read-only literal data with a constant-size guest loop.
A balanced local CALL/RET obtains the literal address relative to the actual
mapped PC. It restores the launcher's LR, retains the real Fabric stores,
SYS_SEAL, source cursor checks, dirty-scratch exclusion, and protected return.
The literal region has a read grant and is outside the executable code extent.
No host copy replaces the guest producer. All changes to this Rust file are
inside its existing `cfg(test)` module.

| Module | Payload bytes | Previous image bytes | Corrected image bytes |
| --- | ---: | ---: | ---: |
| stdio | 274,688 | 2,197,744 | 275,048 |
| format | 328,240 | 2,626,168 | 328,600 |
| dirent | 52,624 | 421,216 | 52,984 |
| errno | 5,224 | 42,016 | 5,584 |
| locale | 62,248 | 498,208 | 62,608 |
| probe | 166,992 | 1,336,168 | 167,352 |

Every corrected image contains 360 code bytes plus the exact payload. Those
counts come from the diagnostic that reads the actual Asm64 emitter statements
and canonical descriptor table; Rust execution remains a separate check.
Output reservation still includes aligned private scratch and its sentinel.
`ANKA_COMPILER_RUN_CONFIG` continues selecting the image and output limits;
explicit insufficient limits refuse with required/available values. No default
budget, compiler implementation, AOM, metadata format or exact fixed-point
comparator changed. The six native AOM inputs remain byte-identical.

The focused selector now checks all six fixture geometries before guest work,
then tests a non-word-sized tail, the largest actual module, and the existing
18-bit boundary case. The real source/control/status refusal test remains in
the selector. The native diagnostic checks exact copy bytes, sentinel boundaries,
PC-relative relocation, corruption/status visibility and explicit small/large
policy selections. Its interpreter is not the protected Rust/Fabric oracle.

## Evidence and continuation

Executed here: five source-driven diagnostic tests and ten runner tests, all
passing; Python 3.9 syntax checks; unchanged compiler and fixed-point source
identities; every payload checked against the uploaded archive. No corrected
Rust build, protected execution or fixed-point run was performed remotely.
The user's earlier ten focused passes apply to the original overlay.

Apply this correction over the existing TC145 overlay, then continue:

```bash
cd /Users/enginatik/git/cee/anka &&
unzip -o "$HOME/Downloads/anka110-stdio-publication-fixture-fix.zip" -d . &&
python3 scripts/test_anka110_publication_fixture.py &&
python3 scripts/test_anka110_stdio_runner.py &&
bash scripts/check-anka110-stdio-runtime.sh --guest-only
```

This reuses the selected Cargo cache, refreshes the compilation timestamp,
builds once, runs the focused prerequisites, and only then starts the ignored
exact fixed-point/both-compilers witness. The already-passed native library
suite is not repeated by this continuation. No manual touch is needed.
After that succeeds, run `--full-regression` once.
