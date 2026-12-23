# Pinned GNU dependency audit after TC146 / NE147 / SA148 / SM149

**2026-12-22 — diagnostics complete; library builds remain blocked.**
The accepted main commit is 3aebc72e9a5003da0626dcbf43fe14af2d939141.
The run used the accepted archive/overlay and verified nine selected
merged Git blobs, including the two compilers, audit harness, dependency
lock, target-header policy, signal.h and stdckdint.h. All original archive
and recipe pins verified, and source/policy hashes remained stable
throughout. See [provenance](POST_SESSION_DEPENDENCY_AUDIT_PROVENANCE.json)
and the unmodified [raw diagnostic JSON](POST_SESSION_DEPENDENCY_AUDIT.json).
The harness's repository base is null because execution used an archive,
not a Git checkout. No archive was downloaded or substituted.

The actual PP136 preprocessor and both actual AnkaCC C compiler sources
ran through the native diagnostics harness against the pinned nano 9.3
(including its bundled gnulib/regex), gettext 1.0 and libiconv 1.19.1.
No Rust compile, tests, library link, guest execution or actual nano
build. No fake headers, host libc headers, new feature selections, source
patches or limit increases.

| Package | Units | PP136 blockers | Compiler reached | Stage-3 accepted | ABI-2 accepted | Empty partial configuration |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| GNU gettext | 125 | 81 | 41 | 9 | 9 | 3 |
| GNU libiconv | 3 | 2 | 1 | 0 | 0 | 0 |
| GNU regex | 47 | 34 | 13 | 0 | 0 | 0 |
| GNU Unicode | 16 | 0 | 16 | 16 | 16 | 0 |
| Nano | 16 | 16 | 0 | 0 | 0 | 0 |

207 translation-unit diagnostics plus 20 minimized probes. No reported
preprocessing, compiler or configuration/transport **resource** refusals
at the measured first barriers. In comparisons below, unchanged counts
do not imply unchanged first diagnostics.

## Actual next blocker: file metadata

All 16 nano translation units previously stopped at signal.h. All 16
now consume the actual SA148 header and stop at src/definitions.h:66,
the unconditional inclusion of sys/stat.h. No source unit reaches
AnkaCC proper in this audit. The next textual include is the selected
curses header; that is not yet an observed first refusal.

The [conservative source inventory](POST_SESSION_STAT_INVENTORY.json)
identifies physical lines across all conditional branches of the pinned
nano src tree. It does not select which branches belong in the Anka port.

| Requirement | Source-derived evidence |
| --- | --- |
| Path metadata | 31 stat call references; one lstat in the browser |
| File and directory classification | st_mode; S_ISDIR, S_ISLNK, S_ISFIFO, S_ISCHR and S_ISBLK |
| Size | st_size; browser display and temporary file inspection |
| Stable identity and change detection | st_dev, st_ino, st_mtime, st_mtim.tv_sec/nsec; files.c save conflict check around lines 2227–2229 |
| Metadata preservation and directory creation | chmod, fchmod, mkdir; fchown, futimens and st_uid/st_gid/st_atim in backup paths |

Recommendation: formalize a native protected file-metadata contract
first, then implement the selected user-space sys/stat.h adapter and
measure again. The existing DR132 directory record authenticates
identity, generation, parent and kind; GF130 IO 22 authenticates
pinned-handle rights, position, length, revision and transfer window.
TC139 scoped path resolution provides a foundation for lookup. Preserve
these capabilities, nonambient namespace and stale-generation rules.
Specify authorized path versus pinned-handle observations, exact file
incarnation, committed size and revision, metadata observation atomicity,
explicit failure, and a truthful coherent timestamp source before
exposing time fields. Do not pretend a revision is Unix wall-clock time
or mode bits grant authority. Review unsupported symlink, special file,
owner/group and permission mutation semantics explicitly; do not make
POSIX concepts kernel policy. Directory creation must use existing
authority and mutation revision checks.

## Independent dependency blockers

- GNU regex: lib/regex_internal.h:31 requires stdcountof.h (one core
  regex translation unit); other sources require uchar.h, portability
  headers and further compiler work. The pinned gnulib stdcountof.in.h
  contract requires countof to return size_t for arrays and to reject
  pointer operands, including adjusted array parameters. Implement the
  supported array-count semantics in both AnkaCC paths, not an unchecked
  sizeof quotient or host-generated header. lib/regcomp.c:521 and
  lib/localeinfo.c:129,164 make actual use of countof.
- GNU gettext: 18 units still select varargs.h in generated
  libgnuintl.h:481. The template selects stdarg.h when the C language
  predefine is established; review the actual target C23 predefine and
  portability configuration rather than creating a legacy varargs.h
  shim. Other missing headers and compiler diagnostics remain.
- GNU libiconv: generated include/iconv.h remains blocked on the
  unresolved USE_MBSTATE_T selection. The generation receipt correctly
  leaves it unknown rather than substituting a host decision.
- GNU Unicode: all 16 pinned port units continue to emit through both
  compiler paths. That does not imply complete gettext/regex linkage.

## Docket

1. File metadata authority and selected sys/stat.h contract (the new
   all-16 nano preprocessing barrier); use Kleis first.
2. In the independent regex branch, checked array length/stdcountof.h
   and re-audit.
3. Resolve target-generated configuration and further source-derived
   C/pointer/library gaps. No unsupported feature branch is declared
   present merely because a header exists.
4. Build complete regex, gettext/libiconv and curses with AnkaCC;
   connect the accepted trusted terminal reference to a real frontend.
5. Guest-built interactive nano open/edit/save/close/reopen acceptance.

Full [generated diagnostic report](POST_SESSION_DEPENDENCY_AUDIT_DETAILS.md)
includes per-package refusal sites, minimized probes and observed resource
maxima. The previous [TC146 audit](CHECKED_INTEGER_DEPENDENCY_AUDIT.md)
remains a historical baseline.
