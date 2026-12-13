# Nano 9.3 build baseline

2026-12-13, original profile without target configuration: the PP136 native rerun advances all **16** unchanged upstream editor
translation units beyond the original `#ifdef HAVE_CONFIG_H` blocker. The first
failure is now **`src/definitions.h:23`, `#include <config.h>`**, status 2: no
authorized Anka target configuration header exists in the supplied bundle.

The manifest explicitly selects `HAVE_CONFIG_H=1`, as required by the intended
configured build. Omitting it would skip the config include and measure a different
build. No host configure result, empty stand-in header or reduced nano source is
used. Stage-3, ABI-2, linking and execution are not reached; invalid partial
preprocessing output is never compiled or published.

[Per-unit results](NANO_BUILD_BASELINE_RESULTS.md) and
[machine-readable evidence](NANO_BUILD_BASELINE_RESULTS.json) record the exact
source/tool hashes, source sizes, selected resources, work, arena peak, partial
prefix length and actual nested diagnostic location. Direct include inventories
retain all conditional branches and are not a configured dependency graph.

## Target configuration follow-up, 2026-12-13

The [target audit](NANO_TARGET_CONFIGURATION.md) now supplies an explicitly partial,
guarded Anka configuration and real existing headers. Under that selected profile,
all 16 units advance to `src/definitions.h:62`, missing `<dirent.h>`, status 2.
[Paired compiler probes and remaining work](NANO_GAPS.md) distinguish existing
support, syntax gaps, numeric correctness and resource admission. The original
command below retains the missing-config control; use
`audit-anka110-nano-target.py` for the new target profile. Production configuration
and complete nano compilation remain blocked.

## Configuration and dependencies

[config/nano-baseline.json](../config/nano-baseline.json) pins nano 9.3's archive
SHA, all 16 editor units selected by `src/Makefile.am`, full-editor intent and the
compiler profiles. UTF-8 remains selected; tiny mode, debug and optional libmagic
detection are disabled. Other features retain the pinned upstream defaults.

The archive pins bundled gnulib source, but target replacement-object selection,
Anka config.h, generated wrappers, curses, libc/POSIX and gettext dependencies
remain unresolved. The tarball rule for empty revision.h is recorded and is not
yet reached. This remains a reproducible blocker measurement, not closure of the
entire configured-build milestone or a claim that every gnulib object was selected.

The original laptop baseline used Anka main
`1c8bb092216e6f264cb2b8ad358ba21728242d33` plus its roadmap/native-adapter overlay
and stopped at line 22 with unsupported-directive status 6. The current reports
are from the PP136 implementation overlay; exact tool hashes distinguish it from
that historical baseline. Native execution is not guest acceptance.

## Resource selection

The native adapter compiles the complete checked-in guest `ankapp.c`, adapting
only word memory and logical shifts. It dynamically reserves transport from
the selected [preprocessing policy](../config/preprocessing.conf), validates
admission before native copies, and reports failure without returning partial
source. The same 19-field policy is transported by the Rust guest path.

`ANKA_PREPROCESSING_CONFIG` selects a complete policy file. Individual settings
use `ANKA_PP_<UPPERCASE_KEY>`; for example, `ANKA_PP_SOURCE_BYTES=16777216` sets
the aggregate bundle source allowance. [All defaults and accounting details](PREPROCESSING_RUNTIME.md).
The earlier diagnostic-only `ANKA_NATIVE_PP_*` settings are replaced by this
single policy. They are not compatibility aliases.

The baseline chooses a 1048576-byte output reservation, overridable with
`--output-capacity` within the selected output ceiling. Its configurable
per-unit wall timeout is separate from semantic work and dispatch budgets.
Large fixtures cross the old 64-KiB source/output and eight-member limits;
long names and deeper includes are also tested with selected budgets.

Downstream compiler request source envelopes remain separate. Enlarging
preprocessing alone does not enlarge the Stage-3 or ABI-2 compiler consumer.

## Reproduce

Only Python and a native C compiler are needed for this diagnostic run:

```bash
python3 scripts/test_anka110_compiler_comments.py &&
python3 scripts/test_anka110_preprocessing.py &&
python3 scripts/test_anka110_nano_baseline.py &&
python3 scripts/baseline-anka110-nano.py \
  --archive "$HOME/Downloads/nano-9.3.tar.xz" \
  --output target/nano-baseline
```

The archive SHA is checked before use. Each unit runs in a separate process,
with `--timeout` defaulting to 60 seconds including adapter compilation. Exit zero
means all expected blockers were reproduced; it does not mean nano built. An
unexpected blocker, crash, timeout or admission failure returns nonzero.

Example policy selection:

```bash
ANKA_PP_SOURCE_BYTES=16777216 \
ANKA_PP_WORKSPACE_BYTES=67108864 \
python3 scripts/baseline-anka110-nano.py \
  --archive "$HOME/Downloads/nano-9.3.tar.xz" \
  --output-capacity 4194304 --timeout 120
```

PP136 is accepted and merged. The [target audit](NANO_TARGET_CONFIGURATION.md)
records the partial configuration and next dependency blockers. Complete the
reviewed target types and real library/header interfaces, then rerun the same
full units; keep the downstream compiler source limits visible.
