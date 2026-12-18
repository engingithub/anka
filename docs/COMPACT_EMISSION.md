# TC143: compact 32-bit instruction emission

Decision recorded **2026-12-18**, America/Chicago, after the developer confirmed
TC142 merged to main. **Compact compiler/linker/validation implementation now
has passing formal, native and laptop functional acceptance**, including the
exact fixed point, both guest paths and the reported full regression: 2,503 passed,
zero failed, 45 ignored. [Acceptance evidence](COMPACT_EMISSION_ACCEPTANCE.md)
keeps the runs distinct. Merge and controlled benchmark measurements are not yet recorded.
See [implementation and commands](COMPACT_EMISSION_RUNTIME.md).

## Decision and scope

Make compact instruction emission the next focused task before resuming nano's
stdio/signal, generated-configuration and remaining C/call blockers. Anka64 already
executes fixed 32-bit instructions. The compiler's unconditional extra NOP per
instruction is an emitter/object-format convention, not an ISA requirement.
Remove that convention coherently across the bootstrap compiler, Stage-3, ABI-2,
AOM, guest linker and all protected validation/publication paths.

This is a narrow change to the earlier post-nano optimization sequence. General
peepholes, liveness/register allocation and compiler IR optimization remain after
nano. The `q0`, `rb` and `wb` byte helpers are separate candidates for later
measurement; rewriting them is not part of TC143. Host JIT/QEMU, LLVM, RTL and
post-quantum work retain their separate plans. Compact guest code benefits both
the interpreter and future hardware without adding an ISA instruction.

Do not remove arbitrary NOP opcodes. Preserve an intentional NOP and any reserved
fixup until its role is resolved. Only compiler-origin slot padding with no
entry, control-flow, metadata or unresolved-fixup use can disappear. Relayout
happens during compilation/linking, before sealing; there is no binary cleanup
pass over published artifacts.

## Evidence motivating the decision

The developer supplied these benchmark counts. They were not rerun for this
implementation packet, and apply to these workloads, not every Anka64 program.

| Workload | Executed instructions | Padding NOPs | NOP share |
| --- | ---: | ---: | ---: |
| Compile main | 241,446 | 116,534 | 48.27% |
| Compile transform | 409,287 | 197,510 | 48.26% |
| Link | 570,250 | 279,269 | 48.97% |
| Total | 1,220,983 | 593,313 | 48.59% |

The report attributes every executed NOP in these benchmarks to compiler-generated
slot padding. `q0`, `rb` and `wb` account for 225,532 of those NOPs (38.01%).
Removing only those padding executions would leave 627,670 instructions: a
1.9453 ratio of original to remaining instruction counts. **This is not a
wall-time speedup prediction.** Helper work, fabric traffic, preprocessing,
allocation and bootstrap costs must be measured again on the implementation.

## Representation contract

| Quantity | TC143 rule | What must remain distinct |
| --- | --- | --- |
| Instruction and code address | Four-byte word and alignment | Register/ABI scalar width remains 64 bits |
| Code patch | Exactly four owned, writable bytes | No eight-byte overwrite or read beyond a four-byte capability |
| BCC/CALL displacement | Signed 22-bit word displacement; target = current PC + displacement × 4 | The wire relocation kind stays 1; the Rust name is now `CALL_PC22` |
| CALL continuation | PC + 4, inside the caller's protected frame | No PC + 8 convention |
| PFRAME ordinal | Unsigned 26-bit immediate, checked after frame-table rebasing | Operator limits cannot enlarge an ISA field |
| AOM records | Header 112, symbol 160, relocation record 48 bytes | The relocation **patch width** becomes 4; its record size does not |
| Metadata/data alignment | Keep required eight-byte alignment and protected pair layout | Never change every `+8`, word store, or `%8` mechanically |
| Odd instruction count | Code length can be 4 modulo 8 | Required zero section padding lies outside executable code |
| Current format identity | AOM version 4, protected manifest version 6, model layout ID 143 | These are fixed format identities, not resource-policy knobs |

