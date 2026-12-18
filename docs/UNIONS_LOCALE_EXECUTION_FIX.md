# TC142: preserve union initializer views and admit the boolean fault path

Prepared 2026-12-17 from `Archive(20261218-042921).zip` and the supplied
`test-output-anka110-unions-locale-bootstrap-fix.txt.zip`.

## Observed boundary

No additional `touch` is needed for the reported failure. The supplied command
already touched `src/lib.rs`; Cargo rebuilt in 18.44 seconds. The new active
CC_A arithmetic/full CC_B bootstrap check passed in 0.71 seconds. The first eight
focused checks passed and the shared linker was constructed successfully.

The original 32-case execution check completed in 53.69 seconds with six failing
cases, three in each compiler profile:

| Case | First failing boundary | Cause |
| --- | --- | --- |
| `invalid_bool` | Publication: `InvalidProtectedManifest` | The fault path emits `pread` with R12 as its protected base. Protected pairs begin only at R0, R2, R4, R6, R8 or R10. |
| `saved_pointee` | `pload`, Stage-3 PC `0x420` | Initializer pointer stores use the unguarded aggregate root. The ordinary write clears the union's typed-cell marker, and the store has no member guard through which to restore it. |
| `common_prefix` | `pload`, Stage-3 PC `0x4d0` | The same initializer defect prevents the otherwise permitted common-prefix pointer load. |

The pointee tests fail while loading the union's pointer cell, before the saved
pointee is dereferenced. This evidence does not implicate pointee lifetime
checking or justify relaxing common-prefix checks. Selected log excerpts and
input hashes are retained with this correction.

## Lowering correction

Both Stage-3 and ABI-2 now use a legal R6:R7 null pair on the invalid-boolean
branch. Values zero and one skip the fault path; other byte representations
reach the existing checked pointer-read fault. No new opcode or validator
exception is introduced.

The internal initializer contract now passes a **saved protected view slot**,
rather than an aggregate object slot:

- `qsgdecl` passes its already-saved root pointer into `qsginit`.
- `quinit` derives the selected member view, initializes that alternative and
  returns its saved pointer slot. Designated and positional initializers retain
  this slot when recursively initializing nested members and arrays.
- `qsgput` reloads that view before storing. A typed pointer store therefore
  reaches the existing `commit_union_write` with the complete ancestry intact.
- Aggregate-expression initialization also reloads the saved view. Offsets become
  relative to the selected member when crossing a union. The old duplicate
  member-selection call on designated initializers is removed.

Fabric, pointer-cell invalidation, active-member enforcement, common-initial-
sequence checking, lifetime rules and resource profiles are unchanged. The
pointer value written into a member keeps its own provenance; a pointer *to the
member* keeps the member guard and is rejected after an incompatible switch.

## Verification and continuation

The native acceptance selection passes **216 Python/C checks**. Both real C
emitters and the guest C linker regenerate **46 fixtures**: the original cases
plus valid boolean representations, nested/nonzero-offset initializers, pointer
arrays, a saved member alias and an access outside the common initial sequence.
The existing TC140 execution fixtures regenerate without byte changes.

Full native compiler-source preflight passes: Stage-3 bootstrap code is 566,184
bytes; the ABI-2 protected image is 1,899,512 bytes. Compiler admission still ends
at 4,063,232 below the selected 4,194,304-byte input-pool boundary. Configuration
values were not increased. See [verification](UNIONS_LOCALE_EXECUTION_FIX.json)
and [native output](UNIONS_LOCALE_EXECUTION_FIX_NATIVE.log).

A new focused Rust test validates every emitted module through the actual
`ValidatedPointerModule` constructor before the execution test constructs its
shared linker. This tests the admission boundary that native linking did not
cover. The runner verifies this ordering. Execution still requires fresh
instances, exact expected results, and preserved receipts.

Rust compilation and protected execution were **not run here**. Apply the ZIP
at the repository root, then run:

```sh
bash scripts/check-anka110-unions-locale-runtime.sh --focused-only
```

This builds, checks the seed prerequisite, and runs eleven focused checks,
including module admission, all 46 TC142 cases and the TC140 execution cases.
It does not rerun the expensive guest fixed point. After it passes, continue
with `--guest-only`, then `--full-regression`. Keep logs with the source revision;
TC142 is not yet recorded as fully accepted.

The unrelated DMA-13 Kleis generation-width correction is not included or
overwritten by this ZIP.
