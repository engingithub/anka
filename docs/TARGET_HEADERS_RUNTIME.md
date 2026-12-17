# TH141 implementation: target headers and line control

**Continuation, 2026-12-17:** [integer limits and dependency headers](DEPENDENCY_HEADERS.md)
add `limits.h`, real gettext/libcharset template generation and cumulative
selected budgets. All 116 current native checks and 235 positive/235 hostile
Kleis witnesses pass. The [expanded guest probe](DEPENDENCY_HEADERS_LAPTOP_ACCEPTANCE.md) now passes
on the laptop in 498.57 seconds, including the exact fixed point and both guest
profiles. The full-suite result below covers the earlier merged revision.

**Full ordinary regression accepted, 2026-12-17:** 2,468 passed, zero failed,
42 ignored in 2,714.86 seconds; watchdog exit 0. The
[timing record](TARGET_HEADERS_REGRESSION_TIMING.md) attributes 75.93% of elapsed
time to phases inside six complete compiler fixed-point constructions.

**Focused laptop acceptance, 2026-12-16:** the Rust build, 37 focused tests and
ABI-2 continuation pass. The exact fixed point is unchanged; all three modules
compile/link, two fresh launches return 42, the denied header is rejected with
status 2, and final transient usage is zero. The continuation takes **478.52
seconds**. [Acceptance by run](TARGET_HEADERS_ACCEPTANCE.md) binds the transcript
to the matching source archive.

The preceding laptop run passed line-control cases and Stage-3 launches before
its ABI-2 quota refusal. Stage-3 was not repeated by the continuation. The
[storage-profile correction](TARGET_HEADERS_STORAGE_FIX.md) and
[private-API build correction](TARGET_HEADERS_STORAGE_BUILD_FIX.md) are now
verified by the laptop, followed by the full ordinary regression above. The earlier
101 native checks and [210 positive/210 hostile proofs](TARGET_HEADERS.md) remain
separate evidence; the 51 formal source obligations are not 51 guest executions.

## Implemented behavior

| Component | Behavior |
|---|---|
| `stddef.h` | Canonical `size_t = unsigned long`, `ptrdiff_t = long`, protected null `NULL` |
| Partial `sys/types.h` | Reuses `stddef.h`; signed 64-bit `ssize_t`/`off_t`, unsigned-long `ino_t` |
| `errno.h` / `lib/errno.c` | A modifiable protected int lvalue, six version-1 constants, one private zero-initialized static cell per executing application context |
| PP136 | `#line`, macro-expanded operands, `__LINE__` and `__FILE__`; physical origins retained separately |
| Generation | Reviewed facts, complete required template slots, exact dependency/provider identities, explicit diagnostic mode |
| Publication | Effective source and location map returned together; Stage-3 receipts retain both; ABI-2 service seals the map as a publication dependency |

No new ISA instruction or host errno bridge is used. TC140 creates separate
static backing and protected identities for each application execution. Modules
in one linked application resolve the same accessor. Core/fabric ownership and
generation checks apply to saved `&errno` pointers and retirement. There is no
general C TLS or multithreaded-process claim. A future threading implementation
must preserve the task-local contract rather than share this cell across tasks.
Existing directory and file adapters keep their existing status contracts;
including `errno.h` does not silently change them.

The ordinary headers are real authorized bundle members. Their relative paths
are preserved (`sys/types.h` is not flattened to `types.h`). Neither a presumed
filename nor a generated `HAVE_*` flag grants include authority. Equal-width
`unsigned int` and `unsigned long` remain different public types.

## Line control and current transport

Decimal `#line` operands must be 1 through 2147483647. This is a language bound,
not a resource limit. Ordinary subsequent line counts use checked 64-bit
arithmetic. The optional filename is exactly one ordinary string token; escapes
and UTF-8 bytes follow the selected literal profile. NUL is refused. Generated
`__FILE__` tokens escape quotes, backslashes and non-ASCII bytes without losing
bytes. Included files start at their own line 1; returning restores the parent's
continuation. Phase-1 newlines, comments and removed continuations are accounted
for. Inactive directives do not expand or apply their operands.

