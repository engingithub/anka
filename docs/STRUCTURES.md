# TC135: protected C structures

> **TC135 acceptance, 2026-12-12:** the structures baseline is merged. The integration/current-request follow-up passed 157 native checks, 14 watchdog checks, 73 positive and 73 hostile integration witnesses, the full release library (2,400 passed, zero failed, 29 ignored), and all ten explicitly selected guest tests. The developer confirmed this follow-up merged into `main`. [Correction and verification](STRUCTURES_INTEGRATION_IMPLEMENTATION.md).

Formalization and implementation delivery, 2026-12-12. Baseline: TC134 accepted
head `125bd3d15b2671a3fb922e8fb7b6696dc93326b5`, merged in
[PR #80](https://github.com/engingithub/anka/pull/80). The developer confirmed the
TC135 formal gate (167 positive / 167 hostile, 52 runner tests).
[Compiler/runtime implementation, limits and laptop commands](STRUCTURES_RUNTIME.md)
are now supplied. Stage-3, ABI-2 and the linker correction passed focused
laptop acceptance. The integration/current-request correction passed full laptop acceptance and is merged into `main`.

## Existing work that remains authoritative

Structures are not a new subsystem. Reuse these pieces:

| Existing piece | Evidence and responsibility |
|---|---|
| Typed field layouts and pointer cells | `ankacc2_abi2.c` functions `q24`, `q25`, `q27`, `q64`; existing protected object/member operations |
| Forward, self and mutually recursive pointer declarations | `c33_real_recursive_struct_declarations` in `src/anka64/os/compiler_retry/workspace_producer_tests.rs`; incomplete/by-value recursive layouts rejected |
| Configurable workspace directories and wide private type encoding | C3.1/C3.4 in the same test file; more than 16 tags and capacity-independent output already tested |
| Cross-module struct-pointer interfaces and heap lists | C3.5 and `userspace/bin/protected_modules/heap_list{,_provider}.c` |
| Exact module type checking | `theories/anka108_module_types.kleis`; canonical names/layouts, all complete definitions, recursive pointer versus by-value edges |
| Checked layout and protected value copying | `theories/anka110_compiler_foundations_core.kleis` (CF119), imported directly by the new definition files |
| Local storage/lifetime and byte operations | Existing local initialization, P107 frame/pointer metadata and TC134 plain-byte restrictions |

The old module model's four argument lanes do not redefine TC134's current call
transport. Likewise, private compiler type ordinals are not public AOM type IDs.
TC135 preserves those distinctions.

## Historical compiler baseline audit

Both exact compiler sources were run through the existing native adapters at the
accepted baseline. These are parser/emitter diagnostics, **not Fabric execution**.
The complete sources, outcomes, compiler hashes and fixture output capacity are
recorded in [STRUCTURES_BASELINE_PROBES.json](STRUCTURES_BASELINE_PROBES.json).
The adapters returned no AOM for rejected probes; this does not prove runtime
publication atomicity.

| Probe | Protected Stage-3 | ABI-2 |
|---|---:|---:|
| Self-pointer declaration without a preceding forward declaration | Accepted | Accepted |
| Explicit forward declaration followed by self-pointer definition | Rejected: 10 | Accepted |
| Read a member through a struct-pointer parameter | Rejected: 4 | Accepted |
| Allocate a struct and set/read heap members | Rejected: 4 | Accepted |
| Nested complete struct declaration and `sizeof` | Accepted | Accepted |
| Local struct object and `.member` | Rejected: 9 | Rejected: 9 |
| Brace initialization of a local struct | Rejected: 9 | Rejected: 9 |
| Local aggregate assignment | Rejected: 9 | Rejected: 9 |
| Aggregate return type | Rejected: 10 | Rejected: 12 |
| A 1,025-element member array | Rejected: 13 | Rejected: 13 |
| Layout exceeding 8,192 bytes | Rejected: 13 | Rejected: 13 |

ABI-2's existing successes must remain regressions. Stage-3 parity is an explicit
implementation obligation; these profiles must not be described as equally
capable merely because they share much of their source. These narrow probes do
not inventory every nano declaration or prove that all aggregate arguments fail.

## Contract families

Run `bash scripts/check-anka110-structures.sh`. The original six positive/hostile
pairs below and three integration pairs are selected by `--only-structures`,
and included once in the default gate sweep. The integration addendum has
73 positive witnesses and 73 explicit hostile disproofs checked locally, plus
53 gate-runner tests. See [concrete integration contracts](STRUCTURES_INTEGRATION.md)
and [audit checkpoint](STRUCTURES_AUDIT_CHECKPOINT_2026-12-12.md). The original
167/167 evidence remains separate from runtime acceptance.

| Theory suffix | Contract |
|---|---|
| `structures_layout` | Checked declaration-order field placement, alignment and tail padding; complete nested objects; recursive pointer edges; rejection of by-value cycles; fixed-array stride/index/product bounds |
| `structures_initialization` | Positional prefix and omitted zero/null leaves; normalized designated writes; untouched leaves; typed initialization; uninitialized automatic storage remains distinct |
| `structures_copy` | Compatible typed assignment, exact source values, shallow pointer copy, exact self-assignment, partial-overlap refusal, full destination preservation on denial and finite work reservation |
| `structures_lifetime` | Member views confined to their parent, immutable object/generation/scope provenance, permissions, stale/revoked/null denial and returned pointer-field lifetime |
| `structures_modules` | Opaque versus complete uses, pairwise module consistency, source/feature admission and requirements for a future explicitly negotiated aggregate call profile |
| `structures_resources` | Configured capacity versus representation ceiling, complete output size, total live frame/heap/staging reservations, concurrent jobs, exact profile selection, finite work and exact cleanup |

`structures_values_core.kleis` shares the typed semantic leaves. The other core
files contain definitions only. There are no axioms. The layout fold and work
transitions use checked arithmetic rather than trusting a final wrapped sum.
Small `SGTwo` values are fixtures; `SGStore`/`SGKindStore` provide arbitrary
pointwise observations and the laws quantify over configurable leaf counts.
Snapshot keys identify model observations, not serialized authority. Actual
protected identities retain CF119's 256-bit width plus generation and scope.

The fields of a nested structure or fixed array are flattened to semantic leaves
only after validating its layout. This is a semantic specification, not a new
memory representation. It must not create a separate backing allocation for
every field. Field views derive from the containing object's existing authority.

## Language and protection decisions

Implement local objects, nested complete structures, fixed arrays, `.`/`->`,
`&member`, `sizeof`, positional/designated initialization and typed assignment
against these contracts. Resolve initializer paths against declared members;
reject unknown members, excess values and incompatible types before publication.
The model specifies normalized initializer effects; it does not implement brace
elision, expression evaluation order or the complete C initializer parser.

An omitted pointer member becomes a **typed null**. Zero bytes are not permission
to fabricate a pointer. An automatic object with no initializer has indeterminate
semantic leaves; allocation zero-fill for confidentiality does not certify those
leaves as initialized C values. The selected protected copy profile rejects an
uninitialized leaf instead of using its unknown value. This is a stated profile
restriction, not a full ISO C indeterminate-value proof.

Aggregate assignment is shallow: a copied pointer still names the same object,
generation, scope, bounds and rights. It does not clone the pointee or transfer
ownership. A copied stale pointer stays stale. An external heap pointer can
remain usable after its containing local struct dies; a pointer to the struct's
own local member cannot outlive that backing object. Validation checks the
pointee's provenance, not the frame that happens to hold the copy.

Exact compatible self-assignment is admitted. Partial overlap is refused before
any destination update. Use the existing plain-byte library only when the whole
requested region satisfies TC134's plain-byte rules; a struct containing protected
cells cannot silently fall back to `memcpy` or `memmove`.

The copy transition assumes a stable source snapshot and serialized destination,
with current authority checked at commit. Implementation must either establish
that custody and preflight every leaf/resource before writing, or provide an
equivalent staged commit. Failure preserves the complete destination and reserved
work. This does not promise concurrent C atomic assignment, race freedom or a new
hardware transaction instruction. Unsynchronized concurrent mutation is outside
the admitted operation.

Padding is not a C member value. The semantic copy model excludes padding bytes;
it does not define equality via `memcmp`. Materialization must preserve the
existing storage-initialization/confidentiality rules and cannot expose pointer
metadata through padding. Ordinary bytes cannot construct or resurrect tags.

Aggregate arguments/results are modeled as typed copies to independent storage
under an explicitly enabled, exactly matched call profile. Pointer-argument
support alone cannot enable that ABI. Caller-owned result storage must preserve
each contained pointer's original provenance. Choosing the transport encoding,
publishing its feature metadata and proving the producer/consumer agreement are
implementation work, not supplied by the Boolean admission contract.

TC137 subsequently implements qualifiers and additional declaration/type forms;
see [current coverage](TYPES_INTEGERS_RUNTIME.md#implemented-behavior).
Global/static storage is implemented through TC140. [TC142](UNIONS_LOCALE.md) now
formalizes unions; their implementation remains next. Bit-fields, flexible array
members, promoted anonymous members, callbacks and variadic transport remain
separate work.
Unsupported syntax must be rejected clearly, including in nonexecuted branches.
This boundary does not classify ordinary upstream C as a protection violation.

## Historical resource audit before TC135 implementation

The table records the pre-TC135 source, not today's limits. TC135 replaced its
incidental aggregate ceilings with [selected structures policy](STRUCTURES_RUNTIME.md#resource-policy-and-representation),
and TC137 added [current source/output policy](TYPES_INTEGERS_RUNTIME.md#resource-selection-through-the-complete-path).
The observed bounds below are not recommendations for new defaults. Record every
selected value and its enforcing consumer. Configuration must reach both compiler
paths, emitted metadata, capture, linker/loader, protected registries and runners.

| Current site | Observed boundary | Required treatment |
|---|---|---|
| `q27` in both compilers | Member-array count at most 1,024; layout at most 8,192 bytes | Legacy admission policy; expose validated policy after auditing packed counts, offset encodings and every consumer |
| ABI-2 `q60`, Stage-3 local allocation | 4,096 local records; 8,192-byte frame admission | Audit total live call chains, views and staging; do not budget only the largest function |
| ABI-2 `qdir` workspace entries | Struct/field directory capacities already supplied | Preserve capacity independence; avoid reintroducing the legacy 16-tag/64-field fixtures |
| Private type base and packed array flags | Struct bases 100..4195; pointer depth/type lanes; array count/flag packing | Representation constraints; reject unencodable values or version the format explicitly |
| Canonical type trailer `q65` | Name storage, pointer-depth and record encoding checks | Keep exact comparisons; larger workspace alone cannot enlarge a wire field |
| Output producer/capture/linker | Code plus headers, frame/type records, literals and alignment | Check the full artifact, use one selected profile and return no partial success |
| Runtime registry and application runner | Simultaneously live locals, heap objects, temporary copies/results, concurrent jobs and retained observations | Reserve the peak; use bounded execution diagnostics; retire/refund exactly once |

`sg_capacity` separates resource policy from representation. The configured
policy may exceed a representation limit, but admission cannot. `sg_peak` includes
all live frame objects plus heap and staging, then accounts for concurrent jobs.
Its units are a single resource class per invocation; byte and slot accounting
must be checked separately. `sg_output` includes each disjoint output component
once, with the fixed header included in the initial component.

Increasing a timeout or moving a source buffer does not repair a capacity bug.
After the first limit failure, inspect adjacent stages. Emit the operation/phase,
selected profile, requested/available capacity, work progress and live/retained
counts. Repeated PC samples alone are not proof of an infinite loop. No aggregate
capability may be published on an incomplete or failed compile/copy.

## Apple/Arm and C reference check

Apple's ARM64 ABI documents type sizes, alignment and argument placement. Its
`int` and pointer sizes are 4 and 8 bytes respectively; Anka's current protected
compiler uses 8 and 16. Reuse the compiler-layout approach, while preserving
Anka's protected cells and explicit call profiles. No new CPU instruction is
proposed by TC135. See [Apple's ARM64 guidance](https://developer.apple.com/documentation/xcode/writing-arm64-code-for-apple-platforms).

[WG14 N1570](https://www.open-std.org/jtc1/sc22/wg14/www/docs/n1570.pdf) provides the
C baseline: member access (6.5.2.3), compatible assignment and exact overlap
(6.5.16.1), ordered/aligned members and padding (6.7.2.1), and initialization
(6.7.9). Anka-specific authority, null, failure and admission requirements above
are explicit refinements, not claims that C prescribes protected pointers.

## Validation and next implementation

The delivery check passed **167 positive witnesses and 167 explicit hostile
disproofs**, across six pairs, plus **52 Python gate-wiring tests**, confirmed on
the laptop by the developer. Unknown,
timeout, import/parse error, missing solver, incomplete output and duplicate/empty
witness sets fail closed. The Python tests mock solver output and are not proof
evidence. Run the real gate to verify the contracts.

The shared laws use symbolic bindings to preserve expression sharing. Three
hostile snapshot cases use concrete false claims corresponding to the positive
quantified law: initialization yields typed leaves, an untouched leaf changes,
and a successful copy differs from its source. This avoids asking Z3 to build a
model of a negated nested universal theorem over arbitrary snapshot functions.
The positive laws remain quantified; no intermediate results are assumed.

Use an up-to-date Kleis binary. The older October Linux binary in this workspace
could not translate these datatypes and also failed already accepted CF119
value-copy laws. The supplied November 24 binary supports the datatype cases; its SHA-256 is
`1c4af4ced450f5df7a71e43d5d1bba707a40680def583e05250e7eadf74bef0a`.
This is a tool-version distinction, not permission to accept an unknown result.

```bash
bash scripts/check-anka110-structures.sh
# Optional explicit tool locations/deadline (seconds per theory file):
KLEIS_BIN="$HOME/.cargo/bin/kleis" \
KLEIS_ROOT="$HOME/git/cee/kleis" \
KLEIS_TIMEOUT_SECS=120 bash scripts/check-anka110-structures.sh
```

The implementation and native preflight are now supplied in
[STRUCTURES_RUNTIME.md](STRUCTURES_RUNTIME.md). The table above remains the
recorded pre-implementation baseline. Run the supplied Rust and real guest tests
on the laptop before recording runtime acceptance. Aggregate-by-value call
transport remains deferred.
Keep the nano 9.3 target and the existing userspace modernization checkpoint.
Do not broadly rewrite userspace until types, aggregates and static storage have
stabilized alongside strings. New or already-changing programs can adopt accepted
features sooner.
