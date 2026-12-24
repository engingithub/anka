# PP136 workspace investigation — pinned GNU regex

2026-12-24, after TC154 merge. This is a native diagnostic investigation,
not a new implementation, Kleis gate, guest acceptance or full dependency
audit. No production source, default resource configuration, target header,
compiler or ISA was changed. No Rust compile/test was run remotely.

**Finding:** the default workspace refusal is genuine; it is made more
likely by translation-unit-long retention of token lists and normalization
maps. The existing configurable budgets can admit the complete pinned
translation unit in native diagnostics. With explicit larger PP136,
TH141 and compiler-source diagnostic selections, the first actual C
diagnostic is a **scalar bit-field** in `lib/regex.h:446`, status 10 in
both AnkaCC paths. No AOM is emitted for lib/regex.c.

## Source and instrumentation identity

The nano-9.3 archive SHA-256 is
`a9affc52c9596ee0682bcdd4ceb3c0b235eb221d83d733dfd9b0dff45897cb0d`.
The investigation uses the exact selected GNU regex recipe and the
incomplete TC154 target configuration (NLS and UTF-8 remain enabled),
not host-generated config.h or modified GNU C sources. All 47 original
unit bundles and three included implementation files were checked
against the pinned recipe and TC154 member hashes. Each override
regenerates the TH141 receipt to bind its effective preprocessing
policy, while the semantic inputs and bindings remain byte-identical.

The local base is the supplied TC154 accepted source snapshot. On GitHub
main, the following blob identities independently matched the local files:

| Path | Git blob SHA-1 |
| --- | --- |
| userspace/system/compiler/ankapp.c | c38ec32f9c7a0f7c6f0625b96e443687c21bd728 |
| scripts/anka_preprocessing_native.py | 5c5ce9369491ca169c4fe06e4695b6363640afcb |
| config/preprocessing.conf | aed4571799b49dc78b69c3d16808d8bc9ca9dd10 |
| third_party/gnu-regex/build.json | fc93485e1a37f05c3aa3af2737896f4da1d33b27 |
| docs/UCHAR_ACCEPTANCE.md | edeabf36e40872fed09ea5a93e15336c4ec95cc6 |

Of the 293 effective source hashes in the previous TC154 audit, 292 match.
The one changed file is the documented TC154 test-only continuation runner
`scripts/anka_uchar_runtime.py`; it is not used by PP136 or the regex
native adapter.

[scripts/audit-anka110-pp136-workspace.py](../scripts/audit-anka110-pp136-workspace.py)
uses the existing native adapter, then instruments only its generated
native C: tag the exact `take` allocation call sites, differentiate
`slice` callers, and observe the sole `flush` workspace rewind. Every
successful allocation is charged with its actual eight-byte alignment;
reclaimed intervals are subtracted. Per-site live counts sum to the
actual arena offset less the 512-byte initial state. Per-site counts
at the global high-water mark sum to that reported mark. Cumulative
allocated minus reclaimed bytes equal the final arena charge. The
profiler's allocation-record stack is bounded by selected workspace
geometry and is host diagnostic metadata, not guest workspace.

Each of 146 profile/unit executions compared the instrumented and
uninstrumented PP136 result exactly (status, work, sites, high-water,
output and full location/name maps on success; partial byte hash and
observed map/name counters also checked on refusal). No partial source
is submitted to the compilers. All 47 default-profile outcomes match
TC154; the other 46 units' outcomes, work and byte identities are
unchanged at each larger-workspace selection. Original TC154 audit
evidence remains unmodified.

## Workspace measurements

| Workspace selection | Location records selected | PP136 status | Peak workspace bytes | Produced bytes |
| ---: | ---: | --- | ---: | ---: |
| 32 MiB | 262,144 | 14 (workspace) | 33,554,376 | 512,749 partial |
| 64 MiB | 262,144 | 25 (location map) | 51,786,184 | 1,009,390 partial |
| 96 MiB | 262,144 | 25 (same refusal) | 51,786,184 | 1,009,390 partial |
| 64 MiB | 393,216 | 0 | 51,786,184 | 1,111,669 complete |
| 64 MiB | 524,288 | 0 | 51,786,184 | 1,111,669 complete |
| 96 MiB | 524,288 | 0 | 51,786,184 | 1,111,669 complete |

