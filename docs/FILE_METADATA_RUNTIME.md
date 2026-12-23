# FM150 native file metadata runtime

Runtime source implementation and native diagnostics, December 22, 2026.
[Formal contract](FILE_METADATA.md): developer laptop reported **315/315
positive and 315/315 explicit hostile disproofs**, seven runner tests passed.
The developer laptop subsequently confirmed all focused runtime checks,
both protected guest paths, the exact self-host fixed point and full ordinary
Rust regression; see [FM150 acceptance](FILE_METADATA_ACCEPTANCE.md).

## Native boundary

FM150 extends the existing DR132/FS129/GF130 services, without changing on-disk
records, pointer/instruction encoding, compiler source, source publication,
AOM or stored artifact formats. The three new I/O selectors in the existing
typed file trap are native operations, not Unix system calls.

| Selector | Carrier | Input | Output/effect |
|---|---|---|---|
| 24 | delegated directory scope / retained cwd | NUL-terminated scoped path in plain-byte buffer | exact 136-byte observation, or authorized absence (0 + EOF), or failure |
| 25 | live readable scoped file handle | exact output size 136 | immutable pinned version, not current head |
| 26 | scoped file handle | exact 136-byte native expectation | arm an exact comparison for the next ordinary write (selector 5) |

The native observation is 17 little-endian 64-bit words; see
[`anka/metadata.h`](../userspace/include/anka/metadata.h). Selection and
disclosure occur under the existing serialized service lane. Both path input
and exact writable output are preflighted for protection and plain bytes,
and traversal/revision/current grants are rechecked before copy. No
disclosure occurs on denied/stale/uncertain results. Authorized missing is
separate from refusal. Root and final dot use their actual directory scope;
a trailing separator needs a directory. All link/special-file/ambient host
path semantics remain outside this profile.

FS129 already prevents a pinned stale writer from mutating the current
head. The additional FM150 expectation checks the exact key, content
revision/version and extent against the authenticated pinned handle, then
the existing FS129 mutation checks the head and independently authorizes
write. The directory traversal cut is evidence of observation, not content
version; unrelated directory changes do not make the same file content a
different version. Successful writes consume the expectation. Refused writes
retain it (and uncertain writes remain fenced by existing settlement).
This is opt-in checked save on an ordinary write; the existing unguarded
write API is not redefined. A caller such as nano must retain the opened or
observed native record and arm it for each intended checked save, rather
than infer version ordering from seconds or silently retry.

## Identity and clock binding

Trusted DR evidence now has three default-deny hooks: provisioned stable
realm, independent exact metadata grant, and exact field/view clock
evidence. The provider assigns a globally unique, stable realm to the
namespace; it must not recycle it across independent namespaces or
incarnations. That is a **trusted provisioning obligation**, not a guest
numeric option. DR132's monotonic, non-recycled object IDs (including the
root) and concrete generation 1 make the pair (realm, object) injective
without a retained ID table. File backing identities are explicitly checked
against anchor, installation, object and generation. The full native key,
logical revision/version and extent are independent of time.

Clock evidence carries the actual request (namespace, actor, session, view,
exact handle token when present), field, normalized nonnegative signed-64
Unix seconds, nanoseconds, trusted source/sample IDs, and verdict. Mismatched,
malformed, unknown or absent evidence produces absent time; the independently
revoked metadata grant refuses the whole observation. Epoch zero is valid
when attested, never a stand-in for missing. Clock provenance identifiers
remain in the trusted adapter and are not exported in the guest wire.
No sampling the host clock at stat time, reading host inode time/owner, using
an authorization deadline or mapping a revision to time.

Existing bindings remain unchanged and do not implicitly obtain FM150
authority. A deployment must explicitly supply a trusted realm/grant and
record provider through the evidence adapter. The supplied laptop witnesses
use explicitly synthetic exact-scope clock fixtures, not a production wall
clock. There is **no durable timestamp ledger or production clock-capture
service in this slice**. The formal contract already defers persistent clock
refinement. Without truthful time evidence the native observation may
succeed, while complete stat explicitly reports unavailable. This is an
intentional fail-closed boundary, and a real deployment/nano port must
connect an authoritative source of exact modification and access records.

## Compatibility is user space

