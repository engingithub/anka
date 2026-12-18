# TC140: global/static storage and linkage

TC142 updates the current public type wire to version 4 and static manifest to
version 5 for union kinds, initialization and member-guard relocation recipes.
[Implementation and validation status](UNIONS_LOCALE_RUNTIME.md) supersede the
wire descriptions below; earlier acceptance remains evidence for its own revision.

**Implementation follow-up, 2026-12-15:** [current implementation and laptop
acceptance](STATIC_STORAGE_RUNTIME.md) are supplied. Native diagnostics, the
exact fixed point and ABI-2 service suite pass. All six ordinary-suite failures
now pass the [eight focused laptop checks](STATIC_STORAGE_REGRESSION_ACCEPTANCE.md).
The dedicated Stage-3 suite now passes in 288.34 seconds;
[final acceptance](STATIC_STORAGE_ACCEPTANCE.md) records both guest paths. The formal packet below
and its executed evidence are unchanged.

**Formal checkpoint, 2026-12-15.** The developer confirmed TC139 merged. The inspected
baseline is `Archive(20261215-164424).zip`, SHA-256
`f5b1ea3ee722d2c3ae87fda3d092f14fb4bb70eae7f8f1d23f5b1f020cc64736`.
No main commit ID is inferred from that confirmation. That packet extended the Kleis models before the implementation follow-up. [Executed verification](STATIC_STORAGE_KLEIS.log) and the
[witness inventory](STATIC_STORAGE_CASES.json) identify the delivered evidence.

The selected target is global/static storage needed by upstream nano and its
library dependencies. [Third-party libraries and Anka ports](THIRD_PARTY_LIBRARIES.md)
records version pinning, the proposed source layout and adaptation policy.

## Existing contracts and implementation to reuse

| Existing foundation | TC140 use |
|---|---|
| TC137 `types_declarations_core` | Storage-class/linkage selection, static duration, per-unit tentative definitions and typed constant semantics |
| CF119 layout, value and ABI contracts | Checked geometry, full identities, protected pointer access and exact artifact/profile binding |
| TC135 initialization and module contracts | Recursive zero/null leaves, aggregate type/layout evidence and complete-definition compatibility |
| TC139 public-record/array graphs | Cross-module type compatibility, including anonymous and array nodes; local type IDs are not public identity |
| Existing AOM/linker and compiler publication | Ordered dependencies, typed admission, exact artifacts, current authority and separate execution authorization |
| Existing owner/generation/cleanup machinery | Reservation, retained charging, instance retirement and stale-reference refusal |

At the formal checkpoint, `src/anka64/aom.rs` described AOM versions 1/2 with code, optional read-only
data, function symbols and call relocations. ATY1 v3 supplies public type graphs.
The implementation follow-up supplies AOM v3 static symbols and protected
manifest v4 data plans, extending emitters and consumers together. The formal
packet itself assigned no wire version, opcode, register or field offset.

## Eight formal groups

Each positive file has an exact-name, exact-order hostile-negation partner. The
cores are definition-only and introduce no axioms. Groups are split to keep
translation and solver work manageable without weakening the assertions.

| Theory stem, prefixed `anka110_static_` | Positive / hostile | Scope |
|---|---:|---|
| `symbols` | 46 / 46 | Names, linkage, declarations/definitions, tentative completion and unique resolution |
| `storage` | 31 / 31 | Checked layout/table geometry, object identity, instance isolation and final rights |
| `initialization` | 36 / 36 | Constants, zero/null, aggregates, pending address cells and one-time initialization |
| `relocations` | 44 / 44 | Authenticated data references, addends, subobject bounds, cells and overlap |
| `lifetime` | 30 / 30 | Persistence across calls, retirement, generation renewal and denied stale access |
| `publication` | 39 / 39 | Ordered preparation, complete initialization/relocation, sealing and atomic commit |
| `resources` | 35 / 35 | Selected budgets, checked widths, live/retained bytes and cumulative work |
| `transport` | 40 / 40 | Immutable plan identity across every route, content reuse and implementation closure |

