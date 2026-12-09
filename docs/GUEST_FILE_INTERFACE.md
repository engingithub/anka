# GF130: protected guest file interface contracts

Formal delivery, 2026-12-07 (America/Chicago). This implements item 1 of the
agreed [ordinary-file sequence](ORDINARY_FILES_ROADMAP.md#agreed-immediate-sequence).
The [FS129-R1 local service](FILE_SNAPSHOTS_RUNTIME.md) has passed the laptop
runtime gate and full release library suite (2,291 passed, zero failed, 24 ignored).
GF130 added definitions, fixtures, paired positive/hostile witnesses and a strict
formal gate. The developer confirmed 35 runner tests, 152 positives and 152/152
hostile disproofs. That formal packet added no Rust or concrete ABI.
[GF130-R1](GUEST_FILE_RUNTIME.md) now supplies the minimal protected C binding and
real guest lifecycle implementation; laptop runtime acceptance passed and merge
to main is confirmed. See [accepted evidence](ACCEPTANCE.md#guest-files-runtime-accepted).

## Boundary and inherited behavior

GF130 describes the bridge between an executing protected guest and the existing
local snapshot custodian. It imports FS129, which imports OF128/CF119 and the
existing durability and storage contracts. It introduces no axioms. File identity,
version retention, expected-head conflicts, quotas, crash recovery and deletion
refunds remain service responsibilities; the bridge does not invent a second store.

| Operation | Contract in this packet |
|---|---|
| Open or reopen | Observe an existing authorized FS129 open and install a fresh opaque carrier. Existing live registry entries cannot be replaced. Reopen pins the service-selected snapshot. |
| Exclusive create | `gf_create_admission` composes an explicitly registered namespace scope and OF128's exclusive create guard. OF128 still owns durable publication, uncertain outcomes and incarnation advancement. This is a guard contract, not a new create-completion state machine or general directory implementation. |
| Read | Capture an immutable snapshot and protected destination; return the exact available prefix and advance the backend cursor according to FS129. |
| Positioned read | Same snapshot and disclosure checks, without advancing the backend cursor. |
| Write | Capture an exact source and expected head, use the serialized FS129 publication lane, then report a settled full write or a separately identified unknown effect. No silent retry or partial publication. |
| Close | Invalidate the local alias for new calls. Existing admitted operations retain their captured identity and cleanup obligations. The implementation must also close the corresponding FS129 handle without erasing its I/O pins. |
| Cancellation, exit, restart | Stop new admission, retain uncertain results and buffer obligations, and release custody only after verified quiescence. |

The first guest lifecycle will use an explicitly supplied single-file/scoped
creation capability. It does not need a global root, working directory, host
pathname, environment variable or unprotected integer file descriptor. Binding a
created file into FS129 and installing its protected carrier must preserve the
new OF128 incarnation and durable result; this adapter refinement remains part
of GF130-R1, not a theorem claimed by the formal packet.

## Opaque handles and registration

`GFValue` distinguishes scalar bits from an opaque protected value. A registered
`GFEntry` binds its carrier object/epoch, file identity, owner/process incarnation,
executor/execution identity, backend token/session and attenuated read/write rights.
`gf_owned` requires the exact live protected carrier and issuing identity;
`gf_current` additionally requires current scoped authority and delegated execution.
Knowing the object ID, slot or epoch is insufficient.

Typed assignment may copy the same local alias while preserving metadata. It does
not create an independent open, cursor or pin. Closing the registry entry invalidates
all such aliases for new calls. Byte encoding and scalar decoding cannot construct
a handle; protected metadata cannot be stored in an ordinary file. Cross-process
or future cross-thread transfer needs a separately admitted delegation protocol.

Installing an alias requires an existing authorized FS129 open, an idle closed
registry slot, finite work and the next nonwrapping carrier epoch. Reuse does not
reactivate old aliases. The fixed carrier root in the model is an abstract
protected reference to a service registry object; it is **not** a C structure
layout, a license to reinterpret arbitrary pointers, or a selected VM kind encoding.
The concrete bridge must prevent guest byte access to service metadata.

## Protected byte buffers

Reads need a writable plain-byte destination; writes need a readable plain-byte
source. OF128/CF119 checks bind the exact allocation object, generation, bounds,
position, rights and authentic custody. Byte I/O may neither serialize nor overwrite
protected pointer cells. Buffer identity alone does not establish live authority.

Admission captures the range, content version/revision, source or destination
prefix and request identities. The bridge must retain exclusive custody of the
read destination and stable custody of the write source through the applicable
I/O interval. A successful read replaces only the returned prefix and preserves
all bytes outside it. A changed protected allocation or changed captured prefix
is refused. Unrelated bytes outside that prefix need not remain frozen.

Zero-byte requests and EOF transfer no data and require no dereference, even if
the supplied buffer is null or scalar. They still need a valid file operation and
current authority. Zero-request success is not EOF; a positive request at the
snapshot end is EOF. A final short read returns its available bytes; a subsequent
positive read at the end reports EOF. Writes must request positive bounded lengths.

`GFState.window` is selected, not an unlimited request size. The implementation
must compose its configured transfer ceiling with the existing storage profile,
checked offset arithmetic and finite registry/operation capacity. Exhaustion must
refuse admission without wrapping identities or silently increasing allowances.

## Completion status and effect are separate

`GFRequest` binds bridge and backend serials, actor/handle, operation, buffer,
range and exact snapshot/expected revision. A `GFReceipt` is a trusted internal
observation of that request, not a structure accepted on the guest's assertion.
Replies carry status, effect, transferred count, EOF and version/revision.

| Observation | Effect reported | Buffer and outstanding operation |
|---|---|---|
| Successful read with fresh authority and custody | `GFNoEffect` on durable file content | Copy only the verified prefix; release the admitted read obligation. Backend cursor movement is still an effect of a sequential read. |
| Full write, durably committed and correlated | `GFCommitted` | Release source custody after quiescence; return the exact committed result. |
| Bound, verified terminal error establishing no publication | `GFNoEffect` | Zero result fields; release custody only with quiescence. |
| Timeout, lost/unverified write reply or uncertain service result | `GFUnknown` | Retain the exact request; block a fresh write in this lane. Release source custody only if quiescence is independently established. |
| Read completion after revocation or invalid destination | No data disclosed | A verified quiescent completion may settle cleanup without returning bytes. |
| Write outcome unavailable under current authority | `GFUnknown` | Retain the result obligation even if the write may already have committed. |

`GFNoEffect` describes durable content publication, not “nothing in the system
changed”: admission spends work, reads may move a cursor, and failed operations
may leave charged cleanup. A generic error, timeout or empty reply is never proof
that a submitted write did not commit. Failed result fields cannot smuggle counts,
versions or bytes. Unknown/import errors from the solver are likewise never
accepted as hostile disproofs.

`gf_read_admission` and `gf_write_admission` compare exact FS129 transitions.
`gf_write_publication` composes source custody and the durable publication boundary.
`gf_read_service_receipt` binds the captured read flight, and
`gf_write_service_receipt` binds the retained service outcome. Payload verification
remains a trusted lower-layer observation because FS129 models content identities,
not arbitrary byte arrays. The `accepted`, `verified`, `authentic`, `registered`,
`custody` and `quiesced` inputs stand for trusted checks or barrier observations;
they must never become guest-controlled Boolean authorization parameters.

## Cleanup, revocation and uncertain outcomes

Close is local cleanup and remains possible after authority revocation for the
issuing identity. It prevents new calls but does not cancel already admitted I/O.
An admitted read may finish after close if current authority and captured custody
still hold. Pin removal and physical version reclamation remain governed by FS129.

Cancellation settles a read only for the exact actor after quiescence. That path
cannot cancel a write: an accepted write needs its correlated committed/no-effect
outcome or remains unknown. Process exit closes the registry; unquiesced I/O stays
held. Quiescent writes can release their source while retaining the unresolved
result obligation. Cleanup does not require a renewed data grant.

Outcome observation does not reexecute a write or reread a released source buffer.
A retained exact result may be observed under current same-actor authority after
quiescence. Service restart fences guest handles; an authenticated adapter must
correlate any retained request with the recovered session. The model permits a
current-session receipt only as a verified observation, not arbitrary session
retargeting. Eventual cleanup is not promised under indefinite I/O or outage.

## Model scope and verification

The model has one guest registry lane and one outstanding request. It composes the
existing finite FS129 model rather than proving arbitrary numbers of processes or
threads. `peer` frames unrelated state. The byte witness window is **eight bytes**,
with every prefix length 0–8 exercised; this is a finite proof geometry, not the
production transfer limit. Carrier extent 16 and operation codes 1/2/3 are also
model choices, not ABI commitments. There is no complete induction proof, arbitrary
buffer refinement, scheduler, IPC protocol, production trust-anchor adapter or
C compiler lowering proof in this packet.

Files:

- `theories/anka110_guest_files_core.kleis`: definitions and transitions.
- `theories/anka110_guest_files_fixtures.kleis`: concrete independent states.
- `theories/anka110_guest_files.kleis`: 152 positive witnesses and selected laws.
- `theories/anka110_guest_files_false_witnesses.kleis`: 152 paired hostile negations.
- `scripts/check-anka110-guest-files.sh`: strict Python/Kleis gate.

```bash
cd /Users/enginatik/git/cee/anka &&
bash scripts/check-anka110-guest-files.sh
```

The gate uses `$HOME/.cargo/bin/kleis` and `$HOME/git/cee/kleis`; override with
`KLEIS_BIN` and `KLEIS_ROOT`. It runs no Rust compilation or live file/identity/boot
operation. The shared runner has 35 regression tests, including an exclusive
`--only-guest-files` selector and exactly-once default registration.
[Acceptance evidence](ACCEPTANCE.md#guest-file-interface) distinguishes delivery
validation from the subsequently confirmed laptop formal run.

## Runtime implementation gate

[GF130-R1](GUEST_FILE_RUNTIME.md) delivers the minimal protected guest binding and
**create → write → close → reopen → read** in real guest C. Its laptop gate is
passed and merge to main is confirmed. Its coverage includes byte/scalar handle forgery,
stale epochs, revoked completion, pointer-cell buffers, zero/EOF, count/range
limits, unknown outcomes and cleanup. Timed asynchronous I/O remains outside the
synchronous R1 slice. Real guest tests must establish the
Fabric/registry refinement that this finite model leaves open.

FT131 cat/wc with explicit file capabilities and bounded buffers are accepted and
merged. DR132 directories with scoped lookup/create, bounded enumeration and name
updates have passed focused runtime acceptance. Shell navigation, broader tools
and redirection remain open.
No requirement here relaxes Anka64's protected data restrictions to match stdio or
POSIX behavior. Trust-anchor-authenticated remote sessions remain separate work.
