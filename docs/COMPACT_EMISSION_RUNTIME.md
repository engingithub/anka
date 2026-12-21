# TC143 compact emission: implementation and runtime acceptance

Status, **2026-12-18, America/Chicago**: [laptop functional acceptance is
complete](COMPACT_EMISSION_ACCEPTANCE.md); merge is not yet recorded. The supplied
runs cover the Rust build, exact fixed point, combined Stage-3/ABI-2 guest suite,
all 33 corrected focused checks and P107 (397.05 seconds). The developer reports
the full ordinary regression passed: **2,503 passed, zero failed, 45 ignored in
1,726.00 seconds**, watchdog exit 0. Both linked CC2 generations have
`code=417824`, `backing=417824`, `entry=249856` and pass the unchanged exact
comparator. The [regression correction](COMPACT_EMISSION_REGRESSION_FIX.md) closes
the 15 earlier fixture failures. The original benchmark rerun remains separate.

## Implemented path

Active CC_B, Stage-3 and ABI-2 emit consecutive four-byte instruction words.
The trusted bootstrap uses `ankastore32`/`ankaload32`, lowered to existing
halfword instructions. Protected C applications cannot invoke those raw-address
construction primitives. ABI-2 writes its private output through protected byte
access. There is no new ISA instruction and no post-publication binary rewriting.

AOM v4 has four-byte code alignment and four-byte relocation patches. Protected
manifest v6 always includes literal and static counts, even when zero. Old AOM
and protected manifest versions are refused; ATY1 public-type evidence retains
its independent version 4. Genuine NOP instructions remain legal.

Instruction addresses, forward calls, branch fixups, prologues, frame ranges,
literal sites, static recipes and linker PFRAME rebasing use the same compact
geometry. Data words remain eight bytes and protected pointer cells remain
sixteen bytes. Metadata starts at `align8(code_size)` in linked images, and at
`align8(112 + code_size)` in AOM. A possible four-byte zero gap is outside code.
Both literal and static admission now use that aligned base.

The ABI-2 function table previously cleared three low address bits when removing
flags. This would silently round a valid target at 4 modulo 8 down to the wrong
instruction. It now clears only the two flag bits; native tests exercise an actual
forward definition at offset 116. Last-slot tests verify that a four-byte patch
does not touch its neighbor or require eight writable bytes.

Streaming capture, loaders, result validation and producer identity use the
current format. Native static-storage and union/locale AOM fixtures have been
regenerated from the real current C producers. The optional `qemu-frames` loader
required v6 at the TC143 checkpoint. TC144 advances the canonical manifest to
v7; the [frame-loader correction](CALLS_FRAME_LOADER_FIX.md) removes the duplicated
version guard while preserving the frame-only restriction. External callers must
supply current metadata at the aligned boundary. The four optional-loader tests and ordinary regression subsequently passed;
see [TC144 acceptance](CALLS_ACCEPTANCE.md).

The historical frozen bootstrap source is retained for historical tests. The
active development/self-build source is compact. This does not admit old padded
AOM as current input.

## Capacity checks before long tests

No existing numeric budget was increased. `config/compiler-run.conf` now requires
`large_application_output_bytes=2097152`, replacing the hidden 2 MiB large-image
constant. It is independent of ordinary application and producer output limits.
The selected value reaches linker controls, validation, machine charging, native
diagnostics and producer identity. Missing or invalid selections fail rather
than falling back. A complete custom file selected by `ANKA_COMPILER_RUN_CONFIG`
must include this new field.

Measured complete-tool headroom with the checked-in profile:

| Resource | Observed use | Selected allowance | Remaining |
| --- | ---: | ---: | ---: |
| ABI-2 function entries | 228 | 256 | 28 |
| Maximum ABI-2 function locals | 1,382 | 2,048 | 666 |
| ABI-2 source with length envelope | 163,429 bytes | 262,144 bytes | 98,715 bytes |
| ABI-2 AOM output | 1,425,288 bytes | 4,194,304 bytes | 2,769,016 bytes |
| Bootstrap tables | 307,200 bytes | 1,048,576 bytes | 741,376 bytes |
| Linker placement for actual ABI-2 build | 5,791,744 bytes | 25,165,824 bytes | 19,374,080 bytes |
| Linker placement at selected artifact ceilings | 18,878,464 bytes | 25,165,824 bytes | 6,287,360 bytes |

Function entries are the nearest measured compiler-table limit. Future growth
must select both sufficient row counts and table backing; increasing output
alone cannot fix table exhaustion. Source, output, tables, stacks, service storage,
owner quotas, linker backing, work and wall-clock deadlines remain distinct.
The preflight checks current concrete native/service backing geometry too; a
larger configured output is not a promise that every machine has enough RAM.

BCC/CALL use signed **22-bit word** displacements, from -2,097,152 through
2,097,151. PFRAME ordinals have **26 bits**. These are architectural fields,
not configurable budgets. Patchers reject an out-of-range displacement before
encoding; tests cover both exact OFF22 endpoints and the next word outside each.

The Rust AST seed has a separate **signed 18-bit MOVI literal field** and a
three-register expression backend. Its branch limits are built from small
shift/subtract expressions, with geometry and range checks kept within that
backend's depth. The focused runner audits every statement expression and
literal in the actual seed before compiling it. The seed may now occupy an
allocated code region when it exceeds the old 28 KiB zero-base window; the
selected `bootstrap_output_bytes` image ceiling and checked placement admission
still apply. Fixed workspace/source/output ABI addresses are not increased.

