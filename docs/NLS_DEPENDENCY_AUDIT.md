# TC153 pinned GNU dependency audit

2026-12-23. Same pinned nano 9.3, gettext 1.0 and libiconv 1.19.1 archive
bytes and unchanged recipes as the [TC152 checkpoint](INTEGER_HEADER_DEPENDENCY_AUDIT.md).
Target header facts now include the selected TC153 `libintl.h` interface;
NLS and UTF-8 remain enabled. This uses actual PP136, Stage-3 and ABI-2
native diagnostic adapters, not host target libraries. No Rust compile,
guest execution, complete link or nano acceptance. Source snapshot is
the developer's TC152 archive plus accepted documentation, TC153 formal
packet and interface implementation; no new merged commit is claimed.
The [JSON](NLS_DEPENDENCY_AUDIT.json) pins 276 effective input files,
selected policies and source/archive identity; [details](NLS_DEPENDENCY_AUDIT_DETAILS.md)
retain source locations and per-unit results.

| Package | Units | PP136 blocked | Compiler reached | Both accepted | Empty |
| --- | ---: | ---: | ---: | ---: | ---: |
| GNU gettext | 125 | 78 | 44 | 9 | 3 |
| GNU libiconv | 3 | 2 | 1 | 0 | 0 |
| GNU regex | 47 | 34 | 13 | 0 | 0 |
| Unicode port | 16 | 0 | 16 | 16 | 0 |
| Nano with regex header | 16 | 16 | 0 | 0 | 0 |
| Total | 207 | 130 | 74 | 25 | 3 |

The 20 minimized probes are reported separately. All 25 previously
jointly accepted units retain the **same complete artifact SHA-256**
in both compiler paths, compared with TC152. No new PP resource or
configuration/transport refusal was observed. The largest observed
PP workspace was 10,206,880 bytes (lib/regex.c); this is diagnostic
usage, not a new configured limit or a final dependency peak forecast.

## Next actual blocker

GNU regex `lib/regex.c` now preprocesses through the former
`libintl.h` blocker at `lib/regex_internal.h:101`. It stops instead at
**`lib/regex_internal.h:127`, `# include <uchar.h>`**, status 2
(missing authorized header). Partial output carries 87,723 bytes,
but no effective source is emitted for compiler admission. The selected
next work is the truthful C23 Unicode character header and source-derived
conversion compatibility, reusing TC142's existing locale/multibyte
contracts (and TC137/TC152 canonical integer types) instead of introducing
an invented 32-bit representation. Determine the actual selected
`char16_t`, `char32_t`, `mbstate_t`, conversion contracts and
protected bounds before implementation; the remaining port must not
disable Unicode or NLS.

Other previously visible blockers remain:

- Generated gettext `libgnuintl.h:481` selects `varargs.h` for 18
  translation units under the incomplete portability configuration.
  Resolve the actual target stdarg/format selection rather than supplying
  a false host header. Exact-32 assumptions in three printf-support
  units also remain a source port issue.
- Both libiconv source units needing generated `iconv.h` still refuse
  preprocessing.
- All 16 nano translation units still stop at `src/definitions.h:71`,
  `curses.h`. Actual library builds and interactive terminal acceptance
  are separate milestones.

The presence of `libintl.h` proves no runtime translations. Keep
`HAVE_LIBINTL_H` a declaration fact and the translation provider
unresolved until actual protected catalog/locale execution.

Repeat with the existing archive pins and selected policies:

```sh
python3 scripts/audit-anka110-regex.py --archives-dir "$HOME/git/cee/anka/third_party/distfiles"
```

An alternate explicit directory holding the three original pinned
archives is acceptable. The tool never auto-increases resource limits.
