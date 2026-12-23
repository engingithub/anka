# FM150 — native file metadata and published artifact compatibility

**Formal acceptance, 2026-12-22: 315 positive witnesses, 315/315 explicit hostile disproofs and seven Python regression tests; confirmed by the developer laptop transcript.** The [runtime implementation](FILE_METADATA_RUNTIME.md) has passed [laptop acceptance](FILE_METADATA_ACCEPTANCE.md), including the protected guest paths, exact compiler fixed point and full ordinary Rust regression. The original formal slice extended existing storage contracts without changing file formats or compiler sources. The [post-FM150 pinned audit](FILE_METADATA_DEPENDENCY_AUDIT.md) supersedes the initial sys/stat.h preprocessing blocker; native diagnostics now reach curses.h in all 16 nano units.

## 1. Reuse, not another filesystem

The canonical accepted base is main commit
`3aebc72e9a5003da0626dcbf43fe14af2d939141` (TC146/NE147/SA148/SM149).
The reviewed merged source blobs were verified against GitHub; the delivery
is a narrow formal overlay, not a new source snapshot. [Verification](FILE_METADATA_VERIFICATION.json)
records the actual source/solver identities; [50 exact imported predecessor pins](FILE_METADATA_PREDECESSORS.json) are verified before solver invocation. All 745 pre-existing Kleis files are byte-identical.

| Existing contract | Reused meaning |
| --- | --- |
| [OF128](ORDINARY_FILES.md), `anka110_ordinary_files_core.kleis` | Existing OFFile: kind, anchor, installation, directory, name, object, generation, revision, length, content, policy, linked. Ordinary bytes, including empty files. Scoped current authority and charge-before-mutation. |
| [FS129](FILE_SNAPSHOTS.md), `anka110_file_snapshots_core.kleis` | Exact selected committed version versus a retained pinned version. Same-size edits can have distinct revisions and versions. No refund while pinned. |
| [GF130](GUEST_FILE_INTERFACE.md) | Current authenticated carrier and typed plain-byte output span; no serialized token authority. |
| [DR132](DIRECTORIES.md) | Existing LOOKUP=1 and STAT=4, so query uses 5. Current exact namespace cut, authorized node identity and kind; mkdir still DRCreate/DRMkdir admission and durable settlement. |
| [TC139](NANO_ADAPTERS.md) | Scoped path resolver, retained cwd, no ambient fallback, revision checks, actual directory carrier; separator and explicit file/directory rules. |
| AS110 / `anka110_artifact_storage.kleis` | Exact selected role, generation, manifest and read authority; published immutable bytes, retained charges. |
| CS110 / `anka110_compiler_storage_binding.kleis` | Independent current linked-image export admission; ordered retained dependencies, exact image, read-only receipt and charges. |
| `anka105_source_bundle.kleis`, AOM and publication | A mutable source file is not an immutable compiler input/publication. AOM v6 representation and publication/admission remain unchanged. |

OF128, FS129, GF130 and DR132 have recorded 177, 207, 152 and 197 positive
witnesses respectively, with all paired hostile disproofs accepted on the
developer laptop. FM150 imports their definitions without editing them.
No NE147, SM149, SA148, compiler, guest ABI or Rust changes.

## 2. Native observation

`FMKey(kind, anchor, installation, realm, object, generation)` is a projection
of the pre-existing exact identity, plus a **trusted stable service realm**
tag where different object spaces may reuse numeric IDs. It is not an access
capability or a new on-disk identity. In particular heap generation, persistent
artifact generation, ordinary file incarnation and namespace revision are not
interchangeable. A realm must come from trusted provisioning; it cannot be a
guest-assigned number or a pathname/host device identity. Rename preserves
identity. A new object incarnation is distinct. Directory entry names select
objects, never authorize them.