All successful selections have the same exact effective-source SHA-256
`38190d6db6dfa5307576b2f06c19ba3b0330ea9875ae35b3fcf0214ca7859c12`,
full location-map and logical-name hashes. They use 21,374,135 semantic
steps, 292,955 records (18,749,120 bytes at the current 64-byte record
geometry), and 875 logical-name bytes. The first refusal was precisely
a 120-byte token clone in `substitute` (`n=slice(a,0)`), with only 56
workspace bytes remaining, at lib/regcomp.c:1112. It is not a division
failure or stalled preprocessor. The next refusal at full default map
occupancy (262,144) is at lib/regexec.c:3591.

The complete run reaches 51,786,184 bytes (49.39 MiB) high-water and
finishes with 33,057,896 bytes (31.53 MiB) retained in the arena.
It allocates 112,881,544 bytes cumulatively, of which 79,824,160 bytes
are reclaimed across 505 rewinds. Neither cumulative allocation nor
the final bump offset is a live-object reachability measurement.

### What occupies the peak

Measured on the complete 64 MiB / 393,216-record run. Source line numbers
refer to the pinned `ankapp.c`.

| Allocation origin | At global peak (bytes) | Still retained at end (bytes) |
| --- | ---: | ---: |
| node (127), token records | 10,286,760 | 10,286,760 |
| file line slice (1874) | 10,206,840 | 10,623,360 |
| substitute argument slice (1075) | 7,076,760 | 1,453,800 |
| other clone calls (151) | 7,072,320 | 1,563,600 |
| addhide (286) | 6,573,008 | 1,254,160 |
| ppnormalize offset map (356) | 4,205,584 | 4,205,584 |
| substitute argument prescan slice (1058) | 2,280,720 | 458,400 |
| file directive argument slice (1894) | 1,572,240 | 1,574,040 |
| flush working-list slice (1838) | 829,920 | 0 |
| other allocations and initial state | 1,682,032 | 1,638,192 |
| **Total** | **51,786,184** | **33,057,896** |

The implementation has a bump arena, a per-member lex cache, and one
scratch rewind in `flush`. `file` clones lines before the active-branch
test and allocates directive copies and a full configured conditional
frame array on each include entry. Unlike expansion scratch, those
allocations are outside the flush checkpoint. The retained normalized
offset map uses eight bytes for every input-byte position. Macro
expansion constructs further token clones and linked hide-set nodes;
the flush rewind reclaims most of these but directive allocations can
remain until translation-unit teardown. Original cached tokens and
macro definitions may be legitimately live, and some copied lines
provide persistent macro names, parameters or replacement tokens.
The entire final arena cannot be treated as garbage.

**Recommendation:** preserve PP136 and TH141 semantics. Avoid a broad
arena rewrite on the nano critical path solely to meet the historical
32 MiB profile. Later, formalize a lifetime-aware redesign: persistent
lex/cache and macro storage versus scoped directive/expansion scratch;
ownership of token text, physical/logical origins and hide sets;
non-escaping frame and list release; exact output/map equivalence on
admitted inputs, refusal atomicity, cumulative fuel and protection.
Reclaiming lines or maps by blindly moving the bump checkpoint would
risk stale macro/cache references. No lifetime change is made here.

## Service profile and adjacent capacity checks

Do not simply raise every limit. A 64 MiB workspace / 393,216-record
diagnostic selection (24 MiB map backing) leaves 15,322,680 bytes of
workspace and 100,261 location records above the measured complete
workload. It does not change checked-in defaults.

The current service selects an initial 65,536-byte output reservation,
doubles only on the authorized full-output refusal, and limits its
maximum to the page-rounded service-source policy minus the envelope
(current 4 MiB). It carries semantic and guest dispatch fuel across
all attempts. Native diagnostic replay of this sequence gave:

| Output capacity (bytes) | Status | Semantic steps |
| ---: | ---: | ---: |
| 65,536 | 7 | 683,930 |
| 131,072 | 7 | 6,333,902 |
| 262,144 | 7 | 6,548,180 |
| 524,288 | 7 | 13,636,172 |
| 1,048,576 | 7 | 21,233,591 |
| 2,097,152 | 0 | 21,374,135 |
| **Total** | | **69,809,910** |

The sixth attempt returns exactly the direct run's source, locations
and logical names. This fits the unchanged 100,000,000 semantic-step
allowance; 30,190,090 remain. Actual guest dispatch use is unmeasured
and must not be inferred from native semantic steps.

