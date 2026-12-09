# OF128: ordinary byte files on the durable-storage foundation

Status, 2026-12-07: OF128 formal checks passed on the laptop (177 positive,
177 hostile disproofs, 31 runner tests). OF128-R1 now supplies a host-side Rust
ordinary-file service and lifecycle witness; laptop compilation, focused checks,
full-suite acceptance and the retained lifecycle demonstration passed. OF128 merge
to main is confirmed by the developer. GF130-R1 now delivers minimal guest C
bindings, now laptop accepted and merged; an SSH endpoint remains unimplemented. TC127 is accepted and merged by developer confirmation.

[FS129](FILE_SNAPSHOTS.md) now formalizes the bounded multiple-handle, snapshot
and reclamation extension; its laptop formal gate passed. The separate
[FS129-R1 service](FILE_SNAPSHOTS_RUNTIME.md) is now delivered with configurable
capacities, snapshot reads and reclamation; laptop runtime acceptance passed,
including 2,291 passing release library tests (zero failed, 24 ignored). OF128-R1
and its stored format remain unchanged. [GF130](GUEST_FILE_INTERFACE.md) adds the
guest boundary contracts, with laptop formal acceptance confirmed.
[GF130-R1](GUEST_FILE_RUNTIME.md) now delivers the protected C binding and guest
lifecycle witness, now laptop accepted and merged. Supplied-capability `cat`/`wc`
(FT131) are also accepted and merged, and [DR132 directory runtime](DIRECTORIES_RUNTIME.md)
has passed laptop acceptance. The [roadmap](ORDINARY_FILES_ROADMAP.md) retains
compiler/editor integration, shell workflows, logging and scaling as further work. Thread runtime, databases and remote-file protocols remain separate.

## Answer: metadata needs structure; file contents do not

An ordinary file is a finite sequence of bytes, including the empty sequence.
Text, source code, scripts and arbitrary binary data need no compiler envelope,
entry point, dependency list or pointer encoding. Service-owned metadata must
identify the file and its current durable version, bind it to a namespace and
policy, and account for its retained storage. This metadata belongs outside the
user-visible byte stream. It is not a guest-writable C structure carrying rights.

A live file handle is a separate protected object. It is neither a serialized
fat pointer nor an integer file ID that becomes authority when guessed. The
concrete protected-handle ABI is supplied by [GF130-R1](GUEST_FILE_RUNTIME.md).
OF128's own tokens remain abstract selectors authenticated against trusted custody,
not a proposed numeric C ABI.

## Review of existing theories and implementation

The source references below were inspected in `Archive(20261207-202835).zip`.
Existing source comments sometimes describe the first delivery of a slice; later
modules and tests implement additional composition. This review follows the code.

| Existing contract | Concrete implementation inspected | Reuse and boundary |
|---|---|---|
| `anka110_durable_record.kleis`: `d110_ack`, `d110_choice`, poisoning and validated recovery | `authority_persistence/file_backend.rs`; `artifact.rs::commit`, `open`, `recover_prefix` | Reuse the atomic-record/barrier and uncertain-outcome discipline. Assumptions include an honest host, private directory and exclusive advisory lock; this is not whole-host rollback protection. |
| `anka110_artifact_storage.kleis`: reserve, append, seal, publish, read, discard/reap | `authority_persistence/artifact.rs`, `artifact/codec.rs` | Already has current scoped evidence, monotone ticket watermark, bounded sequential staging, exact retry, expected-selection revision, charging and recovery. It is a single-candidate immutable publication lane, not a mutable multi-file namespace. |
| `anka110_compiler_storage_binding.kleis` | `os/compiler_retry/publication/consumer/published/storage.rs`, `storage/envelope.rs` | Export borrows authenticated publication receipts, binds ordered retained dependencies, reserves scratch and independently checks bytes. It does not grant execution. Ordinary files do not require this compiler-specific envelope. |
| `anka110_artifact_transfer.kleis`, `anka110_artifact_transport.kleis`, `anka110_artifact_read.kleis` | `artifact/transfer/codec.rs`, `transport.rs`, `read.rs`, `read/client.rs` | Reuse bounded framing, exact request/reply correlation, current channel/authority checks and no budget refill on reconnect. Do not treat an artifact ticket or read frame as a generic file descriptor. |
| `anka110_guest_artifact.kleis`, `anka110_guest_download.kleis` | `userspace/bin/storage_upload.c`, `storage_download.c`; `storage/download.rs` | Guest C already pumps bounded upload/download requests through protected I/O. These programs do not expose ordinary named-file CRUD to callers. |
| `anka110_stored_retrieval.kleis`, `anka110_stored_restart.kleis` | `artifact/retrieval.rs`; `storage/retrieval.rs`, `launch.rs`, `restart.rs` | Existing retrieval validates envelopes and retains charged custody; launch separately requires fresh execute evidence. File reads must not bypass that boundary. |
| `anka110_storage_profiles_core.kleis` and CF119 protected value-copy contracts | `scoped_pointers/heap/storage_profile.rs`, `host_storage.rs`; compiler profile call sites | Reuse checked accounting and protected buffer/copy requirements. TC126's compiler/host-allocation limits do not already configure a durable ordinary-file quota. |

