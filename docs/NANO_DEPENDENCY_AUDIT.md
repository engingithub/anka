# Pinned nano dependency audit after TC144

**Laptop verification, 2026-12-21:** the user-provided `run-q236eb6b` report
[reproduces this baseline](NANO_DEPENDENCY_AUDIT_LAPTOP_ACCEPTANCE.md): all 191
input hashes, diagnostic outcomes, accepted artifact hashes and compiler/PP136
resource counters match. The user reports all 17 harness checks passed in
2.701 seconds. No additional native or Rust test run is implied by this comparison.

Recorded 2026-12-21 against merged `main` at
`796765f53f39982bf286288305ea723692c2d913`.

The audit completed **207 source units and 20 reduced probes** through native
PP136 and the actual Stage-3 and ABI-2 AnkaCC C sources. Both compilers attempted
all **61 complete, nonempty preprocessed units** and all 20 probes. They agreed
on every status; all **35 accepted artifact pairs have identical lengths and
SHA-256 values**. No resource refusal occurred in this source sweep.

The immediate dependency blockers remain **`stdio.h` for regex, `signal.h` for
nano, and the unresolved `USE_MBSTATE_T` generation choice for libiconv's
`iconv.h`**. TC144's five-argument, callback and variadic-declaration probes now
pass both paths. A declaration-only `realloc` probe does not supply its runtime.

## Scope and source identity

This is native diagnostic execution, not a guest build. A host C compiler builds
adapters around the real AnkaCC implementations; those implementations preprocess
and compile the audited sources. Host headers and host C parsing do not stand in
for target preprocessing or target compilation. Only complete PP136 output is
submitted to either compiler. No library link, guest launch, Rust build/test or
new compiler fixed-point run was performed. The accepted TC144 fixed-point
record remains [CALLS_ACCEPTANCE.md](CALLS_ACCEPTANCE.md).

The compiler, linker, Rust, ISA, fabric, policies, theories, lockfile, recipes and
upstream sources are unchanged from the base commit. Only the native audit
adapter, reporting/tests and documentation change. Existing Unicode port revision
1 remains selected; no new port patch was introduced. All 191 recorded input
hashes stayed stable during the audit. Both the source hashes and separately
selected configuration hashes are retained in the raw JSON.

| Source | Version / independent Anka port revision | Archive SHA-256 |
|---|---|---|
| Nano and its bundled GNU regex/gnulib | nano 9.3; regex port 0 | `a9affc52c9596ee0682bcdd4ceb3c0b235eb221d83d733dfd9b0dff45897cb0d` |
| GNU gettext libintl | 1.0; port 1 | `71132a3fb71e68245b8f2ac4e9e97137d3e5c02f415636eb508ae607bc01add7` |
| GNU libiconv / libcharset | 1.19.1; port 1 | `9a06844846d664d7122161700c10a64480d7c7bcead3091925a785b38c91edab` |
| Typed Unicode tables | Unicode 17.0.0 from nano 9.3; port 1 | Same nano archive, with the existing per-file/generator manifest |

These are the existing [dependency pins](../third_party/dependencies.lock.json),
not upgrades. The recipes distinguish selected runtime units from conservative
conditional portability candidates. A missing `windows.h` in that inventory is
not a requirement to implement Windows support. Generated target configuration
and the final active dependency closure remain incomplete. Full UTF-8/NLS/editor
intent is preserved; unresolved configuration is not recorded as a false feature.

## Outcome by package

| Package | Units | PP136 blocked | Reached both compilers | Stage-3 accepted | ABI-2 accepted | Empty under partial configuration |
|---|---:|---:|---:|---:|---:|---:|
| gettext | 125 | 86 | 36 | 9 | 9 | 3 |
| libiconv / libcharset | 3 | 3 | 0 | 0 | 0 | 0 |
| bundled regex and support | 47 | 38 | 9 | 0 | 0 | 0 |
| existing typed Unicode port | 16 | 0 | 16 | 16 | 16 | 0 |
| nano editor | 16 | 16 | 0 | 0 | 0 | 0 |
| **Total** | **207** | **143** | **61** | **25** | **25** | **3** |

