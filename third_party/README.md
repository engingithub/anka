# Pinned external dependencies

AnkaCC's C23 development milestone is GNU nano 9.3 built with real protected
guest execution. The versions, archive identities, source hashes, recipes
and reviewed generation inputs are selected by
[dependencies.lock.json](dependencies.lock.json). Preserve upstream notices
and distinguish upstream releases from Anka port revisions.

| Dependency | Selection and current scope |
| --- | --- |
| [GNU regex](gnu-regex/README.md) | Nano 9.3 bundled snapshot; first audited TC146 blocker is `stdcountof.h` |
| [GNU gettext](gnu-gettext/README.md) | 1.0, selected libintl runtime plus conditional portability candidates |
| [GNU libiconv](gnu-libiconv/README.md) | 1.19.1, selected library sources; `iconv.h` generation pending |
| [GNU Unicode](gnu-unicode/README.md) | Unicode 17.0.0 generated tables and selected routines; 16 source units accepted |

Keep verified upstream archives in the ignored `distfiles/` cache, with an offline backup. The pinned audit may fetch only selected, checksum-verified archives; see [dependency plan](../docs/THIRD_PARTY_LIBRARIES.md) and [regex audit](../docs/REGEX_DEPENDENCIES.md).

Do not substitute host libraries, fabricate `HAVE_*` facts, broaden include
search implicitly, or silently change archive or file identities. Generated
configuration must follow reviewed target facts and bounded source
authorization. See [dependency-header generation](../docs/DEPENDENCY_HEADERS.md).

The [TC146 pinned dependency audit](../docs/CHECKED_INTEGER_DEPENDENCY_AUDIT.md)
is a source-unit diagnostic, not a complete dependency build. Its nano
results predate the SA148 local signal adapter; trusted terminal integration
and a fresh audit are needed before selecting the next actual gap.
Full regex, gettext/libiconv and curses builds and interactive nano acceptance
remain open. See the [nano roadmap](../docs/NANO_MILESTONE_ROADMAP.md).

Historical details: [previous README](../docs/history/readme-2026-12-22/third_party.md).
