# GF130-R1: minimal protected guest file bindings

Implementation delivered 2026-12-07 (America/Chicago). **The final laptop runtime
gate passed, and the developer confirmed merge to main on 2026-12-08.** Evidence:
102 Python/native checks; 152 positive / 152 hostile GF130 witnesses; 13 GF130
and 23 FS129 Rust tests; three subprocess checks; full release suite 2,304 passed,
zero failed, 24 ignored. The separately selected ABI-2 service regression was
ignored, not executed. [Final acceptance](ACCEPTANCE.md#guest-files-runtime-accepted).
[FT131-R1](FILE_TOOLS_RUNTIME.md) now provides accepted and merged cat/wc clients;
[DR132-R1](DIRECTORIES_RUNTIME.md) adds runtime-accepted directory operations.

## Historical delivery and repair notes

The pending labels below describe the earlier attempts, superseded by the final
acceptance above.

The first GF130-R1 laptop run passed the formal gate and all 100 Python/native
checks, then stopped during Rust compilation with E0603: the guest binding used
the existing private `ordinary_file::component` validator. The repair makes that
pure syntax validator crate-visible, retaining its exact validation rules and all
authority checks. That first attempt did not reach Rust runtime tests.

The second laptop run compiled successfully and ran nine GF130 tests: one passed
and eight failed. The guest witness stopped in CC_B at the prototype-only
`int q47(int bu);` declaration; seven bridge tests stopped during fixture setup
because their agent 100 replaced the cleanup worker's registered agent. The
repair keeps Stage-3 file argument parsing inside its existing recursive parser,
removes the unsupported declaration, and gives the fixture a fresh agent from
`next_agent`. ABI-2 retains its separate bounded parser. Worker authentication,
protection and resource limits are unchanged. A new native seed-syntax guard
rejects prototype-only declarations in the Stage-3 bootstrap source. The repaired
Rust gate, later regressions, subprocess witness and full suite still need the
laptop run below. No Rust was run for this repair.

The third laptop attempt compiled Rust and completed the CC2 fixed point. Seven
of nine GF130 tests passed. The real guest test then stopped at
`Preprocess(PreprocessorRejected(8))`: its angle includes were outside the current
quoted, exact-member preprocessor profile. The pointer-cell test exposed a real
bridge defect: heap bounds/ownership validation alone allowed a file write to
copy a cell containing protected pointer kind.

The 2026-12-08 buffer repair uses the supplied headers' exact quoted bundle names
and runs the native demo checks through the actual preprocessor bodies before
both protected compiler profiles. It adds a file-specific tag-overlap preflight
for heap and local buffers in both directions, before any byte transfer or
backend operation. Partial overlaps and stale pointer kind are refused; zero/EOF
reads still need no buffer access, and short reads check only their actual prefix.
New laptop Rust regressions cover these boundaries. Delivery validation passed
102 Python/native checks. At that delivery, Rust and real guest acceptance were
pending; no Rust compilation or tests were run in the delivery environment.

The fourth laptop attempt passed all 102 Python/native checks, the GF130 formal
gate (152 positive / 152 hostile), and 11 of 12 focused Rust tests. All local/heap
pointer-cell boundary regressions passed. The real guest now preprocesses and
compiles, but its lifecycle ends with `ProtectionFault`: the bounded application's
outer syscall allowlist omitted file syscalls 26/27/28, so it refused the first
file call before dispatch to the existing service.

The runner repair admits those calls only for an exact current file binding
(process slot/generation, context, domain, opaque scope and staging reservation).
It keeps the socket profile separate and retains all operation-level checks.
A new Rust regression traverses the outer dispatcher and exercises both admission
and refusal, including revocation handling. Delivery validation passed 35 Python
gate-runner and six native compiler/preprocessor checks. The updated Rust gate,
real guest lifecycle, later regressions and full suite remain laptop-pending;
no Rust compilation or tests were run for this repair.

This implements the second item in the [agreed sequence](ORDINARY_FILES_ROADMAP.md#agreed-immediate-sequence):
actual protected guest C creates a file, writes `Anka64\n`, closes, reopens and
reads it. A second invocation compiles and runs a read-only guest against the
retained store. Host Rust provisions the empty namespace and delegates the exact
file capability; it does not perform the guest's lifecycle on its behalf.

## Scope and authority

The trusted development runner attaches a binding to the exact new child before
its first instruction. It selects one FS129 store, one component name, read/write/
create rights, and an evidence verifier. The guest receives neither a host path
nor permission to select a different file. The scope and open handle are opaque
protected values with exact process generation, execution context and domain.

The command requires `--lab-authority`. Its synthetic verifier is deliberately
limited to this development witness. A production trust-anchor adapter, remote
file transport, general directories, multiple guest clients and thread scheduling
are not implemented here. Existing identities, installation selections, boot
state and OF128 stores are not modified or automatically converted.

The bounded application runner permits file syscall dispatch only while this
exact binding is current. This does not authorize any individual file operation:
the bridge still checks the saved trap, opaque carrier, buffer, rights and current
backend evidence. An unbound guest and a socket-profile guest do not inherit file
dispatch merely because the kernel supports it. Close remains available after
backend authority revocation so delegated resources can be released.

Without a current file or directory binding, syscalls 26/27/28 terminate the
bounded guest with `ProtectionFault` before bridge dispatch. The bridge's null/-1
fallback is not the bounded runner's contract. A TC133 follow-up laptop run on
2026-12-09 reached the previously ignored ABI-2 service probe and exposed its
stale normal-return expectation. The corrected probe tests all three unbound
calls independently, with a normal-exit control, repeated execution and storage
refund checks. A focused Rust test traverses the outer dispatcher for each call.
The final `test-output-division.txt.zip` confirms seven native checks, both
bounded-runner Rust tests, and complete ABI-2 C5 execution passed. All three
unbound calls faulted as required on both executions, while the normal-exit
control succeeded. [Final evidence](DIVISION_REMAINDER_RUNTIME.md#final-focused-laptop-acceptance).
The accepted bound-file lifecycle and dispatch policy are unchanged.

## Minimal C interface

Include `"/include/anka/file.h"` from the explicitly supplied source bundle;
the demo also supplies `"/include/stdlib.h"`. These are bundle member names,
not host filesystem paths. Angle includes and configurable authorized include
search paths are [planned preprocessing work](C_COMPILER_CONVERGENCE.md#authorized-header-resolution).
This is an Anka protected interface, not ISO `stdio` or
a POSIX descriptor interface. The compiler recognizes two intrinsics because
at GF130 delivery, two protected pointers plus a count exceeded the ordinary
four-register call ABI. TC134 extends ordinary protected calls to R0–R7; the
existing file intrinsics retain their established bridge and tests.
Both Stage-3 protected output and ABI-2 recognize them; raw output refuses them.

| C expression | Meaning |
|---|---|
| `anka_file_scope()` | Obtain the explicitly supplied scope, or null if absent. |
| `anka_file_create(scope)` | Exclusively create the selected file, then open it. Existing files are refused. |
| `anka_file_open(scope)` | Open the selected existing file and pin its current snapshot. |
| `anka_file_io(5, handle, bytes, count)` | Write a positive bounded plain-byte prefix at the handle cursor. |
| `anka_file_io(4, handle, bytes, count)` | Read a bounded prefix from the pinned snapshot. |
| `anka_file_close(handle)` | Close the backend handle and invalidate every local alias. |
| `anka_file_io(7, scope, 0, 0)` | Observe the retained uncertain mutation's exact outcome; never reissue it. |
| `anka_file_result(field)` | Read one field of the last file result without changing it. |

The reference intrinsic is `anka_file_ref(op, scope)`; operations 0/1/2 back the
first three helpers. Reference operations return a protected `void *` or null.
I/O returns the transferred count (zero for close) or `-1`. The header documents
numeric operations and fields without requiring unsupported enum declarations
or macro expansion. Named read/write helpers and richer errors can evolve with
the subsequent bounded-reader/tool work.

| Result field | Value |
|---|---|
| 0: status | 0 OK; 1 authority/buffer protection; 2 malformed/range; 3 bridge busy; 4 conflict; 5 capacity; 6 backend; 7 uncertain |
| 1: effect | 0 no file-content publication; 1 committed; 2 unknown |
| 2: count | Exact transferred byte count |
| 3: EOF | 1 only for a successful positive read at snapshot end |
| 4: revision | Pinned read revision or known mutation result revision |
| 5: request | Retained FS129 mutation identity, when applicable |

Query results before another file operation replaces them. A create can commit
and then fail to open: null does not mean creation was rolled back. Check effect
and request. A post-submission error keeps an unknown effect and blocks another
mutation. Outcome observation may settle a recorded commit; pending/poisoned
state remains refused. Preserve the store after uncertainty. No automatic retry,
implicit recovery, regrant or fresh request is performed by the bridge.

## Protected representation and synchronous custody

An opaque registry record has an authentic slot/generation but **no addressable
backing**. Typed pointer moves and typed local/heap cells preserve its kind.
Scalar bits cannot mint it. Pointer arithmetic and byte dereference fail; its
metadata cannot be serialized into an ordinary file. Reusing a slot advances its
generation and cannot revive an old alias. Backend handles also retain FS129
session/actor binding. Closing invalidates aliases even after authority revocation.

Syscalls 26/27/28 implement reference/I/O/result operations. Reference and I/O
receive an owned protected trap image, with the scope/handle in R2/R3. I/O uses
R4/R5 for the byte buffer and scalar R6 for count. Reference return R0/R1 receives
protected kind only through the exact one-use event reply. Scalar result queries
never mint pointer kind. No compiler-wide calling convention is enlarged.

This first binding admits one scope and one open handle per private guest runner.
The FS129 backend remains configurable and multi-handle; this bridge does not
expose all of it. Its transfer ceiling comes from the immutable FS129 profile's
`window`. Guest staging and transient copy capacity are charged to the existing
heap owner before allocation. Registry slots and nonwrapping generations use the
existing configured protected-pointer registry. Exhaustion refuses admission.

Each operation holds exclusive kernel custody synchronously. No guest scheduler,
thread or asynchronous device can modify the captured range during backend I/O.
Reads validate the actual returned prefix, preserve its suffix and reject
protected pointer cells; writes capture a stable plain-byte prefix. FS129 checks
current evidence before disclosure/publication and retains its snapshot, conflict,
work and durability rules. A zero read or positive EOF read needs no buffer
dereference but still requires an authorized live file operation. Zero read is
not EOF. Zero-length writes are refused.

File transfer examines the actual protected kind metadata, including stale tags,
rather than guessing pointer values from payload bits. Heap checks cover every
overlapping 16-byte shadow cell; local checks cover the corresponding protected
cell ranges. A null/cleared cell has no pointer kind. Ordinary scalar stores retain
their existing tag-erasure semantics, but a file read cannot erase kind as a side
effect of accepting its destination. The current local check scans the retained
cell map; indexing/optimization is separate work.

Exit, fault and runner teardown close the open handle, retire opaque values,
scrub staging and destroy custody before refunding its host-storage charge.
Uncertain durable mutations survive in the backend. There is no outstanding
asynchronous guest buffer to reclaim in this synchronous slice. Concurrent guest
buffer leasing/cancellation and a timed network protocol require later work.

GF130's abstract carrier and eight-byte finite witness window are specification
fixtures, not literal VM layouts. This refinement uses protected pointer kind,
the existing FS129 `Handle`, an immutable selected transfer window and exclusive
kernel custody. It exposes sequential reads/writes, close and exact outcome
observation. Positioned reads, multiple guest handles, truncate, unlink and
guest-directed reclamation remain outside this minimal C interface.

## Laptop acceptance and retained demonstration

Run from the checkout after applying the packet:

```bash
bash scripts/check-anka110-guest-files-runtime.sh --rust &&
CARGO_TARGET_DIR="$PWD/target/guest-files-build" \
  cargo test --release --lib -- --test-threads=1
```

The gate runs the formal contract, native compiler regressions, GF130 bridge/
guest tests, FS129 regressions, the real ABI-2 service/compiler regression, the
binary build and three subprocess tests. Temporary stores are independent of
installed state. The ABI-2 service test verifies the new file traps deny absent
delegation; the delegated lifecycle witness runs Stage-3 protected guest output.

For a separately retained demonstration, choose a **new, nonexistent** directory:

```bash
target/guest-files-build/release/anka guest-files-demo exercise \
  --directory target/guest-files-demo-01 \
  --profile config/ordinary-file-snapshots.conf --lab-authority

target/guest-files-build/release/anka guest-files-demo read \
  --directory target/guest-files-demo-01 \
  --profile config/ordinary-file-snapshots.conf --lab-authority
```

The demo needs `window >= 16` and at least two version slots; reopen requires the
exact provisioned profile. It compiles the current guest compiler and C source
using the existing Rust executable; it never invokes Cargo. The C sources are
[`file_lifecycle.c`](../userspace/bin/file_lifecycle.c) and
[`file_readback.c`](../userspace/bin/file_readback.c). PASS is printed only after
the real guest exits successfully and returns exactly seven expected bytes.
Repeated `exercise` refuses an existing directory. Preserve a failed store and
logs; do not restart an uncertain mutation as a new exercise.

Supplied-capability cat/wc and the directory baseline have subsequently passed
focused runtime acceptance. Shell navigation and redirection remain open.


## FT131-R1 clients of this bridge

The original GF130-R1 lifecycle is laptop accepted and merged. The same runner
now also compiles and executes guest `cat` and byte/newline `wc`, binding only
READ|LOOKUP to the retained selected file. See [file tools](FILE_TOOLS_RUNTIME.md)
for exact output behavior, bounds and the separate laptop runtime gate. The
bridge, snapshot service and handle representation are unchanged.

## DR132-R1 directory-backed guest files

[Directory runtime](DIRECTORIES_RUNTIME.md) adds a separate explicit binding for
namespace trees. It reuses the protected file traps and FS129 byte/version service;
existing single-file bindings keep their semantics. Directory lookup supplies an
opaque file scope which existing open/read/write/close and unchanged cat/wc can use.
Only one file or directory binding may be attached to a guest. Exact process
admission, buffer-kind checks, uncertain outcomes and teardown are preserved.
DR132 Rust/runtime acceptance passed on the laptop; see
[the complete focused results](ACCEPTANCE.md#directories-runtime-accepted).