There are 36 compiler-diagnosed units, 25 accepted units and three empty outputs
under the partial configuration. None of these counts establishes a complete
library build. The 20 reduced probes add ten accepted pairs, nine remaining
construct refusals and one intended pointer-to-integer rejection.

Compared with the [TC142 audit](UNIONS_LOCALE_DEPENDENCY_AUDIT.md):

- Five fixed arguments, a protected function pointer and a variadic declaration
  advance from refusal to acceptance. Accepted probes increase from 7/20 to 10/20.
- Gettext `asnwprintf.c` passes its former missing `stdarg.h` and reaches a compiler
  diagnostic at `gnulib-lib/vasnwprintf.h:54`. Complete compiler inputs increase
  from 60 to 61. This is forward progress, not acceptance of formatting.
- Gettext `l10nflist.c` advances to `static inline` at physical line 76;
  `explodename.c` advances to the null-pointer expression at physical line 49.
- The 16 typed Unicode modules still compile through both paths. Regex's root and
  all nano units retain their earlier first header blockers.

The earlier reports remain historical evidence and have not been overwritten.

## Concrete blockers and their interpretation

| Evidence | Observed result | Required follow-up |
|---|---|---|
| `lib/regex.c` includes `lib/regex_internal.h:24` | PP136 refuses unavailable `<stdio.h>` | Define truthful target stdio interfaces and protected implementations; then retry the unchanged regex source. |
| All 16 nano units, `src/definitions.h:64` | PP136 refuses unavailable `<signal.h>` | Specify nano's required signal/event behavior and target integration; a dummy header would not establish runtime support. |
| libiconv `lib/iconv.c:20`, `lib/compat.c:20` | Generated `<iconv.h>` unavailable; `USE_MBSTATE_T` unresolved | Review the package configuration choice using TC142's existing multibyte-state contract. Its 64-byte `mbstate_t` alone does not decide this configure slot. |
| `libcharset/lib/localcharset.c:26` | Missing `<stdio.h>` | Complete the selected charset/runtime dependencies. |
| Gettext `plural.c` and `plural-exp.c`, `plural-exp.h:134` | Both compilers return 12 at `extern struct eval_result plural_eval(...)` | Aggregate return/by-value call support remains outside TC144; formalize transport before implementing it. |
| Gettext `l10nflist.c:76`; regex `malloc/dynarray.h:109` | Both return 10 at `static inline` declarations | Complete the required declaration semantics. The isolated `restrict` parameter probe also returns 12. |
| Gettext generated/helper headers | Diagnostics at `_GL_ATTRIBUTE_CONST`, `_GL_INLINE_HEADER_BEGIN`; missing `<stdint.h>`, `<assert.h>`, `<uchar.h>` and other interfaces | Resolve only justified target configuration facts and actual required interfaces. Do not erase annotations or select host typedefs as a shortcut. |
| Gettext `explodename.c:49`; regex `mbrtowc.c:115`, `mbsinit.c:65`, `wcrtomb.c:38` | Both return 9 near `((void *)0)` uses | Reduce the exact null/conversion cases before changing semantics. These ordinary C uses have not been shown unsafe. |
| Regex `iswctype-impl.h:21` | Both return 9 at `((int (*)(wint_t)) desc)(wc)` | Reconcile gnulib fallback selection with the existing TC142 descriptor-based provider. Protected callbacks do not authorize casting arbitrary data to callable authority. |
| Regex `wctype-impl.h:30` | Both return 7 at `streq(...)`; the following statement casts `iswalnum` to `wctype_t` | Inspect provider/configuration and the complete reduced case. The cursor alone does not prove which later construct caused rejection. |
| Conditional locking/header-only candidates | Several status-15 diagnostics at end of input | Determine the active configuration before calling these new C-language gaps. |