The source-derived conservative maximum transient quote follows
`source_bundle/storage.rs`, `machine_geometry`, exact bundle and
manifest geometry, the manifest-anchor maximum tool size, and service
maximum output capacity. Its map term charges one guest backing plus
three construction/ingress copies. The existing large service profile
has 268,435,456 transient bytes; these are planning estimates only:

| Workspace / location records | Maximum quoted transient bytes | Headroom (bytes) |
| --- | ---: | ---: |
| 64 MiB / 393,216 | 218,722,128 | 49,713,328 |
| 64 MiB / 524,288 | 252,276,560 | 16,158,896 |
| 96 MiB / 524,288 | 285,830,995 | -17,395,539 |

The 96 MiB profile is unnecessary and would exceed that transient
allowance even before consideration of owner/global headroom. The
64 MiB / 393,216 selection is preferable for these particular pinned
inputs, but real guest storage preflight must check exact current
charges and retained/owner/global quotas. Guest placement, sealed
source/map admission, link/storage and instruction-fuel acceptance
remain separate. No default policy or quota has been changed.

## Next actual C blocker

The complete effective translation unit requires 1,111,677 bytes
including the 8-byte compiler input envelope. The independent native
audit and application-source policies are both 1,048,576 by default.
Both correctly refuse before compiler execution. An explicit separate
diagnostic with 2 MiB for both source policies (all other compiler
policy values unchanged) runs both actual C compiler sources on exactly
those effective bytes. The PP bundle retains its own original
compiler-policy receipt; this is a separate diagnostic stage, not
combined protected admission.

Both AnkaCC paths stop at effective-source byte 24,881, line 1441:

    unsigned can_be_null : 1;

TH141 identifies the original source as nano-9.3 lib/regex.h:446:

    unsigned __REPB_PREFIX(can_be_null) : 1;

Both status values are 10. The existing minimized scalar_bitfield
probe produces 10/10 again; an otherwise identical ordinary-field
control (only `:1` removed) succeeds in both with identical AOM
hashes. Thus bit-fields are now the first confirmed language blocker
in the full regex unit, rather than only a minimized future gap.
Recommended next Kleis work: bit-field storage-unit geometry and
signedness, masks and checked read/modify/write, non-addressable field
semantics, layout/copy/ABI and pointer-cell isolation, configurable
resource policy and both producer paths. The full regex unit has not
compiled. No downstream blockers beyond this site are established.

## Reproduction and evidence

Supply the pinned nano archive in the existing distfiles directory.
The commands below are native diagnostics only; no Cargo invocation.

```sh
cd "$HOME/git/cee/anka"
mkdir -p target/pp136-workspace
python3 scripts/audit-anka110-pp136-workspace.py \
  --archives-dir third_party/distfiles \
  --workspace-bytes 67108864 --workspace-bytes 100663296 \
  --output target/pp136-workspace/regex-all.json

ANKA_PP_LOCATION_RECORDS=524288 \
python3 scripts/audit-anka110-pp136-workspace.py \
  --archives-dir third_party/distfiles --unit lib/regex.c \
  --workspace-bytes 67108864 --workspace-bytes 100663296 \
  --storage-profile config/compiler-storage-large.conf \
  --output target/pp136-workspace/regex-map.json

ANKA_PP_LOCATION_RECORDS=393216 \
ANKA_REGEX_AUDIT_COMPILER_SOURCE_BYTES=2097152 \
python3 scripts/audit-anka110-pp136-workspace.py \
  --archives-dir third_party/distfiles --unit lib/regex.c \
  --workspace-bytes 67108864 --service-growth \
  --compiler-run-config docs/pp136-workspace/diagnostic-compiler-run.conf \
  --storage-profile config/compiler-storage-large.conf \
  --output target/pp136-workspace/regex-service.json
```

The archived diagnostic compiler profile is evidence, not a new installed
default. All profiles are selected explicitly, including any overrides.
The historical receipt identity is verified before new profiles execute.

Evidence: [all 47-unit sweep](pp136-workspace/regex-all.json),
[map boundary](pp136-workspace/regex-map.json),
[service growth and full-unit compiler diagnostic](pp136-workspace/regex-service.json),
[minimized controls](pp136-workspace/bitfield-control.json).
Existing [PP136 tests](pp136-workspace/preprocessing-tests.log) (21)
and [regex audit tests](pp136-workspace/regex-tests.log) (17) also passed.
Both use native C adapters. Earlier exact compiler fixed-point acceptance
is unchanged; no new guest fixed-point or full regression was run.
