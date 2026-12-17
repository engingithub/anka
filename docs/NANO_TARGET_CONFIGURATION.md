# Anka target configuration for nano 9.3

**TH141 update, 2026-12-16:** [implemented partial target headers and generation](TARGET_HEADERS_RUNTIME.md)
add `errno.h`, `stddef.h`, `sys/types.h` and reviewed 8/8/16 size facts without
claiming full POSIX/NLS support. Both native compiler profiles pass the header
checks. With bundled regex authorized, all sixteen nano units now reach
`definitions.h:64`, `<signal.h>`. Rust/guest acceptance remains pending; the
historical audits below retain their original source selections.

**TC139 update, 2026-12-15:** `HAVE_DIRENT_H` now means the real partial target
header exists. It does not assert POSIX completeness, global errno support or
accepted guest execution. Full editor/UTF-8/NLS feature intent is unchanged.
[Implementation and remaining adapter work](NANO_ADAPTERS_RUNTIME.md).

Audited 2026-12-13 against Anka main
`8e6fc92ab93bad5f7e475e3d458678ecd67410fa` (merged PP136), and the unchanged
developer-supplied nano archive, SHA-256
`a9affc52c9596ee0682bcdd4ceb3c0b235eb221d83d733dfd9b0dff45897cb0d`.
The local source files used for that initial audit were checked against GitHub
blob hashes. TC137 has since merged; the refreshed paired probe results and
[current source audit](STATUS_AUDIT_2026-12-13.md) supersede its compiler capability
baseline. The pinned nano archive and target feature intent are unchanged.

**The target selection is now explicit and reproducible. A complete production
configuration remains blocked by missing target types, headers and runtime APIs.**
The TC139 [native rerun](NANO_ADAPTER_TARGET_AUDIT.md) supplies the reviewed
partial `config.h` and real partial `dirent.h`; all 16 unchanged editor units now
stop at **`src/definitions.h:63`, `#include <regex.h>`, status 2**.
The former missing-config result remains a historical baseline, not the current
result for this new profile. Neither compiler is reached by a full nano unit yet.

## Configuration decisions

The machine-readable selection is [nano-target.json](../config/nano-target.json).
It preserves the earlier `nano-baseline.json` intent, rather than running host
Autoconf probes and importing macOS/Linux answers into Anka.

| Decision | Selected value | Implementation status |
|---|---|---|
| Source/build | Release tarball; all 16 `nano_SOURCES` C units, unchanged | Archive and input hashes verified |
| Character mode | UTF-8 | Required; wide-character libc and curses remain missing |
| Editor scope | Full editor; tiny mode off | All 20 `ENABLE_*` selections explicit in the profile |
| Features | Browser, color, comment, extra, formatter, help, histories, justify, line numbers, linter, mouse, multibuffer, nanorc, NLS, operating directory, speller, tab completion, UTF-8, word completion, wrapping | Requests, not claims that each runtime dependency exists |
| Debug | Off; `NDEBUG=1`, `DEBUG` undefined | Agreed baseline |
| libmagic | Off | Agreed optional exclusion; no additional feature silently dropped |
| NLS | On | gettext/ngettext and catalogs unresolved; not replaced by identity stubs |
| Curses | Required wide-character and mouse-capable API; browser/HTTP terminal direction | Library implementation/version and terminal transport not selected |
| External tools | Formatter/linter/speller retained | Executables, launch authority, pipes and completion handling unresolved |
| Revision header | Empty release-tarball `revision.h` | Matches `src/Makefile.am` outside a git checkout; not yet reached in the include traversal |
| Resource/data paths | `SYSCONFDIR`, `LOCALEDIR`, `PKGDATADIR` unresolved | Later logical guest paths must be backed by delegated authority |
| Toolchain identity | Anka Stage-3 protected and TC137 ABI-2 request profile 3 | No GNU/Clang impersonation, Linux/Apple predefines, or new target triple claimed |

`configure.ac:503` onward only enables UTF-8 after wide curses and `iswalpha`,
`iswalnum`, `iswpunct`, `mbstowcs`, `wctomb` checks succeed. They have not succeeded
on Anka. Consequently, `ENABLE_UTF8=1` in the generated **diagnostic** header means
"keep the requested source branches visible", not "configure succeeded".
`src/definitions.h` can also undefine mouse support when the curses header lacks
`NCURSES_MOUSE_VERSION`; future acceptance must check the effective feature set,
not only the requested defines. Disabling these features to pass configure would
change the agreed target.

## Data model and header evidence

