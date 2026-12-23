# Post-TC151 pinned GNU dependency audit

2026-12-23. Merged main `10fc2d49808b5d142134bf22d43bb9dcfabef5ef`
(TC151) was audited with the unchanged PP136 and native C diagnostic
adapters for both AnkaCC paths. The supplied archive matches all 2,489
included tracked blobs of this commit; five unrelated hidden tracked files
are omitted, and no supplied tracked file differs. The raw report has a
null Git HEAD because the snapshot has no .git metadata. The separately
verified source provenance and exact upstream archive identities are in
[provenance](POST_TC151_DEPENDENCY_AUDIT_PROVENANCE.json).

The [complete JSON](POST_TC151_DEPENDENCY_AUDIT.json),
[per-unit report](POST_TC151_DEPENDENCY_AUDIT_DETAILS.md) and
[fresh pinned count source inventory](POST_TC151_ARRAY_COUNT_INVENTORY.json)
retain the original diagnostic results.

| Package | Units | PP136 blocked | Compiler reached | Stage-3 / ABI-2 accepted | Empty under partial config |
|---|---:|---:|---:|---:|---:|
| GNU gettext | 125 | 81 | 41 | 9 / 9 | 3 |
| GNU libiconv | 3 | 2 | 1 | 0 / 0 | 0 |
| GNU regex | 47 | 34 | 13 | 0 / 0 | 0 |
| Unicode port | 16 | 0 | 16 | 16 / 16 | 0 |
| Nano with regex header | 16 | 16 | 0 | 0 / 0 | 0 |
| Total | 207 | 133 | 71 | 25 / 25 | 3 |

All 25 jointly accepted units emitted matching artifact SHA-256 values.
Twenty additional minimized compiler probes reached both paths; 10 passed
in each, for 35 accepted out of 91 attempts per path including the probes.
Compared with [FM150](FILE_METADATA_DEPENDENCY_AUDIT.md), unit identities,
preprocessing statuses/sites and compiler statuses/artifact hashes are
unchanged except the selected regex translation unit's first failure moves
from line 31 (`stdcountof.h`) to line 32 (`stdint.h`). Counts do not decrease
until this unit can complete preprocessing.

## First next blocker: stdint.h

The selected unmodified nano-bundled GNU regex source `lib/regex.c` reaches
`lib/regex_internal.h:32`, diagnostic status 2,
`missing_authorized_header`, physical offset 1139. PP136 produced 38,149
partial bytes but no complete output. Neither compiler was invoked for this
unit. Both TC146 and TC151 headers are present in the exact bundle and
preprocessing has advanced past their includes. Three gettext conditional
printf-support units independently reach the same missing header in
`gettext-runtime/intl/gnulib-lib/printf-args.h:40`.

There is no target `userspace/include/stdint.h`. The pinned upstream
`lib/stdint.in.h` is a template, not an authorized target header.
`userspace/include/inttypes.h` currently defines the canonical `intmax_t`
and `uintmax_t` aliases (`long` and `unsigned long`); this is not a
complete stdint or inttypes interface.

Suggested next Kleis-first task (proposed TC152): extend the [TC137 integer
model](TYPES_INTEGERS.md) and [TH141 target profile](TARGET_HEADERS.md)
with truthful C23 integer typedef/limit/constant exports and checked
target configuration. Reuse TC146 checked arithmetic and preserve
canonical integer ranks, promotions, ABI compatibility, TC151 and the
exact compiler fixed point. In particular:

- Anka's char, short, int/long/long long widths are 8, 16 and 64 bits.
  Exact-width 8/16/64 aliases, least/fast aliases, promoted limit and
  constant macros, canonical maximum-width, size and difference limits
  must agree with those representations. Select fast types explicitly;
  do not copy a host header or claim unimplemented types.
