# TC202 — protected getline for GNU nano 9.3

## Inventory

The [pinned scan](../scripts/fixtures/getline/nano.json) covers the 16 editor
translation units and two shared headers. Three calls are active, with no
inactive calls and no use of `getdelim`. Each caller starts with a null pointer
and zero capacity, reuses both cells, closes the stream and frees the buffer.

| Source | Buffer and stream | How nano consumes the result |
| --- | --- | --- |
| src/history.c:280 | stanza, histories | Accepts positive counts, removes the final byte and recodes embedded NULs |
| src/history.c:416 | phrase, registry | Reads up to 200 records while the count exceeds one, then processes saved positions |
| src/rcfile.c:1385 | buffer, rcstream | Accepts positive counts and strips an optional LF followed by an optional CR |

The first reader assumes a trailing delimiter. On an unterminated record it
drops a data byte. TC202 preserves GNU source and returns the exact record.

## Stream and allocation contract

[stdio.c](../userspace/lib/stdio.c) uses the registered FILE, existing read
permissions, stream phase and pushback, and the Anka heap. The shared
`ssize_t` definition is signed long. The two caller cells use typed accesses.
A non-null buffer must be reallocatable and its declared nonzero span writable.
Only a successful resize publishes a new pointer and capacity. The caller
owns the latest allocation even after a later failure or close.

The count includes LF and embedded zero bytes and excludes the trailing NUL.
EOF after data returns the final partial line. Empty EOF returns -1 without
allocating. Invalid arguments or a non-readable stream give EINVAL. I/O errors
propagate through the stream. Use feof and ferror to distinguish the outcomes.

The payload limit is the least of the stdio output and work limits and
signed long maximum minus one. Capacity starts at two on first allocation
and doubles up to that limit plus one. The heap may refuse growth earlier.
On E2BIG or ENOMEM the stream reports an error, any accepted prefix remains
terminated and the first rejected byte goes back into pushback. After
clearerr the next read resumes there. The prefix has already been consumed.

## Verification

Run `bash scripts/check-anka110-getline-runtime.sh` with one mode per run.

| Mode | Coverage |
| --- | --- |
| --gnu | Recompute the pinned nano call and ownership inventory |
| --formal | Check 52 Kleis scalar examples and their negations for growth, publication, limits, delimiter and EOF rules |
| --native | Run host tests with file receipts and injected allocation failure, compare seven Stage3 and ABI2 modules and link the probe |
| --probe | Include the guest linker and two fresh protected application launches, each expecting exit 42 |
| --all | Include all checks plus fixture regeneration checks and both TC145 protected stdio tests |

The Kleis examples model scalar transitions. Guest execution separately checks
pointer and file authority. The public header changed compiler output, so the
TC145 fixtures and both GNU regex object digests were refreshed.

## TC199 native inventory

Run `bash scripts/check-anka110-nano-inventory.sh --all`. Nine of sixteen
editor units now compile directly, including history.c. The direct graph has
711 resolved edges out of 919. The 73-module projection includes seven
diagnostic editor builds. It resolves 1,690 of 1,706 edges with no ABI
conflicts. Both getline imports resolve to stdio.c. The rcfile.c unit still
needs access and glob support.

The 16 remaining references name 13 missing symbols — access, basename,
chdir, curscr, dirname, glob, globfree, mbstowcs, qsort, realpath, sscanf,
time and wctomb. A complete editor link remains open on both machines.
