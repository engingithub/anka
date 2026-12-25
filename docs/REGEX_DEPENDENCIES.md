# Regex and NLS dependency baseline

**TC157 inline functions (2026-12-24)**

Both compilers passed the [focused guest case](INLINE_FUNCTIONS_RUNTIME.md)
for the helper from `lib/malloc/dynarray.h:109`. The most recent complete
GNU audit below predates TC157. Repeat it with the same archives and PP136
diagnostic profile, comparing the 26 previously accepted AOMs and recording
the next reached site for each of the seven affected units.

**Post-TC156 pinned audit (2026-12-24):** [fresh native evidence](POST_TC156_DEPENDENCY_AUDIT.md) uses the existing explicit PP136 diagnostic profile and unchanged three pinned GNU archives. All 207 units were audited; all 26 previously accepted AOMs are unchanged in both paths. The complete 1,111,669-byte regex unit passes preprocessing and the former bit-field site; both producers reported status 10 at `lib/malloc/dynarray.h:109`, `static inline size_t`. Source-derived controls isolate the inline specifier. This finding motivated TC157. The audit is not a protected library build or nano acceptance.

**TC156 corrected protected guest acceptance (2026-12-24):** [protected scalar bit-fields](BIT_FIELDS.md) passed eight paired Kleis families (409 positive / 409 explicitly disproved hostile; 12 supporting Python checks). [Runtime work](BIT_FIELDS_RUNTIME.md) extends both AnkaCC producers, both metadata validators and the existing protected aggregate service without changing integer/pointer representations or configured limits. The earlier full regression reported 2,599 passed, one failed TC144 metadata mutation test and 58 ignored. [Canonical type-evidence correction](BIT_FIELDS_REGRESSION_FIX.json) preserves ordinary ATY1 v6 and requires genuine bit-field evidence for v7. The [corrected laptop acceptance](BIT_FIELDS_CORRECTED_LAPTOP_VERIFICATION.json) passed nine focused Rust tests (including the previously failing TC144 test), nine native guest fixture checks, exact compiler AOM/image equality (811,408 / 532,008 bytes), all seven cases through each producer and zero transient storage after each ABI-2 case. The corrected source also passed 83 native selected checks, 20 TC144 native extended-call checks and native compiler preflight. The [later TC157 regression](INLINE_FUNCTIONS_RUNTIME.md) passed after the correction. A [subsequent pinned dependency audit](POST_TC156_DEPENDENCY_AUDIT.md) establishes the next actual blocker.

**PP136 workspace investigation (2026-12-24):** [pinned GNU regex diagnostics](PP136_WORKSPACE_INVESTIGATION.md) reproduce the default 32 MiB workspace refusal, then the TH141 location-map refusal. With explicit 64 MiB workspace and 393,216 records, PP136 emits the complete 1,111,669-byte translation unit; peak workspace is 51,786,184 bytes. The existing default 1 MiB source envelopes refuse; a separate explicit 2 MiB native diagnostic makes both AnkaCC paths reach the same bit-field in lib/regex.h:446 (status 10). No AOM for the full regex unit, no changed default policies or production code, and no guest/Rust acceptance. This establishes the TC156 scalar bit-field blocker; native workspace lifetime improvements are a separate optimization.

**TC154 selected runtime acceptance (2026-12-24):** [C32 interface acceptance](UCHAR_ACCEPTANCE.md) combines 342 positive / 342 explicitly disproved hostile Kleis witnesses, 11 supporting tests, 68 native checks and two developer-reported laptop selections. Complete-byte compiler fixed point passed twice (780,504-byte AOM / 509,056-byte image); both positive probes exited 42 and all eleven protection-fault fixtures passed through each AnkaCC path cumulatively. The original retained-publication refusal remains recorded; the corrected ABI-2 continuation passed all five cases with exact storage reclaim and unchanged resource policies. No full-regression rerun or remote Rust compile/test. The [pinned audit](UCHAR_DEPENDENCY_AUDIT.md) advances GNU regex past uchar.h to PP136 workspace status 14 at lib/regcomp.c:1112; 26 units emit matching AOMs, preserving the 25 earlier artifacts. GNU replacement semantics, complete dependency builds and nano remain separate.