All Rust paths in this table are relative to `src/anka64/`.

Specific gaps are visible in the implementation:

- `Manifest::valid` requires nonzero size and compiler-oriented role/profile/image/
  metadata/provenance fields. Empty ordinary files cannot simply be passed through.
- AS110 `append` accepts the next staged prefix or the exact last-chunk retry. It
  does not overwrite an arbitrary range of a published object.
- AS110 `read` requires a nonzero exact count within the manifest size. Ordinary
  EOF, short reads and zero-count operations require a different API contract.
- CS110 `ANKACS01` has a 136-byte header, ordered 40-byte dependency records, and
  executable geometry validation. That is an executable artifact format, not a
  mandatory representation for a text file.
- `discard`/`reap` remove staging or sealed candidates; they do not delete published
  artifacts. A general unlink/reclamation lifecycle remains additional work.
- `Ticket` explicitly says it is a selector, not authority. `Evidence::authorize`
  is consulted on use. OF128 preserves this distinction.

Existing tests cover exact publication retry, revocation during staging, changed
heap images, quota denial, scratch refunds, payload corruption and recovery cuts.
They support reuse of those mechanisms; they are not ordinary-file acceptance.

## Structure of the initial model

| Record | Meaning |
|---|---|
| `OFFile` | Kind, anchor/installation, directory and name binding, stable object ID/incarnation, head revision, length, content-version identity, policy epoch and linked/tombstone state |
| `OFHandle` | Service slot/generation, exact file identity, owner/incarnation, service boot epoch, attenuated rights, current offset, observed head revision and open state |
| `OFContext` | Trusted current scoped authority with validity deadline and explicit Valid/Invalid/Unknown verdict |
| `OFToken` | Presented slot/generation/rights selector; requires independent authenticity and exact current handle binding |
| `OFBuffer` | Protected pointer plus trusted current allocation identity/extent and plain-byte-region classification |
| `OFLimits` | Window, maximum file length, conservative metadata overhead, owner and global storage ceilings |
| `OFState` | File/handle, owner/global accounting, held staging/retired bytes, finite work, poison state and an arbitrary unaffected peer identity |
| `OFRequest` | Exact retained operation identity and complete before/after snapshots for lost-reply observation |

The model covers one canonical namespace component, one object and one handle
slot. A real implementation must enforce this exclusivity, including absence of
other handles/pins before unlink. The peer field establishes a frame property
for unrelated modeled state; it is not a proof of a concurrent multi-file store.
Name identities denote exact validated names, not hashes treated as authority.
The parser must reject empty names, `.`/`..`, separators, NUL and unsupported
encodings; path traversal and symbolic links are outside this first profile.
Directory allocation, enumeration, rename, hard links and cross-directory atomic
transactions remain follow-ups. The directory revision/absence check for create
is a trusted observation over the same serialized namespace transaction.

Rights in the model: read=1, write=2, truncate=4, namespace lookup=8, create=16, unlink=32.
Lookup is explicitly authorized; create alone cannot disclose an existing binding.
Open handles carry only a
nonempty subset of 1|2|4; namespace grants may separately authorize create/unlink.
Seek and sync require a live handle but confer no additional rights.

## Operations and explicit first-profile choices