Serializers and parsers now require AOM v4 and protected manifest v6, including
zero literal/static counts. Old AOM versions 1/2/3 and manifests 2/3/5 are rejected.
ATY1 public-type evidence retains its independent version 4. Current receipts
bind the compact identity and selected large-application output budget. Historical
frozen bootstrap tests retain their original source; the active development and
self-build paths emit compact code. A padded historical artifact is not admitted
as a current compact AOM.

For AOM, `rodata_offset = align8(112 + code_size)` accommodates an odd instruction
count while keeping metadata records aligned. For a linked image with literals,
`lit_start = align8(code_size)`; without literals, `lit_start = 0` and the byte
extent equals code size. The existing contiguous-code/metadata and
`lit_start == code_size` assumptions must be replaced by exact checked geometry,
including zero gap bytes. An entry, branch or continuation into this gap is invalid.
A data-only object may have zero code; an executable image needs a real entry.

## Relocations and protected metadata

Keep logical labels until layout is final. Re-encode branch/call displacements
from the mapped current instruction and target; do not halve arbitrary old
addresses or retain old displacement words. Forward range is 2,097,151 words
(8,388,604 bytes), backward range 2,097,152 words (8,388,608 bytes). One additional
word, misalignment or address overflow must fail before publication.

CALL fixups require a canonical unresolved CALL word, the current four-byte
patch width, a unique matching symbol and public type, and a validated function
entry. Unsupported addends and sealed writes are refused. This preserves the
existing typed import/export and protected-call requirements. The model's symbol
and type IDs denote already validated identities, not authority inferred from a
source name or permission to skip public-record compatibility checks.

Map every frame entry and exclusive end, function export, local branch label,
import site, literal site, static recipe site and any saved code offset through
the same layout. Preserve frame ownership, scopes, local shapes, protected pair
kinds and all non-address payloads. Rebase PFRAME ordinals using the complete
frame prefix and check all 26 bits. Every record must be consumed and validated;
checking only the first or last record is insufficient.

`PUNFRAME; RET` becomes adjacent words four bytes apart. An in-frame CALL must
return to its next four-byte instruction. Existing literal/static recipes locate
`MOVI r0, mode` exactly four bytes before SYS, retaining the supported modes and
operand validation. A generic four-byte validator must not bypass these recipes.
The formal per-record rules complement existing frame, static-lifetime, type and
publication contracts; they do not replace them.

## Exact compiler fixed point

Retain the existing comparison in `src/anka64/cc2_fixed_point.rs`:

```rust
a.bytes == b.bytes && a.code_size == b.code_size
    && a.lit_start == b.lit_start && a.entry == b.entry
```

Build the entire current source lineage through CC2_0, CC2_1 and CC2_2. Pin the
exact source/preprocessed bytes, compiler inputs, target/ABI, effective resource
policy and compact format. Require **CC2_1 == CC2_2 using the full comparison
above**, with both builds successfully complete. Deterministic symbol/module
order, frame ordinals, layout, section gaps, unused serialized fields and
relocations are part of reproducibility.

Compact outputs will differ from the old padded compiler. That is expected;
exact equality between successive compact self-builds remains mandatory. No
NOP stripping, normalized disassembly, size-only test, digest-only comparison,
reused second build, host recompilation or threshold relaxation may manufacture
success. Producer reuse must still honor its exact source/configuration identity
and fresh-instance isolation rules.

The Kleis model checks this acceptance predicate, including a mismatch in the
last byte, entry/segment mismatches, changed inputs and incomplete lineage. It
**does not prove that the C implementation reaches a fixed point**. The
actual self-compilation gate is still required before acceptance.

## Resource and failure contracts

Resource policy is an explicit model input. Account for output bytes, workspace,
labels, fixups, metadata and work together. Include simultaneous old/new layout
maps, shadow output, table growth and validation storage in the live peak.
Rows and bytes are different units; multiplication, rounding, rebasing and
addition must reject overflow before allocation or encoding. Each failed
reservation preserves the prior state. Increasing one selected limit can admit
the same request without changing the architectural encoding or another limit.

The implementation must carry the selected policy through bootstrap, native
fixtures, guest service, retry, capture, loader and publication. Do not add an
independent fixed-size scratch array, mask a count to fit an operand or silently
clamp a configured limit. Diagnostic/refusal paths should report the selected
bound, requested amount and phase. Existing watchdogs and dispatch accounting
remain enforced; compact execution does not have to consume the same counts as
padded execution.

