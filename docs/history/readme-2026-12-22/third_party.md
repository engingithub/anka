> **Historical snapshot (2026-12-22).** Former `third_party/README.md`. This preserves the pre-refresh explanation and checkpoint history; status claims and commands may be superseded. Relative Markdown links have been rebased. See the [live README](../../../third_party/README.md) and [acceptance records](../../ACCEPTANCE.md) for current guidance.

# Third-party source and Anka ports

The adopted [library/dependency plan](../../THIRD_PARTY_LIBRARIES.md) keeps exact
upstream versions and Anka adaptation revisions separate. All selected target
libraries and generated C must compile through AnkaCC.

The [lockfile](../../../third_party/dependencies.lock.json) now pins nano 9.3's bundled GNU regex,
GNU gettext 1.0's libintl runtime and GNU libiconv 1.19.1. Package directories
contain per-file source recipes and provenance/status notes. Gettext/libiconv
now have Anka port revision 1 for reviewed header-generation recipes; bundled
regex remains at revision 0. Upstream source bytes and versions are unchanged,
with no patches. A standalone gnulib version is not invented.

Verified original archives belong in the ignored `distfiles/` cache with an
offline backup. The audit can fetch only pinned official archives with `--fetch`,
checking SHA-256 before cache publication. Outputs go to fresh
`target/regex-audit/` directories; future full build trees use `target/deps/<name>/`.

The [regex audit](../../REGEX_DEPENDENCIES.md) ran 175 library/support candidates
and all 16 nano units through the available native preprocessing/compiler path.
The [header continuation](../../DEPENDENCY_HEADERS.md) generates the reviewed
gettext/libcharset headers and explicitly blocks `iconv.h` on its multibyte ABI.
Full target configuration, remaining headers, compiler/runtime gaps and exact
conditional object selection remain open. Source pins are not build acceptance.

Anka-owned adapters remain in `userspace/include/` and `userspace/lib/`.
Upstream capability-related changes are reviewed patches with exact invariants
and retained behavior, and substantial derivatives keep their fork provenance.
