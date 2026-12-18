# TC143 source integration inventory

Audited against the supplied current archive plus the accepted TC142 fixture
and documentation overlays; identifiers and source hashes are in
[COMPACT_EMISSION_VERIFICATION.json](COMPACT_EMISSION_VERIFICATION.json).
The table records the pre-migration conventions that guided the implementation.
All listed current production paths have now been migrated. Historical frozen
bootstrap sources stay explicit exceptions; their padded output is not current AOM.
[Implementation verification](COMPACT_EMISSION_IMPLEMENTATION_VERIFICATION.json)
binds the initial implementation source and policy hashes. The subsequent
[seed correction](COMPACT_EMISSION_SEED_FIX.md) records the laptop's first failure
and the corrected source hashes. [Laptop functional acceptance](COMPACT_EMISSION_ACCEPTANCE.md)
now closes the corrected focused checks, guest paths and full regression. The
[contract and decision](COMPACT_EMISSION.md) are authoritative.

| Producer/consumer | Observed convention | Required compact change |
| --- | --- | --- |
| `src/anka64/guest_compiler/canonical_source.rs`, `canonical_emit`, branch/call patchers and reserved function prologues | Full word store containing instruction + NOP, position +8; fixups overwrite both halves | Emit/patch exactly four bytes; resolve prologues and logical labels consistently; preserve the next instruction |
| `userspace/system/compiler/ankacc2_stage3.c` | Padded emission, branch/prologue patching, address-bearing records | Four-byte emission and current layout throughout; leave real eight-byte data writes intact |
| `userspace/system/compiler/ankacc2_abi2.c` | Same slot convention plus typed frames/literals/statics | Preserve every typed descriptor and map every instruction address; migrate all recipe checks |
| `src/anka64/aom.rs` | Versions 1/2/3, code/export alignment 8, relocation width 8, `AOM_RELOC_CALL_PC20` | Current compact version and code alignment 4; width 4 and accurate OFF22 naming; exact section-gap admission |
| `userspace/system/compiler/ankald.c`, `rb`, `wb`, `patchall`, `recipevalid` | 64-bit CALL/PFRAME patches; recipe prefix at site −8 | Four-byte patches, prefix at −4, deterministic metadata merge and section layout; keep byte-helper optimization separate |
| `src/anka64/ankald.rs` and `ankald/storage.rs` | Eight-byte entry checks, slot verification, literal/code contiguity | Admit four-byte entries and exact aligned literal boundary, patch within four bytes, validate full linked image |
| `src/anka64/pointer_frames.rs` | Manifest versions 2/3/5, frame endpoints aligned 8, `chunks_exact(8)` with high NOP, relocation footprint 8 | New manifest identity; scan every real four-byte instruction; retain all branch, call, frame, exit, public type, literal and static checks |
| `src/anka64/dev_compiler.rs`, `dev_compiler/bootstrap_tables.rs` | Development output and launch alignment assumptions, output/table geometry | Propagate selected bounds; accept valid offset 4 and refuse overflow/unresolved labels; use actual OFF22 width |
| `src/anka64/compiler_adapter.rs`, `compiler_adapter/protected_modules.rs` and submodules | Capacity, transport, validated output and code/metadata materialization | Bind compact identity and exact extents before exposing private output; charge gap and all live backing/storage |
| `src/anka64/static_storage.rs` and `static_storage/`, `fabric/static_storage.rs` | Code-site static initialization/relocation recipes and per-instance state | Remap code sites; retain exact data object sizes, alignment, pointer kinds, ownership and instance isolation |
| `src/anka64/os/compiler_retry/{capture,loader,publication}.rs`, `service.rs`, published execution | Checked artifact capture, frozen policies, publication and reuse | Validate the actual new format at each use; retain selected limits, source/configuration binding, sealing and fresh admission |
| `src/anka64/cc2_fixed_point.rs` and `userspace_rebuild.rs` | Complete self-build lineage and exact bytes/code/literal/entry comparison | Keep comparison unchanged; rebuild both generations, update only format-dependent fixtures and evidence |
| `src/anka64/isa.rs`, `core.rs` | Four-byte fetch; signed OFF22; CALL saves PC +4 | Keep semantics unchanged; test exact boundaries and current-PC origin |

## Additional findings resolved during implementation

- ABI-2 packs function address and flags in one word. Clearing three bits rounded
  valid compact targets down by four bytes; it now clears only the two tag bits.
- Core literal/static admission added offsets directly to code length. It now
  uses `align8(code_size)`, with short 20-byte literal and 44-byte static code tests.
- Protected v6 always carries literal/static counts, including zeros. Streaming
  capture and handwritten fixtures now agree with the full parser.
- All CALL code patches are four bytes. Metadata/data words stay eight bytes;
  public type evidence keeps its independent ATY1 version.
- The large-application 2 MiB ceiling was outside configuration. Its required
  selected field now reaches linker controls, validation, machine charging and
  producer identity. No default budget was increased.
- The active bootstrap needs four-byte raw construction access. Trusted-only
  `ankaload32`/`ankastore32` lower to existing halfword instructions; protected C
  cannot invoke them. No ISA instruction or arbitrary binary rewrite was added.
- The seed's OFF22 bounds must be constructed within IMM18 and its three-register
  expression backend. Its relative control flow also permits code placement
  beyond the old zero-base window, using the existing selected image budget and
  placement manager. The focused sequence checks these before a guest rebuild.

## Representation review

Audit each match by meaning, not by numeric substitution:

| Value | Meaning | Action |
| --- | --- | --- |
| 4 | Architectural instruction width | Current compact emission/patch stride |
| 8 | Scalar word, metadata alignment, serialized word or old instruction slot | Change only old instruction-slot uses |
| 16 | Protected pointer pair/other record sizes | Preserve unless a separate established format rule requires otherwise |
| 22 | BCC/CALL signed displacement bits | Full range, no 20-bit shortcut or silent mask |
| 26 | PFRAME unsigned ordinal bits | Check rebased prefix + ordinal before encoding |
| Policy field | Source/output/workspace/table/dispatch/trace bound | Carry the selected value through every consumer; no hidden fixture ceiling |

Test code lengths 4, 8 and 12, entries at both 0 and 4, and a final four-byte
capability. An aligned section gap must not be mistaken for another instruction.
Keep true 64-bit source headers, workspace words and data objects unchanged.

TC143's per-record formal predicates deliberately do not encode the entire
existing AOM/manifest grammar. Runtime conformance must retain exact manifest
consumption, duplicate/unknown rejection, all records including the last, public
signature matching, local shapes, pointer kinds, initialization and lifetime.
The publication predicate assumes those trusted checkers have actually run.

## Evidence required before acceptance

- Exact format fixtures and parser/linker hostility at both native and guest paths.
- Configured small-limit refusals and the same request succeeding with an explicit
  sufficient policy; no default inflation to hide a failing bound.
- Exact CC2_1/CC2_2 equality over every byte plus code/literal/entry geometry;
  deterministic source and effective policy identity.
- Stage-3 and ABI-2 guest behavior, fresh instance/static/pointer isolation,
  preserved faults and required audit/authority effects under the stated model.
- Same-source benchmark deltas and actual wall time, without interpreting host
  time or instruction counts as RTL cycle measurements.
- Full ordinary regression on the developer machine, with retained revision and
  configuration identities. The accepted TC142 baseline remains historical evidence.
