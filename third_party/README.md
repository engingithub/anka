# Third-party source and Anka ports

The adopted [library/dependency plan](../docs/THIRD_PARTY_LIBRARIES.md) keeps exact
upstream versions and Anka adaptation revisions separate. All selected target
libraries and generated C must compile through AnkaCC.

Planned checked-in contents are `dependencies.lock.json` and one package
directory containing `build.json`, `patches/` and a provenance/port README.
Recipes reference the existing target feature and resource configurations.

Verified original archives belong in an ignored `distfiles/` cache with a
separate offline backup. Working source and build outputs belong under
`target/deps/<name>/`. Add the cache ignore rule when the cache is introduced.

This documentation packet does not fetch or vendor any new library, choose
unresolved versions, or implement the build helper. Nano 9.3 is already pinned
in the existing baseline/target configurations; its bundled gnulib source stays
identified by that archive until a separately justified source selection changes it.

Anka-owned adapters remain in `userspace/include/` and `userspace/lib/`.
Upstream capability-related changes are reviewed patches with exact invariants
and retained behavior, and substantial derivatives keep their fork provenance.