`FMView(key, revision, version, extent)` has either an exact byte extent or
`FMNoExtent` (directory). It describes a committed observation, not data rights.
An ordinary file view takes its content revision/identity and exact length
from OF128/FS129, not the stat caller's proposal. Directory observations use
the current DR132 namespace revision conservatively; it may change even when
a particular directory is untouched. The committed FS head must match the
stored OFFile revision, content ID and length. The stat-specific FS checks
reuse sf_ready, sf_public and sf_version_valid, including uniqueness of the
version slots. The complete sf_invariant remains an obligation of the existing
FS129 service, including its unrelated handles, flights and writer. This is
not a replacement filesystem invariant.

- **Path:** authorized `dr_lookup(...,5,...)` at one serialized cut. A real
  DRFound node must bind the selected ordinary backing object with
  `dr_file_identity`. No disclosing metadata from a staging/private candidate
  or mixing a directory entry from one cut with file length from another.
  FMMissing is distinguishable only after authorized lookup; stale/unknown
  authority or an unsettled cut is FMRefused.
- **Resolved path:** TC139 NAWalk must match the current root, directory
  carrier and revision. Stat and lstat give the same result in the verified
  no-symlink profile. Unsupported symlinks, special-file types, ambient paths
  and unverified breadcrumbs are not silently interpreted as ordinary files.
  A trailing separator requires a directory. The delegated root/cwd/final
  dot use the resolved directory carrier's own STAT authority, not an
  invented child filename.
- **Pinned handle:** first profile requires an authenticated current readable
  GF130/FS129 handle and an independently authorized exact FMHandleGrant
  (view, actor, token). No implicit right for write-only descriptors. Read
  authority is not inferred from metadata permission. The returned metadata
  is the pinned immutable version, not a silently refreshed head.
- `fm_save` requires exact expected/current metadata and current native write
  authorization at the mutation transaction. It is a precondition/refinement
  of existing durable mutation, not an independent write syscall.

All route/clock/authority verdicts and settled-cut observations are trusted
current service evidence over the **exact** operation. They cannot be guest
booleans. At runtime a scoped directory traversal, file observation, reply
reservation, serialization and final disclose check must be connected under
the service's serialized authority/effect lane. The intermediate
`fm_path_result` takes only an authenticated DR lookup result; it is not a
public entry point. Neither independent predicates nor the bounded fixture
prove concurrent implementation atomicity.

## 3. AOM and published artifact invariants

An AOM is a structured object module; valid AOM bytes do not grant execution.
A compiler publication freezes actual bytes and exact provenance before
admission. `CompilerPublicationReceipt` distinguishes producer, custodian,
object, protected heap generation, length, permission, inputs and admission.

FM150 has separate kinds for ordinary byte files, directories, live
module/image publications and durable module/image representations. The
abstract `FMReceipt` binds the exact published view, producer and custodian
identities/incarnations, exact content, ordered input identity, admission,
policy and retained charge. These are equality identities for complete,
independently validated records, not guest numbers or hashes masquerading as
verification. A receipt is not a launch grant. The protected heap generation
is the live publication's own generation; the version is bound to that
generation and the revision denotes its publication epoch. The store's
manifest size is the actual stored representation length (for CS110, includes
envelope and dependency records), not code size, literal size or image
length. Selection revision is not content version for an immutable artifact.

The AS110 route checks published phase, exact selected generation,
`as110_auth(...,3)`, complete `as110_bound` manifest, independently verified
bytes and settled charged custody. The abstract AS110 role 1 is recognized as
a distinct stored kind, not evidence that the CS110 implementation exports
modules. CS110 export continues to require role 2 and its exact existing
admission predicate. Neither stat success, copying bytes, chmod, pathname,
producer identity nor custody can satisfy that predicate by itself. No
native execution, export or new publication API is introduced.

