# Post-TC156 pinned GNU dependency audit

2026-12-24. Anka main `b6cd2dab8d24041c29aa500c12d6acc95a7e803a` was observed
on GitHub after TC156 merge. The actual audit ran on the reconstructed
developer source snapshot (14 selected source/configuration/evidence blobs
matched that revision), not a Git checkout. The [provenance](POST_TC156_DEPENDENCY_AUDIT_PROVENANCE.json)
records the source basis, all three locked archive identities, 26 preserved
AOM hashes and the test-only follow-up. [Raw audit](POST_TC156_DEPENDENCY_AUDIT.json) pins 301
source inputs; [full details](POST_TC156_DEPENDENCY_AUDIT_DETAILS.md) retain every physical site.

**Finding: the next actual blocker is C function specifiers, specifically
the selected `static inline` definition.** TC156 scalar bit-fields pass
the minimized probe and the full regex unit now reaches
`lib/malloc/dynarray.h:109` through both compilers. No AOM is emitted for
the full regex unit; no Rust build/test, guest execution or library link
was performed.

## Selected diagnostic resources

The default configuration is unchanged. Explicit profile overrides reuse
the previously accepted PP136 investigation selection (64 MiB workspace,
393,216 TH141 location records, 2 MiB source allowance in both independent
compiler-source policies). All other settings, including semantic fuel,
compiler output/transport, target header configuration, NLS and UTF-8, are
as selected by the existing files. No limit is silently increased.

| Resource | Selected | Observed on complete lib/regex.c |
| --- | ---: | ---: |
| PP136 workspace bytes | 67,108,864 | 51,786,184 peak |
| TH141 location records | 393,216 | 292,955 |
| Compiler source envelope bytes | 2,097,152 | 1,111,677 |
| PP136 semantic work | 100,000,000 | 21,374,135 |

PP136 returns status 0; exact effective output is 1,111,669 bytes with SHA-256
`38190d6db6dfa5307576b2f06c19ba3b0330ea9875ae35b3fcf0214ca7859c12`,
matching the historical successful PP136 diagnostic. Explicit reprocessing
reproduced the hash. The full audit recorded zero PP136 resource refusals
and zero configuration/transport resource refusals at the reached stages.
These are native observations, not guest quota or instruction-fuel usage.

## Full selected inventory

| Package | Units | PP136 blocked | Compiler reached | Both accepted | Empty |
| --- | ---: | ---: | ---: | ---: | ---: |
| GNU gettext | 125 | 76 | 46 | 9 | 3 |
| GNU libiconv | 3 | 2 | 1 | 0 | 0 |
| GNU regex | 47 | 28 | 19 | 1 | 0 |
| Unicode port | 16 | 0 | 16 | 16 | 0 |
| Nano with regex header | 16 | 16 | 0 | 0 | 0 |
| **Total** | **207** | **122** | **82** | **26** | **3** |

The 20 minimized feature probes are separate. All 26 previously accepted
units preserve their exact AOM SHA-256 in both producers. Relative to the
TC154 full audit, one additional unit reaches the compilers and none of the
other full-unit compiler status codes change. The `scalar_bitfield` minimized
probe now passes both paths. The `static_inline` probe still refuses (10/10).

## Next concrete C diagnostic

The exact preprocessed full regex source now refuses at byte 50,323,
effective line 2414, column 14 (just after the word `inline`).
TH141 maps it to `lib/malloc/dynarray.h:109`, rather than TC156's former
bit-field site (`lib/regex.h:446`). The unchanged pinned declaration is:

```c
static inline size_t
__dynarray_error_marker (void)
{
  return -1;
}
```

Both Stage-3 and ABI-2 return status 10 at the same cursor; neither emits
an artifact. This first diagnostic is shared by six GNU regex units
(the full regex unit and five dynarray helper units) and one GNU gettext
unit (`gettext-runtime/intl/l10nflist.c:76`, another static inline definition).

The [source-derived controls](POST_TC156_DEPENDENCY_AUDIT_INLINE_CONTROLS.json) pass through
actual PP136 and both native compilers. They distinguish the specifier
from the typedef, static linkage or return expression:

| Native isolated control | Stage-3 | ABI-2 |
| --- | ---: | ---: |
| Source-derived static inline size_t helper | 10 | 10 |
| Same source-derived helper, only inline removed | 0 | 0 |
| Ordinary static int function | 0 | 0 |
| static inline int function | 10 | 10 |
| inline static int function | 10 | 10 |
| inline int function | 10 | 10 |
| Ordinary external function | 0 | 0 |

The three accepted controls produce identical AOM hashes across both
producers. No GNU source was modified for the full-unit audit. AnkaCC need
not perform machine-code inlining to conform to C's inline rules; ordinary
protected calls may remain. Recommended next gate: **TC157 — C23 inline
function specifiers and linkage**, starting with source-derived internal
linkage definitions, declaration order, same header included in multiple
translation units, identity/address and function-pointer behavior, and the
distinct external inline/extern inline rules. Do not silently strip
`inline` or conflate external-definition/linkage semantics. Preserve the
protected call ABI, symbol identity, exact compiler fixed point and
configurable resources. Keep unrelated goto, restrict, pointer operations
and aggregate calls separate until their next actual blocker.

## Other unresolved dependency work

Generated/selected portability headers and truthful configuration remain
open (particularly unictype.h, unicase.h, varargs.h selection, float/math
helpers and generated iconv.h); all 16 nano translation units still first
reach missing curses.h in their selected probe configuration. These are
not cleared by TC156 or by the explicit resource profile. Full protected
dependency builds and interactive nano acceptance remain outstanding.

## Audit-harness follow-up

The original native diagnostic suite retained a pre-TC156 assertion
requiring a valid scalar bit-field to fail: 16 passed, one failed. The
test-only change marks the original valid case positive, adds valid
member access and an invalid 65-bit-width control (target int width 64),
and compares complete accepted AOM hashes. All 17 tests then pass. This
changes no compiler, configuration, diagnostic adapter or historical
source pin. The raw full audit precedes the test-only correction; its
source hashes are intentionally preserved. See the before/after
[test transcript](POST_TC156_DEPENDENCY_AUDIT_NATIVE.log) and provenance.

## Reproduction (native only)

```bash
cd "$HOME/git/cee/anka"
ANKA_PP_WORKSPACE_BYTES=67108864 \
ANKA_PP_LOCATION_RECORDS=393216 \
ANKA_REGEX_AUDIT_COMPILER_SOURCE_BYTES=2097152 \
ANKA_COMPILER_RUN_CONFIG="$PWD/docs/pp136-workspace/diagnostic-compiler-run.conf" \
python3 scripts/audit-anka110-regex.py \
  --archives-dir third_party/distfiles \
  --output target/post-tc156-audit
python3 scripts/test_anka110_regex_audit.py
```

Use a new output directory on subsequent runs. Select other validated
resource settings explicitly as needed; profiles are not hard limits of
the compiler design. No Rust commands are invoked by these diagnostics.
