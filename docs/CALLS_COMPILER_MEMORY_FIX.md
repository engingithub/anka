# TC144 compiler-machine memory correction

2026-12-21. Apply to the current TC144 checkout in the same PR.

## Observed failure and missed boundary

The supplied laptop log passes the release build and all ten focused Rust checks,
including admission of 54 AOM files and execution of 52 cases in fresh protected
instances. The exact guest compiler fixed point passes with a 470,200-byte image
and entry 261,232. The Stage-3 multi-module probe then runs twice and exits 42.

ABI-2 producer construction fails before executing any compile instructions:
`source_bytes=182180`, `output_capacity=8388608`,
`protected producer compilation: Placement(OutOfMemory)`. The previous preflight
checked compiler output/scratch, linker and service storage, but omitted the
development compiler machine's hardcoded 7 MiB placement pool. The output alone
was 8 MiB. This was a missing preflight boundary, not an infinite guest loop.
The log's fixed-point success belongs to the preceding source revision; it does
not complete TC144 acceptance or establish acceptance of this correction.

## Configurable host memory

`config/compiler-memory.conf`, selected by `ANKA_COMPILER_MEMORY_CONFIG`, replaces
the hardcoded physical RAM, virtual ceiling, placement base/size and supervisor
stack. It has independent application/bootstrap and producer profiles:

| Setting | Application/bootstrap | ABI-2 producer construction |
| --- | ---: | ---: |
| RAM | 16 MiB | 64 MiB |
| Virtual ceiling | 16 MiB | 64 MiB |
| Placement base | 65,536 bytes | 65,536 bytes |
| Placement pool | 7 MiB | 56 MiB |
| Supervisor stack | 16 KiB | 16 KiB |

The compiler's child stack remains selected by `structures.conf`. Source, output,
table and execution allowances remain in `compiler-run.conf`. Increasing an output
allowance does not silently enlarge memory, clamp that allowance, or retry after
exhaustion. Supply a complete alternate memory file when changing the profile:

```bash
ANKA_COMPILER_MEMORY_CONFIG="$HOME/anka-compiler-memory.conf" \
  bash scripts/check-anka110-calls-runtime.sh --rust
```

Configuration parsing requires every key, rejects duplicates/unknown keys and
invalid versions, and checks page alignment, representability and placement-pool
containment. Before allocating Fabric RAM, runtime admission sums every live
page-rounded object: launcher, compiler image, source envelope, output, workspace,
tables, and the immutable adapter profile when present. It separately accounts
for the child stack/trap and, for supervised bootstrap, the simultaneously live
parent stack/trap. Kernel physical allocation starts at the checked pool end.
Failures identify the selected key and required versus available bytes.

Virtual placement propagates the selected ceiling into bootstrap-table headers.
The guest table initializer also contained a separate 16 MiB address ceiling;
it now checks signed address representability and overflow while the loader's
selected geometry and Fabric mappings enforce the actual allowance. Its count,
directory identity, exact-capacity, type and authority checks remain in place.
The updated BT121 model distinguishes the selected ceiling from address width.

The linked compiler launcher now sits immediately after the compiler backing and
uses a checked signed PC-relative CALL. A larger output arena had also moved the
compiler beyond CALL's reach from address zero. Moving the launcher preserves
ordinary CALL/RET return authority and does not widen or truncate OFF22. Actual
out-of-range or misaligned calls still refuse. Page/instruction widths and wire
formats are representation constraints, not adjustable memory allowances.

Prepared-producer reuse binds the effective compiler memory profile alongside the
existing construction policies. The runner propagates and records the exact file
hash. Two linker negative tests also used literal replacements of obsolete 32 MiB
defaults; they now replace an exact named key and assert it exists once.

## Measurements and verification

The corrected native preflight produces a 470,344-byte linked Stage-3 compiler,
entry 261,376. The change comes from the table initializer's checked arithmetic;
it does not change the fixed-point equality requirement. The ABI-2 source and
protected producer output remain unchanged.

| Producer construction boundary | Required | Selected available |
| --- | ---: | ---: |
| All placed objects, actual compiler/source/table sizes | 9,383,936 bytes | 58,720,256 bytes |
| Placed objects at selected compiler/source/table ceilings | 11,829,248 bytes | 58,720,256 bytes |
| RAM end including pool and child stack/trap | 59,838,464 bytes | 67,108,864 bytes |
| Virtual end, actual sizes | 10,485,760 bytes | 67,108,864 bytes |

The selected bootstrap ceilings also fit the application profile: 5,537,792
placed bytes in its 7,340,032-byte pool, with both process stacks/traps included
in the separate RAM check. Runtime admission uses actual bytes, not this estimate.

- 119 native C/Python tests pass. A new test reproduced rejection of the actual
  guest table initializer at 16 MiB before the fix; it now passes at 16 and 24 MiB
  and still rejects an overflowing table extent before installing a directory.
- The 52 cases / 54 AOM fixtures regenerate exactly; the AOM bytes and fixture
  manifest are unchanged. The correction evidence records the new compiler hash.
- BT121: 44 positive witnesses pass; all 44 paired hostile witnesses are explicitly
  disproved. These include selected larger/smaller limits, exact boundaries,
  overflow, directory substitution, and a quantified non-wrapping extent property.
- The Rust runner now executes 17 exact focused checks before the ignored guest
  test. New checks exercise selected memory, both process stacks, relocated CALL
  boundaries, producer reuse, and a tiny guest compiler using the real selected
  producer output/source path. This catches setup failures before self-hosting.
- Rust build, focused execution, corrected guest fixed point, ABI-2 acceptance and
  full regression have **not** run here. They remain developer-machine checks.
  `src/anka64/cc2_fixed_point.rs` is byte-identical to the supplied archive.

The supplied archive also dates several sources at 12:00 local time, later than
the morning test run. ZIP timestamps have no timezone; future build inputs can
make Cargo recompile at every focused test. The runner now refreshes future-dated
build inputs and the compilation root once, preserving all file contents. Tests
check this behavior, and the result records which future timestamps were changed.
The correction ZIP uses America/Chicago timestamps. No manual touch is needed.

The native adapter and Kleis proofs do not replace Rust/Fabric execution or prove
whole-compiler correctness. Retain the new guest and regression results together.

Evidence: [identities](CALLS_COMPILER_MEMORY_FIX.json),
[native transcript](CALLS_COMPILER_MEMORY_NATIVE.log),
[Kleis transcript](CALLS_COMPILER_MEMORY_KLEIS.log),
[measured preflight](CALLS_PREFLIGHT.json), and
[supplied failure log](CALLS_COMPILER_MEMORY_FAILURE.log).

## Apply and resume

```bash
unzip -o "$HOME/Downloads/anka110-tc144-compiler-memory-fix.zip" \
  -d /Users/enginatik/git/cee/anka &&
cd /Users/enginatik/git/cee/anka &&
bash scripts/check-anka110-calls-runtime.sh --rust
```

The runner does native/preflight work,
builds once, performs focused prerequisites and then runs the exact guest fixed
point and both compiler paths. After that passes:

```bash
bash scripts/check-anka110-calls-runtime.sh --full-regression
```

Keep `target/calls-acceptance/result-rust.json`, `result-full-regression.json` and
their logs with this source revision. Do not treat the earlier Stage-3 success as
a substitute for the new fixed-point run.