The current manifest version is **141**; old version 136 is refused. The fixed
prefix remains 256 bytes. New words are logical-name budget at 184, location
record budget at 192, record buffer address at 200 and name-buffer address at 208.
The result grows from 64 to **96 bytes**: the original six result words remain;
48/56 contain successful record/name counts; 64/72/80/88 contain first-error
physical line, presumed line, name offset and name length. Failure publishes
neither a successful output nor a source map.

Each 64-byte location record contains output begin/end, original member and byte
offset, physical line, presumed line and name offset/length. Token origins are
retained through macro cloning. Leading trivia belongs to that token's interval;
this is a token-origin map, not an assertion that every whitespace byte maps
linearly to its original offset. Records cover the exact emitted output.

The canonical bundle is `TH141B1` with all **21** preprocessing policy words.
The immutable `TH141M1` map envelope retains exact bundle bytes, effective source,
records and logical names. A private constructor validates geometry before
return; receipt checks bind the map to the exact source/bundle. Labels cannot
substitute for physical source identity. The ABI-2 service carries the map under
charged input custody, seals it, and includes it in existing dependency
revalidation. Cleanup releases resident storage; retry work stays cumulative.
The low-level `compile_source_bundle_to_aom_stage3` convenience function still
returns only AOM bytes; retained build evidence belongs to the receipt/service
APIs, not that convenience return value.

## Selected resources

| Selection | Default | Scope |
|---|---:|---|
| PP `logical_name_bytes` | 1 MiB | Retained presumed filenames, independent of physical member-name limits |
| PP `location_records` | 262144 | 64-byte output-token map records, independent of output capacity |
| Generation `generated_bytes` | 8 MiB | Complete rendered target-header bytes |
| Generation `schema_entries` | 4096 | Reviewed fact count |
| Generation `workspace_bytes` | 32 MiB | Template/schema/replacement/output staging |
| Generation `work_steps` | 100000000 | Deterministic rendering work |
| Service `provenance_bytes` | 12 MiB | Immutable source/tool/map arena after the fixed control region |
| Service `heap_bytes` | 32 MiB | Separate physical and virtual heap region |
| Service `reserved_bytes` | 16 MiB | Remaining service RAM |
| TH141 runner custodian owner | 512 MiB | Simultaneous retained + transient storage |
| TH141 runner retained/transient | 384 / 256 MiB | Independent class ceilings under that owner |
| TH141 runner global | 1 GiB | Registry, custodian and compiler-owner storage together |

`config/preprocessing.conf` and `ANKA_PP_LOGICAL_NAME_BYTES` /
`ANKA_PP_LOCATION_RECORDS` select the new PP limits. Existing token/source/output,
workspace, stack, execution and owner quotas remain independent. Guest map RAM
and retained envelope/copy peaks are included in preprocessing admission.

`config/target-headers.conf`, `ANKA_TARGET_HEADERS_CONFIG` and `ANKA_TH_*` select
generation budgets. They bound rendering payload/work, not Python interpreter
RSS. Selected preprocessing policy and compiler/structure configuration hashes
also enter the generation identity.

`config/compiler-service-memory.conf` and
`ANKA_COMPILER_SERVICE_MEMORY_CONFIG` replace the fixed service provenance-end
constant. The arena ends at the **actual selected heap physical base**, with
checked page rounding, RAM arithmetic and custodian admission. Defaults preserve
the previous 64 MiB service RAM and 70 MiB retained charge. Enlarging this profile
does not raise owner/global storage quotas. Those must independently admit it.
The runner selects `config/compiler-storage-large.conf` through
`ANKA_COMPILER_STORAGE_CONFIG`. Both cold and prepared-producer constructors
pin that file before realm construction; an absent selection outside the runner
preserves the original default. `anka rebuild --storage-profile FILE` overrides
the environment explicitly. Invalid files and conflicting registry-global
overrides are rejected, never silently replaced. Explicit typed-storage
constructors keep their supplied profile. Small denial fixtures remain small.
Map exhaustion, name exhaustion and location overflow are statuses 25, 26 and 27;
malformed `#line` is 24. Existing output retry status 7 remains distinct.

## Generated configuration boundary

