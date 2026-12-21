# TC144 call-path audit

> Historical December 18 audit of the supplied source. Its “current” columns and
> rejection counts describe that baseline, not the TC144 implementation or the
> later pinned main revision. See [CALLS_RUNTIME.md](CALLS_RUNTIME.md) for the
> implementation, actual geometry, resource measurements and pending Rust acceptance.

2026-12-18. Baseline: the supplied TC143 source archive; the developer reports
TC143 merged to main. This is a source audit plus native compiler diagnostics,
not a Rust build or guest execution. Source hashes and exact locations are in
[CALLS_AUDIT.json](CALLS_AUDIT.json). The proposed contract is in [CALLS.md](CALLS.md).

## Findings across the complete path

| Boundary | Current implementation | Consequence for TC144 |
| --- | --- | --- |
| CC_B bootstrap | `canonical_primary` permits four ordinary call arguments; a separate intrinsic path transports up to six scalar operands. Forward fixups retain exact arity. | The intrinsic path is not six-argument C support. New compiler helpers must remain seed-compilable, or the seed must be upgraded first. |
| Parameter parsing, both C producers | `q48` stops at four. Parameter type/name tables begin at 61800/61832/61864; four slots fit each region. | Raising the guard alone overwrites the next table. Replace fixed regions with charged counted storage. |
| Function tables | 80-byte rows: header through byte 40, four type words from byte 48. | Row geometry, bootstrap allocations, lookup and serializer traversal must migrate together. |
| Caller evaluation | Four scalar variables `t0..t3` retain protected argument temporary identities. Arguments are evaluated before reloading argument registers. | A fifth temporary has no slot. Use a bounded vector; preserve each evaluated value across nested argument calls. |
| Protected register transport | `r0..r7`; scalars use one lane, pointers use an aligned pair. Both caller and callee check an eight-lane endpoint. | Eight lanes are an architectural allocation, not a four-argument language rule. Overflow requires an actual protected transport. Never split a pair. |
| Raw bootstrap transport | Push scalar arguments on the raw stack, reload registers, reclaim temporary stack bytes. | It cannot be reused to transport protected pointer authority. The raw seed and protected application paths require distinct refinements. |
| Temporary/local storage | `q60` allocates one 48-byte descriptor per protected local/temp and stops at 4096. These descriptors accumulate through the function. | This is a separate hardcoded compiler count limit. Increasing arity increases total frame/descriptor pressure even when calls are sequential. Make the operational count configurable, while retaining checked operand and packed-identity bounds. |
| Callee entry | `q52` saves register arguments into locals; PFRAME validates and zero-initializes the new frame. PLOCAL helpers use `r8:r9` as scratch. | A caller argument packet must not be allocated in a frame that PFRAME will clear. Capture any hidden carrier before PLOCAL clobbers it. |
| Protected kind storage | Core register pairs and Fabric pointer cells store `ScopedPointer`; event save/restore retains those private kinds. | Add a distinct callable variant throughout copy, spill, aggregate/static storage, invalidation and saved-context handling. Encoding a code address into existing data-pointer words is insufficient. |
| Public AOM | v4 symbols are 160 bytes, `argc` at 120, four type words at 128. Rust parser and guest linker reject `argc > 4`. | Counted signatures need a coherent wire migration. A parser-only relaxation cannot succeed. |
| Structural signatures | ATY1 v4 uses 560-byte function records: 80-byte header plus return and four 96-byte refs. Rust and C validators enforce four parameters and eight lanes. | Introduce a variadic marker and counted parameter references. Retain full structural compatibility, qualifier rules, data/function pointer distinction and bounded graph comparison. |
| Linking | Guest `vsyms`, `tvalid`, `tfuns`, `tsymbol`, public-type binding and protected frame validation all depend on old strides. | Change every iterator and size calculation. A function-reference relocation must name a validated function entry and matching signature, never an arbitrary address/addend. |
| Protected admission | Rust AOM parsing, `ValidatedPointerModule`, frame manifests, compiler receipts and link-result validation are independent gates. | All must validate the new layout and exact selected ABI. A valid C-emitted AOM alone is insufficient. |
| CALL/RET | CALL is direct PC-relative. It checks protected frame entry, then writes LR/pushes return authority; RET checks private authority and generation. No indirect-call semantic exists in `Sem`. | Add a checked indirect transfer. Do not emulate it by loading LR and returning, or by a raw computed branch. Reuse return authority and entry validation. |
| Frame resources | `StructureLimits` selects frame bytes, stack bytes, live locals and depth. The runner checks exclusive depth; PFRAME reserves locals and backing before its writes. | The TC144 proposal requires pending-call resource reservation before minting return authority. Today some entry failures occur at the following PFRAME/runner check; this timing is an explicit implementation obligation. |
| Publication/reuse | Frozen inputs, exact module bytes, compiler lineage, selected profiles, quota reservations and receipts protect admission. Compiler entry remains `[2001,1001]`; application entry remains empty. | Bind the new call policy/signatures through load, retry, publication, execution and producer reuse. Larger ordinary function signatures must not relax these privileged entry contracts. |

## Resource ledger and classification

