# TC144 protected calls and typed argument transport

2026-12-21. Implementation supplied against main
`1251412f5cb0dda221c3d966429eeabf4d9d75f7`.
`origin/anka110-9-or-or-more-arguments` was reference material only; it is not a
merge dependency. Nano remains the immediate milestone.

**Functional acceptance complete.** Refined Kleis contracts, native diagnostics,
focused Rust checks, protected execution, exact compiler fixed point, both guest
compiler paths and the ordinary full regression pass. See the
[accepted results](CALLS_ACCEPTANCE.md), [runtime scope](CALLS_RUNTIME.md) and
[implementation verification](CALLS_IMPLEMENTATION_VERIFICATION.json). The earlier
[call audit](CALLS_AUDIT.md) remains a historical baseline. Merge has not yet been reported.

## Implemented call contract

Both C producers use a normalized return type, ordered fixed parameter types and
variadic marker. Parameters retain existing adjustment/conversion rules. Empty
parameter lists mean exact zero-argument prototypes. By-value aggregate arguments,
floating-point variadics, unprototyped calls and ellipsis without a fixed prefix
remain outside this profile.

Function-pointer declarators work in typedefs, locals, parameters, record fields,
arrays and static initializers. Function names and address-of function expressions
produce authenticated callable identities; copying preserves private pointer kind.
Integer fabrication, data/function conversion, arithmetic on function pointers and
interior function targets are rejected. A current callable binds its owning process,
context/domain and exact admitted code generation/entry. Each invocation rechecks
current execution authority and full structural signature compatibility.

| Transport | Implemented rule |
| --- | --- |
| Fixed register arguments | `r0..r7`, declaration order; scalar takes one lane, protected pointer an even pair. |
| Overflow fixed arguments | Caller-owned protected packet; scalar aligned to 8, pointer aligned to 16. Spilling is sticky. |
| Variadic tail | Default-promoted, typed entries in the packet, even when register lanes remain. |
| Indirect target | `r8:r9`, restored after all argument evaluation. |
| Hidden packet carrier | `r10:r11`; the core snapshots values into private call state before callee frame initialization. |
| Result | Scalar `r0`, protected pair `r0:r1`. |
| Frame/special registers | `r12` scratch, `r13` FP, `r14` LR, `r15` SP. |

The target/packet carrier choices refine the opposite provisional assignments in
the December 18 proposal. No user parameter occupies either hidden pair.
Each expression is evaluated once and retained across nested calls. Packet loads
validate the exact declared caller local, extent, alignment and pointer cells;
scalar payload words cannot manufacture pointer authority. The private invocation
snapshot survives callee frame zeroing. Caller-object pointers retain their actual
pointee lifetime; callee-local pointers expire on frame release.

The core adds `PFUNC` (opcode 47, checked PC-relative function reference), `PCALL`
(49, authenticated indirect transfer), `PARG` (51, snapshot parameter load), and
`PVA` (53, typed variadic cursor operations). Direct and indirect calls share the
existing return-authority path. They do not synthesize RET authority. Compact
four-byte instruction emission is unchanged. Instruction descriptions, assembler,
decoder and generated ISA theory are updated together.

The kernel's sealed application exit launcher has a separate one-use binding to
its selected zero-argument, nonvariadic entry. Its CALL still creates ordinary
return authority; this does not authorize arbitrary callers outside the admitted
C image. Root ABI-2 compiler entry remains the existing privileged two-parameter
contract, with its initial arguments captured before PFRAME writes.

## Typed variadics and lifetime

`stdarg.h` supplies `va_list`, `va_start`, `va_arg`, `va_copy` and `va_end` through
the new compiler intrinsics and PVA. `va_start` checks the current variadic function
and final named fixed parameter. Bool/char/short promote to target signed 64-bit
`int`; other integer and pointer types retain their promoted type. A null pointer
in ellipsis must be a typed pointer value, not scalar zero.

`va_arg` validates exact promoted type, active call lease and cursor bounds before
reading or advancing. `va_copy` creates an independent cursor; copying a va_list
value aliases its cursor. `va_end` revokes that cursor and aliases. Forwarded cursors
can read the still-active owner's call. All its cursors expire at return/unwind.
The initial profile does not implement ISO C's signed/unsigned or void/character
pointer exceptions for `va_arg`. Formatted I/O needs a separate checked consumer;
TC144 does not implement printf, signals, qsort or realloc.

## Exact metadata and policy

| Object | TC144 format |
| --- | --- |
| AOM | Version 6; function symbol `128 + 8*max(argc,8)` bytes, argc at offset 120, variadic marker in the function size word. Data symbol sizes retain their meaning. |
| ATY1 | Version 6; function record `80 + 96*(max(argc,8)+1)` bytes, return followed by parameter references, zero unused slots, variadic bit in binding flags. |
| Protected frame manifest | Version 7; existing frames/literals/statics followed by exact call block when present. |
| Call block | Magic 144, version 1, total byte length and module count; module base/length, entry/site counts, type byte count; entries; sites; exact ATY1 bytes. |
| Call site | PC, kind, 96-byte expected type, argument count, packet-local index or all-ones sentinel, then counted 96-byte argument types. Kind 0 is CALL/PCALL; kind 1 is typed va_arg. |
| Compiler request/policy | Current request profile 5 and compiler-run policy version 5 carry the four independent call limits. |

Module entries bind ATY1 indices to actual function symbols. Guest linking rebases
module bases while retaining relative call records and full type evidence. Function
relocations name exact function entries and permit no addend. Static callable cells
are installed from validated relocations as private identities, never code-address
integers. Rust admission binds metadata to the exact sealed image, and publication,
retry and producer reuse retain the selected policy. Obsolete format versions are
rejected; no installed-user compatibility path is added.

All sizes use checked arithmetic before count-driven allocation/traversal. Selected
argument, packet, signature and validation-work limits are independent. Frame/local,
stack, source/output, registry, retained-object/byte and service storage limits still
apply. Function/cursor/cache/invocation records share the selected retained-object
and logical retained-byte accounting. These charges are logical records, not an
allocator-RSS measurement. See the resource ledger in [CALLS_RUNTIME.md](CALLS_RUNTIME.md).

## Formal coverage and acceptance boundary

Eight definition-only families cover signatures, layout, copy/lifetime, invocation,
variadics, resources, metadata/relocations and publication. **236 positive witnesses
and 236 explicitly disproved hostile witnesses pass** with the supplied Kleis build.
The added geometry witnesses refine the original abstract proposal to actual AOM
and ATY1 minimum/eight/nine/large-arity record sizes and overflow refusal. There are
no new axioms. Current logs are [CALLS_KLEIS_CURRENT.log](CALLS_KLEIS_CURRENT.log).

Trusted premises remain explicit: structural validation, current Fabric authority,
validated entry membership, reservation, authenticated values and return-stack top.
These are contract proofs, not a proof of every C/Rust source line. Invocation
snapshot allocation precedes CALL commitment; actual callee frame allocation still
occurs at PFRAME with its existing fault behavior. Native compiler acceptance does
not establish guest protection or whole-compiler convergence.

The exact fixed point remains mandatory: same source, environment, policy and ABI;
successful stages; **complete AOM and complete linked-image byte equality** between
CC2_1 and CC2_2, with existing entry/literal/lineage checks. TC144 bytes may differ
from TC143. No metadata masking, normalization or digest-only substitute is allowed.
`src/anka64/cc2_fixed_point.rs` is unchanged from pinned main.