- There is no 32-bit standard scalar rank in the current TC137 ABI.
  Least/fast 32-bit types can be wider than 32 bits; exact-width
  `int32_t` and `uint32_t` must never be aliases for 64-bit storage.
  The non-_LIBC regex path deliberately avoids exact-width types
  (regex_internal.h:165-168, 311-328). Audit actual requirements before
  adding any new representation. Gettext's `gmo.h:55-66` selects a
  32-bit unsigned catalog field by standard-type width and has a failure
  branch when none fits: later catalog-format work must handle real
  32-bit serialized values, not widen them. This is source inspection,
  not a newly reached first preprocessing diagnostic.
- TH141 intentionally omits `intptr_t` and `uintptr_t`: protected pointers
  are 16 bytes and not integer authority. The original regex source
  `regcomp.c:2614-2615,3742` transports a subexpression index as a
  `void *` callback cookie and converts it back. Preserve behavior with
  a typed, lifetime-valid scalar context object or explicitly typed callback
  port; do not fabricate a pointer from an integer, truncate a protected
  pointer or add a raw-address escape. This is an identified source-level
  future adaptation, not a compiler error reached by the full regex unit.
- Only publish `HAVE_STDINT_H` once the target provider and selected
  configuration are justified; keep other unknown features unresolved.
  Test preprocessor-visible constants, exact type layout, signed and
  unsigned boundaries, canonical declarations across modules and hostile
  pointer/refusal cases. Any new compiler/runtime implementation needs both
  guest paths, exact fixed-point comparison and laptop regression.

## Remaining docket

| Work | Measured state / remaining requirement |
|---|---|
| Integer header | Next isolated regex blocker: stdint.h; propose TC152 before introducing any exact-width or pointer representation changes. |
| Generated dependency configuration | Gettext's incomplete portability selection reaches varargs.h in 18 units. Libiconv's generated iconv.h is blocked on the unknown USE_MBSTATE_T decision. Truthful target and header-generation selections remain necessary. |
| Other C/library gaps | uchar.h, assertions, inline/restrict, aggregates, compound literals, real realloc, pointer subtraction/ordering and source-derived protected-port adaptations remain on the docket. The candidate inventory is not a requirement to build every platform helper. |
| Curses | All 16 nano units stop at src/definitions.h:71, curses.h. Trusted SA148 terminal integration is not yet a curses implementation. |
| Complete dependencies | Actual AnkaCC guest builds and links of selected regex, gettext/libiconv and curses remain open. |
| Interactive nano | Guest-built open/edit/save/close/reopen acceptance remains open. |

## Resources and repeatability

All three input archives matched the existing pinned size and SHA-256.
Gettext expanded to 247,291,870 bytes (92.1% of the existing 256 MiB
budget); the largest unit bundle was 5,738,172 bytes, PP workspace peak
7,947,928 bytes, compiler input envelope 54,772 bytes and emitted artifact
58,208 bytes. Zero preprocessing, compiler, configuration/transport resource
refusals were reported. Source stability was true. No policy values were
changed or automatic budget retries used. These are native early-blocker
observations, not guest storage/capacity measurements.

From a clean checkout, with the exact gettext, libiconv and nano archives
in the chosen archives directory:

```bash
mkdir -p target
python3 scripts/audit-anka110-array-count-sources.py \
  --nano-archive "$ARCHIVES/nano-9.3.tar.xz" \
  --gettext-archive "$ARCHIVES/gettext-1.0.tar.xz" \
  --output target/post-tc151-array-count-inventory.json
python3 scripts/audit-anka110-regex.py \
  --archives-dir "$ARCHIVES" \
  --nano-archive "$ARCHIVES/nano-9.3.tar.xz" \
  --output target/post-tc151-audit
```

Use a fresh output directory. The original exact policy values, hashes,
compiler version and resource counters are recorded in the JSON. No Rust
compile or test, guest execution, fixed-point rerun, complete dependency
build, final library link or interactive nano acceptance was performed.
This audit changes documentation only; it does not implement TC152,
alter TC151 acceptance or change the post-nano development methodology.