A verified ordinary copy of an immutable module's bytes is still an ordinary
file, with its own identity/versions and no publication receipt. Editing
that file cannot alter a retained publication. Published metadata mutation
is explicitly unsupported in the first profile; the whole original
receipt/AS110 state, including provenance, charge, selection and bytes'
identity, remains unchanged. No AOM, manifest, persistent envelope or
fixed-point comparison changes.

## 4. Real time, not revision disguised as time

Clock evidence is separate from logical versions. `FMClock` is either
FMNoTime or FMWall(seconds, nanoseconds, source, sample). Known time in the
first profile is nonnegative Unix seconds representable by signed 64-bit
time (1970 epoch zero is a valid known time), normalized nanoseconds
0..999999999, and a trusted exact source/sample identity. This is a **proposed
compatibility representation**, not a claim that target time.h or a fresh
trusted clock service already exists. Unknown time is not zero, not host
stat time, and not a numeric revision. Evidence for access vs modification
is field-specific, bound to exact observed version and committed cut. An
authorization deadline/monotonic tick must not be reused as wall time.

Native metadata can be available while wall time is unknown. The complete
selected stat projection in this formal slice requires both verified times;
otherwise it explicitly reports unavailable. A future port may introduce
an explicit reduced profile and audited source adaptation rather than
fabricating the missing fields. This choice deliberately makes clock
binding a runtime/port obligation. No automatic atime mutation on stat;
unrelated reads, time rollback and same-timestamp edits are not file-version
ordering guarantees. Persisting time evidence atomically with the exact
content version (or explicit absence) is a later runtime refinement.

Nano's pinned `src/files.c:2227–2229` tests increase of st_mtime (seconds)
or st_dev/st_ino mismatch. Even a genuine same-second timestamp or clock
rollback can evade that warning. FM150 therefore keeps exact generation,
revision and version checking at the native save boundary; the user-space
port must explicitly retain/compare its expected version, not rely on that
warning or overload wall time to trick upstream comparison.

## 5. User-space sys/stat.h policy

A successful projected value represents a regular file or directory, an
exact checked length (nonnegative signed long off_t; directory zero is
explicitly the no-byte-extent convention), conservative read/write **hints**,
and mapped st_dev/st_ino values, plus known normalized times. Internal clock
source/sample identifiers are not copied into the user-space value. Hints are a
subset of 0666; type bits are 0100000 or 0040000. They do not perform IO,
grant authority or represent kernel Unix permissions. Other mode/type bits
(including symlink, FIFO, character/block device, set-id and execute) are
not supported kinds in this selected adapter. No Unix user or group owner is
fabricated from an Anka principal. No actual header/ABI layout is selected
here.

The ID registry is scope-local, trusted, charged and injective for live
observations (including identities retained by pending comparisons). Pairwise
FMIdPair requires equal key iff identical exported device/inode pair. It is
stable across renames/versions, distinct on recreation or scope changes.
The runtime needs a non-recycling or explicitly lifetime-safe registry,
checked capacity and stale-reply refusal. A truncated hash, object ID alone
or host inode/device cannot guarantee this.

`fchown`, chmod/fchmod, futimens, custody transfer and making executable
are unsupported mutations in this first profile, with explicit denial and
no state change, even with a live writable file handle. Native custody
transfer, if ever implemented, requires a separate authority and atomic
resource-accounting contract; it is **not** in FM150. Existing DR132 mkdir
remains separately authorized. This is not a general POSIX contract.

Pinned source decisions (source inventory across all branches, not an
active compile pass):

- `src/files.c:1617–1637`: HAVE_FCHOWN and HAVE_FCHMOD conditionally select
  backup ownership/mode copying; leave these false/unselected rather than
  implement Unix ownership. Do not define them to 0 if upstream uses ifdef.
- `src/files.c:1658–1662`: backup futimens result is ignored, but the call
  and st_atim/st_mtim fields occur when that backup code is selected. An
  explicit unsupported adapter result or correctly audited source selection
  is required; never fake a successful timestamp setter.