| Operation | Contract |
|---|---|
| Lookup/open | Resolve exactly within the supplied namespace and current policy. Never truncate. Allocate a fresh nonwrapping handle generation, retain file contents and attenuate requested rights. |
| Exclusive create | Require create authority and a checked absent name/tombstone at the expected directory state. Produce an empty ordinary file with metadata charge and a fresh incarnation/revision. Creation does not implicitly open it. |
| Read | Read up to the requested bounded count and remaining file bytes. Short reads advance only by actual count; a positive request at EOF returns count zero with EOF. A zero-count read is not an EOF probe and does not dereference a buffer. |
| Write | A nonzero bounded chunk overwrites at the current position or extends at EOF. No holes. Validate a readable plain-byte buffer, exact observed revision and write right. Publish a new version rather than editing a compiler artifact. |
| Seek | Absolute position from zero through current length, with current authority and finite work. No signed relative arithmetic or sparse seeks in this slice. |
| Truncate | Separate explicit right; shrink through zero, clamp the caller's position, advance the revision. Extending truncation/zero-filled holes remain later work. |
| Sync | Verify current authority and a settled durable head. Initial successful writes already require durable acknowledgement; no hidden buffered writeback is introduced. |
| Close | Invalidate the handle, not the file. No content deletion or retained-storage refund. Safe cleanup may proceed after grant expiry/revocation or poisoning, with exact handle ownership/authenticity still required. |
| Unlink | Require namespace unlink authority and no live handle in the exclusive profile. Commit a tombstone; retain payload charges until separately verified reclamation. |
| Reclaim | Refund only exact unselected staged/retired storage after confirmed deletion and absence of pins/IO; never merely because a handle closed or a reply was lost. |

There is no automatic retargeting of a stale handle after another head revision.
A mismatching observed revision fails closed; close/reopen is explicit. Future
snapshot readers are specified separately in [FS129](FILE_SNAPSHOTS.md); concurrent
append still requires additional contracts. Neither is implemented by R1.

Ordinary payload transfer uses CF119's `cp_live` checks and plain-byte-region
classification. A file buffer cannot serialize protected-pointer cells or overwrite
them through a byte operation. A write needs readable source memory; a read needs
writable destination memory. Zero transferred bytes require no memory access.
The byte-level splice and read laws specify content behavior independently of
opaque version IDs. A new version ID may represent identical content; IDs are
not checksums or proof of byte correctness.

## Durable mutation and accounting

The OF128-R1 host implementation uses private copy-on-write staging and a durable
head-reference switch, building on the existing publication discipline. This is
reuse through shared D110 primitives, not a claim that `ArtifactStore` provides
these operations. The ordinary-file adapter supports empty content and its own
metadata format without weakening CS110/AS110 executable validation.

`of_mutate` and `of_create` construct admitted logical candidates. They do not
acknowledge I/O. `of_ack` additionally requires `d110_ack` and current scoped
authority. A post-commit revocation can deny disclosure without undoing the commit.
Actual implementations must bind that evidence to the complete operation and
serialize authority checks with the effect/disclosure boundary.

Each candidate is charged in full, including rounded metadata overhead, while the
old selected version stays charged. Shrinking a file can therefore require spare
space. The candidate state retains the old version in `held`; an old-head recovery
retains the private staged candidate in `held`. Neither branch gets an automatic
refund. Metadata overhead must include bounded staging/record/IO bookkeeping;
preallocated handle custody is a separately accounted service obligation.

OF128 imports the existing D110 crash choices: before rename recover old, during
the rename/barrier uncertainty recover old or new, and after acknowledged barriers
recover new. Recovery requires a valid settled head, preserves charges, and closes
old live handles. Reopening uses fresh validated service/session context. Corrupt
or unsettled heads are not converted to success. A poisoned live service must not
retry by reconstructing another candidate. Exact durable outcome queries return
retained results; they do not repeat writes or recharge storage.

The bounded model itself has no codec or cryptographic verifier. OF128-R1 adds
a concrete host codec, durable backend and private-stage deletion, as described
below. Trusted evidence remains a refinement obligation, never a flag supplied
by guest C. Neither the model nor R1 solves hostile-host rollback or multi-host
consistency.

## C API and implementation follow-up

No `FILE *`, POSIX descriptor number, syscall number or final C signature is chosen
by the formal OF128 packet. The later [GF130-R1 binding](GUEST_FILE_RUNTIME.md)
maps the bounded guest file operations onto existing protected calls and FS129
using an opaque protected handle. Its result values distinguish
EOF, invalid/stale handle, denied authority, revision conflict, allowance exhaustion,
I/O error and uncertain commit. A denied preflight preserves state; an uncertain
backend operation retains its reservations and requires recovery.

R1 supplies a host-side create/write/close/reopen/read witness and a second-process
read using explicit synthetic lab authority. Its unit tests cover empty files,
stale handles, quota failure, revocation and crash cuts. Explicit truncation and
a genuinely trust-anchor-authorized guest C witness remain follow-ups.
A subsequent compiler integration should freeze an authorized source-file revision
into a source bundle. Editing that file must not change a previously published
executable's bytes, dependency receipts or execution authority.