`config/compact-acceptance.json` selects a 1,200-second guest phase deadline,
matching the existing TC142 acceptance profile. `ANKA_TC143_ACCEPTANCE_CONFIG`
selects another file; an explicit `ANKA_DEBUG_TIMEOUT_SECS` takes precedence.
The existing watchdog, selected dispatch budgets and progress diagnostics remain.
The runner does not enlarge any of these on failure.

## Evidence available

[Final acceptance by laptop run](COMPACT_EMISSION_ACCEPTANCE.md) supersedes the
initial pending statuses in the historical verification records.

- Kleis: 92 gate tests, four case checks, 190 positive witnesses and 190 explicit
  hostile disproofs. The metadata contract's RET opcode was corrected from 51 to
  the actual ISA opcode 56 before this run.
- Native: **165 tests across 16 suites**, plus complete-tool resource preflight
  and three fixture consistency checks. These run actual C producers/linker with
  host adaptations for memory and shifts; they do not establish Rust CPU or
  Fabric conformance.
- Complete emitted preprocessor: 107,180 code bytes, 26,795 instructions, zero NOPs.
- Complete emitted guest linker: 84,888 code bytes, 21,222 instructions, zero NOPs.
- Complete emitted Stage-3 compiler: 288,032 code bytes, 72,008 instructions, zero NOPs.
- Linked protected ABI-2 compiler: 637,240 code bytes, 159,310 instructions,
  zero NOPs; complete image 1,260,976 bytes.

These are **static emitted instruction counts**, not executed counts, wall-time
speedups or RTL cycles. The developer's original three benchmark workloads must
be measured again after functional acceptance.

Evidence: [Kleis output](COMPACT_EMISSION_KLEIS.log),
[native checks](COMPACT_EMISSION_NATIVE.log),
[preflight](COMPACT_EMISSION_PREFLIGHT.json), and
[source/configuration verification](COMPACT_EMISSION_IMPLEMENTATION_VERIFICATION.json).

## Run on the developer Mac

The accepted corrected continuation used the following commands. Keep them for
reproduction or a new failure; this documentation-only update requires no rerun:

```sh
touch src/lib.rs
bash scripts/check-anka110-compact-runtime.sh --regression-fixes-only
```

This rebuilds the test binary and runs the 16 original focused checks plus 17
short regression checks before P107. The latter group contains the 14 cheap
failing tests, a positive lifetime control and two complete-image loader/reuse checks.
All independent short regression failures are collected; none permits P107 to
start. The separate fixed-point-only and TC142 guest-only suites are not repeated.
P107 still constructs its own required producer lineage and executes the protected
compiler; it cannot be replaced by a fixture pass. After this selection succeeds,
run `--full-regression`. The full suite includes its own P106 and P107 checks.

From the repository after applying the implementation archive, start with:

```sh
bash scripts/check-anka110-compact-runtime.sh --focused-only
```

This runs compact native boundary checks and resource preflight, compiles the
complete Rust test binary with `cargo test --release --lib --no-run`, then runs
short exact tests for seed encoding, actual CALL/BCC patch execution at zero and
at a relocated base, layout boundaries and selected image rejection, followed
by format/linker/metadata/identity, aligned literal/static admission, fixed-point
geometry, storage and generated fixture admission.
Build/native/seed-preflight failures stop immediately. The independent short
regression group collects all failures before stopping. Every named test must
actually run and pass; zero selected tests cannot count as success.

After the focused checks pass:

```sh
bash scripts/check-anka110-compact-runtime.sh --guest-only &&
bash scripts/check-anka110-compact-runtime.sh --full-regression
```

The guest selection checks the active seed first, then the existing TC142
Stage-3/ABI-2 guest path with complete compiler lineage, current library modules
and fresh linked executions. The ordinary full suite includes the exact p106
fixed-point and p107 protected compiler rebuild regressions. It does not imply
that every separately ignored acceptance test has run.

For a narrow failure investigation, select one of:

```sh
bash scripts/check-anka110-compact-runtime.sh --fixed-point-only
bash scripts/check-anka110-compact-runtime.sh --abi2-only
bash scripts/check-anka110-compact-runtime.sh --native-only
```

`--abi2-only` selects the existing p107 regression. `--native-only` runs no Rust.
The script is a Bash-3-compatible wrapper around the selector; there is no empty
shell array under `set -u`, and selectors never implicitly start the full suite.

Keep `target/compact-acceptance/result-*.json`, `preflight.json` and logs with the
tested source revision. Result files bind source and effective configuration
hashes and record only that selection's result. A reused producer must still pass
its exact identity checks; cases retain fresh runtime authority and isolation.

## Fixed-point requirement

`src/anka64/cc2_fixed_point.rs` is byte-for-byte unchanged. Its comparator requires
equal complete bytes, `code_size`, `lit_start` and `entry`, and still constructs
both successive generations. No normalized comparison, NOP stripping, reused
second generation or lowered acceptance threshold is introduced.

The supplied laptop runs establish that comparison and successful Stage-3 and
ABI-2 execution. The corrected focused continuation and reported full regression
now pass. The regression correction changed only Rust test bodies/fixtures, native
diagnostics, the acceptance runner and documentation; the compiler, linker, core
admission, selected limits and fixed-point implementation remained unchanged.
Keep all selection logs with their source revisions. Nano and upstream dependency
build acceptance remain separate work.
