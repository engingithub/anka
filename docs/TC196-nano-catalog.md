# TC196 — protected nano gettext catalogs

Base revision `6d1797b`. Both MCPUR2 and standalone QEMU use the same
guest code and pinned source selection. Interactive execution remains open.

## Source inventory

[Exact inventory](../scripts/fixtures/nano-catalog/nano.json) covers the
16 selected nano 9.3 units and two shared headers. PP136 feature markers
distinguish active source sites from inactive branches, including units
that cannot yet preprocess in full. Each use counts separately. Macro
definitions and translation markers are separate from runtime calls.

| Active use | Count | Location or route |
|---|---:|---|
| setlocale(LC_ALL, "") | 1 | nano.c 1863 |
| nl_langinfo(CODESET) | 1 | nano.c 1863 |
| bindtextdomain(PACKAGE, LOCALEDIR) | 1 | nano.c 1870 |
| textdomain(PACKAGE) | 1 | nano.c 1871 |
| _ | 312 | gettext via definitions.h 79 |
| P_ | 11 | ngettext via definitions.h 80 |
| N_ | 402 | deferred markers via definitions.h 86–87 |

The active profile includes libintl.h at definitions.h 77. The inactive
branches contain 51 more underscore calls, seven N_ markers and the second
setlocale spelling. Counts are source occurrences, including nonliteral
arguments, and do not measure unique message IDs. All eight earlier
inventory fixtures record the new generated header digest.

The pinned archive contains 41 compiled GNU catalogs. Under the default
[TC184 policy](../config/gettext-catalogs.json), 30 pass individual
admission. Seven use unsupported plural expressions, three fail plural
metadata validation and one fails the UTF-8 declaration check. Each entry
records its digest, size and admission outcome. Combined selections must
also fit the cumulative catalog and compiler budgets.

## Authority and selection

TC196 extends the [TC184 linked provider](TC184-gettext.md). The exact
root `anka:/locale` identifies the immutable collection already included
in the application. Selecting that root is idempotent. A null directory
queries it. Both operations require a linked domain. An empty or null
domain returns EINVAL, absent domains return ENOENT and other directories
return ENOTSUP. Scans consume the existing locale work budget. No input
pointer is retained, no path is normalized and no directory rights are
acquired. The fixed binding adds no mutable directory state.

This checkpoint covers linked resources only. Dynamic loading, replacement
and revocation through delegated FM150 ordinary-file snapshots remain
separate work under the [TC153 formal contract](NLS.md). The build must
trust the generated module. No runtime host filesystem or host locale
lookup is involved.

The generated target header selects PACKAGE "nano" and LOCALEDIR
"anka:/locale". The dedicated [nano locale policy](../config/nano-locale.conf)
selects C.UTF-8 for the empty locale request. The system default remains C.
The first linked language is selected initially. Use anka_message_language
to switch among explicitly linked languages. C and POSIX preserve originals.

Generate a resource module and an inventory from the pinned archive with

```sh
python3 scripts/anka_nano_catalog.py inventory.json --pack catalogs.c --language tr --language fr
```

Link catalogs.c once with userspace/lib/gettext.c, locale.c and errno.c.
The acceptance suite uses only po/tr.gmo, the existing TC184 nano selection.
Its 60,018 bytes and 649 records are preserved in the emitted object.
Generated GNU catalog bytes remain in the local results directory.

## Verification

Run `bash scripts/check-anka110-nano-catalog-runtime.sh --probe` and then
`bash scripts/check-anka110-nano-catalog-runtime.sh --all` on the laptop.

* --formal checks 86 Kleis examples and all negations for binding, lookup,
  borrowed access and the selected plural rule. This is a model check.
* --native executes the C algorithm with locale doubles, checks both
  compiler outputs, links in both orders and rejects missing providers.
  The target header, TC184 and NLS compiler regressions run here.
* --gnu rechecks the eight fixture digests against recomputed inventories,
  the stock source sweep and the cumulative TC195 variant. Both compilers
  pass the catalog setup and reach nano.c line 2208 at the flags_cmdline
  array bound. The stock sweep retains the earlier signal stop.
* --probe compares guest ankald output to the native reference and launches
  five fresh applications. Expected outcomes are Exited(42), three
  ProtectionFault results and Exited(42). The negative cases attempt writes
  to a translation and the root, then supply an unterminated directory.
* --all adds the compiler fixed point and the full five-module consumer
  through both guest compiler paths. Use the dedicated UTF-8 policy for
  this test. The protected guest runs are separate from the host checks.

The guest compiler test in `--all` defaults to `ANKA_DEBUG_TIMEOUT_SECS=0`
after the protected probe. This removes the debug wall-clock cutoff for
that test. Explicit caller values take precedence. Progress logging and
finite guest dispatch budgets remain in effect. If compilation fails,
retain the run directory, especially `tc196_guest_nano_catalog.log`,
which identifies the module and records periodic progress.
