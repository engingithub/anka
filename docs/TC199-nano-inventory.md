# TC199 — GNU nano 9.3 translation units and providers

[TC214](TC214-nano-direct.md) replaces the projection with one direct
build. The current inventory saves all objects and the native reference.

This records the original TC199 baseline. [TC200](TC200-regex-abi.md)
supersedes the regex experiment and folding workaround.

**TC198 was a major self-hosting milestone.** On the reported laptop run,
both protected guest compiler paths produced the same 1,349,016-byte
object for the complete ported nano.c. The test took 10,689.91 seconds.
ABI2 used ten growth retries. The original TC199 run checked the digest in
the [TC198 receipt](TC198-nano-main.md#resource-evidence). The current
[TC205 checkpoint](TC205-multibyte.md) pins the paired native object after
the stdlib declarations changed anonymous type names.

## What compiles on main 46cdc16

The native PP136 and AnkaCC adapters use the pinned archive, TC198 target
header and cumulative TC193, TC195 and TC198 ports. The inventory checks
src/Makefile.am against every src/*.c in the archive. The TC195 command
marker is counted once as a provider. No host headers supply editor APIs.

Six units emit identical Stage3 and ABI2 objects directly. Six more reach
a compiler error in both producers. For four others PP136 refuses a
missing header before either compiler can run. The table lists the first
active missing headers in sequence, then the first paired compiler result
after binding only those headers to empty diagnostic members. Numbers
after @ are expanded byte offsets. Import and export counts for blocked
units come from diagnostic copies only.

| Unit | Headers absent at source line | Paired result | Imports | Exports |
|---|---|---|---:|---:|
| browser.c | | 7 @56623, qsort line 100 | 92 | 11 |
| chars.c | | 7 @64345, strncasecmp line 457 | 17 | 29 |
| color.c | | matched | 23 | 7 |
| cut.c | | matched | 53 | 18 |
| files.c | libgen.h 26, sys/wait.h 32 | 7 @57370, dirname line 244 | 151 | 46 |
| global.c | | 7 @66360, atoi line 415 | 82 | 163 |
| help.c | | matched | 74 | 4 |
| history.c | | 7 @60768, getline line 280 | 46 | 16 |
| move.c | | matched | 40 | 31 |
| nano.c | | matched | 293 | 56 |
| prompt.c | | matched | 93 | 23 |
| rcfile.c | glob.h 30 | 7 @77494, access line 886 | 161 | 32 |
| search.c | time.h 25 | 7 @59337, time line 188 | 90 | 26 |
| text.c | time.h 31, sys/wait.h 33 | 4 @58475, loop fallthrough | 110 | 49 |
| utils.c | | 7 @55058, strtol line 117 | 31 | 29 |
| winio.c | | 33 @96006, MB_CUR_MAX line 1461 | 166 | 69 |

## How to read the graph

Every row is one external symbol import per owning module. Multiple calls
can share a row. The inventory excludes private symbols and kind-3
declarations. It retains all exports, including unreferenced definitions.
The native ankald group checker compares each import against the loaded
directory, including type evidence. Codes 0, 4 and 5 mean compatible,
missing and incompatible. No executable was produced.

| Input set | Imports | Compatible | Missing | Incompatible |
|---|---:|---:|---:|---:|
| Direct objects only | 755 | 369 | 383 | 3 |
| All units with diagnostic copies | 1,705 | 1,672 | 21 | 12 |
| Same diagnostic set with regex selections aligned | 1,705 | 1,684 | 21 | 0 |

The direct set omits ten editor objects and one GNU provider. Many of its
383 missing edges point into those omitted units. The projected graph
contains 16 editors and 56 providers, with 1,019 exported symbols.
Of 1,522 editor imports, 1,157 refer to other editor modules, 332 to
Anka libraries, 12 to GNU regex and 21 lack a provider. The remaining
183 edges belong to providers. The selection includes userspace/lib,
TC185 regex, dynarray and case folding, and the TC196 Turkish catalog.

| Missing symbols | Consumers |
|---|---|
| qsort, realpath | browser, files |
| access | files, rcfile |
| basename, dirname, chdir | files |
| atoi | global, history |
| getline | history, rcfile |
| glob, globfree, mbstowcs, sscanf | rcfile |
| time | search |
| strtol | utils |
| curscr, wctomb | winio |

## Two separate regex blockers

The full type-pair check returns link status 9 with work remaining.
The editor sees re_pattern_buffer.__buffer and an int regoff_t. The
provider selects buffer and ssize_t through _GNU_SOURCE and
_REGEX_LARGE_OFFSETS. Even the direct objects expose incompatibilities
in nano.c and color.c. A second experiment adds just these two defines
at the start of the editor's in-memory lib/regex.h. Both compilers rebuild
all units. The graph retains identical owners, names and providers, and
all 12 regcomp, regexec, regerror and regfree edges pass. Link status
advances to 4 for missing symbols. The shared target configuration still
needs a reviewed fix.

Separately, both compilers reject the TC183 folding-only localeinfo.c at
byte 18,526 with diagnostic 10 in GNU verify's sizeof of an anonymous
structure. The inventory translates just the two predicates into named
bit-field checks for the projection. Reversing either predicate must
produce diagnostic 13 in both compilers. The next compiler investigation
should isolate this sizeof case and rerun the TC185 provider gate.

## Diagnostic boundaries

The [inventory](../scripts/anka_nano_inventory.py) keeps diagnostic objects
in memory. Its [declarations](../scripts/fixtures/nano-inventory/diagnostic.h)
supply no implementations. They include provisional types for glob and
qsort. The existing string provider exports strncasecmp and strcasestr,
but chars.c needs declarations. Other changes in the projection are

* Explicit return tails after loops in chars.c, text.c and winio.c.
* A private address for SKIPTHISFILE in files.c instead of the integer
  sentinel at line 141. A real port must preserve the distinct skip state.
* Fixed diagnostic bounds for BUFSIZ and MB_CUR_MAX, retaining each
  runtime dependency. These bounds are unsuitable for execution.
* Placeholder strings for P_tmpdir and SYSCONFDIR. Real paths require
  authorized directory policy.

These projections reveal dependencies only. A future implementation may
change the graph. Neither machine has passed interactive acceptance here.

## Reproduce

Run `bash scripts/check-anka110-nano-inventory.sh --all`. Set
ANKA_NANO_ARCHIVE to the pinned nano-9.3.tar.xz if outside the standard
locations. No Rust build or guest run is part of this inventory.

The dedicated native policy combines 1,024 bootstrap functions with 512
aliases, a 2 MiB source reservation and a 12 MiB diagnostic output arena.
The 24 MiB large link profile and 50 million comparison steps cover the
combined directory and independent group checks. Defaults remain unchanged.

The printed results directory contains inventory.json with the direct
and projected graphs, imports.csv with both group results, the separate
regex-experiment.json, summary.json, logs and checksum manifests.
The pinned graph digest makes changes visible for review.
