# TC154 — selected C32 runtime implementation

2026-12-24. The developer's laptop passed all 342 positive and 342
explicitly disproved hostile Kleis witnesses and the 11 supporting Python
tests. The formal definitions and TC142 decoder/encoder are unchanged. See
[the laptop acceptance](UCHAR_ACCEPTANCE.md) and [test-harness correction](UCHAR_STORAGE_REPAIR.md).
This implementation selects only the source-derived C32 interface from
[TC154](UCHAR.md); it is not complete C23 Unicode support.

## Implementation

- `userspace/include/uchar.h` selects `char8_t` (one byte), `char16_t`
  (two bytes), and the existing canonical `char32_t` (eight bytes,
  unsigned) and `mbstate_t` (64 bytes). `<wchar.h>` and `<uchar.h>`
  agree in either inclusion order. No new exact-32 integer ABI,
  C8/C16 conversions or complete-header version claim.
- `userspace/lib/uchar.c` implements `mbrtoc32` and `c32rtomb` as a
  separate, real linkable module over the TC142 wide codec, locale and
  errno modules. Signed wide temporaries are not reinterpreted as
  unsigned character pointers. The full unsigned scalar carrier is
  validated before conversion. The two C32 default states are private
  and independent of each other and TC142's wide defaults.
- The decoder stages state, validates full protected state access before
  reading, uses a current checked byte read and stops at NUL, first
  complete scalar, first invalid byte or caller length. No speculative
  lookahead. The encoder stages at most four bytes (UTF-8 geometry),
  checks the full destination and physical non-overlap with state
  before byte publication, and commits state last. Complete typed scalar
  output is checked separately. These are existing TC134/BA155
  operations, not unchecked pointer casts or a new ISA instruction.
  Protection failures are not mapped to EILSEQ.
- The existing execution/access machinery supplies per-access current
  validation; span preflight is **not** a new atomic multi-object
  transaction. Concurrent mutation of one state is outside the
  specified contract. This implementation does not claim that a later
  asynchronous revocation can roll back an already-admitted output
  write. The formal commit witnesses depend on current commit exclusion;
  guest acceptance is separate.
- TH141 revision 7 publishes the reviewed `HAVE_UCHAR_H` declaration
  fact with the canonical type-provider hashes and source receipts.
  No GNU working-conversion or replacement claim, no host fallback.
  NLS and UTF-8 remain selected. GNU C-locale surrogate byte tokens are
  not native Unicode scalars; the GNU replacement path is still open.

There are no changes to production Rust, compiler sources, linker,
existing locale codec, instruction set, or kernel semantics. The
historical pins remain in [UCHAR_PREDECESSORS.json](UCHAR_PREDECESSORS.json);
the exact selected runtime refinements and new sources are bound
separately in [UCHAR_RUNTIME_SOURCE_PINS.json](UCHAR_RUNTIME_SOURCE_PINS.json).

## Evidence and local acceptance

The 65-check native diagnostic suite exercises PP136, both actual AnkaCC C
compiler sources, actual AOM relocation/linkage with the real four
library modules, canonical header ordering, incompatible typed-pointer
refusal, missing-provider refusal, byte-for-byte compiler-path AOM
equality, and all eleven negative fixtures (compiled and linked only).
The host algorithm adapter uses the same PP136 output with normalized
scalar widths, a diagnostic locale/errno provider and instrumented byte
accesses; it executes the real positive probe, deterministic random
Unicode round trips with every split, malformed input, carrier
boundaries, no lookahead and profile changes. It cannot establish
Fabric protection, revocation or exact guest fixed point.

Native runner evidence: [log](UCHAR_NATIVE.log) and
[verification](UCHAR_NATIVE_VERIFICATION.json).
On the developer laptop, the original full guest selection was:

```sh
bash scripts/check-anka110-uchar-runtime.sh --guest-only
```

The selected guest gate builds the ordinary Rust test binary, performs
storage preflight for each exact bundle, compares the complete AOM and
linked compiler image of the CC2 fixed point, separately compiles the
four actual library modules with each compiler, rejects missing provider,
then compiles/links/runs the positive probe (exit 42) plus eleven protected
fault fixtures per producer. Negative fixtures cover pointer cells,
short scalar/byte/state spans, readonly destinations/state, stale and
one-past input, and state/output overlap. The expected process-level
protection fault alone does not identify the exact faulting instruction;
the laptop observed all eleven Stage-3 and seven ABI-2 fault cases.
Four ABI-2 cases remained unexecuted following retained-storage refusal.
The corrected laptop continuation then passed those four cases, the
positive control, exact fixed point and all five exact link storage
reclamations. See [cumulative acceptance](UCHAR_ACCEPTANCE.md).

Use `--abi2-continuation` to reproduce the focused continuation. Use
`--native` (default) for native checks only; `--focused-only` for
Rust build and storage preflight; `--rust` for both diagnostics and guest;
`--full-regression` for the explicit ordinary regression selection.
Per the [change-impact methodology](DEVELOPMENT_METHODOLOGY.md),
the completed focused continuation suffices for this isolated
header/library change; no full regression was rerun. No remote Rust
compile or tests ran.

Resource profiles and operator overrides are unchanged; see
`config/uchar-acceptance.json` for the selected guest-phase deadline,
`ANKA_TC154_ACCEPTANCE_CONFIG`, `ANKA_DEBUG_TIMEOUT_SECS`,
`ANKA_DEBUG_SILENCE_SECS` (see the watchdog script for actual
configuration), `ANKA_PP_*`, and the existing compiler/service storage,
run, structure and memory policies. A refusal is evidence, not a reason
to increase limits automatically. The guest runner uses the existing
`target/integer-header-build` cache unless `CARGO_TARGET_DIR` is set.

The [fresh pinned dependency audit](UCHAR_DEPENDENCY_AUDIT.md) is native
only and does not accept GNU replacement builds or interactive nano.