## Formal evidence and limits

The supplied Kleis build passes **190 positive witnesses and 190 explicit hostile
disproofs**. The runner also passes **92 gate tests and four compact-case checks**.

| Theory pair | Positive / hostile |
| --- | ---: |
| Layout and instruction correspondence | 31 / 31 |
| Four-byte patches | 21 / 21 |
| Branch and call relocations | 27 / 27 |
| Protected metadata | 23 / 23 |
| Linking and segment geometry | 24 / 24 |
| Selected resource limits | 18 / 18 |
| Exact fixed-point contract | 26 / 26 |
| Publication and observations | 20 / 20 |

Eight independent positive/hostile theory pairs keep proof cost bounded. Their
cores are definitions, not axioms that assume correctness. Symbolic byte stores
allow arbitrary extents; concrete fixtures test first and final bytes. The
pre-fixup slot relation retains every logical word, including intentional NOPs;
branch/relocation encodings are then checked separately after layout. Universal
properties cover displacement round trips and neighboring-byte preservation.

[Cases](COMPACT_EMISSION_CASES.json), [actual gate output](COMPACT_EMISSION_KLEIS.log)
and [verification identity](COMPACT_EMISSION_VERIFICATION.json) record the run.
The selected gate requires all positive assertions and an explicit Z3 disproof
of every paired hostile assertion. Unknown, missing evidence, import/parse
errors and timeouts fail closed.

Publication's checker outcomes are trusted-validator inputs, not booleans the
guest can assert. The abstract model does not implement the AOM parser, prove
all existing metadata validators, or establish instruction-by-instruction
compiler refinement. Differential observations preserve program results, data,
required authority/audit effects and faults under a declared execution model;
numeric PCs need layout mapping. Diagnostic fetch counts, timing and scheduler
instruction counts may change. Arbitrary interrupt interleavings are not proven
equivalent merely by deleting NOPs.

## Implementation and acceptance sequence

Use the [source integration inventory](COMPACT_EMISSION_INTEGRATION.md). Finish
cheap boundary and format checks before the expensive self-builds.

1. Freeze exact format fixtures: odd code count, two adjacent non-NOP words,
   final four-byte patch, forward/backward OFF22 edges, metadata and literal gaps.
2. Migrate canonical CC_B emission/prologues/fixups, Stage-3 and ABI-2 emission,
   AOM admission, the guest linker, Rust bridge and every protected validator as
   one coherent change. Reuse existing byte operations or explicitly bounded
   stores; do not retain an eight-byte access assumption for the last word.
3. Run cheap parser/link/metadata hostility, selected-limit and source geometry
   checks, then a Rust compile-only check locally. Include bad final records,
   changed public types, out-of-frame targets and missing PUNFRAME.
4. Rebuild exact CC2_0/1/2 lineage and require the existing byte/geometry equality.
   Build and run the real ABI-2 producer and both guest paths with fresh realms.
5. Re-run the same compile/link benchmarks with pinned source and policy; record
   bytes, real/padding NOP counts, instruction counts, fabric work and wall time.
   Intentional NOPs must remain. Keep functional/authority evidence separate from
   performance observations and future RTL cycle measurements.
6. Run applicable regressions and the full ordinary suite on the developer Mac.
   Record exact revision/configuration and retained results before acceptance.

The implementation changes production Rust/C and generated native fixtures. The
fixed-point comparator and existing numeric policy defaults remain unchanged;
the formerly constant large-application output allowance is now a required policy
field. Formal and native checks have run. Rust compilation, guest self-compilation
and nano acceptance have not run here. The implementation also corrects the
formal RET opcode from 51 to the actual ISA opcode 56 and reruns all 190 pairs.

```sh
bash scripts/check-anka110-compact.sh
```

The runner uses `KLEIS_BIN` (default `$HOME/.cargo/bin/kleis`), optional
`KLEIS_ROOT`, and positive `KLEIS_TIMEOUT_SECS` (default 120 per theory file).
No Rust compilation or dependency fetch occurs.