The small `anka-target.h` template contains only the four real header-presence
facts, int/long/pointer sizes 8/8/16, and `_GL_GNUC_PREREQ(major,minor)=0`.
AnkaCC is not advertised as GCC. Unknown template slots are errors. Known-absent
presence macros become `#undef`, while numeric facts may become `0`.
No header fact establishes a runtime provider, and UTF-8/NLS intent is retained.

The generator binds template, generator, provider files, upstream lock/versions,
port revisions, target ABI, bindings and selected policies. Production-mode
generation also requires exact Stage-3 and ABI-2 image bytes. This receipt binds
identity; it does **not** authenticate arbitrary caller-supplied images as a
validated producer. The ordinary compiler lineage and source-bundle publication
gates remain required. There is no name-only cache. The CLI publishes a complete
new directory and refuses an existing destination.

Nano/regex diagnostic bundles also carry `@anka/config-receipt.json` as an
immutable, unbound member. It binds the generated facts, assembled configuration
digest and exact include edges. Canonical bundle publication retains this
evidence without granting permission to include the metadata as C source.

```sh
python3 scripts/generate-anka110-target-configuration.py \
  --diagnostic --output target/th141-generated-diagnostic
```

The continuation now generates `libgnuintl.h` and `localcharset.h` from pinned
templates. It does not complete upstream `config.h`, `iconv.h` or Unicode
templates. Required unresolved package slots remain blockers. Target library
code must still compile with AnkaCC; no host library is linked into the guest.

## Validation and laptop commands

The original native run passed **101 tests**: 5 formal-manifest integrity, 8 generation,
19 target-header/line tests, 21 preprocessing, 15 comments, 6 bootstrap source,
6 nano-target, 7 baseline, 12 regex-audit and 2 runner-selection checks. The
runner was later expanded to four passing checks; the complete native sweep
was not repeated during acceptance documentation.
It executes the actual preprocessor, both actual AnkaCC C sources, guest linker
logic, and the CC_B parser/emitter through native diagnostic adapters. It
compiles the exact three-module guest acceptance probe in both profiles. Native
execution is not protected Anka guest execution.

[Resource preflight](TARGET_HEADERS_PREFLIGHT.json) records the exact compiler
source identities and selected capacities. The updated preprocessor emits
214360 bytes through native CC_B, below its 1 MiB manifest anchor and selected
2 MiB bootstrap output reservation. Its own source preprocesses unchanged, using
22496 map records out of the selected 262144. These are native measurements,
not a predicted guest elapsed time. The later laptop log separately confirms
CC2_1 = CC2_2 at 764936 code/backing bytes, entry 445832.

The [earlier pinned audit](TARGET_HEADERS_REGEX_RESULTS.md) covers 191 complete
source units/candidates and 20 paired compiler probes. `plural.c` and `regex.c`
advance to `<limits.h>`; all 16 nano units advance to `definitions.h:64`
`<signal.h>`. Generated gettext/iconv headers, Unicode/locale interfaces and
existing C gaps still block the libraries. No upstream archive/version changed.

For a complete guest rerun, use the focused checks and shared lineage:

```sh
bash scripts/check-anka110-target-headers-runtime.sh --rust
```

This runs native checks, compiles **all** Rust tests before a slow guest,
then runs focused map/errno/memory/ingress/service checks. The ignored guest
integration performs the exact fixed point once, exercises actual `#line`
preprocessing, compiles and links three modules with both compiler profiles,
and launches each linked result twice expecting 42 and fresh errno state.
The ABI-2 producer is prepared once; execution realms remain isolated.
Watchdog logs go to `target/target-headers-acceptance/`.

The supplied guest continuation has passed. Run the ordinary regression suite next:

```sh
bash scripts/check-anka110-target-headers-runtime.sh --full-regression
```

The accepted continuation used `--abi2-only`. That mode builds the Rust
tests, runs fast storage/ingress/service checks, rebuilds the required validated
lineage and executes only the ABI-2 portion. The Stage-3 probes are not repeated.
The early storage check uses current selected preprocessing geometry and the
recorded resident charge; it is a regression floor, not a general future peak
prediction. Live admission still enforces every owner/class/global charge.

`--native`, `--focused-only` and `--guest-only` are also available for diagnosis.
The runner uses no empty Bash arrays and Python stays compatible with 3.9.
Retain exact logs with this revision. Only the supplied runs are recorded as passed.
