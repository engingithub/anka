# TC209 — protected glob and globfree

Base commit `13ead3e`. GNU nano 9.3 expands the tilde before calling
`glob` in [rcfile.c lines 984 and 994](../scripts/fixtures/glob/nano.json).
It requests GLOB_ERR and GLOB_NOCHECK, iterates gl_pathc entries, then
calls globfree even after failure. The in-memory nano port checks the exact
call and spells the null callback as integer zero. AnkaCC currently rejects
the data pointer expansion of NULL for this function pointer parameter.

## Contract

The caller supplies fresh or previously freed result storage. Success
returns zero and publishes owned writable strings, a count and a typed
null-terminated pointer vector. Free the result before reuse. globfree
releases the strings and vector, clears both fields and tolerates repeated
cleanup. Failure publishes no partial list. GLOB_NOMATCH preserves errno.
GLOB_NOCHECK copies the original spelling on no match. Allocation failure
returns GLOB_NOSPACE. Invalid arguments and unsupported flags abort with
EINVAL. An error callback can stop a scan. GLOB_ERR stops it even when
the callback returns zero. Backend, capacity and revision failures cannot
be converted to a successful fallback.

Matching is bytewise. A component supports stars, question marks, backslash
quoting and bracket lists, ranges and negation. Wildcards stay within a
single component. Leading dots require an explicit dot or GLOB_PERIOD.
GLOB_NOESCAPE disables quoting. Slashes separate components and repeated
slashes collapse on matched paths. A trailing slash requires a directory.
GLOB_MARK adds a slash to directory matches. TC206 qsort orders the typed
pointers by unsigned byte spelling unless GLOB_NOSORT is set. This subset
omits locale collation, named character classes, recursive globstar, brace
and tilde expansion, GLOB_APPEND and GLOB_DOOFFS.

Absolute paths start at the delegated root. Relative paths follow TC208.
Literal paths use access, and wildcard scans use DR132 enumeration.
A checked open captures status before releasing its temporary scope.
Each matching name is copied before the next read. At most one stream is
open per scan. Every subsequent open must authorize independently.
There is no cross-directory snapshot or authority embedded in a result.

Expansion iterates over two lists of prefixes. The path policy covers
the terminator, and each vector growth checks the signed allocator range.
Heap, stream, path depth, work and execution limits use existing policies.
The provider uses no host filesystem, recursive matcher or fixed match cap.

## Verification

From the repository root, use the TC208 Kleis and nano archive settings.

```sh
bash scripts/check-anka110-glob-runtime.sh --probe
bash scripts/check-anka110-glob-runtime.sh --all
```

The native stage tests the matcher against independent pattern cases,
injects allocation and scan failures, compares all ten Stage3 and ABI2
objects and checks the reference link. The laptop probe requires the
admitted guest link to equal that reference and two fresh executions to
exit 42. The full check adds 20 Kleis cases and their negations, authority
regressions and the GNU inventory. The Kleis cases model local decisions.

TC199 projects 1,713 resolved imports out of 1,716 across 77 modules with
zero ABI conflicts. The eight additional imports belong to glob.c. Both
glob symbols resolve in the diagnostic rcfile object. Its direct build
reaches sscanf and still needs SYSCONFDIR. Ten of sixteen editor units
compile directly. The remaining missing providers are curscr, sscanf and
time. Both machines still require end-to-end nano acceptance.
