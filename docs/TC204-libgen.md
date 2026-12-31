# TC204 — protected pathname components

## GNU nano 9.3 inventory

The [pinned scan](../scripts/fixtures/libgen/nano.json) covers 16 editor
translation units and two shared headers. All three calls are active in
the selected profile. No inactive calls or calls to __xpg_basename appear.

| Source | Call | Lifetime |
| --- | --- | --- |
| files.c:244 | dirname(namecopy) | First writable copy, freed at 247 |
| files.c:245 | basename(secondcopy) | Second writable copy, freed at 246 |
| files.c:346 | dirname(namecopy) | Used by strcmp, stat, messages and access before the copy is freed at 377 |

The first two results must coexist as arguments to the same snprintf call.
Neither argument evaluation order may invalidate the other result.

## Target contract

[libgen.h](../userspace/include/libgen.h) declares the mutable POSIX-style
interfaces. [libgen.c](../userspace/lib/libgen.c) scans bytes in the
original object and writes a terminating NUL only when shortening a path.
The result borrows the original object or a read-only dot literal.
Callers retain and free the original allocation. No global scratch storage,
allocation, filesystem query, working directory, or host libc is involved.

| Input | dirname | basename |
| --- | --- | --- |
| null or empty | . | . |
| note | . | note |
| /note | / | note |
| /a///b// | /a | b |
| // | / | / |
| a/../b | a/.. | b |

Anka selects one root for slash-only paths, including exactly two slashes.
Internal separator runs in the retained prefix remain intact. Components
such as dot and dot-dot carry no traversal authority. Each function accepts
a writable terminated path. Separate copies are necessary when the caller
needs both results. The scan is linear in input length and uses constant
extra space. Protected object bounds govern each access.

## Verification

Run `bash scripts/check-anka110-libgen-runtime.sh --all`. The gate includes
the GNU scan, 70 Kleis scalar examples and their negations, 9,848 paired
host cases plus null inputs, matching Stage3 and ABI2 modules and a guest
link checked against the native reference. The Kleis examples model cursor
movement, the dot fallback, termination bounds and buffer lifetime.

The protected probe runs two success cases around three separate fault
cases. It checks simultaneous heap copies, interior aliases and write
through a borrowed suffix. The fault cases attempt literal truncation,
scan an unterminated object and read a suffix after free. Each must end
in ProtectionFault. No directory grant is supplied.

## TC199 checkpoint

Run `bash scripts/check-anka110-nano-inventory.sh --all`. The only changed
imports from TC203 are basename and dirname in files.c. The new provider
adds one module without adding any imports. The 74-module projection has
1,694 compatible edges out of 1,706, zero ABI conflicts and 12 unresolved
references to 10 symbols. The direct build remains at 9 of 16 editor units.
The next missing header for files.c is sys/wait.h at line 32. The diagnostic
projection still needs chdir, qsort and realpath for that unit.