| Limit or width | Classification | Required treatment |
| --- | --- | --- |
| Four parameter slots / 80-byte function rows / 160-byte symbols / 560-byte signatures | Current representation and implementation | Replace together, with a new exact format. Not an environment-variable fix. |
| Eight argument lanes, 16 machine registers, 64-bit scalar words, 16-byte protected pairs, four-byte instructions | Architecture / selected ABI | Preserve; implement overflow storage. Do not silently change widths. |
| OFF22 displacement and PFRAME ordinal fields | ISA representation | Keep signed 22-bit word displacement and checked 26-bit ordinal. Never enlarge a policy beyond an encoding without changing its lowering. |
| PLOCAL signed 18-bit nonnegative index | ISA representation | Maximum encoded index is 131071. This does not authorize exceeding any other local-table or frame bound. |
| Packed variable identity, pointer depth and type tags | Representation | Audit independently from PLOCAL. Local-variable identity and frame-local ordinal are different namespaces. No narrowing before validation. |
| Registry slot+1 and generation | Representation / lifetime | Both payload fields are 32 bits; slot+1 must not wrap to zero. Object generations and return authority use full 64-bit generations. Do not mix them. |
| `q60` 4096 local/temp records | Hardcoded operational ceiling | Make it selected policy and transport it to both producers, allocation preflight and every validator. |
| `frame_bytes=131056`, stack/shape constraints | Policy inside existing representable geometry | Keep explicit selected policy and its encoding checks. Larger argument packets do not bypass frame limits. |
| Bootstrap functions 256, locals 2048, fixups 4096 and associated table bytes | Existing selected compiler policy with additional encoding bounds | Recompute full compiler-source requirements and table geometry before a guest bootstrap. TC143 recorded 228/256 functions; adding helpers can exhaust this headroom. |
| Source ceilings, output arenas, work, retries, service/owner/global memory | Independent selected budgets | Carry exact overrides through all phases; distinguish live payload, retained capacity and cumulative work. Never retry with a hidden larger budget. |
| Compiler admission slots `1..8` | Separate hardcoded service concurrency ceiling | `service_jobs` configuration accepts a wider count, but arena admission still rejects more than eight. Unify this policy or explicitly reject it at configuration preflight; do not confuse it with argument lanes. |
| Admission metadata estimate `8*image_bytes + 2 MiB`, per slot plus shared image | Accounting model, not an argument limit | Recompute against larger signature/frame metadata; preserve checked arithmetic and retained charging. Do not merely enlarge the owner quota. |
| Type validation limits | Byte-derived geometry plus selected `control_work` | Counted signatures require checked total refs/bytes before walking. Charge each comparison and graph traversal; caching cannot bypass revalidation. |

The admission arena currently computes `code + slots*page_round(stack + statics)`
and adds `(slots+1)*(8*image_bytes+2 MiB)` before its trace charge. This makes
concurrency and retained metadata part of the same preflight as argument storage.
The selected linker has independent physical/virtual/placement/stack budgets
(`config/linker-memory.conf`); publication also charges custodian and global storage.

The new argument policy must report parameter count, total call arguments, temporary
vector bytes, spill payload, signature bytes, new frame locals, nested live stack,
retained compiler backing, cumulative validation work and final artifact bytes.
The largest single frame is not the total stack requirement. A source with many
sequential calls also grows the current monotonic frame descriptor list.

## Reproduced baseline

Run `python3 scripts/audit-anka110-calls.py`. The recorded output is
[CALLS_NATIVE_BASELINE.json](CALLS_NATIVE_BASELINE.json), with the exact source for
every probe and hashes of the producers/harness. Fifteen sources ran through
each real native C producer (30 compilations):

- Four fixed scalars, four pointers, mixed scalar/pointer alignment and a forward
  four-argument definition compile and link in both profiles: eight successes.
- Five/eight/nine/sixteen fixed arguments and five pointers fail with status 12.
- Callback locals/fields fail with status 10; callback parameters fail with 12.
- Variadic declarations fail with 10.
- Wrong arity still fails with 12; raw-pointer fabrication still fails with 9.

These are current blockers, not tests requiring future compilers to keep failing.
No full upstream library build or Rust protected execution was run here. The
existing pinned dependency audit supplies the priority: five-argument `regexec`,
Unicode property callbacks, nano callbacks/qsort, and formatting variadics.
`stdio.h`, `signal.h`, package configuration and other C gaps remain separate.

## Implementation order and acceptance

1. Preflight complete Stage-3 and ABI-2 self-source, seed syntax, helper count,
   descriptors, code/metadata bytes and nested stack. Record the selected policies.
2. Replace parameter/type/temp arrays and table geometry. Add declarator/type
   support for function types, pointer fields and variadic prototypes. Retain
   exact prototype and entry validation; by-value aggregates remain out of scope.
3. Implement paired register allocation, caller-owned packet storage, call-scoped
   lease, callee capture/copy and cleanup. Test nested evaluation and forwarding.
4. Migrate AOM, ATY1, frame/call-site metadata, C/Rust linkers and all admission
   paths as one change. Refresh native fixtures with their generators and hashes.
5. Implement protected callable creation, copying/static relocation, checked
   indirect transfer, and typed `va_start`/`va_arg`/`va_copy`/`va_end`.
6. Run cheap native and malformed-admission tests first, then fresh protected
   instances, both guest producers, exact CC2 fixed point, service publication/
   retry/reuse isolation and targeted prior regressions. Run the full suite once
   those pass. Finally rerun pinned dependency diagnostics to measure new blockers.

Boundary cases must include 0/4/5/8/9 arguments, aligned/misaligned mixed pairs,
late signature mismatches, nested calls, forwarded variadic cursors, stale code
and data generations, revoked packet leases, count/byte/work/depth exhaustion,
32/64-bit boundaries, metadata truncation/overlap, nondefault policies, failed
publication, and fresh valid controls after every hostile case.
