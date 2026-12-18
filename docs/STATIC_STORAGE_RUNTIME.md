# TC140 globals, static storage and linkage implementation

TC142 updates the current public type wire to version 4 and static manifest to
version 5 for union kinds, initialization and member-guard relocation recipes.
[Implementation and validation status](UNIONS_LOCALE_RUNTIME.md) supersede the
wire descriptions below; earlier acceptance remains evidence for its own revision.

Implementation accepted: 2026-12-16. [Consolidated evidence](STATIC_STORAGE_ACCEPTANCE.md). Both compiler sources, the guest linker,
Rust validators, publication/capture consumers and protected loading paths are
updated. Native diagnostics pass. The earlier laptop log confirms the memory
correction, exact compiler fixed point and **ABI-2 service suite: one passed in
3,547.45 seconds**. The ordinary library sweep then reports **2,453 passed,
six failed, 40 ignored** in 2,339.93 seconds.

The [regression correction and timing record](STATIC_STORAGE_REGRESSION_FIX.md)
repairs test-only module geometry, role expectations, mutable-control assertions
and the old code-address ceiling. The focused selector `--regression-fixes-only`
ran successfully; `--resume-regressions` remains available for an optional ordinary
suite rerun. Both skip the already-passed ABI-2 run. **The laptop continuation passes all eight
exact Rust checks**, closing the six failures and checking two adjacent fixture
consumers. [Acceptance by run](STATIC_STORAGE_REGRESSION_ACCEPTANCE.md) records
this separately from the prior ordinary suite and ABI-2. **The final Stage-3
selection passes in 288.34 seconds**, after 280 native checks and two entry tests.
It covers all 21 source cases and four access controls, with the exact fixed point
preserved. Both dedicated guest paths are accepted; no further test rerun is
required for this documentation-only update.

The unchanged [formal contract](STATIC_STORAGE.md) has the previously reported
301 positive witnesses, 301 explicit hostile disproofs and 73 gate checks. Those
results are separate from implementation acceptance.

## Implemented behavior

- File-scope objects, `extern`, internal data/functions, static locals and
  same-unit tentative definitions. Unused extern declarations create no object.
  External tentative unknown-bound arrays complete to one element; incomplete
  internal tentative objects, duplicate definitions and unresolved uses fail.
- Scalar, zero/null, string, array and record initialization, including omitted
  aggregate leaves and designated initialization. Static initialization requires
  constants; automatic-object addresses and fabricated integer pointers fail.
- Forward, self and mutual data references, record/array subobject views and
  one-past positions. Bounds, target identity, pointer cells and final rights are
  validated before an instance can execute. A one-past view cannot be read.
- Per-instance private storage initialized once, retained across calls and
  invalidated on instance retirement. Const storage and its pointer targets have
  separate rights. A const pointer can still refer to a writable object.
- Public type graphs participate in cross-module resolution. Private record tags
  in unrelated units do not acquire a shared public identity merely by spelling.

The existing DR132/GF130/FS129 file/directory implementation is unchanged.
Truncation, atomic append and replacement rename remain separate backend gaps.
Callbacks, indirect calls, extended argument transport, variadics, TLS and
nonconstant C++ initialization are outside TC140.

## Current transport and protection boundary

| Boundary | Encoding / behavior |
|---|---|
| AOM | Version 3 adds data kind 2, internal binding 3 and static section 3. Existing 160-byte symbols remain. Data symbols describe pointers to their object types through ATY1 v3. |
| Function relocations | Existing 48-byte call relocations still target functions only. A data symbol cannot satisfy a function use. |
| Protected manifest | Version 4 retains frame records, includes an explicit literal count, then static objects and reference sites. Data-only modules may have no code; a linked executable still requires a valid entry. |
| Static object | Six u64 words: symbol, byte length, alignment, writable flag, pointer-cell count, relocation count; then padded template bytes, cell offsets and relocations. |
| Data relocation | Five u64 words: destination cell, target, position, view base, view length. These are validated coordinates, never serialized live capabilities. Module targets are symbol indices; linked targets are object ordinals. |
| Address acquisition | Existing protected syscall 29 returns the object associated with an authenticated immutable call site. User integer arguments cannot select an arbitrary object or mint authority. |
| Instance construction | A separate process-lifetime scope uses private backing below the automatic stack range. Static bytes are added to the selected automatic-stack allocation, not subtracted from its allowance. |
| Publication | Complete ordered module bytes bind templates, identities, types, rights and relocation plans. Rust verifies the guest linker's exact result. Core admission binds the static trailer to the current sealed image. |

The loader creates all identities privately before resolving pointer cells,
including cycles. It installs bytes and protected kinds before admitting guest
execution. Failed construction exposes no runnable instance. Existing scoped
identity retirement, backing ownership and cleanup machinery remain authoritative.

AOM v1 raw bootstrap, v2 typed modules and v3 static modules are explicit current
formats with distinct semantics. There is no guessed-layout compatibility path.
The linker control marker is 140; descriptors start at byte 144, after the
private cumulative type-work counter. All producers and consumers change together.

## Resource preflight

