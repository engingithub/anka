# TC135 integration follow-through

**Current-format note, 2026-12-13:** this accepted TC135 record describes its
original 1,088-byte request. TC137 is now merged and requires profile 3/1,152
bytes, source/execution policy and ATY1 version 2. See
[current implementation and acceptance](TYPES_INTEGERS_RUNTIME.md). Historical
sizes and test measurements below are retained as evidence of the earlier change.

2026-12-12. Based on `Archive(20261212-212723).zip`, after the developer confirmed
that TC135 merged into `main`. This follow-up corrects concrete integration gaps
in the merged implementation. It does not replace the earlier structures work.

**Subsequent correction, 2026-12-12:** the laptop run reached 2,399 passed,
one failed and 29 ignored. The remaining failure exposed an obsolete-profile
fixture. [The current-request correction](COMPILER_REQUEST_CURRENT.md) removes
acceptance of those request formats throughout the path. Its 157 native checks,
73 positive / 73 hostile integration witnesses and full laptop acceptance now
pass: 2,400 library tests, zero failures, and ten explicit guest tests.
[Final evidence](STRUCTURES_WORK_STATUS.md#final-laptop-acceptance).

## Changes and checks

| Contract | Concrete correction | Checks now covered by passing laptop acceptance |
|---|---|---|
| Preserve the selected bootstrap budget | `BootstrapTables` retains the caller's byte limit. Adding or replacing structure tables cannot restore the global maximum. | Exact page-rounded limit, one byte short, second extension, unchanged default geometry. |
| Bind selected policy throughout transport | The ABI-2 loader records the exact policy used for profile 2. Its sealed publication profile includes all compiler and runtime settings. Stage-3 evidence now includes these same runtime settings. | Changed geometry and unchanged geometry with changed runtime budget both refuse publication. |
| Revalidate consumers | Retry pins, epoch refresh, publication, receipt reads and downstream ABI-2 linking/execution/storage use the selected-policy check. Module consumers reject mismatched selected policies. Stage-3 binding, module validation and linked publication/execution also compare their retained Fabric policy. | Denial leaves epoch, candidate and output bytes intact; restoring the exact selection permits continued use. Mixed-profile linking refuses before allocating staging. |
| Reserve the complete copy peak | Read the authorized descriptor directly from Fabric memory. Reserve decoded leaves, payload, tags and the replacement map before allocating the layout. An owner-bound scope guard returns scratch on every error and success. | Exact scratch boundary, malformed late leaf, nested reservation refusal, repeated failure/refund, checked arithmetic overflow. |
| Charge retained tracking | Include record-vector capacity and initialization-vector capacities in `tracked_bytes`. Stage a replacement record vector before committing growth. Scratch accounts for its coexistence with retained records. | Registration refusal preserves payload; retiring frames releases roots and permits repeated capacity reuse. |
| Simultaneous stack and identity peaks | Keep complete-stack and registry preflight before frame writes. Select call depth and live-local limits through structures policy; size application and compiler registries from those selections. | Independent pending-local/depth boundaries, parent-plus-child stack exhaustion without mutation, larger paid registries. |
| Real guest nesting | Add nested structure recursion and an escaped deepest-frame member to the existing shared guest cases. | Both Stage-3 and ABI-2 run every case twice; now 13 cases per path. Native compilation/linking of all 13 already passes. |

The original integration patch changed no instruction encoding, public pointer
payload, C lowering, workspace-directory format or structure syscall number.
The subsequent current-request migration removes obsolete request parsing from
the ABI-2 compiler; it does not add new C syntax. No default resource allowance
is increased.

## Policy propagation

The 1,088-byte ABI-2 request still carries its five geometry words at 128–132;
its remaining extension words stay zero. Trusted loader state captures the full
selection, independently of guest bytes. Publication serializes a versioned
13-word policy: schema version; object, frame, array, shape and nesting bounds;
compiler stack bytes; tracking object/byte and scratch bounds; call depth;
application and compiler live-local limits. Every publication requires this
selected-policy evidence. The former three-word unbound profile is rejected.
Modules compiled under different selected policies require rebuilding together.

Stage-3's coordinator profile extension is version 3 and contains the same
policy binding plus its existing table counts. This changes provenance evidence,
not the emitted program ABI. Existing stored evidence is not silently upgraded.
A policy change requires a new matching compilation/publication.

`ANKA_STRUCTURES_CONFIG` remains the single configuration-file selector. The new
optional keys have the existing behavior as their defaults:

| Key | Default | Meaning |
|---|---:|---|
| `call_depth` | 128 | Exclusive call/return and active-frame depth bound; applies to live and saved protected contexts. |
| `application_live_locals` | 4,096 | Simultaneous local identities, including the pending frame, in the protected application envelope. |
| `compiler_live_locals` | 16,384 | Corresponding allowance for an admitted ABI-2 compiler. |

Older version-1 files may omit these three keys and retain those defaults. New
explicit zero, negative, malformed, repeated or overflowing selections fail.
The checked-in file lists all three. The defaults for every pre-existing key
remain unchanged.

The application heap constructor reserves at least its selected local count
and enough scopes for its selected depth. Direct compiler registries reserve
one selected compiler allowance plus the existing shared heap allowance; the
service reserves two. Registry byte quotas and validated registry capacity
bounds still apply. Selecting a larger count does not grant memory or bypass a
failed reservation. Explicitly smaller test registries retain their intentional
exhaustion behavior. Per-manifest admission bounds remain a separate existing
profile; these settings govern *simultaneously live* frames and locals, not the
number of declarations accepted in an individual manifest.

## Accounting boundary

An aggregate operation holds the Fabric exclusively. Consequently one aggregate
scratch reservation is live per Fabric even when several guest processes are
scheduled. The guard binds that reservation to the authenticated core context;
a nested operation cannot replace it. Temporary vectors are dropped before the
reservation is returned, including after descriptor rejection or a late copy
failure. Descriptor bytes add zero temporary allocation because they remain in
the already authorized Fabric backing; the decoded layout owns its leaf vector.
All fallible validation and staging precedes destination payload/tag mutation.

Retained tracking is global across that Fabric's processes. Its charge includes
both vector capacities and the metadata records. Pruning a retired frame drops
its initialization vector; capacity retained by the record vector stays charged.
Growth stages a replacement so an allocation/capacity refusal cannot leave an
oversized live vector. The global subsystem bound is checked as
`tracked_bytes + scratch_bytes`, with checked arithmetic and one scratch holder.
Existing payload, registry, heap-shadow and compiler host-storage accounting
remain separate and are not counted as refunds from this subsystem.

The sparse map uses a conservative node allowance derived from key/value sizes,
with room for 16 entries, 32 pointer-sized fields and a header per potential
entry plus a split node. The current [Rust B-tree node implementation](https://doc.rust-lang.org/src/alloc/collections/btree/node.rs.html)
has 11 entry slots and 12 child edges. This allowance must be reviewed when the
standard-library container implementation changes. It is not an allocator RSS
measurement or a proof of arbitrary future allocator internals. Tracking/scratch
are bounded host-emulator storage, not new guest `malloc` charges. Enlarging a
policy cannot bypass pointer authority or payload quotas.

## Delivery evidence and completed acceptance

Executed here: **155 native tests in 14 suites, all passed**. These execute the
actual native C compiler/linker bodies, the complete bootstrap input and gate
runner tests. They include all 13 exact structures guest sources in both compiler
profiles. The log is `STRUCTURES_INTEGRATION_NATIVE.log`.

No Rust build, Rust test or guest execution was run here during delivery.
Subsequent laptop execution passed the full library and all selected guests.
The later current-request correction revised the transport contract and passed
all 73 integration witnesses and 73 hostile disproofs. The original 167/167
structures results remain the earlier formal baseline. Runtime acceptance and
formal models are separate evidence, not an automatic proof of Rust refinement.

Run the focused correction checks first if desired:

```bash
bash scripts/check-anka110-structures-closure.sh --focused
```

To repeat the complete acceptance in one command:

```bash
bash scripts/check-anka110-structures-closure.sh --full
```

`--full` runs native diagnostics and watchdog checks, the **complete release
library suite**, the explicit TC135 and TC134 ignored guests, and the retained
C3.1, C3.2, workspace-retry, C3.3, C3.4 and C3.5 ignored guests. It preserves the existing build cache, policy
overrides and debug logs, and stops at the first failed command. It does not
raise timeouts or retry a failed test. `--native` runs no Rust commands.

The laptop completed that acceptance across the successful non-Rust prefix and
`--resume-rust` continuation; all 15 Rust commands exited zero. Function
pointers, aggregate parameters/results by value and broad userspace modernization
remain separate work.
