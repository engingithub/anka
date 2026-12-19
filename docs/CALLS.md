# TC144 protected calls and typed argument transport

2026-12-18. **Formal proposal and source audit only.** TC143 is merged; nano is
the current milestone. Both compilers still reject the larger/callback/variadic
cases recorded in [CALLS_AUDIT.md](CALLS_AUDIT.md). No C, Rust, ISA definition or
production resource configuration is changed by this package.

## Proposed contract

Ordinary fixed calls, callback calls and variadic calls share one normalized
signature: return type, ordered fixed parameter types and a variadic marker.
Existing parameter adjustment and conversion rules apply before transport.
Functions returning void are supported; void parameters, incomplete by-value
aggregates and an ellipsis with no fixed prefix are outside this selected profile.
An empty parameter list is the existing exact zero-argument prototype policy,
not an unprototyped escape from checking.

A callable is a protected kind distinct from a data pointer or integer. It binds
a code object, full object generation, authorized function entry, canonical
signature, context and domain. Current execution permission is checked for the caller's context and
domain at invocation, as well as the object's sealed/current state. Copying or
storing a callable preserves protected kind; byte writes destroy that kind.
Data-pointer copies also retain view bounds and union guards; access intersects
the view with current object bounds, including the unrestricted root-view sentinel.
Integer reconstruction, data-to-function casts, pointer arithmetic and stale
objects do not produce callable authority. Loading a stored reference revalidates
its protected kind; static references are resolved only through typed relocations.

| Transport | Proposed rule |
| --- | --- |
| Fixed register arguments | `r0..r7`, in declaration order; scalar uses one lane and protected pointer uses an even two-lane pair. |
| Overflow fixed arguments | Caller-owned protected packet; scalar slot aligned to 8, pointer slot aligned to 16. Once spilling begins, later arguments stay in the packet. |
| Variadic tail | Default-promoted, explicitly typed entries in the packet, even if registers remain available. |
| Hidden packet carrier | Reserve `r8:r9`; snapshot into private pending-call state before frame entry/PLOCAL can overwrite the pair. No user parameter consumes these lanes. |
| Indirect target | Reserve `r10:r11` for callable transport at transfer time. Spill/reload it across argument evaluation, which may call other functions. |
| Results | Preserve current scalar `r0` / protected pair `r0:r1` convention. |
| Frame/special registers | Preserve `r12` scratch, `r13` FP, `r14` LR and `r15` SP; explicit clobber handling must be audited in lowering. |

The register choices are a proposed ABI refinement, not proof of an implemented
instruction. The checked indirect-call encoding or supervisor mechanism must be
specified before runtime implementation; the formal transfer is encoding-neutral.
It must not borrow RET authority to manufacture a callback.

Evaluate each argument once in the compiler's existing order and keep its value
stable across nested evaluations. After conversion, freeze a typed packet with
an owner, nonreused call identity/epoch, exact extent and immutable descriptor.
Capture it before creating/zeroing the callee frame, copy parameters using typed
loads/stores, and revoke its call-scoped lease at return/abort. The packet's
backing caller frame may remain alive. A copied pointer to a caller object keeps
that object's lifetime; a pointer to callee-local storage expires at callee exit.
A packet address or `va_list` cannot escape its call lease as lasting authority.
Argument-expression side effects that occurred before a fault are not rolled back.

Validate the target, normalized signature, converted arguments, complete layout,
packet authority and capacity before control transfer and return-authority minting.
A denied transfer preserves the modeled PC/LR/depth; earlier C evaluation effects
remain. The implementation must reserve all fallible host/Fabric resources before
committing frame or packet writes. Existing RET authority, generation checks and
frame release remain mandatory.

## Typed variadics

Use TC137 integer promotions: Bool/char/short promote to the 64-bit signed `int`;
int/unsigned int/long/long long retain their promoted types. Data and function
pointers remain distinct protected kinds. Floating-point variadics await a
floating-point ABI. `va_start` opens the current call's tail; `va_arg` checks the
lease, cursor bounds and exact promoted type before reading or advancing.
`va_copy` gives an independent cursor over the same bounded lease, and `va_end`
invalidates that cursor. All cursors expire when the call lease expires.

