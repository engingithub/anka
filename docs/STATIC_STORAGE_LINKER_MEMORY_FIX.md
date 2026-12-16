# TC140 ABI-2 producer: selected linker memory

Checkpoint: 2026-12-15. The supplied laptop excerpt completes the exact CC2
fixed point, then compiles the protected producer successfully: 157,396 source
bytes, 1,922,536 AOM bytes, exit/error zero. `RebuildService::new` fails while
linking that producer with `Link(Placement(OutOfMemory))`, before compiling the
first ABI-2 source case. The test ends after 320.34 seconds. This is a placement
capacity failure, not an infinite loop or exhausted dispatch allowance.

## Measured cause

The transport reserves three times the total input for scratch. This is both
guest type-comparison workspace and output storage; the image's eventual size
does not replace that live requirement. The old physical pool was 7 MiB.

| Simultaneously placed object | Logical bytes | Page-rounded bytes |
|---|---:|---:|
| Native-measured linker code | 157,480 | 159,744 |
| Control, one descriptor and `main` | 168 | 4,096 |
| Protected producer AOM | 1,922,536 | 1,925,120 |
| Scratch, three times AOM size | 5,767,608 | 5,771,264 |
| Total | | **7,860,224** |

The pool provided 7,340,032 bytes, a **520,192-byte shortfall**. The virtual end,
including the fixed control address, stack and trap, is 8,011,776 bytes. The old
8 MiB virtual ceiling barely fits this artifact and would fail as it grows.
Stack and trap backing are outside the physical placement pool and must fit
inside RAM as well.

## Correction

`config/linker-memory.conf` selects complete application and compiler-producer
transport profiles. Set `ANKA_LINKER_MEMORY_CONFIG` to another complete file to
override them. Keys are unsigned decimal bytes; all geometry is page-aligned,
positive and representable. Unknown, missing, duplicate, overflowing or
incompatible settings fail. No retry silently increases a selected allowance.

| Setting | Application default | Producer default |
|---|---:|---:|
| `ram_bytes` | 16 MiB | 32 MiB |
| `virtual_bytes` | 8 MiB | 32 MiB |
| `placement_base` | 65,536 | 65,536 |
| `placement_bytes` | 7 MiB | 24 MiB |
| `stack_bytes` | 16 KiB | 16 KiB |

Each setting has the `application_` or `producer_` prefix. The control address,
page size and one-page trap are ABI/architecture values. Module and image
admission still use the existing compiler/link profiles; larger transport RAM
does not enlarge an application's authority or admitted artifact size.

Before creating transport objects, the runner checks each page-rounded input,
scratch, code, controls, virtual end and stack/trap backing. For a retained
publication Fabric it also reserves room for a distinct sealed result image
and the two launch pages. A selected physical pool cannot overlap the existing
private heap. Application publication keeps that heap's current placement;
a larger pool must be placed outside it and backed by sufficient RAM.

The shared-service consumer reads the memory selection once, charges the
selected RAM in its transient reservation, and passes the same selection into
execution. Error paths retain the existing exact refund/cleanup obligations.
Debug output reports the selected profile and required layout. Resource denial
names the setting and requested/available bytes before guest dispatch.

The current 4 MiB producer-output and 2 MiB linker-code ceilings require
18,878,464 placed bytes with one module and controls. The new 24 MiB pool leaves
6,287,360 bytes of headroom at those ceilings. This is explicit finite policy,
not a promise that every future workload fits.

## Verification and continuation

Executed here: **27 focused tests passed** (5 memory-policy/geometry, 11 TC140
native compiler/linker, 11 native entry/linker tests), plus shell/Python syntax
checks and full-source native preflight. The native producer remains exactly
1,922,536 AOM bytes and 1,770,464 linked bytes, entry zero, 211 functions. The
measured layout is recorded in [the preflight](STATIC_STORAGE_PREFLIGHT.json).
These are host diagnostics, not Rust or guest acceptance. No Rust build/test was
run here. The existing TC140 formal witnesses are unchanged; this resource-policy
correction does not constitute a new formal verification run.

The older overlay-consistency script had a stale constructor anchor: the
supplied baseline already uses `RebuildService::new_with_storage`. Its check now
requires that current call. No service-construction behavior changes for this
correction. [Test and source identities](STATIC_STORAGE_LINKER_MEMORY_FIX.json)
keep this diagnostic update distinct from Rust acceptance.

The supplied Rust tests check the exact old-pool refusal, page-rounding and
virtual boundaries, publication headroom, invalid settings, quota scaling,
private-heap exclusion, real boot/placement under smaller and larger selections,
and a valid 2 MiB protected AOM through the real guest linker. That last fixture
crosses both former physical and virtual limits without rebuilding CC2. The
consumer tests retain actual quota, publication, execution and refund checks.

Apply this changed-files ZIP on top of the prior TC140 implementation and entry
correction. Resume with the existing build cache:

```sh
unzip -o "$HOME/Downloads/anka110-static-storage-linker-memory-fix.zip" \
  -d /Users/enginatik/git/cee/anka &&
cd /Users/enginatik/git/cee/anka &&
touch src/lib.rs &&
bash scripts/check-anka110-static-storage-runtime.sh --resume-abi2
```

This runs affected native diagnostics and measured geometry, an incremental
Rust build, focused memory/consumer and loader/publication checks, then ABI-2
guest acceptance and the full ordinary library suite. It skips the separate
Stage-3 guest suite. `--linker-memory-only` stops after memory/storage/consumer
checks; `--abi2-only` performs the focused checks and ABI-2 without the full
library sweep. Preserve `CARGO_TARGET_DIR` if your existing cache uses another
directory. The `touch` invalidates stale crate fingerprints without deleting
dependencies or the cache.

Subsequent laptop evidence: all seven memory tests, two storage tests,
85 consumer tests, 13 loader tests and 23 publication tests pass. ABI-2 service
acceptance passes in 3,547.45 seconds. The ordinary suite has 2,453 passes,
six failures and 40 ignored tests. The [next correction](STATIC_STORAGE_REGRESSION_FIX.md)
addresses those six stale fixture/assertion failures and skips another ABI-2 run.
[All eight focused laptop checks now pass](STATIC_STORAGE_REGRESSION_ACCEPTANCE.md),
closing all six failures. The later [final acceptance](STATIC_STORAGE_ACCEPTANCE.md)
also records the dedicated Stage-3 pass in 288.34 seconds. Both guest paths are
accepted; the earlier full-suite and focused rerun results remain distinct.