Remaining reduced construct refusals are bitfields (10), cleanup `goto` (9),
`static inline` (10), `restrict` parameters (12), same-object pointer subtraction
and ordering (9 each), compound literals (9), static assertions (10), and wide
character literals (9). Status pairs are identical across both compilers.
The pointer-to-integer probe remains an intentional negative control (9).
The full [generated ledger](NANO_DEPENDENCY_AUDIT_RESULTS.md) retains every first
header failure and compiler cursor with physical source origin where available.
Macro-expanded positions use token origins rather than inventing a byte offset
inside the original macro spelling; end-of-input diagnostics are labelled as such.

## Measured resource usage

All figures below are **usage up to the first blocker**, not projected full nano
requirements. There were zero preprocessing, compiler, configuration/transport or
worker-timeout resource refusals. Selected limits were not increased, silently
retried or clamped. Explicit small-limit refusals are tested separately.

| Resource | Maximum observed | Selected budget | Source |
|---|---:|---:|---|
| Expanded regular archive bytes | 247,291,870 | 268,435,456 | gettext archive; 92.1% of budget |
| Source bundle including predefines | 5,730,941 bytes | 8,388,608 | libiconv `lib/iconv.c` |
| Members including predefines | 298 | 1,024 | libiconv `lib/iconv.c` |
| Authorized include bindings | 306 | 16,384 | libiconv `lib/iconv.c` |
| Complete preprocessed output | 54,761 bytes | 8,388,608 | gettext `plural.c` |
| Compiler source envelope | 54,769 bytes | 1,048,576 | gettext `plural.c`; includes eight-byte envelope |
| PP136 workspace peak | 7,942,344 bytes | 33,554,432 | gettext `vasnwprintf.c` |
| PP136 work steps | 984,890 | 100,000,000 | gettext `vasnwprintf.c` |
| Location records | 16,667 | 262,144 | typed Unicode `toupper.c` |
| Logical filename bytes | 487 | 1,048,576 | gettext `localename.c` |
| Accepted artifact, each compiler | 58,208 bytes | 1,048,576 | typed Unicode `toupper.c` |
| Call validation steps, each compiler | 1,710 | 1,000,000 | regex `lib/wctype.c` |
| Control work steps, each compiler | 4,320 | 10,000,000 | gettext `iswpunct.c` |
| Control depth peak, each compiler | 11 | 256 | regex `lib/wctype.c` |
| Expression depth peak, each compiler | 8 | 256 | gettext `iswxdigit.c` |

The tightest measured allowance is archive expansion: gettext has 21,143,586
bytes remaining in its existing 256-MiB budget. Keep this configurable through
`ANKA_REGEX_AUDIT_EXPANDED_BYTES`; choose a new value deliberately if a future
source selection needs it. No increase is needed for the current pinned archive.

Reservations are separate from observed use. Stage-3 reserves 16 MiB of native
backing; the largest addressed transport end was 2,225,649 bytes. Its selected
bootstrap tables occupy 307,200 bytes inside a 1-MiB table reservation. ABI-2
selects 2,048 entries per table, a 712,704-byte table extent, and a 1-MiB compiler
workspace inside the audit's 2-MiB workspace ceiling. Its output reservation is
1 MiB plus a 64-byte native test guard. The source, output, table and policy
checks all precede copying. The current ABI request validator still caps each
table count at 4,096; the audit reports this existing boundary before constructing
a request. This is an existing implementation ceiling, not an established encoding-width limit. Raising it needs a coordinated producer/request/
admission change; the configurable audit count alone cannot bypass it. It did
not cause a refusal in this sweep.

TC144's selected call policy remains 1,024 arguments, 65,536 packet bytes,
1,048,576 signature bytes and 1,000,000 validation steps. Native diagnostics
record the available work/depth counters; they do not measure every table's live
occupancy or packet/signature high-water mark. Output-front and scratch-tail
values in JSON are final observations, not workspace peaks.

| Native worker | Wall seconds | Reported process high-water RSS bytes |
|---|---:|---:|
| gettext | 29.471 | 324,026,368 |
| libiconv | 5.969 | 294,592,512 |
| regex | 9.319 | 294,592,512 |
| typed Unicode | 9.689 | 294,592,512 |
| nano | 2.653 | 294,592,512 |
| reduced probes | 7.363 | 294,592,512 |