The initial profile deliberately requires exact promoted `va_arg` types; it does
not model ISO C's signed/unsigned and void/character-pointer exception cases.
Libraries requiring those cases need explicit reviewed conversion rules. A null
pointer passed through ellipsis must be a typed pointer value; scalar zero cannot
silently become pointer authority. Formatting APIs will need their own checked
format/type consumers; this work does not implement printf or signal delivery.

## Metadata and policy

Replace four-entry signature storage with checked counted records. The formal
size proposal uses a 96-byte header, one 96-byte return reference and `n` 96-byte
parameter references: `192 + 96*n`. This is a reviewable geometry proposal, not
a byte-level decoder specification or an edit to current ATY1 v4. A later wire
specification must define every field, reserved byte, offset, graph edge and
version for AOM, ATY1 and protected call/frame metadata together. Reject obsolete
formats explicitly; there is no installed-user compatibility requirement.

Canonical type keys in the model denote already validated structural identities
within one linked environment. Equal untrusted integers or hashes do not establish
compatibility. Type graph cycle handling, recursive function signatures and
cross-module normalization must use the existing bounded structural validator,
extended with memoized pair traversal. Function references bind exact entries;
nonzero function addends, data symbols, interior instructions, overlapping records
and partial signature prefixes are rejected. Instruction geometry stays compact:
four-byte sites, current-PC OFF22 and PC+4 continuation; protected cells stay 16 bytes.

Argument count, packet bytes, signature bytes, frame locals, stack/live/retained
bytes, call depth, validation work, compiler source and output sizes are independent
selected policies. Propagate them through seed/Stage-3/ABI-2, request, linker,
loader, retry, receipt and producer-reuse bindings. Do not add a larger hidden
constant or silently clamp an override. Existing architectural and packed-field
limits still apply. Source length includes the eight-byte envelope; page-rounded
actual backing must fit without truncation. See the audit's resource ledger.

## Formal coverage and its limits

The eight definition-only families model signature equality and full argument
checking; paired lane/spill transitions; protected copy and packet/pointee lifetime;
callable checks and fault-atomic control transfer; variadic cursor transitions;
checked resource reservation/release and policy propagation; relocation/metadata
geometry; and exact publication/fixed-point acceptance. Witnesses include symbolic
properties and concrete boundary/refusal cases, with matched explicitly disproved
negations. There are no new axioms.

Trusted premises are explicit: current Fabric authorization, structural type
validation, validated entry membership, packet sealing, reservation and authenticated
return-stack top. These models do not derive those premises from bytes. They do
not prove C parsing, actual code emission, whole-program sequencing, nested return
stack implementation, a raw wire parser or a complete resource bound for self-hosting.
The models are contracts to refine, not evidence that callbacks already execute.

The exact compiler fixed point remains mandatory: both successful stages, exact
lineage, identical source/environment/policy/call ABI, identical complete emitted
bytes, code size, literal boundary and entry. A new ABI may change the new fixed
point's bytes relative to TC143; it must not weaken CC2_1-versus-CC2_2 equality,
mask metadata, normalize outputs or substitute a digest-only comparison.

## Run

```bash
bash scripts/check-anka110-calls.sh
```

`KLEIS_BIN`, `KLEIS_ROOT` and positive `KLEIS_TIMEOUT_SECS` select the actual tool,
stdlib root if needed, and per-file deadline. The runner performs generation and
gate checks before proofs. Timeout, unknown, parser/import errors, missing witnesses
and incomplete hostile disproofs fail closed. This command runs no Rust tests.

The optional current native diagnostic is:

```bash
python3 scripts/audit-anka110-calls.py
```

[CALLS_VERIFICATION.json](CALLS_VERIFICATION.json) records the supplied Kleis binary,
proof-input hashes and observed checks; [CALLS_KLEIS.log](CALLS_KLEIS.log) is its log.
Implementation and guest acceptance follow the audit's ordered checklist.
