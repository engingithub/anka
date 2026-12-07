# TC126 configurable compiler-service storage

Status, 2026-12-06: laptop accepted; 39 positive Kleis witnesses, 39 explicit hostile
disproofs and 27 gate-runner regression tests passed. The production CLI build,
focused Rust checks, both real-service witnesses and the full release suite passed:
2,250 passed, zero failed, 23 ignored (320.07s). Merge to main is confirmed by the developer. TC125 unary minus is accepted and merged. This delivery does not
install a runtime or change any existing enrollment, boot grant or selection.

## Select a profile

Use the operator-facing rebuild command with a separately built development binary:

```bash
CARGO_TARGET_DIR="$PWD/target/compiler-storage-build" cargo build --release --bin anka
./target/compiler-storage-build/release/anka rebuild \
  --storage-profile config/compiler-storage-large.conf \
  --run userspace/bin/protected_pointer_probe.c
```

The existing development rebuild path constructs the guest tools once per
invocation. This is explicit compiler work; ordinary hosted boot still uses its
installed precompiled images. A program's exit status is its own result, not a
storage-profile acceptance test. Use the gate below for acceptance.

Without `--storage-profile`, rebuild uses the default column. The example file
selects the larger column. Values in files are decimal **bytes**, not MiB or host
RSS measurements (1 MiB = 1,048,576 bytes).

| Setting | Default | Larger example | Meaning |
|---|---:|---:|---|
| `compiler_owner_bytes` | 256 MiB | 256 MiB | Each admitted compiler process's accounted owner ceiling |
| `custodian_owner_bytes` | 256 MiB | 512 MiB | Shared service custodian: all retained and transient charges together |
| `retained_bytes` | 256 MiB | 384 MiB | Custodian retained-class ceiling |
| `transient_bytes` | 256 MiB | 256 MiB | Custodian transient-class ceiling |
| `global_bytes` | 512 MiB | 1 GiB | Shared registry ledger, including fixed metadata and every owner |

These are overlapping ceilings, **not preallocated partitions or reservations**.
For example, the larger profile cannot consume 384 MiB retained plus 256 MiB
transient simultaneously: their 640 MiB sum exceeds its 512 MiB custodian ceiling.
Compiler owners also compete for global headroom. No profile guarantees that
all admitted owners can reach their individual maxima concurrently.

A profile file is at most 4,096 UTF-8 bytes. It requires exactly these six keys,
each once: `version`, `compiler_owner_bytes`, `custodian_owner_bytes`,
`retained_bytes`, `transient_bytes`, `global_bytes`. Version must be `1`.
Blank lines and lines beginning with `#` are allowed. Other lines must be exact
`key=unsigned_decimal`, without whitespace around either side. Unknown, missing,
duplicate, malformed and overflowing values reject; no fallback replaces a bad file.

All five byte ceilings must be nonzero multiples of 4,096 and at most 4 GiB.
Each owner ceiling must fit the global ceiling; each class ceiling must fit the
custodian ceiling. Validation occurs before reading program inputs or bootstrapping
tools. Valid numbers do not guarantee a usable workload: the new realm must still
pay its actual fixed metadata and 70 MiB service-baseline charge, followed by its
tools and requested work. A small valid profile may therefore refuse construction.
The file is read once into a typed configuration. Later file edits do not change
a live service, account, receipt or attempt. Production does not select this
profile through test environment variables.

## Accounting and protection

The implementation extends the existing reservation ledger. Every request is
page-rounded with checked arithmetic and must fit its class, owner total and
global remainder before that reservation mutates counters or allocates backing.
Stale revision, closed owner, exhausted identity and full reservation-directory
checks remain mandatory. Ordinary guest heap allocations count as retained;
guests cannot choose a class, increase their allowance or create a new authority.

Retained charges include the service baseline, tool/source inputs, candidate and
published image custody, provenance and any staging charge that may transfer into
a retained receipt. Classification is deliberately conservative: a temporary
object is not automatically transient if its existing custody can become retained.
Transient charges cover explicitly scoped preprocessing/linker execution,
compiler capture, application machines and reports, frame/TCP operation guards,
and download/restart scratch. Compiler-capture transients belong to the producing
compiler account; that account is governed by its owner/global ceilings. The two
independent class ceilings apply to the shared custodian account.

The class is recorded in the authenticated reservation, not supplied on refund.
Closing an owner does not refund live retained or transient storage. Refunds use
the exact live token after the existing owner of the payload destroys/releases it;
duplicate or stale tokens cannot refund another allocation. Trusted payload-drop
ordering remains an implementation obligation, not something a byte counter can
prove. Existing RAII guards keep their cleanup order. A failed reservation changes
no ledger state; a larger operation may have already made separately charged
preparations, which its existing guards must release or retain appropriately.
There is no automatic quota increase, retry, receipt eviction or counter reset.

Profile-configured accounts return `StorageDenied` with the resource, storage
class, requested logical and rounded bytes, owner/class/global remaining bytes,
and current usage/limits. The first failing check is reported (owner, global,
then class); more than one ceiling can be insufficient. Older accounts retain
their existing `Capacity` error shape. A denial does not authorize execution or
invalidate a previously valid receipt.

## Scope and remaining limits

This is accounted service-storage configuration, not a general memory or durable
disk quota system. It does not resize the compiler's 32 MiB physical allocation
pool, its provenance arena or object table, the isolated application's 64 MiB
registry limit, source/output bounds, stack/frame/local limits, trace records,
work budgets or concurrent-job count. An increased storage profile can expose a
different existing limit; that limit still refuses. The four-GiB profile maximum
is a finite policy ceiling, not a promise of that much allocatable guest memory.

The explicit interface covers fresh `anka rebuild` services. Legacy stored
launch/restart realm construction keeps its existing configuration. This patch
does not introduce a boot-profile migration or change an installed binary.
Retained-artifact retirement, durable build-cache policy and coherent stack/frame/
local profiles remain separate Kleis-first tasks. Unlimited publication retention
is not solved by a larger quota. TC127 implements TC-6 scalar `>`/`>=`; laptop Rust acceptance passed; merge to main is confirmed by the developer.

## Validation on the laptop

```bash
bash scripts/check-anka110-storage-profiles.sh --rust &&
CARGO_TARGET_DIR="$PWD/target/compiler-storage-build" \
  cargo test --release --lib -- --test-threads=1
```

Without `--rust`, the script runs only the Python gate-runner regression and the
storage-profile Kleis pair. With it, the script also builds the development binary,
runs the focused profile/ledger/execution/storage/restart filters (including
transient-cap denial with receipt preservation and partial-report refund), explicitly runs
both ignored real-service witnesses, and checks CLI help. The default-profile C5
test retains the accepted TC125 test-lifetime boundary. The new larger-profile
witness compiles and runs TC124 and TC125 cases twice in **one** service, checks
rejections, preserved receipts and refunded transients, and never swaps realms to
make the larger-profile test pass. It passed on the laptop in 91.05s; the separate
default-profile C5 passed in 131.96s. The larger-profile final usage was
179,269,632 retained owner bytes, zero transient bytes and 256,787,664 global
bytes. These are accounted charges for this run, not host RSS or a performance
guarantee. Both witnesses ran explicitly despite being ignored by the full suite.

The Kleis model covers finite profile geometry, nonwrapping admission, all three
ceilings, immutable configuration, denied-state preservation and exact refund
premises. It does not prove Rust implementation equivalence, host allocation
success, call-site classification or payload destruction. The supplied Rust
witnesses have now passed for this tested implementation scope. Test counts from different revisions
or overlapping filters must not be added together.
