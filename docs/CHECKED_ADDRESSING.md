# Checked scalar addressing correction

Recorded 2026-12-17, immediately after the accepted TH141 dependency-header
continuation. Nano remains the current milestone. This correction closes the
address-wrap inconsistency before further compiler/library work.

**Latest laptop result:** the [build correction](CHECKED_ADDRESSING_BUILD_FIX.md)
closes the initial 13 compiler diagnostics. The corrected build and
[129 focused Rust tests](CHECKED_ADDRESSING_FOCUSED_ACCEPTANCE.md) now pass:
112 core tests, including all eight new addressing tests, and 17 mapping tests.
The subsequent [full ordinary regression](CHECKED_ADDRESSING_ACCEPTANCE.md)
also passes: **2,476 passed, zero failed, 42 ignored** in 2,789.68 seconds.
This closes the remaining regression gate; merge is not yet recorded.

## Cause and implementation

DN-49 added checked signed effective addresses for `ldb`/`stb` while explicitly
leaving older word instructions unchanged. `ld`/`st`, `ldh`/`sth` and `xchg`
still used `wrapping_add`. A wrapped destination could resolve to an otherwise
authorized object. Fabric permission checking cannot recover the original
arithmetic once the CPU has discarded the overflow.

`src/anka64/core/addressing.rs` now supplies one checked request builder.
Loads, stores and `xchg` pass the original base and signed displacement to it.
Instruction fetch passes PC with displacement zero. All widths share the same
range resolver; protected-pointer mapping and public AddressMap consumers use
that resolver too. The old first-match resolver and separate byte request
builder are removed.

| Stage | Required condition |
|---|---|
| Effective address | `base.checked_add_signed(displacement)` succeeds; the decoded I-format displacement remains signed 18-bit. |
| Virtual span | Nonempty `[address,address+length)` has a representable `u64` exclusive end. |
| Mapping | The entire span fits one entry. Any second intersecting entry, even a partial overlap or same-object duplicate, refuses it. Adjacent entries cannot be stitched. |
| Object span | Object offset addition and its exclusive end both fit `u64`. |
| Fabric | Original object, access kind, exact width/length and context reach the existing authorization, generation and commit checks. |
| Refusal | `TranslationFault` occurs before any operand transaction; destination, tags, flags, PC, return authority and backing bytes stay unchanged. A successful instruction fetch may already be recorded. |

The exclusive-end rule is the existing protected-mapping/Fabric convention:
`MAX-width` plus `width` is representable; a request including address
`u64::MAX` is not. Zero-sized mapping entries have no coverage. An overflowing
mapping that intersects the request is invalid; a disjoint high mapping cannot
wrap into a low-address alias. This is per-request validation, not certification
of every unused map entry.

Exact byte stores still need only write authority and never perform an enclosing
word read. Narrow loads still zero-extend. `xchg` snapshots its source/base before
updating a destination that aliases the base register. Protected application
frames still prohibit raw scalar memory instructions. Existing data alignment
behavior, fetch alignment, pointer-cell alignment and fabric fault handling are
preserved. No opcode, C ABI, wire format or generated ISA table changes.

`lea`, ordinary scalar ALU arithmetic and branch-target arithmetic are outside
this correction. `lea` computes a scalar and does not access memory; this change
does not establish provenance for a raw scalar produced by prior arithmetic.

## Resource and integration review

The address width, instruction displacement width and operand widths are
architectural representation facts, not configurable capacity ceilings. The
resolver adds no allocation, cache, table, loop budget or policy knob. It scans
the existing mapping entries once with constant auxiliary storage. The existing
scalar-read path remains allocation-free; its regression tests are selected.

The signature review covers every private memory-helper call, including tests.
Public AddressMap signatures are unchanged. Their consumers include syscall
range admission, spawn descriptors, DMA buffers, development launches and
protected-pointer loads/stores. Full-span requests now reject ambiguity instead
of silently taking the first entry. Existing valid disjoint mappings retain
their object offsets. Compiler, linker and policy configuration bytes are unchanged.

## Verification and laptop commands

The two Kleis pairs pass **104 positive witnesses and 104 explicit hostile
disproofs**, including signed extrema, every width, exclusive-end boundaries,
overlaps, object-offset overflow, authority separation and refusal-state
projections. There are no safety axioms. These contracts are not a proof of all
Rust code or hardware speculative behavior; the mapping pair models two entries,
with actual map iteration covered by Rust tests.

**85 gate checks and five runner checks pass.** Shell syntax is checked. See
[recorded output](CHECKED_ADDRESSING_CHECKS.log) and
[source identities](CHECKED_ADDRESSING_VERIFICATION.json).

Eight new Rust tests exercise actual encoded instructions, both displacement
signs and I-format extrema, destination/base aliasing, preserved pointer kinds on
fault, all access widths, exact transaction spans, wrong/stale authority, fetch
boundaries and overlapping maps. A separate `i128` oracle checks translation
across 1,440 base/displacement/width/access-kind combinations. The wrapped-address
cases first prove that the wrapped destination is mapped and authorized.

**Rust compilation and execution have not run in this delivery workspace.** Run:

```sh
bash scripts/check-anka110-checked-addressing.sh
bash scripts/check-anka110-checked-addressing-runtime.sh --focused
```

The focused runner first compiles every library test, including ignored tests,
then runs core regressions and existing spawn/mapping tests. It does not run a
compiler fixed point or the full suite. It reuses the existing Cargo build
directory and watchdog. Explicit environment/configuration selections are
preserved, including invalid values that must be diagnosed by their consumer.

After focused acceptance, run the full ordinary regression before merging:

```sh
bash scripts/check-anka110-checked-addressing-runtime.sh --full-regression
```

Logs are under `target/checked-addressing-acceptance/`. The full suite still
excludes ignored guest tests. The earlier
[header acceptance](DEPENDENCY_HEADERS_LAPTOP_ACCEPTANCE.md) covers the supplied
baseline, not this subsequent CPU change.