**TC153 interface checkpoint (2026-12-23):** [target libintl.h](NLS_RUNTIME.md) and truthful target configuration passed 55 focused native checks with both compiler paths producing matching AOMs and a separate test-only provider linkage; missing provider is refused. The [pinned dependency audit](NLS_DEPENDENCY_AUDIT.md) moves GNU regex to `lib/regex_internal.h:127` (`uchar.h`); all 25 previously accepted units retain identical artifact hashes. NLS/UTF-8 remain enabled. The protected guest header/linkage acceptance subsequently passed through both paths, including exact compiler convergence; the combined working tree also passed the [BA155 broad integration regression](BYTE_ACCESS_ACCEPTANCE.md) on 2026-12-24. Actual gettext translation and full dependency integration remain open. No compiler/kernel change or remote Rust build/test; use the change-impact testing policy.

**TC153 formal checkpoint (2026-12-23):** [selected NLS interface and protected catalog contracts](NLS.md) preserve the enabled UTF-8/NLS profile. Six paired Kleis families passed (227 positive / 227 explicitly disproved hostile; ten Python checks) and cover nine public gettext entry points, truthful header versus runtime evidence, scoped FM150 bindings/catalog snapshots, revision-0 MO geometry, protected lookup/fallback and configurable resource accounting. The target header, actual translation runtime and fresh pinned build audit remain separate. [Change-impact-based testing](DEVELOPMENT_METHODOLOGY.md#change-impact-based-testing-effective-2026-12-23) replaces routine full regression for small isolated changes; exact compiler convergence and broad/integration regression remain required when applicable.

**TC152 accepted (2026-12-23):** [integer header acceptance](INTEGER_HEADER_ACCEPTANCE.md) is complete through both protected compiler paths, exact compiler fixed point and full ordinary Rust regression. The [pinned TC152 native audit](INTEGER_HEADER_DEPENDENCY_AUDIT.md) advances the selected regex unit to missing authorized `libintl.h` at `lib/gettext.h:26`; three gettext printf-support units expose an assumed exact `int32_t`. These are configuration and source-port blockers, not grounds for fictitious integer typedefs. Complete guest libraries and nano remain open.

**TC146 checked integer implementation checkpoint, 2026-12-22:** [implementation and evidence](CHECKED_INTEGER_RUNTIME.md) cover C23 checked add/subtract/multiply through both AnkaCC paths. The developer confirmed all 342 positive and 342 hostile Kleis witnesses. Native compiler diagnostics and a fresh pinned audit pass their scoped checks; the audit advances regex to `stdcountof.h` (`lib/regex_internal.h:31`). The [developer laptop guest acceptance](CHECKED_INTEGER_ACCEPTANCE.md) confirms the exact complete-byte fixed point and both protected guest paths (594.84s); the full ordinary Rust regression is not shown. This does not establish complete upstream library acceptance.

**TC145 functional acceptance complete, 2026-12-22:** [protected stdio
and checked formatting](STDIO_FORMATTING_RUNTIME.md) passes all 27 focused checks, the
unchanged exact compiler fixed point, and Stage-3/ABI-2 fresh file-backed
launches returning 42. Full ordinary regression: **2,543 passed, zero failed,
47 ignored in 2,839.62s**. The [acceptance record](STDIO_FORMATTING_ACCEPTANCE.md)
distinguishes the supplied guest log from the reported full-suite summary.
The libraries reuse TC139/DR132/GF130/FS129 with configurable, publication-bound
resource policies. The historical TC145 audit reached
`stdckdint.h` in regex and `signal.h` in nano. Generated configuration, complete
dependency builds and interactive nano acceptance remain open.

**Historical TC144 dependency audit, 2026-12-21:**
[207 source units and 20 probes](NANO_DEPENDENCY_AUDIT.md) were checked on merged
`main` (`796765f53f39982bf286288305ea723692c2d913`) with native PP136 and both
AnkaCC paths. Five-argument, callback and variadic-declaration probes now pass.
Of 61 complete nonempty source units, 25 compile in both paths; all 35 accepted
unit/probe artifact pairs are byte-identical. At that revision regex stopped at `stdio.h`,
nano at `signal.h`, and libiconv at unresolved generated `iconv.h`. No source
sweep resource refusal occurred; usage and reservations are recorded separately.
TC145 now supplies stdio and formatting as described above. Truthful package
configuration and full dependency/nano acceptance remain open.

**TC142 implementation, 2026-12-17:** TC142 refreshes the dependency audit to 207 units, including the 16 pinned Unicode port modules. Regex now reaches `stdio.h`; nano still reaches `signal.h`. Full gettext/libiconv/regex configurations and guest library builds remain blocked.
[Scope, evidence and commands](UNIONS_LOCALE_RUNTIME.md).

**Historical continuation, 2026-12-17:** [limits and pinned package generation](DEPENDENCY_HEADERS.md)
advance the [191-unit audit](DEPENDENCY_HEADERS_AUDIT.md) to `ctype.h` in regex,
compiler rejection of `union` in gettext `plural.c`, and real locale/stdio gaps
after generated headers. `iconv.h` still lacks a reviewed multibyte-state choice.
Gettext/libiconv port revisions are now 1; exact upstream pins remain unchanged.

**Earlier TH141 follow-up, 2026-12-16:** the [refreshed implementation audit](TARGET_HEADERS_REGEX_RESULTS.md)
supersedes the first blockers below: regex/gettext `plural.c` now reach
`<limits.h>` and nano reaches `<signal.h>`. Header, line-control and partial fact
generation code is implemented and passes native checks. Library configurations
and builds remain blocked; this historical dependency pin and laptop baseline
remain valid records of the earlier revision.

Recorded **2026-12-16**, after the developer confirmed producer reuse merged.
This checkpoint pins upstream sources and records their first failures through
the available native PP136/AnkaCC diagnostic path. It changes no compiler, ISA,
fabric or runtime implementation and claims no guest library acceptance.

## Laptop verification, 2026-12-16

The developer's `run-30kwlm08` reproduces this baseline: all 102 input hashes,
archive pins, policies and diagnostic outcomes match. The generated Markdown
is byte-for-byte identical. Twelve harness checks passed in 1.454 seconds;
there were no worker failures or resource refusals. [Retained laptop evidence
and exact comparison](REGEX_AUDIT_LAPTOP_ACCEPTANCE.md) remain distinct from
future guest library acceptance. No correction or rerun is required.

## Source decision

Use **GNU regex as bundled in nano 9.3**. Nano already contains this implementation
and its gnulib integration. Its `lib/Makefile.am:2233–2243` builds `lib/regex.c`,
which includes `regex_internal.c`, `regcomp.c` and `regexec.c`. Those three files
are included implementation pieces, not three additional link objects.
`m4/regex.m4` records the bundled selection and large-offset interface. Nano's
`configure.ac:524–529` uses `REG_EXTENDED` with this implementation; it does not
assume the unsupported `REG_ENHANCED` extension.

Keep the full UTF-8/NLS editor target. Pin external gettext's **libintl runtime**
and GNU libiconv as its encoding dependency. These are source selections for the
Anka port, not claims that they already compile together on Anka.

| Package | Exact upstream identity | Selected role |
|---|---|---|
| GNU regex / bundled gnulib | nano **9.3** archive snapshot | Regex, public header, allocation and Unicode/locale support |
| GNU gettext | **1.0** | libintl runtime and bundled portability candidates; host tools excluded |
| GNU libiconv | **1.19.1** | Encoding library and libcharset; command-line tool excluded |
| Anka runtime | Current source hashes in the report | Existing protected allocation, strings and adapters; remaining libc/locale services are gaps |

The [lockfile](../third_party/dependencies.lock.json) records origin URLs, archive
hashes, dependency edges and recipe hashes. Each package has a source recipe with
per-file hashes and independent **Anka port revision 0**, with no patches.
No separate gnulib release or commit was established: its containing archive
and file hashes identify each bundled snapshot. Preserve upstream versions,
licenses and notices when subsequent port patches are introduced.

| Archive | SHA-256 |
|---|---|
| `nano-9.3.tar.xz` | `a9affc52c9596ee0682bcdd4ceb3c0b235eb221d83d733dfd9b0dff45897cb0d` |
| `gettext-1.0.tar.xz` | `71132a3fb71e68245b8f2ac4e9e97137d3e5c02f415636eb508ae607bc01add7` |
| `libiconv-1.19.1.tar.gz` | `9a06844846d664d7122161700c10a64480d7c7bcead3091925a785b38c91edab` |

The archives were downloaded from their official HTTPS origins and matched to
these content hashes. Detached upstream signatures were not verified. The nano
hash also matches the existing baseline/target pin. Optional downloads are
hash-checked before cache publication and retained under ignored
`third_party/distfiles/`; the patch contains no pristine upstream archive.

## Dependency scope and unresolved configuration

The selected graph is regex → libintl → libiconv, with each layer also depending
on Anka's runtime and applicable bundled gnulib support. This does not select a
complete libc, curses implementation or all remaining nano dependencies.

| Inventory | Translation-unit candidates | Selection evidence |
|---|---:|---|
| Regex and nano-bundled support | 47 | One regex unit, five dynarray helpers, Unicode conversion/classification, conditional locale/locking helpers |
| gettext libintl and support | 125 | 25 runtime units from `LIBINTLSOURCES`, including distributed generated `plural.c`; 100 conservative portability candidates |
| libiconv/libcharset | 3 | `lib/iconv.c`, `libcharset/lib/localcharset.c`, `lib/compat.c` from `lib/Makefile.in` |
| Nano with the actual bundled regex header | 16 | Existing editor source manifest; diagnostic header binding only |

There are **175 library/support candidates and 16 editor units**. Recipe rows
distinguish runtime sources from conditional candidates. Bundled Windows support
is inventoried, but a missing `windows.h` is not an Anka runtime requirement.
The exact active portability closure depends on target configuration; do not
link all candidates indiscriminately.

Generated `config.h`, `iconv.h`, `localcharset.h`, `libgnuintl.h`, gnulib wrappers
and dynarray headers still require Anka target decisions and their real generation
rules. Uninstantiated `.in.h` templates do not count as headers. Wide-character
ABI, locale/codeset behavior and locking/threading policy remain unresolved.
No single-thread or ASCII-only exemption is selected. Nano and gettext bundle
different gnulib snapshots; the eventual link must select providers for overlapping
exports, including localcharset and Unicode helpers, without duplicate definitions.

## What actually ran

The audit executes the existing PP136 preprocessor and both actual AnkaCC C
implementations through native diagnostic adapters. The host C compiler builds
the adapters; it does not compile the imported library code. Each full unit goes
through PP136 first. A refusal stops that unit; partial preprocessing output is
never submitted as a successful compilation input.

The library diagnostic configuration states known selections only: NLS stays
enabled, bundled regex uses large offsets, and existing Anka headers can be
bound. No host `sizeof`, host configure cache, fabricated types or header stubs
are imported. Normal preprocessor handling of an undefined configuration macro
is not evidence that the corresponding target feature is absent. Empty or
platform-disabled output cannot establish a successful port.

The [JSON results](REGEX_AUDIT_RESULTS.json) retain source, recipe and adapter
hashes, effective policies, header member hashes, physical source locations,
compiler cursors, statuses and timings. Input hashes were stable across the run.
The [generated summary](REGEX_AUDIT_RESULTS.md) lists first preprocessing blockers
and all minimized probes.

| Group | PP136 refused | Nonempty units reaching both AnkaCC paths | Empty under partial configuration |
|---|---:|---:|---:|
| Regex/support, 47 | 47 | 0 | 0 |
| gettext/support, 125 | 114 | 8 | 3 |
| libiconv/libcharset, 3 | 3 | 0 | 0 |
| Nano header diagnostic, 16 | 16 | 0 | 0 |

Of gettext's eight compiled inputs, **`gettext-runtime/intl/hash-string.c`
passes both native parsers/emitters**. Seven receive diagnostics. Five report
status 15 at end of input after configuration-dependent bodies; these are not
seven newly established language gaps. The other two stop at unresolved
`_GL_ATTRIBUTE_CONST` and a `size_t` declaration. Actual cursors are preserved.

No Rust build, guest execution, library link, compiler fixed-point test or complete
nano build ran. No regex header was installed into `userspace/include`;
production `config/nano-target.json` is unchanged.

## Concrete first blockers

| Source/input | First observed blocker | Consequence |
|---|---|---|
| `lib/regex.c` and dynarray helpers | `lib/libc-config.h:42`, `<errno.h>`; PP136 status 2 | Supply the real target error interface |
| All 16 nano units with bundled `regex.h` authorized | `lib/regex.h:23`, `<sys/types.h>`; status 2 | Target offset/type definitions are next |
| gettext runtime | `stddef.h`, `stdio.h`, `assert.h`, `ctype.h`, `sys/types.h`, `locale.h`, generated `libgnuintl.h` | Actual target ABI and services are needed, beyond declarations |
| Distributed `plural.c:75` | `#line 1 "plural.y"`; status 6 | PP136 does not yet accept this source-location directive |
| Two gettext printf-support candidates | `vasnprintf.c:68`, `_GL_GNUC_PREREQ (10, 0)`; status 11 | Missing generated compiler-feature configuration, not evidence that ordinary macro expansion is broken |
| libiconv `lib/iconv.c:20`, `lib/compat.c:20` | Generated `<iconv.h>`; status 2 | Generate the header from explicit Anka target choices |
| libcharset `lib/localcharset.c:23` | Generated `localcharset.h`; status 2 | Complete target interface and provider selection |
| Unicode helpers | `uchar.h`, `wchar.h`, `wctype.h`, generated Unicode headers | Define wide-character/locale interfaces and compile selected implementations |

The original production-profile nano audit still reports missing `regex.h`.
The new diagnostic authorizes the actual pinned header only for this experiment
and reaches `sys/types.h`. Neither result means regex is available at runtime.

## C and protected-runtime gaps exposed by the source

Twenty small probes isolate source forms and controls: six pass and fourteen
are rejected, with matching Stage-3/ABI-2 statuses. They supplement full-source
failures; they do not replace them.

| Construct | Stage-3 / ABI-2 status | Source relevance / required behavior |
|---|---|---|
| Scalar bitfields | 10 / 10 | `regex.h` pattern-buffer flags; layout, access and public compatibility |
| Scalar and pointer-bearing unions | 10 / 10 | `regex_internal.h:354` token union; preserve pointer kinds and lifetime |
| Cleanup `goto` | 9 / 9 | `regcomp.c:785` and other cleanup paths; preserve lexical lifetime on transfer |
| `static inline` | 10 / 10 | Regex helpers; retain linkage rather than blindly removing the keyword |
| `restrict` parameter spelling | 12 / 12 | `_Restrict_` configuration; deliberate macro and qualifier treatment |
| Five fixed parameters | 12 / 12; four pass | Public `regexec` has five arguments; extend both compiler paths and ABI validation |
| Function pointers | 10 / 10 | Classification callback route in `c32_apply_type_test.c`; protected execution authority |
| Pointer difference/ordering | 9 / 9 | String cursors; same-live-object semantics and rejection cases |
| Compound literals | 9 / 9 | `malloc/dynarray-skeleton.c:469`; typed aggregate initialization/copy |
| Wide-character literals | 9 / 9 | `WIDE_NEWLINE_CHAR` in `regex_internal.h:120`; selected wide-character ABI |
| Static assertions | 10 / 10 | Conditional gnulib route; fallback configuration remains unresolved |
| Variadic declarations | 10 / 10 | libintl formatting/diagnostics; typed argument transport |

Scalar code, four-argument calls, `void` results, a `void *` realloc declaration/call
and comma expressions pass the controls. A deliberately invalid pointer-to-integer
probe is rejected; it is a protection control, not an allegation of an upstream cast.

`realloc` declaration syntax passing does **not** provide a realloc runtime.
Regex reallocates pointer-bearing token/state collections (for example
`regex_internal.c:1402,1413,1416,1567`) as well as scalar/byte storage. Preserve
typed references, aliases, lifetime and the original allocation on failure.
Byte `memmove` remains appropriate for character buffers; its mere presence is
not a capability violation. Pointer-bearing aggregates need existing typed-copy
machinery and an explicitly specified relocation path.

Five arguments is an ABI/parser boundary, not a resource quota to raise in
isolation. Unsupported C does not by itself establish a security conflict.

## Resource preflight and reproducible command

[regex-audit.json](../config/regex-audit.json) independently configures archive
bytes, expanded bytes, member count, download/worker deadlines, compiler source
and output, native memory, ABI workspace and table reservations. Select a file
with `--config` or `ANKA_REGEX_AUDIT_CONFIG`; override a numeric field with
`ANKA_REGEX_AUDIT_<UPPERCASE_FIELD>`. Output/memory/workspace reservations must
be page aligned. Existing preprocessing, compiler-run and structures policies
are also validated and recorded; a source override does not silently raise
output, scratch, table or work budgets.

Defaults are 1 MiB compiler source, 1 MiB output, 16 MiB native memory,
2 MiB ABI workspace and 2,048 ABI table entries. Each package/probe worker has
a configurable 180-second deadline and per-unit progress. The largest observed
conservative source bundle was **5,654,506 bytes**, within the selected 8 MiB
PP136 source policy. The observed first blockers are not resource refusals.
The native transport test accepts 70,000 bytes and separately refuses that source
under a selected 65,536-byte ceiling before writing outside the reservation.

Run with Python 3 and a host C compiler for the native adapters:

```sh
python3 scripts/test_anka110_regex_audit.py &&
python3 scripts/audit-anka110-regex.py \
  --nano-archive "$HOME/Downloads/nano-9.3.tar.xz" --fetch
```

`--fetch` obtains only missing pinned archives. Offline, put all three under
`third_party/distfiles/` or select `--archives-dir` and omit `--fetch`. A bad hash
is an error, not permission to substitute another release. Each run uses a fresh
directory under `target/regex-audit/`; `--output` must name a new directory.
**Exit zero means the diagnostic record completed, including known blockers;
it does not mean the libraries build.**

The [harness log](REGEX_AUDIT_CHECKS.log) records **12 passing checks** in 3.520
seconds here, including real native adapters, header authorization, corruption
and selected-limit refusals. Durations on another host are not promised.
No long Rust test run is required to reproduce this audit.

## Next implementation decisions

1. Complete real target scalar/offset/error definitions, generated header rules
   and PP136 `#line` behavior. Rerun full sources to advance their first blockers.
2. Scope the next C contracts around confirmed regex forms: bitfields/unions,
   cleanup jumps, five-argument calls and protected callbacks. Include both
   compiler paths, public metadata and guest transport from the outset.
3. Supply protected realloc and selected Unicode/locale/libintl services;
   resolve duplicate gnulib providers without discarding encoding or NLS behavior.
4. Compile/link selected actual sources with AnkaCC and run regex, encoding and
   catalog tests in fresh guest instances before claiming availability.

This inventory adds no Kleis theory: it measures existing behavior. New language,
call, relocation and service semantics need contracts before implementation.
Catalog file access must reuse DR132/GF130/FS129 authority. Truncation, atomic
append and replacement rename remain separate backend gaps.