Total: **301 positive witnesses and 301 matching hostile assertions**. The gate
requires every positive success and every explicit Z3 disproof; timeout, unknown,
parse/import error, missing solver or incomplete evidence fails. Gate-runner tests
are separate from actual Kleis results.

## Symbol and declaration semantics

External identity spans the selected program's modules. Internal names include
module identity; static locals include lexical scope. Calling frames never form
part of a static object's identity. A data symbol cannot satisfy a function use.
Same-scope declarations retain consistent linkage and compatible composite types.

Tentative declarations merge within one translation unit. End-of-unit completion
creates a definition where required; unused `extern` declarations allocate no
object. External uses require exactly one definition across the linked closure.
Multiple external definitions fail, including definitions produced by tentative
completion in different units; no common-symbol merging extension is assumed.

The selected C11 baseline allows an external tentative unknown-bound array to
complete to one element. Internal incomplete tentative declarations are refused;
unrelated incomplete types never receive an invented size. Function `static`
linkage is file-scoped; authenticated function-pointer values remain later work.
The language reference is [WG14 N1570](https://open-std.org/jtc1/sc22/wg14/www/docs/n1570.pdf),
especially 6.2.2, 6.2.4, 6.6, 6.7.9 and 6.9.2. These selected rules are not a claim
of full C conformance or support for later-edition extensions.

## Storage and initialization

Every loaded program instance owns independent static object identities and
mutable state. This initial contract also keeps const static objects per instance;
future physical sharing needs its own identity/authority proof. Declarations of
the same resolved object within an instance must reach the same storage.

Static objects are initialized before entry and persist across calls. Constants
use TC137 conversions; arrays and records reuse TC135/TC139 layout and initializer
rules. Omitted values become scalar zero or protected null, and backing/padding
is cleared. A byte pattern alone cannot manufacture a protected pointer or null tag.
Dynamic C++-style local-static initialization, thread-local storage, unions and
function-pointer initializers are outside this packet.

Physical clearing, semantic initialization and identity renewal are distinct.
An explicit non-null address initializer leaves its fresh pointer cell unset
until relocation authenticates the target. The `GSLoad.initialized` cursor counts
validated templates, not a claim that pending address cells can already be read.
`GSCell` witnesses cover those pending cells and their one-time completion.
All such cells must be resolved before exposure or entry.

## Data references and lifetimes

Relocations describe a resolved symbol and checked position/view; their serialized
bytes are not live authority. Existing trusted loader/Fabric mechanisms establish
the actual protected reference after validating instance, generation, target
type, bounds, rights and current authority. Full-width identities remain intact.

Allocate all static identities before resolving their references. Self-pointers
and mutually referential objects are valid; directory-tree acyclicity does not
apply to ordinary object graphs. A pointer to a later-defined object is resolved
through the validated symbol closure.

Scale addends with checked arithmetic. Preserve the selected array/member view;
one-past can be represented but cannot be dereferenced. Pointer-cell destinations
must have the exact selected width, alignment and protected kind. Duplicate or
overlapping relocation writes are refused. Data references cannot grant execute
rights. A const pointer-bearing object can contain a permitted pointer to mutable
data; destination constness and pointee rights are checked separately.

Returning from a function preserves static state. Retirement revokes access before
physical cleanup; reuse waits for cleanup and requires a fresh nonzero generation.
Generation exhaustion refuses reuse. A fresh instance receives fresh initialization,
not the previous instance's mutated contents. Static storage is unrelated to
restoring durable file contents, and `volatile` does not add synchronization.

## Preparation, publication and accounting

The loader owns ordered cursors over a validated immutable plan:

1. Reserve the full required resources and allocate each planned identity once.
2. Materialize each validated scalar/aggregate template; keep address cells pending.
3. Resolve each typed data relocation once, then install final object rights.
4. Recheck exact plan and current authority, seal, and atomically publish against
   the expected registry epoch. Authorize entry separately.

Duplicate completion, out-of-order progress or a caller-supplied count cannot
substitute for the loader's state. Failure exposes no partial candidate and keeps
the old publication unchanged. A concurrent winner invalidates a stale expected
epoch. Failed staging still has cleanup obligations; publication failure is not
evidence that physical backing has already been reclaimed.

Keep object bytes/count, total backing, symbols, relocations, table/scratch bytes
and work selected and validated. Count padding, pointer metadata, templates,
relocation scratch, simultaneous instances and retained failed candidates. Live
bytes and retained retiring bytes are disjoint charged quantities. Cleanup can
refund only the exact completed retained allocation; cumulative work stays spent.
An output-capacity retry must remain distinguishable from representation refusal.

No new operational default is introduced here. Small/larger witness limits are
test selections. Existing source, compiler-run, structures, application and owner
policies remain in force. Schema index widths are representation contracts;
increasing a selected count cannot make an unencodable index valid.

## Implementation conformance map

| Boundary | Required implementation evidence |
|---|---|
| Both C compilers and bootstrap predecessor | Complete declaration/initializer sources, static-symbol lowering and source/table/output policy; exact self-source accepted |
| AOM emitter/parser and typed interfaces | Versioned static descriptors, definition/import identities, layouts, relocation geometry and checked counts; no live pointer serialization |
| Guest linker and Rust validation | Deterministic cross-unit resolution, unique definitions, public graph compatibility and matching current schema |
| Direct launcher and ABI-2/service loader | Independent instance storage, authentic data reference creation and the same selected policy |
| Frozen requests, publication and consumers | Bind ordered modules, source, compiler, linker, type graph, initializer plan, layout and policy through to consumed artifacts |
| Fabric/owner lifecycle | Final read/write rights, current authority, generation, retained backing and exact cleanup |
| Tests and derived artifacts | Updated current-format fixtures and references, valid controls before deliberate exhaustion, and all later assertions in long witnesses |

Read the complete paths before choosing a wire extension. Symbol/relocation table
growth must reach emitters, serializers, request envelopes, linker scratch,
admission, retained receipts and execution. Avoid a hidden small limit in a
consumer after making the producer configurable. A current schema change requires
coordinated migration; this project assumes no users requiring legacy fallback.

Before expensive laptop guests, run cheap checks on the exact preprocessed
fixtures and all negative cases affected by the newly accepted syntax. Preserve
intentional exhaustion tests and independent current-schema checks. Complete the
fixed point, both guest paths and required regression checks under the exact
delivered sources. Keep Rust builds/tests on the developer's laptop.

## Evidence limits and acceptance

The cores are executable bounded semantic models. Their typed identities and
validator evidence abstract real protected tables, exact canonical comparisons,
serialized loader custody and current authority. Production code must discharge
those assumptions; a Boolean parameter is not permission for a guest to assert
its own validity. Cursors are trusted loader state, never untrusted wire counts.

Two-leaf aggregate fixtures reuse TC135 observations; two-object publication
examples are not production limits. The resource/geometry rules quantify or
parameterize the actual selected quantities. No compiler refinement, arbitrary
C parser proof, clock-level atomicity or full nano build follows from these models.

The [source-derived acceptance cases](STATIC_STORAGE_SOURCE_CASES.json) require
two-module resolution, independent private names, repeated static-local calls,
zero/null/aggregate initialization, forward/self/mutual data references,
const-write refusal, two simultaneous instances, retirement/reuse and resource
failure before publication. Function callbacks, variadics, pointer difference,
and full regex/curses/runtime dependencies remain on the roadmap. Truncation,
atomic append and replacement rename remain distinct backend gaps.

Run the formal packet:

```sh
bash scripts/check-anka110-static-storage.sh
```

`KLEIS_BIN`, `KLEIS_ROOT` and `KLEIS_TIMEOUT_SECS` select the executable, stdlib root
and positive per-file process timeout. The checked-in log identifies the executed
binary hash; matching version text alone is insufficient to identify a build.