- Other chmod uses and the geteuid/ROOT_UID branch require review; no root
  principal or UID/GID hierarchy is introduced merely for upstream checks.
- Browser classification, size and save conflict checks require the truthful
  observations above. lstat must never imply symlink following.
- Header shapes, errno translation, exact off_t/time_t layout, compiler
  support, protected buffer copy, runtime time source and source selections
  are subsequent work. No POSIX semantics move into the kernel.

## 6. Resource preflight and failure semantics

No new fixed operational ceilings, no existing resource profile changes.
The selected FM150 model has one outstanding reservation (bounded proof
lane), one pairwise ID-map invariant and predecessor bounded FS/DR fixtures.
It does not cap the production registry to one or two records.

| Resource | Meaning and model guard | Runtime refinement |
| --- | --- | --- |
| owner/global bytes | selected FMBudget, FMUsage; sp_fit checks before addition | all retained ID mapping/provenance and staging charged to correct existing custodian; no silent increases |
| ID-map entries | selected entry count ceiling, no overflow or reuse while live | whole registry/identity lifetime accounting, bounded mapping |
| reservation bytes | selected maximum per result/entry reservation; actual encoded length independently checked | target layout byte count, mapping and result buffer reservations before use |
| work | selected remaining work; reservation decrements, release does not refill | bounded traversal, observation, serialization; no uncharged retry or reconnect |
| cleanup | exact reservation ID/size, verified quiescence and deletion | retained registry entry not refunded as transient output |
| output | exact completion bound to reservation, required byte count, protected current writable plain-byte span and current disclosure authority | no partial record, protected cell overwrite, stale/foreign reply or error converted to success |

Fixtures exercise exact-limit success, smaller denial, explicit larger
profile, full registry, overflow and zero work, stale reservation and output
correlation, incomplete buffer, invalid/stale pointer and unknown/revoked
authority. Field widths (64-bit representation, signed length/time range,
nanoseconds normalization) are representation limits, not operator resource
policies. Remote diagnostics use existing prebuilt Kleis only; see the
configurable runner deadline and evidence JSON. Actual runtime peaks are
not measured by these formal fixtures.

## 7. Gate and remaining acceptance

`bash scripts/check-anka110-file-metadata.sh` checks deterministic fixture
generation, runner regression tests, and exactly the FM150 positive/hostile
families. Each hostile assertion is the exact negation of its positive
counterpart; parser errors, missing examples, unknown/timeout, generic
failure or incomplete disproof never pass. Core definitions add no axioms
or assumptions. `--only-file-metadata` is exclusive and each pair appears
exactly once in the default formal sweep. KLEIS_BIN, KLEIS_ROOT and
KLEIS_TIMEOUT_SECS remain configurable. The deadline uses the existing
FS129/DR132 extended class, not a raised runtime resource budget. The initial
180-second composed observation diagnostic timed out, so the new selector
reports each theory start, separates observation, pinned handles and routing
into independent pairs, and uses exact generated literal fixtures instead of
repeated accessor reconstruction. The new guards retain the existing
authority/selected-version checks and explicitly scope unrelated FS invariants
to the underlying service.

The final work-environment run evaluated all eight pairs with the existing strict runner, independently grouped, and separately checked all seven Python runner tests. An independent raw observation hostile replay also explicitly disproved all 30 cases. The exact laptop wrapper and full predecessor sweeps were not rerun remotely.

The actual predecessor definitions and fixtures are used in the composition
witnesses. Some cases intentionally isolate the new projection at a known
trusted DRFound result. Full runtime integration, clock binding, selected
source configuration, exact compiler fixed point and pinned dependency
re-audit are separate acceptance. No Rust compile/test, native C build,
guest run or dependency re-audit in FM150 formal work. The formal model
proves the scoped relations and tested laws, not arbitrary filesystem
concurrency, cryptographic validity, full runtime atomicity or POSIX
compliance.