The existing Anka profile has an unsigned one-byte `char`, signed eight-byte
`int`, and sixteen-byte protected data pointers. TC134 and TC135 already enforce
the pointer representation, layouts, metadata and lifetimes. This is **not LP64**;
do not copy host `long`, `size_t`, `ptrdiff_t`, `wchar_t`, `off_t` or function-pointer
definitions into a target header. TC137 now implements integer ranks/conversions,
qualifiers and the accepted declaration forms, with Kleis and dedicated guest
evidence. Target library typedef choices, wide-character/file-offset interfaces
and function-pointer transport still need their own decisions and implementation.
A parser accepting `typedef int size_t` would not establish the required unsigned
size type. [Current type model](TYPES_INTEGERS.md).

The current userspace tree provides `stdlib.h`, `string.h` and `strings.h`.
`stdlib.h` exposes only `malloc(int)` and `free(void *)`; byte-library counts use
signed Anka `int` and the current signatures omit `const`/`size_t`. Header existence
is recorded separately from nano-compatible declarations and behavior.
`anka/file.h` and `anka/directory.h` are implemented protected interfaces, not
drop-in `stdio.h`, `unistd.h`, `dirent.h` or `sys/stat.h` replacements.

The audit inventories **594 distinct `#undef` slots** in the pinned `config.h.in`:
21 requested feature/debug decisions, 8 package identity values, 3 existing-header
facts, 12 absent-header facts, 5 explicit disabled-feature decisions, and **545
unresolved target/gnulib decisions**. The last group is deliberately not converted
to false or populated from host configure. It includes decisions which may later
prove irrelevant; 545 is not a count of 545 missing features.

The source inventory contains **95 literal include sites and 37 distinct header
spellings**, counting inactive and foreign-platform branches. It is not an active
dependency graph. Bundled gnulib headers/templates and 25 explicit gnulib imports
are recorded. Generating wrappers and selecting replacement objects still needs
a truthful target configuration; compiling every C file in `lib/` is not that
selection. `src/Makefile.am` also requires `libgnu.a`, `LIBINTL`, `GETRANDOM_LIB`,
`CLOCK_TIME_LIB`, `LIBTHREAD`, plus the configured curses linkage. These configure
variables may eventually be empty or select target libraries; they are not
automatically new external packages.

## Authorized diagnostic bundle

`scripts/anka_nano_target.py` generates the partial header from the reviewed
profile. It includes an error unless the explicit
`ANKA_NANO_CONFIGURATION_AUDIT=1` predefine is supplied, so it cannot silently
serve as a finished production configuration.

The bundle contains the unchanged nano source headers, generated config/revision
headers and the three real Anka headers above. Only matching literal include
edges are authorized, with requester, delimiter and spelling preserved. For
example, `definitions.h` receives the angle-bracket `config.h` binding. Missing
`dirent.h` is left missing, not fabricated. There is no host filesystem search.
PP136 already governs this mechanism; this task introduces no new authority ABI.

The output records exact member hashes and granted edges, policy, source and
profile hashes, work and peak workspace, and the actual nested diagnostic.
Invalid partial preprocessor output is discarded. The archive and source files
are unchanged. No upstream adaptation is introduced by this audit.

## Reproduction and evidence

Python 3.9+ and a native C compiler suffice; this command does not run Cargo:

```bash
python3 scripts/test_anka110_nano_target.py &&
python3 scripts/test_anka110_nano_baseline.py &&
python3 scripts/audit-anka110-nano-target.py \
  --archive "$HOME/Downloads/nano-9.3.tar.xz"
```

It writes `target/nano-target/config.h`, `audit.json`, `audit.md` and separate
per-unit preprocessing reports. `--output`, `--target-config`, `--timeout`,
`--probe-timeout` and `--output-capacity` select the diagnostic inputs/budgets.
The target JSON supplies the defaults: 60 seconds per preprocessing unit,
60 seconds for the small compiler-probe batch, and 1 MiB output reservation.
`ANKA_PREPROCESSING_CONFIG` / `ANKA_PP_*` still select actual PP136 policy.

Exit zero means the **recorded outcomes were reproduced**, including expected
rejections and checked literal values. TC137 corrected the earlier octal defect;
the current controls require `0644` = 420 and rejection of invalid `09`. A changed diagnostic is reviewable progress
or a regression, not an automatic success. The 45 paired C probes use the existing
adapters for the actual Stage-3/ABI-2 sources. They isolate syntax from missing
headers; they do not mean a full nano unit compiled. Three literal controls also
use the existing raw scalar diagnostic interpreter, not the protected guest VM.

Recorded native evidence: 6 new profile/authority checks and the 7 existing
baseline checks passed; 16 full source preprocessing attempts reached the exact
expected header blocker; 45 paired compiler probes reproduced their recorded
statuses. No Rust or guest test was run for this audit. The reported preprocessing
peak is 3,887,120 bytes and maximum work is 318,163 steps **to that early blocker**,
not an estimate of complete nano compilation cost.

[Results](NANO_TARGET_AUDIT_RESULTS.md), [machine-readable evidence](NANO_TARGET_AUDIT_RESULTS.json),
and the [concrete remaining gap list](NANO_GAPS.md) record the current compiler checkpoint.