File operations precede advanced shell syntax and SSH. Remote sessions must still
authenticate through the configured trust anchor; an SSH key or file path alone
must not establish Anka identity or authority. OF128 does not implement login.

## Formal validation

The new core imports D110 durability, TC126 checked accounting and CF119 protected
buffer/value definitions. The positive/hostile pair is selected by
`--only-ordinary-files` and appears once in the default sweep. The gate rejects
unknown assertions, missing disproofs, import errors and timeouts.

Actual Kleis/Z3 passed 177 positive witnesses and explicitly disproved all 177
hostile assertions. All 31 gate-runner regression tests passed. The reused D110,
TC126 and three CF119 formal pairs also passed separately. These are model
and tooling results; they do not establish R1 runtime acceptance.
Validation results are recorded in [ACCEPTANCE.md](ACCEPTANCE.md#ordinary-files).
Run the formal-only gate on the laptop:

```bash
bash scripts/check-anka110-ordinary-files.sh
```

It uses `KLEIS_BIN`/`KLEIS_ROOT` when supplied, otherwise the existing laptop defaults.
No Rust compilation or live service operation is performed by this gate.

## OF128-R1 host implementation and lifecycle witness

Code: `src/anka64/authority_persistence/ordinary_file.rs`, its `codec.rs`,
`backend.rs` and `tests.rs`; command: `src/anka64/ordinary_files_demo.rs`.
R1 reuses D110's exclusive lock, CRC64 and Linux/macOS file/directory barriers.
The incremental CRC helper preserves the existing D110 checksum definition.
CRC detects accidental corruption; it is not a signature or authority proof.

| Item | Concrete R1 representation |
|---|---|
| File identity | Anchor, installation, explicitly provisioned object ID and generation. No recreation/unlink in R1; generation is 1. |
| Namespace binding | Exact ASCII component plus directory and policy IDs in trusted metadata. One file per explicitly provisioned directory. |
| Current head | Revision, length, immutable payload serial and CRC in `ordinary.record`. |
| Metadata storage | Canonical 1,024-byte `ANKAOF01` record with checksum and zero reserved bytes; `ordinary.pending` is a temporary replacement record. |
| Contents | `version-0000000000000001.bytes`, etc.; plain bytes, including empty. No mandatory compiler envelope. |
| Handle | Opaque Rust object bound to a live service instance, namespace, persisted session and nonwrapping open epoch; owner/rights/position held by service. Never serialized. |
| Limits | Explicit immutable `Limits`: payload, I/O window, owner/global allowance, other-account reservation, mutation slots and work. No environment fallback or automatic enlargement. |
| Outcome | Latest exact caller/request result, committed or recovered-aborted. Querying it never repeats the mutation. |

Private directories are mode 0700 and files 0600. Existing namespaces are never
reprovisioned. Symlinks, hard-linked files, invalid names, unknown directory entries,
changed configuration, corrupt heads and corrupt selected payloads are refused.
Host path selection/provisioning is trusted operator work, not guest path authority.
The host must assign unique namespace/object identities. The local filesystem,
host kernel and cooperating writer are trusted; snapshots must not roll state
back. This is not a portable or hostile-host filesystem implementation.

Each write durably reserves the entire new payload before creating it, copies the
old bytes to a private version, applies the bounded splice, flushes bytes and
directory, then commits the new head. Old published versions remain charged.
Reopening validates and settles the head before recovery. An unselected pending
version is deleted and its directory flushed before the reservation is durably
refunded. This composes OF128 recovery with a separately confirmed reclamation
step; recovery alone is not permission to refund. A second interruption after
deletion but before refund retains the reservation and is recoverable.

A mutation serial is burned at reservation, including aborted writes. Work is
persisted and never refilled by reconnect/reopen. Each admitted I/O operation
spends a unit; its actual I/O is bounded by the configured payload/window. The
owner charge includes six rounded metadata-record blocks, bounded service/name
bookkeeping, two I/O windows and all retained/staged payload allocations. Each
payload charge rounds length plus metadata overhead to 4 KiB. These are conservative
ledger charges, not host RSS measurements or physical pool reservations. R1 uses
an explicitly configured reservation for other accounts, not a multi-tenant quota
coordinator. Published-version garbage collection is not implemented in this
original OF128-R1 backend, so repeated writes eventually exhaust its allowance
or mutation slots. FS129-R1 separately implements safe retired-version reclamation;
DR132 composes FS129 and adds charged whole-object retirement.

`Evidence` defaults to Unknown/deny. A trusted adapter receives the exact namespace,
caller, operation, revision, range and rights. It must validate current anchor-derived
authority and serialize checks with effects/disclosure. R1 checks before work and
again at publication/disclosure. Reads use a private staging buffer until the final
check; denied disclosure preserves caller output and position. Revocation after
publication can deny the reply while the committed result remains durable. Close
still permits owned-handle cleanup after revocation. The supplied lab verifier is
synthetic and restricted to `hello.txt`; no production credential adapter is supplied.

R1 implements create/open/read/write/seek/sync/close and recovery/outcome observation.
It intentionally does not implement the entire OF128 contract: truncate, unlink,
published-version reclamation, multiple files/handles, guest buffers, C wrappers,
source-file compilation and remote authorization were further slices at OF128
delivery. FS129/GF130 now provide multiple handles, reclamation and protected guest
I/O, and DR132 provides multiple named files and unlink. Truncate, source-file
compilation integration and production remote authorization remain open. Rust slice
borrows in this host backend do not demonstrate CF119 guest-pointer enforcement.
No ordinary-file read grants executable publication or launch authority.

### Run on the laptop

From `/Users/enginatik/git/cee/anka`:

```bash
bash scripts/check-anka110-ordinary-files-runtime.sh --rust &&
CARGO_TARGET_DIR="$PWD/target/ordinary-files-build" \
  cargo test --release --lib -- --test-threads=1
```

The runtime gate runs the formal gate, focused Rust tests, existing D110 backend
regressions, builds `anka`, then runs the Python witness against that real binary
in fresh subprocesses and temporary directories. It never starts boot, enrollment,
Keycloak or issuer/provider services. The full suite remains a separate command.

For a visible retained demonstration, choose a new directory whose parent exists:

```bash
target/ordinary-files-build/release/anka ordinary-files-demo exercise \
  --directory target/ordinary-files-01 --lab-authority &&
target/ordinary-files-build/release/anka ordinary-files-demo read \
  --directory target/ordinary-files-01 --lab-authority
```

Expected output includes `PASS create empty ordinary file`, `PASS write committed
bytes`, `PASS close`, `PASS reopen and read exact bytes, then EOF`, followed in the
second process by `PASS fresh-process reopen and read exact bytes, then EOF`.
The supplied laptop log records both commands passing. Each JSON result has
`guest_c:false`, `lab_authority:true`, revision 2, 36 bytes and 53,248 charged owner
bytes; file identity and charge remain the same across the second process. Repeating
`exercise` against the existing directory refuses; `read` reopens existing state.
Preserve a failed directory for diagnosis rather than rerunning a mutation.

## Comparison with Google Zanzibar

Primary reference: Pang et al., [Zanzibar: Google's Consistent, Global Authorization
System](https://www.usenix.org/conference/atc19/presentation/pang), USENIX ATC 2019;
[paper, sections 2.1–2.4](https://www.usenix.org/system/files/atc19-pang.pdf).

| Concern | Zanzibar in the paper | Anka OF128 / R1 |
|---|---|---|
| Core question | Does a user have a relation to an object? | Is this scoped operation currently authorized, and can this live handle safely perform it? |
| Policy | Relation tuples, groups and computed usersets | Trusted `Evidence` boundary; no relation graph engine in R1 |
| Content consistency | A zookie stored atomically with a content version bounds the age of later ACL checks | Local revisions and serialized evidence checks; no distributed consistency token implementation |
| Enforcement | Client services apply authorization decisions | File service validates live handles and commits; future guest binding must also enforce Fabric buffer rules |
| Scale | Globally replicated authorization service | Exclusive single-file, single-handle host backend |

Zanzibar prevents stale ACLs from granting access to newer content through its
causal-consistency protocol. A zookie is a freshness bound, not a file handle or
memory capability. Zanzibar does not supply Anka's protected-pointer metadata,
storage accounting or payload crash-recovery implementation.

Our design inference: a future Zanzibar-style provider could sit behind `Evidence`.
It would complement, not replace, the file service and Fabric. The adapter must
bind trust-anchor-authenticated principal, exact file incarnation, namespace,
operation and relevant content/policy freshness. A valid relation must never
manufacture a guest pointer or bypass bounds, generation, quota or execute checks.
Before remote integration, extend Kleis contracts and persisted metadata to bind
policy-consistency evidence to content publication. Merely checking twice is not
proof of distributed causal consistency or a solution to a revocation race.
An SSH session still authenticates through the configured trust anchor; neither
an ACL tuple, a pathname nor an independently accepted SSH key establishes that identity.
