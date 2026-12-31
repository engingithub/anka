# TC207 — protected realpath for GNU nano 9.3

Base `447af5c`. The [pinned scan](../scripts/fixtures/realpath/nano.json)
finds four active calls, all requesting allocated storage. Browser line 688
and files line 352 use ".". At files lines 1362 and 1378 get_full_path
tries the complete name, then the parent of a missing candidate. Nano can
resize the returned allocation before appending the last component.

## Resolution and storage

[fd.c](../userspace/lib/fd.c) shares the TC203 file query with access.
Both absolute and relative names start at the process's delegated root.
DR132 has exact byte names, directories and ordinary files. It has no
symbolic links or independent mutable working directory. The result is
a spelling within the delegation. It confers no authority on subsequent
opens. No host path or host current directory participates.

1. Check input through its NUL within the selected path_bytes limit. Allocate
   input length plus two bytes after checking signed arithmetic. Copy into
   the private allocation starting at offset one.
2. Submit the original terminated bytes in one F_OK query. DR132 checks
   lookup, metadata authority, scope, directory requirements, configured
   depth, work and revision. An absent component before ".." still fails.
   A final slash on a regular file fails as well.
3. After success, write the leading slash and compact in place. Skip empty
   and dot components. A parent pops at most one component and stops at
   root. The write cursor never overtakes unread input. The compaction
   takes linear time, since each byte can be popped at most once.
4. Check room for the absolute spelling and NUL under the selected policy.
   Return the original allocation for a null destination. Otherwise validate
   the complete writable byte span before copying and free the scratch
   allocation. On ordinary failure return NULL without modifying caller
   storage. Successful calls preserve errno.

Null input, exhausted input limit and refused byte spans use EINVAL.
Empty and authorized missing paths use ENOENT. Authority denial and
non-directory traversal use EACCES. Absolute output beyond policy uses
ERANGE. Allocation overflow uses EOVERFLOW. Allocation or backend capacity
failure uses ENOMEM. Conflicts use EAGAIN and other service failures EIO.

For metadata queries exceeding the heap transfer window the directory
adapter validates the entire span including pointer shadow before staging
checked windows into its existing buffer under one borrow. The resolver
still sees one request. This leaves the transfer window and selected
path budget unchanged. The regression selects a larger path budget and
checks success, missing, over-limit and revoked cases across the boundary.

## Native checkpoint

The graph has 76 modules, 1,702 compatible imports of 1,708 and no ABI
conflicts. Browser builds directly, bringing the count to 10 of 16.
Files still uses a diagnostic overlay and needs sys/wait.h. The six
remaining symbols are chdir, curscr, glob, globfree, sscanf and time.
The graph digest is
`af09d41cb2b6abe173432061c694785c2b4a4c2e89b8d2643409d6b892178e79`.
The updated stdlib.h produces a paired native nano.c object of 1,349,016
bytes with digest
`9ad26d9d54492d0dd3798ad0945b418959f0b0f8612e3a1860becfbf9a7d053e`.
This checkpoint leaves guest nano.c self-compilation, full linking and
interactive acceptance open.

## Reproduction

Run from the repository root with ANKA_NANO_ARCHIVE, KLEIS_BIN and
KLEIS_ROOT selecting the same inputs as TC206.

```sh
bash scripts/check-anka110-realpath-runtime.sh --probe
bash scripts/check-anka110-realpath-runtime.sh --all
```

The native stage checks 28,001 synthetic receipts and algorithm cases,
TC187 and TC203 host regressions, target configuration, Stage3 and ABI2
module equality, symbol resolution and native linking. Only the Rust
tests exercise actual directory authority and protected storage. The
probe checks the window boundary, admits seven objects, compares the
guest link to the reference before publication and requires two fresh
directory-backed launches to exit 42. The full gate adds the GNU scan,
native inventory, TC203 authority tests and 16 Kleis assertions with
disproved negations. The model checks local bounds, component, authority
and output decisions. It does not prove the entire C implementation.
