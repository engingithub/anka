# Nano 9.3: first build baseline

Recorded 2026-12-13 against Anka main
`1c8bb092216e6f264cb2b8ad358ba21728242d33`, with the nano roadmap documentation
overlay. This packet changes the native diagnostic adapter, not the guest ISA,
compiler, preprocessor or runtime. The original nano source is unchanged.

## Observed result

All **16** editor translation units from upstream `src/Makefile.am` were submitted
in full to the actual checked-in `ankapp.c` comment/directive/recursive-expansion
bodies, compiled natively using the existing TC120 adapter. All return status **6**
at **`src/definitions.h:22`, `#ifdef HAVE_CONFIG_H`**. The location is captured
from the actual directive-parser call during include traversal, not inferred
from a lexical inventory. Each unit first includes `prototypes.h`, which includes
`definitions.h`.

This is an ordinary preprocessing language gap, not a protection conflict or a
source-size exhaustion. Both Stage-3 and ABI-2 stop at their common preprocessing
prerequisite; neither compiler was invoked with an invalid partial expansion.
Linking and execution were not reached. Native bodies do not exercise guest
bundle admission, capabilities, scheduling, or memory-fabric enforcement.

[Per-unit report](NANO_BUILD_BASELINE_RESULTS.md) and
[machine-readable results](NANO_BUILD_BASELINE_RESULTS.json) record source hashes,
full source sizes, effective native budgets, emitted prefix lengths, toolchain
hashes and direct includes from **all conditional branches**. That include list
is explicitly not a configured dependency graph.

## Configuration and dependency pinning

[config/nano-baseline.json](../config/nano-baseline.json) pins the supplied archive,
entry point, full-editor configuration intent and compiler profiles. UTF-8 stays
selected; tiny mode, debug and optional libmagic detection are disabled. Remaining
features follow the pinned upstream defaults. No editor source is removed from
the manifest to make compilation appear successful.

The archive pins the bundled gnulib source snapshot. It does **not** provide an
Anka target `config.h`, selected gnulib replacement-object list, a curses port,
or complete libc/POSIX/gettext dependencies. Their target implementations and
versions remain unresolved in the manifest. Host Autoconf results must not be
used to assert Anka platform properties. No empty stand-in headers were supplied.
The tarball's empty `revision.h` creation rule is recorded but is not reached.

Consequently this closes the **first reproducible blocker measurement**, not the
entire configured-build stage. Target header contracts, dependency versions and
selection of library translation units still need to be completed. The report
covers all 16 editor units, not a claim that every conditional gnulib object has
already been selected or compiled.

## Native resource correction

The old TC120 test transport contained `sources[8][65536]` and a fixed 131072-byte
output buffer. Four upstream files exceed that source capacity: files.c (76650),
nano.c (73494), text.c (95354), winio.c (114000). This was an incidental fixture
limit; it must not be mistaken for a guest compiler limit.

The adapter now allocates each source at its actual size and the output at the
requested capacity. It validates admission before any native copy. The following
environment settings select ceilings when the adapter is constructed:

| Setting | Default | Quantity |
|---|---:|---|
| `ANKA_NATIVE_PP_SOURCE_LIMIT` | 1048576 | Bytes per source member |
| `ANKA_NATIVE_PP_MEMBERS_LIMIT` | 64 | Members including root |
| `ANKA_NATIVE_PP_OUTPUT_LIMIT` | 4194304 | Maximum output reservation in bytes |

The baseline chooses an explicit 1048576-byte output reservation via
`--output-capacity`; this is independent of the output ceiling. Smaller intentional
exhaustion tests remain valid. Invalid settings are rejected. Refusals identify
the setting and requested/available amounts; no silent truncation or growth occurs.

Guest include depth 32 and name length 127 bytes remain mirrored by the native
adapter. Neither is reached here (three active sources, short header names).
They have not been relabeled configurable or bypassed. This packet makes no claim
that all limits in later compiler/linker/runtime phases have been audited.
Guest execution profiles are listed in the manifest but not exercised or measured.

## Reproduce on the laptop

From the Anka repository; only Python and a native C compiler are needed:

```bash
python3 scripts/test_anka110_compiler_comments.py &&
python3 scripts/test_anka110_nano_baseline.py &&
python3 scripts/baseline-anka110-nano.py \
  --archive "$HOME/Downloads/nano-9.3.tar.xz" \
  --output target/nano-baseline
```

The archive SHA must match before any source is attempted. The runner derives its
unit list from the pinned Makefile. It reports each unit as it starts and uses a
configurable `--timeout` (default 60 seconds) per native unit process, including
adapter compilation. Exit zero means the expected baseline was reproduced,
**not that nano built**. A changed blocker, probe crash, admission failure or
timeout returns nonzero and requires inspection of the report.

Example policy override:

```bash
ANKA_NATIVE_PP_SOURCE_LIMIT=2097152 \
ANKA_NATIVE_PP_MEMBERS_LIMIT=128 \
ANKA_NATIVE_PP_OUTPUT_LIMIT=8388608 \
python3 scripts/baseline-anka110-nano.py \
  --archive "$HOME/Downloads/nano-9.3.tar.xz" \
  --output-capacity 4194304 --timeout 120
```

## Verification and next work

Executed: 15 existing TC120 native checks and 7 baseline/transport checks passed;
all 16 full-source attempts recorded the expected first blocker. Tests cover
sources and outputs above the old capacities, more than eight members, configured
source admission at/above the boundary, invalid settings, deliberate output
exhaustion, recursive diagnostic location and reset between runs.

One inherited seed-syntax assertion incorrectly prohibited comments in ABI-2,
whose accepted TC134 source already contains comments. The restriction now applies
only to the actual seed sources (Stage-3 and ankapp), retaining their checks.
No Rust builds, guest tests or new Kleis verification were run.

Next: formalize and implement preprocessing conditionals, object/function macros,
continuations and authorized angle-header resolution, reusing the existing bundle
and comment handling. The minimal regression starts with `#ifdef HAVE_CONFIG_H`;
full-source progress must rerun these exact units. Then establish target config.h
and real dependency headers. Do not strip directives or stub declarations to
bypass them. Only after preprocessing can the compiler's next C blocker be measured.
