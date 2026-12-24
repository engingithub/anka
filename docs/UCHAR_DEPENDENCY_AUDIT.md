# TC154 pinned GNU dependency audit

2026-12-24. Same pinned nano 9.3, GNU gettext 1.0 and GNU libiconv 1.19.1
archives and unit recipes as [TC153](NLS_DEPENDENCY_AUDIT.md). Target
header receipt now includes the selected TC154 declarations. UTF-8/NLS
remain enabled. Actual PP136 and both native AnkaCC diagnostic adapters
were used. No Rust build/test, guest execution, full library link or nano
build was run. Source snapshot is the prior selected merged baseline plus
TC154 formal and runtime files (no new merged commit claimed).
[JSON](UCHAR_DEPENDENCY_AUDIT.json) pins 293 effective source files and
configured policies; [details](UCHAR_DEPENDENCY_AUDIT_DETAILS.md) retain
per-unit results and physical diagnostic sites.

| Package | Units | PP136 blocked | Compiler reached | Both accepted | Empty |
| --- | ---: | ---: | ---: | ---: | ---: |
| GNU gettext | 125 | 76 | 46 | 9 | 3 |
| GNU libiconv | 3 | 2 | 1 | 0 | 0 |
| GNU regex | 47 | 29 | 18 | 1 | 0 |
| Unicode port | 16 | 0 | 16 | 16 | 0 |
| Nano with regex header | 16 | 16 | 0 | 0 | 0 |
| **Total** | **207** | **123** | **81** | **26** | **3** |

20 minimized probes are separate. All 25 previously accepted units
retain the same complete AOM SHA-256 in both compiler paths. The newly
accepted unit is lib/c32rtomb.c (11,160-byte AOM), under the incomplete
GNU configuration; this does not prove replacement selection or
runtime byte-token behavior.

## Actual next blocker

lib/regex.c passes the former lib/regex_internal.h:127 missing uchar.h
failure. PP136 now stops at lib/regcomp.c:1112:

    for (i = ASCII_CHARS / BITSET_WORD_BITS; i < BITSET_WORDS; ++i)

Status **14** is a workspace allocation refusal (not a C division or
compiler language diagnostic). It produced 512,749 partial output bytes,
12,420,385 preprocessing work steps and 33,554,376 workspace peak bytes
against the selected 33,554,432-byte workspace (32 MiB). No effective
translation unit reached either compiler. This is the new resource
refusal compared with TC153; the limit has not been changed. Review PP136
workspace use and select a separately recorded operator-configured
diagnostic profile, if desired, to reach the subsequent language or
configuration blocker. Do not infer compiler acceptance from refusal.

Other visible source-derived work remains:

- GNU regex lib/mbrtoc32.c:135 reached both compilers, both refuse
  status 9 at if (s == NULL) with the current partial header selection.
  lib/btoc32.c:83 reaches status 7 at the btowc call.
- GNU regex and gettext C32 classification/mapping units need generated
  unictype.h, unicase.h, and related portability selections. TC142
  native Unicode tables already exist; do not invent a competing ABI.
- GNU gettext still has 18 varargs.h selections, float/math/other
  helpers, and generated configuration work. GNU libiconv still lacks
  its generated iconv.h. All 16 nano units reach curses.h.

Repeat with the same pinned archives and current settings:

    python3 scripts/audit-anka110-regex.py --archives-dir "$HOME/git/cee/anka/third_party/distfiles"

ANKA_PP_WORKSPACE_BYTES is an explicit existing diagnostic override;
resource selection is not automatic. No release or guest runtime
capability facts have been inferred from this audit.