Existing `config/compiler-run.conf`, `config/structures.conf` and
`config/application-run.conf` remain operator policies. Linker physical RAM,
placement, virtual space and stack now use `config/linker-memory.conf`, selected
by `ANKA_LINKER_MEMORY_CONFIG`. The producer has 32 MiB RAM and a 24 MiB placement
pool; the application profile retains its existing geometry. Output/table storage, source envelopes,
object geometry, tracking, scratch, call depth and dispatch work stay bounded.
Parser/initializer traversal spends the selected control/expression budget.
Static symbols, pointer cells and relocations use the selected shape allowance.
Input byte geometry bounds manifest counts before allocation; runtime object and
tracking policies apply before identities are exposed.

The raw guest linker now maps after its fixed control page. Its code size follows
`bootstrap_output_bytes`; it no longer needs to fit below address 0x20000.
The bootstrap diagnostic's source/output/table backing follows the selected
policy rather than a fixed 512-KiB output array. The compiler-admission arena
retains the complete immutable image, including metadata, and service input
placement follows its actual extent instead of overlapping a larger compiler.

[Measured preflight](STATIC_STORAGE_PREFLIGHT.json) records source hashes and
actual native-emitted artifact geometry. It checks the full ABI-2 producer,
linker, automatic-stack reservation and service backing before the slow guest
runs. The latest preflight additionally checks the producer linker's complete
page-rounded live transport and selected artifact ceilings, using selected
compiler, structure and linker-memory profiles. Guest logs print the effective
selection. Representational widths remain independent of operator budgets.

## Evidence and laptop commands

**279 tests across 21 native suites and 14 watchdog tests passed.**
[Native run log](STATIC_STORAGE_NATIVE.log) and
[verification record](STATIC_STORAGE_IMPLEMENTATION_VERIFICATION.json) identify
the checked sources. The TC140 native suite compiles the 21 formal source cases
through both compiler paths, checks both module orders, exact templates,
relocations, private names/types, refusal controls and selected work exhaustion.
The regression sweep includes TC139, preprocessing, types, structures, strings,
control flow, arithmetic, bootstrap and output retry. These tests execute adapted
C compiler/linker bodies on the host; they do not execute the Rust protected CPU.

Run the complete selected laptop sequence:

```sh
bash scripts/check-anka110-static-storage-runtime.sh --rust
```

This first runs native checks and geometry preflight, builds the Rust tests, runs
focused schema/linker/admission/publication checks, then both TC140 guest suites
and the ordinary release library suite. The Stage-3 suite establishes the exact
fixed point and exercises the source cases, repeated fresh instances and denied
writes/one-past access. The ABI-2 suite uses the actual service, including capture,
publication, linking, execution and cleanup. Core tests cover simultaneous
instances, state isolation, pointer lifetime and resource/plan denial.

After the first laptop linker failure, run
`bash scripts/check-anka110-static-storage-runtime.sh --resume-linker`. This
rechecks the edited native diagnostics, rebuilds the Rust test binary, then runs
linker control tests, the full linker group, loader/publication checks, both TC140
guest suites and the ordinary library suite. It reuses the existing build cache
and skips the already-passed, unchanged native/preflight prefix. `--linker-only`
stops after the focused linker checks.

Other focused continuations are `--stage3-only`, `--abi2-only`,
`--regressions-only` or `--p107-only`. The new `--regression-fixes-only` runs eight
exact checks after an incremental build; `--resume-regressions` then runs the
ordinary suite. These two selectors also skip unchanged native compiler preflight. With no option, the script
runs native diagnostics only. Watchdog intervals/deadlines and compiler dispatch
budgets remain configurable. Keep logs under `target/static-storage-acceptance`
with this exact source revision; do not combine overlapping selections into an
invented full-suite count.

For the earlier root-return failure, use `--resume-guest`. This runs the two
affected native suites and incremental Rust build, then `tc140_entry_` before
the exact Stage-3 and ABI-2 guest suites and full library regressions. The short
Rust checks execute 40 native-emitted cases through actual guest linking,
receipt publication and protected C entry. They cover all 16 accepted contract
cases, two admitted access controls and two hostile accesses in both producer
profiles. They do not replace compilation by guest CC2. `--entry-only` stops
after these short checks. Source cases retain their original returning `main`;
the direct process-entry API still requires explicit exit.

After ZIP extraction, touch `src/lib.rs` before the incremental test build to
invalidate the crate fingerprint even when archive timestamps predate a cached
test binary. This preserves the build cache and dependencies. See the entry
correction for the exact continuation command.

For the earlier ABI-2 placement failure, `--resume-abi2` ran: selected memory
preflight, incremental Rust build, real transport/producer-link probes,
consumer/loader/publication checks, ABI-2 acceptance, then ordinary library
regressions. `--linker-memory-only` stops after the focused memory, storage and
consumer group. These groups and ABI-2 now pass. See [the measured cause and
profile](STATIC_STORAGE_LINKER_MEMORY_FIX.md). Use the newer regression-only
continuation above for the six failures in the resulting ordinary suite.

Nano remains blocked by target dependencies. The paired compiler probes advance
from 35/45 to 39/45 accepted; all 16 full units still stop at `regex.h`. The refreshed
[native audit](STATIC_STORAGE_NANO_AUDIT.md) is not a successful nano build.