[`sys/stat.h`](../userspace/include/sys/stat.h) and
[`stat.c`](../userspace/lib/stat.c) provide the selected `struct stat`,
`stat`, `lstat`, scoped `anka_stat_at`, `anka_fstat` (opaque handle),
and `mkdir`. `off_t` and wall `time_t` are signed long (8 bytes in the
current Anka C23 data model). No generic `time.h` is claimed. The projection
checks kind, exact signed length and both normalized times before changing
the C destination. Directory size zero is an explicit convention.
Mode includes the kind only (zero verified rw hints), never a permission
grant. `mkdir` delegates to DR132 refresh/mutation under native scoped
authority, ignoring ordinary permission hints and denying special mode bits.
`chmod` returns ENOTSUP without a kernel call. Numeric `fstat`, `fchown`,
`fchmod` and `futimens` have no selected ABI and must not be assumed to exist.
Pinned nano's conditional ownership/mode-copy branches are explicitly
unselected; its unguarded timestamp setter and other UID/GID uses remain
port decisions, not fake success. New errno names append to the existing
Anka namespace without changing any previous value.

Ordinary files containing AOM bytes are still ordinary files. Live and
durable publication observations/receipts remain at the existing validated
AS110/CS110 APIs; they are neither routed through DR132 nor exposed as
`struct stat`. This slice does not add a new guest artifact-metadata or
publication API. It retains the exact immutable receipts, admission,
ordered dependencies and charged custody. No file metadata operation can
create, mutate, export or execute a publication.

## Configurable resources

Existing selected path bytes/depth/work/retained paths, DR capability count
and work, FS window/versions/work, protected heap owner/global limits and
storage reservation all remain in force. The native record is a fixed ABI
size, smaller than the already reserved DR132 reply buffer. Guard storage
per admitted slot is explicitly included in the existing host reservation
using checked arithmetic (existing per-slot accounting + actual
`size_of::<Option<View>>()`). No added independent unbounded ID map or
timestamp ledger; the external trusted provider owns and accounts for its
own retained evidence. Path copies are bounded by the selected path limit
or the fixed record width and protected heap allocation. All existing
profiles remain configurable; no default quota increases. The acceptance
runner uses existing selected compiler, storage, preprocessing and
application policies, with configurable `ANKA_FM150_ACCEPTANCE_CONFIG`
and `ANKA_NANO_ADAPTERS_CONFIG`.

## Acceptance

Remote: formal runner Python regression (7), target-header native regression
(19), nano target regression (6), real PP136 and both native compiler
paths with cross-path linking, and host-only mock projection witness.
No Rust compile or tests remotely. [Pinned audit](FILE_METADATA_DEPENDENCY_AUDIT.md)
now reaches curses.h in all 16 nano units; regex still needs stdcountof.h.
The native compiler diagnostic does not substitute for guest execution.

The subsequent laptop runs passed all six focused checks (including storage
preflight), the exact complete-byte fixed point (770,520-byte AOM /
500,208-byte image), both compiler paths on fresh launches (exit 42,
666.36 seconds), and the ordinary full regression (2,589 passed, 0 failed,
51 ignored, 2,921.19 seconds). These are distinct acceptance modes; the
ignored fixed-point witness was run separately. See [the evidence record](FILE_METADATA_ACCEPTANCE.md).

On the developer laptop, select independently (native is the default):
```sh
bash scripts/check-anka110-file-metadata-runtime.sh --native
bash scripts/check-anka110-file-metadata-runtime.sh --focused-only
bash scripts/check-anka110-file-metadata-runtime.sh --guest-only
bash scripts/check-anka110-file-metadata-runtime.sh --full-regression
```
Focused: exact scoped path/absence/unknown time, pinned version and guarded
save with ordinary AOM-looking bytes, short/typed output and write-only
denial, configurable work refusal, wrong clock field/view refusal and
selected compiler storage preflight. Guest: exact complete-byte self-host
AOM and image comparison, accepted predecessor sizes 770520 / 500208,
fresh file-backed successful guest launches (exit 42) through each path.
Full regression is a separate choice, with the same existing Rust suite.
The runner records selected profiles, exact predecessor pins, source hashes,
exact test identities and logs under target/file-metadata-acceptance.
