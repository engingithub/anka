# TC139: nano file/directory adapters and remaining declarators

## Status and scope — 2026-12-15

TC138 is merged into `main`, verified at
[`12e6ddbdc8d98075a48fdc021a433c8fc892850c`](https://github.com/engingithub/anka/commit/12e6ddbdc8d98075a48fdc021a433c8fc892850c).
The original packet supplied formal contracts/source inspection. The subsequent
[implementation](NANO_ADAPTERS_RUNTIME.md) adds array declarators, public record
compatibility and protected path/directory-stream adapters. Both dedicated guest
suites, the exact fixed point and the final P107 continuation passed; see
[acceptance by run](NANO_ADAPTERS_ACCEPTANCE.md). The file-stream and
metadata contracts below remain future adapter work; nano does not yet build.

Reuse GF130 protected guest files, FS129 snapshots, DR132 directory trees,
TC134 byte strings, TC135 protected aggregates, TC137 types/source policy and
PP136 authorized headers. Saving already works. The new work connects those
facilities to nano's expected interfaces and completes specific declarator forms.
It does not create a second filesystem or translate guest names into host paths.

Eight independently checked theory pairs cover paths, directory streams, file
streams, metadata, declarators, public type identity, resources and header
bindings. [Machine-readable cases](NANO_ADAPTER_CASES.json) name every assertion;
[formal run](NANO_ADAPTER_KLEIS.log) records the actual result. There are no new
axioms. Positive and hostile files have matched, unique witness names; the hostile
assertions negate the positive assertions. Unknown, timeout, missing proof,
parse/import failure or generic assertion failure cannot count as disproof.

```sh
bash scripts/check-anka110-nano-adapters.sh
```

`KLEIS_BIN`, `KLEIS_ROOT` and positive `KLEIS_TIMEOUT_SECS` select the executable,
stdlib root and per-file deadline. The default deadline is 120 seconds, not a
solver correctness assumption. The wrapper also runs the gate-runner regressions.

## Source evidence and implementation reuse

Nano is the unchanged `nano-9.3.tar.xz`, SHA-256
`a9affc52c9596ee0682bcdd4ceb3c0b235eb221d83d733dfd9b0dff45897cb0d`.
The historical audit stopped at missing `dirent.h`. The TC139
[refreshed complete-unit audit](NANO_ADAPTER_TARGET_AUDIT.md) reaches missing
`regex.h` in all 16 units. All 13 focused baseline declaration sources now
compile/link natively in both profiles; both dedicated protected guest suites subsequently passed. The corrected P107 continuation also passed in 510.11 s.

| Actual requirement | Existing implementation to retain | Adapter or additional behavior |
|---|---|---|
| `src/browser.c:56,84,401,420`: `readdir`, `opendir`, `closedir`; `:75`: `rewinddir` | DR132 lookup, separately authorized child scopes, revision-bound scans/pages and protected carrier cleanup | Delegated path resolution; independent stream cursors; borrowed `dirent` result lifetime; end versus error; explicit rewind to a fresh revision |
| `src/files.c:2446,2459,2479`: directory traversal | The same DR132 bridge | Reuse one adapter implementation for browser and completion paths |
| `src/files.c:1531,1536`: `fread`/`fwrite` copying | GF130 checked plain-byte transfers and exact result receipts; FS129 immutable versions | Item/byte accounting, bounded windows, stream indicators and retained uncertain requests |
| `files.c`: `fopen`, metadata and file-position uses | GF130 scope/open/read/write/close; FS129 already has bounded seek | Selected mode semantics; guest exposure of existing seek and authorized metadata; truthful unsupported operations |
| `files.c`: unlink/rename and saving paths | DR132 unlink and atomic **no-replace** moves; existing file save/write | Replacement rename needs a new atomic backend operation; it cannot be emulated by unlink then move |
| `lib/regex_internal.h:221`: `typedef bitset_word_t bitset_t[BITSET_WORDS]` | TC137 scalar typedefs and type model | Array typedefs, preserved dimensions and qualifiers |
| `lib/sys_types.in.h:91`: anonymous record typedef with an array member | TC135 layouts, typed fields and module evidence | Compatible anonymous record descriptions across translation units; conditional gnulib template selection remains a build decision |

The gnulib template is evidence of a potential dependency declaration, not proof
that every branch of that template is selected for Anka. Likewise, `char **`
indexing in nano is not evidence of a multidimensional array declaration.

Relevant implementation paths are
[`guest_directories.rs`](../src/anka64/os/guest_directories.rs),
[`guest_files.rs`](../src/anka64/os/guest_files.rs),
[`ordinary_file/directories.rs`](../src/anka64/authority_persistence/ordinary_file/directories.rs),
[`ordinary_file/snapshots.rs`](../src/anka64/authority_persistence/ordinary_file/snapshots.rs),
[`directory.h`](../userspace/include/anka/directory.h) and
[`file.h`](../userspace/include/anka/file.h).

## Paths and directory streams

A resolver starts from an explicitly supplied root, or a retained cwd proven to
belong below that root. An absolute guest path means that delegated root, not the
host root. There is no ambient cwd, host filesystem lookup or authority acquired
from an inode/object number. Every child transition must pass DR132's current
lookup and independent child-authority checks. File lookup additionally requires
the matching file identity and current GF130 authority.

A path tokenizer preserves exact byte spelling. It recognizes separators, `.`
and `..` before submitting ordinary components to DR132. Root `..` remains at the
delegated root; non-root ascent requires the protected resolver's verified
breadcrumb. Saved names and parent IDs do not themselves grant ascent authority.
Concurrent revision changes invalidate the walk. Stale results never become a
successful lookup. Trailing slash requires a directory. UTF-8 bytes are retained;
this layer does not normalize Unicode or claim character-width behavior.

An adapter `DIR *` must bind its own authenticated registry entry and DR132 cursor.
TC139 replaces the former single active scan with cursor state on each
authenticated handle; each `DIR *` opens its own backend scan. The model checks cursor, revision, session and
capability continuity; composition witnesses call the existing `dr_page` and
`dr_descend` definitions directly.

A successful `readdir` returns a borrowed record with a stream-specific generation.
The next read, rewind or close invalidates the previous borrow. Reading a different
stream preserves it. A successful entry advances the cursor and reserves space
for the complete name and NUL. An error cannot masquerade as EOF. EOF preserves
the prior error value: the caller clears its error indicator before reading if
it needs to distinguish end from failure. Close requires authentic ownership;
revoked read permission must not prevent cleanup. Retained cleanup/storage remains
charged after logical close.

Nano's browser makes two passes, separated by `rewinddir`. Rewind takes a current
authorized revision; it does not guarantee the two passes see an identical list.
The implementation must check counts/capacities during the second pass and detect
read errors. Directory contention requires a bounded, explicit recovery policy;
returning NULL and silently treating a stale scan as EOF would be wrong. Record
any needed nano adaptation at the actual source sites and retain browser behavior.

## File streams, outcomes and metadata

The byte model checks overflow before `size * count`, uses a selected transfer
bound and rejects pointer-bearing storage at the byte-transfer boundary. A read
prefix cannot exceed the pinned snapshot extent. Position advances by actual
bytes, while `fread` and `fwrite` return complete elements. A partial element is
not counted as complete; a prefix consumed before an I/O error remains accounted.
Zero-size/count calls perform no backend transfer. EOF and error indicators are
separate; `clearerr` cannot release an unresolved mutation.

`na_write` describes processing a byte-write result, not issuing an extra syscall.
A valid committed receipt binds the retained request, object, old version, offset
and count; the new version and length must match the existing FS129 write contract.
Uncertain or malformed outcomes retain the exact request and attempted byte count.
`na_observe` processes an authenticated observation of that same operation. It
cannot change the original count or issue a second write. A verified no-effect
failure may release the lane; a malformed committed receipt may not.

The write proof covers one admitted byte window. An arbitrary-size stdio request
must use bounded windows, preserve the committed prefix and charge each attempt.
The implementation must stop on an error/uncertain outcome and must not spin on
zero progress. Whole-file replacement, multi-window atomicity, buffered stdio,
formatted output and a complete POSIX I/O specification are not proved here.

| Operation | Current fact | Consequence for target headers and adapters |
|---|---|---|
| Read/open/close and ordinary save/write | Implemented in GF130/FS129 | Wrap the real operations with delegated scopes and accurate result handling |
| Seek within the pinned file version | Implemented underneath in FS129; absent from the current guest I/O switch | Extend the bridge and reuse the existing seek/lifetime contract; do not invent another file-position subsystem |
| Seek beyond EOF | Not provided by current FS129 seek | Refuse until explicitly specified and implemented; do not advertise unrestricted `fseek` |
| Open with truncation (`"w"`) | Ordinary writes preserve length as `max(old_length, end_offset)` | New truncate semantics are required for an existing file. An overwrite of a shorter prefix is not truncation |
| Atomic append | A cursor positioned at a sampled EOF is insufficient under contention | Require an actual atomic append operation before promising append semantics |
| Replacement rename | Current move refuses an existing destination | Require an atomic replacement transaction and its own backend contracts before enabling this behavior |
| `stat` fields | Directory entry identity/kind and file snapshot facts are available at different boundaries | Bind current identity, generation, revision and snapshot; publish only verified fields representable in the target ABI |
| Modes, uid/gid, timestamps and symbolic links | Full POSIX metadata and symlink semantics are not implemented by DR132 | Define a real target policy or report unsupported behavior; do not synthesize host-derived or guessed metadata |

The mode predicate is an **availability guard**, not an implementation/proof of
truncation or atomic append. Likewise the rename predicate requires a real
atomic-replacement capability; it does not establish that such a backend exists.
Metadata is information, never a handle or a grant.

## Original declaration baseline and current contract

The following table is the pre-implementation baseline, superseded for current
compiler behavior by [TC139 native results](NANO_ADAPTERS_RUNTIME.md).
[Paired native diagnostic results](NANO_ADAPTER_DECLARATION_BASELINE.json) retain
the exact 13 sources and compiler-source hashes. Status zero means parsing/emission
only; these probes were not executed in the guest and do not prove multi-module
link compatibility.

| Probe group | Stage-3 / ABI-2 result |
|---|---|
| Flat initialized array, ordinary array parameter, local anonymous record typedef, opaque record-pointer typedef, abstract array `sizeof`, named record typedef | Six accepted controls, all `0 / 0` |
| Nested array object, array typedef, array-typedef element in another array, qualified array typedef, pointer-to-array, nested array member | Six refusals, all `10 / 10` |
| Nested array parameter | One refusal, `12 / 12` |

The new declarator model preserves constructor order: an array of pointers is
not a pointer to an array. A typedef is the same type graph, not a new nominal
type. Nested sizes/strides use checked multiplication and selected depth/byte
budgets. Array parameter adjustment removes only the outer dimension. `sizeof`
and unary `&` suppress decay. Qualifiers apply at the correct type level; element
qualifiers survive parameter adjustment. An omitted bound is distinct from a
zero-sized object; verified initializer inference may complete it before storage
allocation. VLA and flexible-array semantics are separate work, not silently
accepted by the fixed-bound model.

The public-record model distinguishes declaration identity within a translation
unit from compatibility between units. Anonymous records in different units may
be compatible when complete member descriptions agree. Local numeric tag ordinals
or coincident byte sizes are insufficient. Tags, exact member names, member types,
array bounds, offsets, size and alignment must agree as required. An incomplete
record permits pointer transport, not object allocation, member access or stride.
An incomplete declaration cannot conceal conflicting complete definitions: retain
TC135's pairwise closure check across all participating modules.

Implementation must compare verified recursive descriptor graphs and preserve
protected pointer fields. The two-member record examples here are finite witness
geometry; they neither impose a two-member compiler limit nor prove every
recursive graph. Existing TC135 graph/layout evidence remains necessary. Existing
local anonymous-record support must not be described as wholly missing.

## Resource preflight and policy transport

The original formal packet changed no runtime budgets. TC139 implementation
now selects adapter limits and a measured bootstrap output arena; see
[NANO_ADAPTERS_RUNTIME.md](NANO_ADAPTERS_RUNTIME.md). Numeric formal fixture values
are selected examples, not new production defaults. The contracts exercise exact
bounds, one above the bound, larger valid selections, overflow, retained charges,
wrong owners/generations and profile substitution.

| Resource or representation | Existing selection / binding | TC139 obligation |
|---|---|---|
| Path bytes, component count/depth and traversal work | New adapter selection, layered over DR132 `depth` and `work` | Admit the whole NUL-terminated path before copying; checked component steps; no ambient fallback or unlimited retry |
| Directory entries, capability slots and namespace bytes | `config/directories.conf`, immutable namespace profile | Preserve selected limits and spent work; new stream objects cannot escape owner/total quotas |
| File handles, operation slots, versions, payload, window and retained bytes | `config/ordinary-file-snapshots.conf`, immutable FS129 profile | Stream windows must fit the selected backend window; admission/reservation must reach producer, bridge and cleanup |
| Current directory record name field | 128 bytes in the current 168-byte guest record | This is an actual schema bound. A larger policy alone cannot enlarge the record; change schema/ABI validation coherently if needed |
| Adapter stream slots, result buffers, resolver stack and retained borrows | `config/nano-adapters.conf` plus the existing heap/owner profile | Owner/context/generation binding; account live and retired storage separately; refund once after verified deletion/quiescence |
| Declarator/type nodes, array bytes, depth, parser work | Existing compiler workspace/source policy plus explicitly selected new fields where needed | Check every constructor and full descriptor walk before emission; freeze and validate the same selection at all consumers |
| Four source roles and emitted artifacts | TC137/TC138 `compiler-run.conf` and current request profile 4 | Preserve bootstrap/producer/application/service admission, complete-source custody and artifact accounting; no hidden 64-KiB assumption |
| Integer and pointer representation | Current Anka type model: 64-bit integers, 128-bit protected pointers | Overflow/representability checks are semantic constraints, not arbitrary resource knobs |

Policy agreement means the authenticated producer, consumer and frozen selection
agree, not that independently chosen defaults happen to match. Closing a stream
does not refund storage still held by a borrowed result, pending outcome or pinned
snapshot. Failed admission cannot leak handles/bytes; attempted work remains spent.
An attempt cannot create a stream with a zero work charge.

## Proof boundary and implementation exit evidence

These are executable refinements of adapter transitions, not a proof that current
Rust/C already conforms. `authentic`, `binding`, `verified`, `plain`, current-policy
and descriptor facts are premises that the existing protected bridge/validator
must establish from actual state. A caller-controlled Boolean cannot replace
those checks. DR132/GF130 composition cases exercise real lower-level predicates;
other adapter-state models specify the remaining boundary obligations explicitly.

The imported DR132 theory uses three namespace slots and compact names for its
finite witnesses. The runtime's 168-byte record is a different representation.
Do not serialize the logical witness or infer runtime capacity from it. Likewise,
selected name/type depths and two stream slots in a witness are not production
limits. General parsing, arbitrary tree induction, Unicode normalization, complete
recursive-type equivalence and full libc are outside this packet's proof claim.

Proceed with one coherent implementation group:

1. Complete the measured array/declarator forms in both compiler paths and keep
   the six accepted controls, TC135 typed copying and TC137 qualifiers intact.
   Bind public header type descriptions through compiler, AOM, linker and loader.
2. Provide truthful target headers and protected path/directory-stream adapters
   over DR132; expose needed existing file seek/metadata operations through the
   guest bridge. Keep unsupported backend semantics explicit until their own
   implementation/contracts are supplied.
3. Test independent streams, two-pass rewind under contention, end/error handling,
   stale/forged/foreign carriers, borrowed-result invalidation, short transfers,
   pending outcomes, resource exhaustion and exact cleanup through both guest paths.
4. Retain exact self-hosting fixed-point acceptance. Refresh all selected nano
   translation units and dependencies with real headers, recording their next
   blocker and the effective source/resource measurements. This packet does not
   close globals/statics, callbacks/variadics, process services or curses/UTF-8 UI.

The reference C declaration rules are ISO C11 draft
[N1570](https://www.open-std.org/JTC1/SC22/WG14/www/docs/n1570.pdf),
§§6.2.7, 6.7.3, 6.7.6 and 6.7.8. Directory borrowed-result and end/error behavior
is described in the
[GNU C Library directory-stream documentation](https://sourceware.org/glibc/manual/2.42/html_node/Reading_002fClosing-Directory.html).
These references describe the compatibility target; Anka authority and lifecycle
requirements still govern its implementation.