Workers used 64.463 seconds in total against an unchanged 180-second deadline
per worker. This sum excludes parent archive validation and other orchestration;
it is not an end-to-end benchmark. Host RSS includes process/archive overhead and
may retain inherited pre-exec high-water values. It is not isolated compiler
memory, guest owner quota, Fabric traffic or guest dispatch usage. Those require
later guest measurements. The recorded environment was Linux x86_64, Python
3.12.16 and Debian host `cc` 14.2.0; laptop elapsed time may differ.

## Audit harness correction and checks

The original main-branch harness failed before source diagnosis with
`ValueError: native wrapper bound changed: 16777208`. It expected obsolete fixed
arrays; the current wrappers use `sizeof(memory)` and dynamic ABI-2 allocation.
The retained [initial log](NANO_DEPENDENCY_AUDIT_HARNESS_FAILURE.log) is a harness
failure, not an AnkaCC source-language failure.

The adapter now sizes only the generated Stage-3 memory declaration, reuses the
current dynamic ABI-2 wrapper/request and TC144 policy, initializes the Stage-3
output tail from the selected output capacity, and validates disjoint source,
output and table geometry. ABI-2 capacity requests retain the requested role and
size rather than becoming generic syntax diagnostics. Reports preserve source
locations, artifact hashes, resource counters and worker costs.

All **17 harness tests passed in 22.765 seconds**. Tests exercise exact pins,
authorized header bindings, archive safety, nondefault backing, source/output
refusals, the current table boundary, output requests, call-policy refusal and
macro-location mapping. A 65-function fixture requests output capacity at 64 KiB;
at 1 and 2 MiB, each compiler produces the same bytes. Lowering the selected
argument budget to four refuses a five-argument call in both actual compilers.
These are deliberate resource tests, separate from the refusal-free pinned sweep.
No new Kleis semantics are introduced by this diagnostic-only change.

## Reproduce and next work

With the three pinned archives already cached:

```sh
python3 scripts/test_anka110_regex_audit.py &&
python3 scripts/audit-anka110-regex.py \
  --archives-dir third_party/distfiles \
  --output target/nano-post-tc144-audit
```

Or use the local nano download and explicitly permit fetching absent pinned
archives:

```sh
python3 scripts/test_anka110_regex_audit.py &&
python3 scripts/audit-anka110-regex.py \
  --nano-archive "$HOME/Downloads/nano-9.3.tar.xz" --fetch
```

No `touch src/lib.rs` or Rust rebuild is needed for these Python/native-adapter
changes. The command's successful exit means diagnostics completed; its result
still says library builds are blocked. Do not replace a retained run when
comparing revisions. Existing `config/regex-audit.json`, `ANKA_REGEX_AUDIT_*`
overrides and the selected PP136/compiler/structure policy files remain the
control points; their effective values and hashes are recorded for each run.

The next implementation proposal is **protected stdio and checked formatting,
with truthful package configuration**, reusing TC144 typed variadics and the
existing GF130/DR132/FS129 operations. Specify any new runtime semantics in Kleis
before implementation. Resolve target-provider selections against the existing
TC142 Unicode/locale implementation rather than importing incompatible fallback
casts. Use the active source closure and reduced examples to order remaining C
forms, aggregate calls, same-object pointer operations and failure-preserving
`realloc`/pointer-aware sorting. Truncation, atomic append and replacement rename
remain distinct backend gaps. Signal/event and curses/terminal integration,
complete guest dependency builds, and open/edit/save/close/reopen acceptance
remain on the nano roadmap. None is declared complete by this audit.

Evidence: [raw results](NANO_DEPENDENCY_AUDIT_RESULTS.json),
[generated per-unit ledger](NANO_DEPENDENCY_AUDIT_RESULTS.md),
[harness checks](NANO_DEPENDENCY_AUDIT_CHECKS.log),
[worker log](NANO_DEPENDENCY_AUDIT_RUN.log), and
[verification record](NANO_DEPENDENCY_AUDIT_VERIFICATION.json).
