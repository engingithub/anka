# TC145 protected stdio and checked formatting acceptance

**Accepted on 2026-12-22.** The final implementation passes the focused Rust
checks, exact compiler fixed point, both guest compiler paths and fresh
file-backed execution. The developer subsequently reported a passing full
ordinary regression. TC145 is ready for its feature commit and PR; this record
does not claim it has already been committed or merged.

## Evidence by selection

| Evidence | Result | Scope |
| --- | --- | --- |
| Kleis contracts | 328 positive witnesses; 328 hostile witnesses explicitly disproved | Ten stdio/formatting families; previously recorded implementation gate |
| Final native checks | 87 Python/native tests plus fixture freshness; 36 additional array/structure/bootstrap test executions | Existing workspace-fix record; these are not guest executions |
| Laptop `--guest-only` prerequisites | Rust build and all 27 focused tests passed | Supplied complete console log; includes positive/hostile close and resource-growth checks |
| Exact compiler fixed point | Equal complete AOMs: 741,584 bytes; equal images: 474,680 bytes | Existing whole-byte, code/literal-boundary and entry comparator preserved |
| Guest Stage-3 and ABI-2 | Six modules built on each path; two fresh file-backed launches per path returned 42 | Dedicated guest witness passed in 2,016.39s; watchdog exit 0 in 2,016.423s |
| Laptop `--full-regression` | **2,543 passed, 0 failed, 47 ignored**, 0 measured, 0 filtered out; 2,839.62s | Developer-supplied terminal summary; watchdog exit 0 in 2,839.669s |

The ignored dedicated TC145 witness was explicitly run and passed in
`--guest-only`. The ordinary suite's 47 ignored tests are not counted as passes.
No Rust build or test was run remotely for this documentation update, and no
claim is made to have inspected the complete full-regression log.

The accepted guest source is the supplied `Archive(20261222-063834).zip`.
Its source and policy contents were checked against the delivered workspace
correction; source identities and the console log digest are recorded in
`STDIO_FORMATTING_ACCEPTANCE.json`. The base was main
`d311576a38933d12feac3b43d2faf12f953e7d4f`; the ZIP is an uncommitted working-tree
snapshot, not a new Git revision. The full-regression report is accepted as the
developer's subsequent run on this working tree.

`STDIO_FORMATTING_ACCEPTANCE.log` retains the supplied guest console log and the
subsequent full-regression summary as separately labeled evidence. Keep the
laptop's original `target/stdio-acceptance/guest.log`, `regressions.log`,
`result-guest-only.json` and `result-full-regression.json` with the committed
source. The latter full log and result JSON were not supplied for this update.

Stored terminal transcripts have trailing whitespace normalized so
`git diff --cached --check` can pass. The JSON records original and stored
digests; result and diagnostic text is unchanged. Earlier delivery records
retain the original transcript digests.

## Accepted behavior and corrections

The actual guest C `stdio.c` and `format.c` providers reuse TC139 protected path
adapters and the existing DR132/GF130/FS129 file operations. Acceptance covers
owner-bound opaque FILE objects, explicit standard-stream binding, buffered
transfer/receipt handling, checked pinned-file positioning and typed formatting
through TC144 argument snapshots. Capability lifetime and publication checks
remain enforced.

The final selections cover the earlier publication-fixture geometry,
application trace handoff, `fclose` lifetime and ABI-2 workspace-growth failures.
The close control must succeed before stale-token reuse is tested as hostile.
Table exhaustion now requests valid growth within the selected workspace and
retry budgets; representation, identity, cumulative-work and quota refusals
remain checked. Historical `*_FIX.*` records retain their original observations
and local-only validation scopes; this acceptance record supplies the later
laptop outcome.

## Final guest storage

These are the final charged capacities printed by the successful witness, not
peak host RSS or cumulative allocation totals. Owner and retained usage refer
to overlapping accounting views and must not be added together.

| Account | Used bytes | Selected limit bytes |
| --- | ---: | ---: |
| Owner | 263,520,256 | 536,870,912 |
| Retained | 263,520,256 | 402,653,184 |
| Transient | **0** | 268,435,456 |
| Global | 391,369,952 | 1,073,741,824 |

The retained prepared producer and published artifacts are expected charged
storage. Zero transient usage confirms the witness's final cleanup assertion;
it does not imply that all retained objects or global accounts were destroyed.
All selected policy files are unchanged by the workspace fix and by this
acceptance update. Configurable policy ceilings remain distinct from fixed
representation bounds.

## Nano work remains

TC145 closes its protected stdio/checked-formatting scope. It does not establish
complete POSIX stdio, an upstream dependency build or an interactive nano run.
The [pinned native dependency audit](STDIO_FORMATTING_DEPENDENCY_AUDIT.md) still
identifies these next concrete blockers:

- GNU regex: checked integer support through `stdckdint.h`.
- Nano's 16 units: `signal.h` and a defined target event/signal contract.
- Gettext/libiconv: truthful generated configuration, including `iconv.h`,
  supported typed `stdarg` paths and reviewed portability helpers.
- Remaining C, pointer/aggregate-call and runtime gaps: see [NANO_GAPS.md](NANO_GAPS.md).

Complete AnkaCC builds of the pinned libraries, terminal/curses integration and
open/edit/save/close/reopen editor acceptance remain required. Truncation,
atomic append and replacement rename remain distinct backend gaps; existing
seek/write and flush operations do not substitute for them. Nano remains the
immediate priority.

## Reproduction

The completed laptop selections were:

```bash
bash scripts/check-anka110-stdio-runtime.sh --guest-only
bash scripts/check-anka110-stdio-runtime.sh --full-regression
```

The acceptance ZIP changes documentation and evidence only. No implementation,
configuration, generated fixtures or formal contracts change, so applying it
does not require repeating these runs.
