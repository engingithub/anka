# TC145 ABI-2 workspace growth correction

**Follow-up, 2026-12-22:** this correction passed all 27 focused tests, the exact
guest fixed point, both compiler paths and fresh file-backed launches. The
subsequent ordinary suite passed 2,543 tests, zero failed, with 47 ignored.
See [the acceptance record](STDIO_FORMATTING_ACCEPTANCE.md). The diagnosis and
native measurements below preserve the correction's original evidence.

The close-lifetime correction had passed. The next failure was an initial
table-capacity refusal incorrectly classified as a representation error.

## Evidence and cause

The supplied log records a successful Rust build, all 22 focused passes, exact
compiler fixed-point AOMs of 741,584 bytes and images of 474,680 bytes, and two
Stage-3 file-backed launches returning 42. The guest witness then failed after
620.06 seconds. The failing ABI-2 compile lasted 11.524 seconds and reported:

```text
RepresentationRejected { cursor: 2909, diagnostic: 8 }
```

The real service starts its seven workspace tables with capacities
`[128, 256, 64, 64, 32, 128, 128]`: functions, fixups, locals, typedefs,
type records, fields and enums. The native harness previously used larger
type/field capacities. At physical cursor 2909 in preprocessed `stdio.c`, the
compiler begins `struct si_stream` after consuming all 32 type records and
97 field records. Function signatures and array types share these tables.

Running the actual ABI-2 C source natively with the service's directory
reproduces exactly that cursor, usage and diagnostic. `q23` returned terminal
error 8. The same mistake occurred in array construction, nested-field copying,
array field relocation and function-signature construction. Raising the initial
table sizes would merely move the failure to a larger source.

## Change

`qtabneed` emits the existing workspace `NeedCapacity` reply for a valid,
increasing requirement within the current 4,096-entry representation. Existing
single-entry table requests use it too. A function signature requests its
entire result-plus-parameters field reservation; nested copies likewise report
the complete required field count before copying. A failed attempt publishes
no AOM. The first diagnostic stays authoritative.

The existing Rust coordinator validates the exact role and request identity,
grows only the requested table, accounts for the function-frame companion,
checks the selected byte ceiling, and cleans up before retrying the immutable
source. Retry count and executed work remain cumulative. This correction does
not change that protocol, its Kleis contract, selected policy files, protection
checks or the exact fixed-point comparator.

Invalid/non-increasing requests and needs above 4,096 remain terminal. The
encoding bound agrees with the current directory decoder and type encoding;
it is distinct from configurable `workspace_bytes` and `service_retries`.

## Measured native results

Each source starts with the service directory, takes only its required retries,
and produces the exact checked-in AOM. These are native compiler measurements,
not estimates of guest wall time or proof of protected retry execution.

| Unit | Preprocessed bytes | Growth retries | Final type / field capacity | Final workspace bytes | AOM bytes |
| --- | ---: | ---: | --- | ---: | ---: |
| stdio | 17,561 | 2 | 64 / 256 | 69,632 | 275,024 |
| format | 22,951 | 3 | 128 / 256 | 73,728 | 328,240 |
| dirent | 4,124 | 0 | 32 / 128 | 61,440 | 52,624 |
| errno | 336 | 0 | 32 / 128 | 61,440 | 5,224 |
| locale | 3,286 | 0 | 32 / 128 | 61,440 | 62,248 |
| probe | 10,279 | 2 | 64 / 256 | 69,632 | 167,952 |
| close control | 6,734 | 1 | 64 / 128 | 65,536 | 77,616 |
| stale-close probe | 6,823 | 1 | 64 / 128 | 65,536 | 77,952 |

The existing selected workspace ceiling is 1,048,576 bytes and the retry budget
is eight. No defaults were increased. A deliberately smaller selected workspace
still refuses growth; an explicit larger selection succeeds with identical
output. Boundary tests cover structs, unions, arrays, nested records, function
signatures, sticky diagnostics, whole reservations and the encoding maximum.

The real native Stage-3 compiler also compiles the complete changed ABI-2
producer using its protected producer profile. The real guest linker, run
natively with its compiler-tool profile, accepts it: 183,524 source bytes,
3,633,480 AOM bytes, 3,353,584 image bytes, 750,248 code bytes, entry zero and
240 frames. These fit the existing selected producer source/output policies.
Stage-3 source and the exact fixed-point comparison are unchanged.

The complete native TC145 selection passed 87 Python/native tests plus fixture
regeneration checks. Another 36 array, structure and bootstrap-table tests
passed. All eight AOM fixtures and all six native linked outputs remain exact.
No Rust compilation or tests were run remotely.

## Historical continuation commands

These selections subsequently passed. Do not reapply this older correction or
rerun them merely to install the accepted documentation update.

Overlay this focused patch on the current TC145 working tree. It includes the
changed ABI-2 compiler, shared native harness and runner updates; it is not a
standalone replacement for the complete TC145 implementation.

```bash
cd /Users/enginatik/git/cee/anka &&
unzip -o "$HOME/Downloads/anka110-stdio-workspace-retry-fix.zip" -d . &&
bash scripts/check-anka110-stdio-runtime.sh --guest-only
```

The runner executes output/workspace preflights and read-only fixture checks
before Cargo, builds once, runs 27 focused tests, then runs the complete exact
guest witness. It refreshes build inputs; no manual `touch` is needed. The five
additional focused tests are existing Rust workspace growth/refusal tests.
Any native preflight failure stops before the expensive guest work.

After the guest selection passes:

```bash
bash scripts/check-anka110-stdio-runtime.sh --full-regression
```

Keep both result JSON files and logs with this source revision. Commit and
merge only after those results pass; leave `Archive.zip` untracked.
