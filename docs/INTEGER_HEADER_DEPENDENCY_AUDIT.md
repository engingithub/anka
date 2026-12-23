# TC152 pinned GNU dependency audit

2026-12-23. Repeated after the TC152 target header and shared PP136
implementation against the same hash-pinned nano 9.3, gettext 1.0 and
libiconv 1.19.1 archives as the
[post-TC151 audit](POST_TC151_DEPENDENCY_AUDIT.md). All audited source
input identities match the delivered implementation. See the
[JSON record](INTEGER_HEADER_DEPENDENCY_AUDIT.json),
[per-unit details](INTEGER_HEADER_DEPENDENCY_AUDIT_DETAILS.md) and
[runtime provenance](INTEGER_HEADER_RUNTIME_PROVENANCE.json).
The snapshot has no Git metadata; its base is merged TC151
`10fc2d49808b5d142134bf22d43bb9dcfabef5ef` plus the supplied TC152
formal packet and this implementation, not a claim of a merged TC152 commit.

| Package | Units | PP136 blocked | Compiler reached | Stage-3 / ABI-2 accepted | Empty under partial configuration |
|---|---:|---:|---:|---:|---:|
| GNU gettext | 125 | 78 | 44 | 9 / 9 | 3 |
| GNU libiconv | 3 | 2 | 1 | 0 / 0 | 0 |
| GNU regex | 47 | 34 | 13 | 0 / 0 | 0 |
| Unicode port | 16 | 0 | 16 | 16 / 16 | 0 |
| Nano with regex header | 16 | 16 | 0 | 0 / 0 | 0 |
| Total | 207 | 130 | 74 | 25 / 25 | 3 |

Each jointly accepted dependency unit retains its previous exact artifact
hash in both compiler paths. Including twenty additional minimized probes,
35/94 native compiler attempts per path accepted. Zero resource refusals
in either preprocessing or compiler diagnostics; no limits were increased.

## First actual next regex blocker

The selected `lib/regex.c` now preprocesses past the target
`stdint.h` and stops at **`lib/gettext.h:26` `# include <libintl.h>`**
(status 2, offset 1075, 80,693 partial bytes). Neither compiler reached
this full unit. The full-editor configuration requests NLS. The next
dependency-configuration task should inspect the pinned gettext-generated
public interface and the target runtime providers it needs, preserving that
selection rather than disabling NLS just to unblock a header scan.
The existing partial `libgnuintl.h` generation is not a complete target
`libintl.h` or an accepted gettext implementation.

## Newly observable gettext compiler blocker

Three selected conditional printf-support units
(`printf-args.c`, `printf-parse.c`, `wprintf-parse.c`) now complete
preprocessing. Both compiler paths refuse the identical physical source
site `gettext-runtime/intl/gnulib-lib/printf-args.h:130`:
`int32_t a_int32_t;` (compiler status 10). This correctly exposes a
portability assumption rather than admitting a false exact-width typedef.
Review active configuration and actual selected formatter requirements.
Where exact widths matter, explicitly represent and validate them at the
consumer boundary. TC152's four-octet catalog model and callback context
port remain future source adaptations; no upstream files were changed.

## Other blockers

All 16 nano units still stop at `curses.h`. The gettext portability
selection reaches `varargs.h`, other C headers and generated decisions;
libiconv still requires generated `iconv.h`. Generated dependency
configuration, actual library builds and interactive nano acceptance remain
open. This native audit is not guest execution, library linking,
or full nano acceptance.

Repeat using the pinned archives from the repository root:

```bash
python3 scripts/audit-anka110-regex.py \
  --archives-dir "$ARCHIVES" \
  --nano-archive "$ARCHIVES/nano-9.3.tar.xz" \
  --output target/tc152-dependency-audit
```
