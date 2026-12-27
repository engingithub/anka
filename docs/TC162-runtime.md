# TC162 protected realloc runtime

This patch targets Anka `6ee9992ae1f94d660c8605dc5493e2c57ea0c7ed`. The four
[TC162 R2.1 specification](TC162-realloc.md) files are preserved. Its 111
examples and their negations concern the model. Runtime acceptance requires
separate laptop evidence.

## Protected boundary

The target header declares `void *realloc(void *, unsigned long)`. Anka's
`size_t` is unsigned long. Stage-3 and ABI-2 recognize this direct intrinsic
like malloc/free. Each compiler applies the ordinary protected void-pointer
assignment rules, saves the typed base in a frame slot before evaluating the
count, then reloads it. The count is an integer converted to a 64-bit word.
Only canonical null or an authenticated pointer can enter the pointer slot.
There is no addressable realloc function symbol. The preprocessor and linker
use their existing include, declaration and typed call machinery. The test
corpus includes nested calls and a declaration mismatch across modules.
No protected call format, admission rule, fixed-point comparison or compiler
service syscall permission changes.

The following Anka application traps use one owned saved syscall image.
R0 selects the operation. R1 is the requested logical size. R2 and R3
together carry a protected pointer, or untagged zero for null.

| Operation | R0 | R2 and R3 | R4 | R5 |
|---|---:|---|---:|---:|
| C realloc | 39 | Base or null | 0 | 0 |
| Exact layout resize | 39 | Live base | Original size | Original alignment |
| Exact layout allocation | 40 | Null | 0 | Requested alignment |

The reply replaces R0 and R1 with a tagged result or null. R2 is 0 on
success, 1 on refusal, or 2 for an invalid argument. R3 and the old argument
tag are cleared. Malformed register kinds or forged pointer words fault.
C observes the pointer. A null base with zero size returns null. A non-null
base with zero size returns null and retains the source. Every successful
positive request uses a fresh identity even when the size is unchanged.

The cross-project reference is [anka-cranelift RS03.1](https://github.com/engingithub/anka-cranelift/blob/6efc83b15e9dfec04ccb1d9ce7d04714377bf7af/docs/RS03.1.md#L344-L350).
RS03 implements fixed-size allocation. These traps implement the Anka side
of its future layout binding. The kernel records the logical alignment at
allocation, checks both original layout fields on resize and requires both
rounded layouts to fit signed transport. A future Rust allocator must issue
the layout traps and retain the old allocation on refusal. The Rust backend
and its allocator symbols are unchanged. The direct Rust tests here enter
the Anka kernel through protected events. No Rust guest codegen claim is made.

## Replacement and cleanup

The live source must be the owner's writable root at offset zero. A separate
page reservation covers the replacement at peak usage, including an independent
cleanup record. The kernel checks process mappings and capabilities. Fabric
checks current custody, revision, fresh object identity, exclusion, outstanding
work and physically disjoint ranges. Refusals before copying cancel the
unattached reservation. Monotonic identity and revision counters can advance
on cancellation. Payload, old authority and reservation balances are preserved.

Only complete aligned 16-byte pointer cells in the shorter prefix carry
shadow authority. Their payload words, token and active guard must agree.
A stale complete token causes refusal. A partial cell keeps just its retained
bytes. The new tail and padding are zeroed with empty shadow. Rust must still
treat newly grown storage as uninitialized. Self-references keep the old
identity and become stale. TC162 conservatively refuses an allocation with
tracked union history because copying bytes cannot reconstruct active members.

Staging writes directly into exclusive unpublished backing with zero transient
payload scratch. The bounded Fabric footprint includes fixed plan storage.
Without yielding, the commit publishes the replacement, puts the old lifetime
into Closing, queues its existing job, then writes the one-use reply. The
existing Undertaker retires, begins scrub, clears bytes and shadow in bounded
chunks and releases the old rounded charge once. Clean alone gives no refund.
Fenced recovery and stale or duplicate receipts use the existing worker rules.

## Configuration

The application runner reads decimal values when creating a new application.
The registry and service keep their existing independent compiler settings.

| Environment variable | Application default |
|---|---:|
| ANKA_APP_HEAP_OWNER_BYTES | 1048576 ordinary, 16777216 outbound |
| ANKA_APP_HEAP_RETAINED_BYTES | owner limit |
| ANKA_APP_HEAP_TRANSIENT_BYTES | owner limit |
| ANKA_APP_HEAP_GLOBAL_BYTES | 67108864 including fixed infrastructure |
| ANKA_APP_HEAP_POOL_BYTES | 2097152 |
| ANKA_APP_HEAP_CLEANUP | 512 |
| ANKA_APP_HEAP_CLAIMS | 512 |
| ANKA_APP_HEAP_OWNER_CLAIMS | 128 |
| ANKA_APP_HEAP_MAX_ALIGN | 4096 |

Owner and class limits are positive page multiples. Each class must fit
the owner limit, which must fit the global limit. Classes share owner
headroom. The pool must fit the actual application memory map starting at
0x800000 and pass placement checks. Limits on metadata, process memory,
claims, slots and jobs can bind first. The supported alignment ceiling
is a power of two through 4096. Values below 16 refuse C replacements.
The page size (4096), maximum scrub chunk (4096) and shadow width (16)
follow R2.1. Use the normal compiler profiles, including
`ANKA_COMPILER_STORAGE_CONFIG`, to select compiler resource limits.

## Laptop acceptance

Run `bash scripts/check-anka110-realloc-runtime.sh --all` after installation.
The downloaded runner also installs the patch and archives the evidence.
Use its `--install-only` mode to inspect the patch first.

* `--native` checks R2.1 and negations, native ankapp, Stage-3 and ABI-2
  object parity, ankald link parity, protected calls, casts and bootstrap
  storage. Native checks do not execute guest code.
* `--focused-only` runs the application heap suite including eight TC162
  tests, cleanup and recovery, TC144 admission and storage preflight.
* `--guest-only` requires byte-identical compiler AOM and linked compiler
  images from the existing witness, then 16 guest cases on both paths.
* `--all` runs the three groups above. It is the default.
* `--remaining` adds the TC160 and TC135 ignored guest checks, TC159
  predecessor chain and non-ignored library regression. The library suite
  includes the non-ignored TC162 unit tests.
* `--full-regression` runs both `--all` and `--remaining`.

The external runner records the base revision, file digests, logs and exit
status under `target/realloc-runtime-acceptance`. It never stages, commits
or pushes files. For iterative edits run the installed gate directly.
