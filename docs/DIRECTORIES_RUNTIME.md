# DR132-R1: durable directory trees and protected guest operations

DR132 formal acceptance passed on the laptop: 39 runner checks, 197 positive
witnesses and 197/197 explicit hostile disproofs. This packet implements the
runtime. **The complete focused laptop runtime gate passed after the visibility
repair:** 47 Python/compiler checks, 25 DR132 Rust tests, 13 GF130, 23 FS129 and two
FT131 regressions, release build and three subprocess methods.
[Accepted evidence](ACCEPTANCE.md#directories-runtime-accepted). No new full-library
run is established by this log. DR132 implementation is now verified in merged
main; see [the current audit](STATUS_AUDIT_2026-12-13.md). The
compiler checks execute the actual preprocessor and both protected C compiler
profiles through their native adapters; they are not Fabric execution evidence.

## Implemented behavior

`ordinary_file::directories::Store` owns one durable namespace catalog and its
nonblocking exclusive host lock. Files use existing FS129 stores, addressed by
immutable object ID under private internal names. User components never become
host paths. OF128 and FS129 formats are unchanged. A move updates one catalog;
it does not rename backing payloads or invalidate independently authorized open
snapshots. File authority is checked by FS129 against the stable object identity,
not inferred from an enumeration entry or the current spelling of a name.

The service implements exclusive file creation, mkdir, component lookup, entry
metadata, bounded enumeration, no-replace rename/subtree move, unlink, empty
rmdir, recovery and trusted reclamation. Every linked non-root entry has exactly
one linked directory parent. Root cannot be renamed or removed. Exact byte names
reject NUL, slash, empty components, `.` and `..`; backslash and non-ASCII bytes
remain ordinary component bytes. There are no symlinks, hard links, implicit parent
resolution, ambient root or full-path parser.

The ancestor walk is bounded by the configured depth and fails on exhaustion.
It rejects self-parenting and moving a directory under any descendant. The whole
candidate tree is also checked, so moving a deep subtree cannot exceed the depth
limit even when the destination's own ancestor chain fits. Recovery validates
parent links, cycles, unique identities/names, phases, journal and resource bounds.

The root is explicitly delegated. Child lookup returns metadata; descent then
requires a current independent grant for that exact child, with rights no greater
than the parent capability. Directory rights and file READ/WRITE rights remain
separate. File contents and immutable snapshots use existing FS129 authority,
version, handle, I/O pin and reclamation machinery. Closing a capability retires
its protected carrier; scalar copies of its words cannot recreate authority.

## Serialization, durability and recovery

One namespace owner serializes mutations. Host clients may share it through a
mutex; another process cannot acquire the namespace lock concurrently. Each
mutation carries the expected namespace revision. A winning operation fences
competing operations, including unrelated directory changes. Opposing sibling
moves cannot both commit: the stale request fails, and a fresh retry must pass
the new ancestry check. This is coarse serialization, not a throughput or
starvation-freedom claim.

Admission consumes a service request number, work and, for creation, a fresh
object ID plus its reservation. The catalog durably records the proposal before
creating a private FS129 object. Current exact source/destination authority is
rechecked before the whole candidate catalog is published. The payload object
must already exist durably. A final check protects outcome disclosure. An
unsubmitted refusal is distinguishable from an admitted uncertain operation.

The versioned catalog uses canonical bounded encoding, CRC, compare-before-commit,
a temporary file, flush barriers and atomic rename, reusing the existing local
persistence primitives. It assumes an honest local filesystem/device and trusted
cooperating custodians, like FS129; CRC is not authentication or rollback defense.

After an uncertain error, preserve the store and do not resubmit the mutation.
Reopening under the exclusive lock validates and reconciles the retained catalog:

- A published candidate remains committed, even if acknowledgement was lost.
- A retained unpublished proposal becomes a no-effect outcome. Its IDs/request
  and work stay consumed. Prepared objects are durably deletion-marked and removed
  before the reservation is refunded.
- A fresh session fences previous capabilities and cursors. Recovery itself does
  not grant new execution, file or directory authority.

The last exact outcome is retained, not an unbounded history. The guest bridge
retains uncertain namespace/file requests and blocks fresh mutations in the same
lane until resolution. Operation 7 observes an outcome; it never retries a write.
An unresolved pre-publication operation needs custodian reopen/recovery.

## Accounting and lifetime

The immutable directory and file profiles are both recorded in the catalog and
must match on reopen. The supplied directory profile has 128 object slots,
64 levels, 64 live directory capabilities/cursors and 10,000 namespace work units.
Names have a 128-byte limit; each enumeration result is one 168-byte plain record.
These are runtime bounds, independent of the three-slot Kleis witness geometry.

The namespace reserves service/metadata space and 512 units per occupied slot.
Before admitting a file, it additionally reserves that FS129 store's **entire
configured owner budget** in the namespace parent ledger. This conservative
composition prevents several individually valid FS129 stores from overbooking
the namespace total. A configured entry limit is not a promise that enough byte
budget exists to fill every entry with a file. Namespace work is durably charged
for admitted mutations and service lookup/page attempts, including refusals after
entry to those reads. Invalid traps/buffers are rejected before service entry.
Refused mutation traffic still needs scheduler admission policy at deployment.

Unlink/rmdir leaves charged tombstones. Trusted reclamation derives live directory
references/cursors and FS129 handles/in-flight pins. It refuses pinned objects,
records deletion intent, removes only the exact private object layout, synchronizes
deletion and then refunds the reservation once. There is no guest “force free”.
Old object IDs are never reused. Catalog compaction fences enumeration by advancing
the revision. Tombstones remain charged until the custodian calls reclamation;
the guest witness intentionally leaves its unlinked file for inspection/recovery.

## Guest interface

`userspace/include/anka/directory.h` uses the existing protected `anka_file_ref`
and `anka_file_io` intrinsics. No compiler or machine instruction change is needed.
Include `file.h` before it. `file_tools.h` already includes `file.h`.
Names in these helpers are bounded NUL-terminated component buffers; the trap
uses explicit byte lengths. These accepted directory witnesses predate TC134
and retain explicit name-array initialization as regression coverage. TC134 now
supplies [protected C literal support](STRINGS_RUNTIME.md); its runtime laptop
acceptance remains separate from the accepted directory baseline.

| Call / operation | Meaning |
|---|---|
| `anka_file_scope()` | Runner-supplied root or explicitly selected file scope |
| `anka_directory_refresh(dir)` / I/O 19 | Capture current revision for one subsequent mutation; no automatic retry |
| `anka_directory_lookup(dir, name)` / I/O 10 + reference 10 | Lookup then obtain an independently authorized child scope; intervening mutation invalidates the staged lookup |
| `anka_directory_mkdir` / I/O 11 | Exclusive directory creation |
| `anka_directory_create` / I/O 12 | Provision and publish a new file scope; use lookup then `anka_file_open` |
| `anka_directory_unlink` / I/O 13 | Unlink a file entry; retained snapshots remain subject to file authority |
| `anka_directory_rmdir` / I/O 14 | Remove an empty directory |
| `anka_directory_destination(dst)` / reference 11 | Select an opaque destination scope for the next move |
| `anka_directory_move(src, names)` / I/O 15 | Atomic no-replace move; buffer is old-name NUL new-name NUL |
| `anka_directory_stat(dir, buffer)` / I/O 16 | Buffer initially holds name; requires at least 168 writable plain bytes for result |
| `anka_directory_scan(dir)` / I/O 17 | Begin one bounded revision-bound scan |
| `anka_directory_page(dir, buffer)` / I/O 18 | Return one 168-byte record, or zero with EOF=1 |
| `anka_file_open(scope)` / reference 2 | Open an FS129 file snapshot using independently supplied file rights |
| `anka_file_close(scope_or_handle)` / I/O 3 | Close a scope or file handle and retire its protected carrier |
| Existing I/O 4 / 5 / 7 | Read, write, observe exact unresolved outcome |

A record contains five little-endian 64-bit words: object ID, generation (1),
parent ID, kind (0 file / 1 directory), and name length, followed by 128 zero-padded
name bytes. It carries no authority. Status/effect/revision/request fields reuse
`anka_file_result`. Missing authorized lookup is zero status with EOF=1; stale or
denied lookup/enumeration is failure with EOF=0. An error never masquerades as EOF.

All input/output spans use existing Fabric checks for ownership, extent, permission
and overlapping pointer-kind cells, before backend work or disclosure. The bridge
has a bounded registry, one scan, one staged lookup/destination and bounded private
staging. Teardown closes file handles, drops cursor/capability pins, retires opaque
carriers, scrubs buffers and releases the host-storage reservation.

## Acceptance and use

```bash
bash scripts/check-anka110-directories-runtime.sh --rust
```

This runs the delivery Python checks, 25 new DR132 Rust tests (including the real
protected guest), GF130/FS129/FT131 regressions, the release binary build and three
subprocess test methods. The methods include fresh-process cat/wc, second-owner
lock exclusion, corruption refusal, missing authority/store refusal, help, and
preservation of an existing single-file layout. It does not run the full release
library suite or assert actual ABI-2 execution; both compiler paths are checked,
while the real guest uses the existing Stage-3 execution path.

For a new temporary or explicitly selected lab directory:

```bash
# PATH must not already exist for exercise.
target/guest-files-build/release/anka directories-demo exercise \
  --directory /tmp/anka-directory-lab \
  --profile config/directories.conf \
  --file-profile config/ordinary-file-snapshots.conf --lab-authority

# A new host process resolves left/right/note and runs the unchanged wc program.
target/guest-files-build/release/anka directories-demo wc \
  --directory /tmp/anka-directory-lab \
  --profile config/directories.conf \
  --file-profile config/ordinary-file-snapshots.conf --lab-authority
```

`exercise` runs guest C that creates `/left`, `/right`, `/right/note` and `/extra`,
writes two files, unlinks `/extra` while retaining a readable snapshot, moves the
complete `/right` subtree under `/left`, rejects a cycle and nonempty rmdir, and
checks enumeration invalidation. The slashes here describe the tree; no ambient
path parser is exposed. Output is `Anka64\n`. Fresh `cat` emits those same bytes;
`wc` emits `1 7\n`. `inspect` reopens/reconciles and prints bounded usage JSON.

No existing file store, installed identity, provider selection or boot state is
migrated. This is an explicit lab-authority runner plus runtime service, not a
production hosted-boot delegation adapter. Full-path shell navigation, editor save
replacement, production grants, scalable locking and migration of existing files
remain separate integrations. Nano 9.3 remains the subsequent compiler target;
these tools exposed division/remainder and string-literal gaps. TC133 now implements
checked CPU division/remainder with native/formal and [focused real guest
acceptance passed](DIVISION_REMAINDER_RUNTIME.md#final-focused-laptop-acceptance).
TC133 subsequently passed the full release suite (2,339/0/25, 513.04s) and merged
to main by developer confirmation. [TC134 strings](STRINGS.md) is now the compiler task.
String literals remain open.


## DR132-R1 first laptop run: backend visibility repair

The supplied laptop log confirms all 47 Python/compiler checks passed (39 runner,
two directory compiler and six guest-file compiler tests). Rust compilation
stopped with eight E0624 diagnostics: the parent directory service and sibling
tests called `commit`, `object_path` and `finish_delete`, which were private to
the `backend` child module. No Rust tests, release binary or subprocess checks ran.

Those three helpers now use `pub(super)`, limiting access to the enclosing
directory module and its children. The new unused test import was removed.
No operation, authority, accounting, persistence or guest ABI behavior changed.
At that repair-delivery checkpoint Rust/runtime acceptance was still pending.
The subsequent complete laptop run passed; see
[accepted DR132 evidence](ACCEPTANCE.md#directories-runtime-accepted). To repeat:

```bash
bash scripts/check-anka110-directories-runtime.sh --rust
```
