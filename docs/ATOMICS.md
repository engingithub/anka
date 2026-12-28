# Protected atomics before threads

**Kleis R4.1 · proposed Anka64 contract for Rust and C23.** This specification can advance independently of TC165, GNU nano and [thread scheduling](THREADS.md). TH08 integrates spawn, join and locking. Runtime support, ISA encodings, object features and target changes require separate acceptance.

Read the [AT02–AT04 scalar contract](AT02-AT04.md) first, then the [AT06 typed-pointer contract](AT06.md). Both reuse AT01 authority, typed storage and AT05 ordering. R4 defines semantic operations only. The assumed arbitration point and trusted metadata snapshots still need an implementation refinement.

See the [AT07 Petri-net analysis with four Graph Editor screenshots](AT07.md) for the shutdown starvation witness and bounded interference experiment.

R4.1 corrects five positional Boolean arguments in AT02 and AT03. In Kleis, a bare identifier followed by a single equals sign at the start of an argument denotes a named field. Write `ac_write(k,(a=c))` to pass an equality proposition. AT04 uses the same scalar commit path. All R4 case names, expected outcomes and counts are retained. Run `--suite new` to repeat the three scalar suites and then check the three AT06 suites.

## Run on the development laptop

From the Anka root, use Python 3.8+, Bash, Git and the installed Kleis CLI with Z3.

```bash
bash scripts/check-atomics.sh
# Only the 310 R4 additions, scalar stage followed by typed pointers
bash scripts/check-atomics.sh --suite new
# For a focused replay
KLEIS_TIMEOUT_SECS=1800 bash scripts/check-atomics.sh --suite trace
```

The default timeout is 900 seconds per Kleis invocation. Set `KLEIS_BIN` and `KLEIS_ROOT` to override the executable and the checkout containing `stdlib/prelude.kleis`. The runner recognizes `~/.cargo/bin/kleis` and `~/git/cee/kleis`. The default results directory is `target/atomics-kleis-acceptance/<run>`. Set `ATOMICS_LOG_DIR` to a fresh path for a caller-managed run. A focused replay covers only the selected suite.

| Suite | Expected checks | Model | Cases |
| --- | ---: | --- | --- |
| authority | 37 | [AT01 spatial and descriptor rules](../theories/at01_authority.kleis) | [R1 inventory](../theories/at01_checks.kleis) |
| fabric | 35 | [AT01.2 current grant and mapping](../theories/at01_fabric_core.kleis) | [Fabric](../theories/at01_fabric.kleis) |
| heap | 47 | [AT01.1 private heap and leases](../theories/at01_heap_core.kleis) | [Heap](../theories/at01_heap.kleis) |
| order | 13 | [AT05 orders and read-from](../theories/at05_sc_core.kleis) | [Order](../theories/at05_sc.kleis) |
| trace | 43 | [AT05 execution](../theories/at05_execution_core.kleis) | [Execution](../theories/at05_execution.kleis) |
| net | 15 | [AT07 Petri net](../theories/at07_net_core.kleis) | [Reachability and firing](../theories/at07_net.kleis) |
| load | 52 | [AT02 scalar operations](../theories/at02_scalar_core.kleis) | [Load, store and exchange](../theories/at02_scalar.kleis) |
| cas | 45 | [AT03 common commit](../theories/at02_commit_core.kleis) | [Compare and swap](../theories/at03_compare.kleis) |
| rmw | 90 | [AT04 scalar computation](../theories/at02_scalar_core.kleis) | [Arithmetic and bitwise](../theories/at04_rmw.kleis) |
| values | 31 | [AT06 validity](../theories/at06_value_core.kleis) | [Representation](../theories/at06_values.kleis) |
| pointer | 70 | [AT06 cell transition](../theories/at06_pointer_core.kleis) | [Pointer operations](../theories/at06_pointer.kleis) |
| address | 22 | [AT06 checked movement](../theories/at06_value_core.kleis) | [Address operations](../theories/at06_address.kleis) |

A complete R4.1 run requires 500 positive results and 500 matching disproofs. The full run includes 190 R3 cases. The `new` selection runs 187 scalar cases and then 123 pointer cases. In either combined run a scalar failure skips the pointer stage. The `scalar` and `typed` selections replay one stage. Single suite names in the table are also accepted. A focused run cannot certify the complete revision.

The [R4 inventory](../scripts/atomics-r4-cases.json) pins the new names in source order. The net suite also runs the [state explorer](../scripts/explore-atomics.py) and checks all four saved projections. The [runner](../scripts/check-atomics.sh) checks each core, suite and generated negative file. It compares named results with the [R2 inventory](../scripts/atomics-r2-cases.json) and [AT07 additions](../scripts/atomics-at07-cases.json), negates each entire assertion including quantifiers, and requires an explicit Z3 disproof for every negation. Unknown outcomes, parse errors, timeouts, unexpected status or changed inputs fail the run. Logs record source and executable hashes, Git HEAD, selected suites, generated negations and per-command results. The counts describe the acceptance criteria. Keep the laptop run as evidence.

## What R2 adds

### AT01.2 · current authority

[Anka's permission bits](../src/anka64/state.rs) give READ, WRITE and ATOMIC the values 1, 2 and 8. The existing generic Atomic request checks ATOMIC and the [legacy precommit path](../src/anka64/fabric.rs) requires a write payload. Protected loads need their own read-only path. At issue and again at the linearization point, select one current capability in the requesting domain. A load needs mask 9, a store 10 and every read-modify-write needs 11, including an unsuccessful CAS. These are required subsets. Reject undefined bits, split grants, a sealed object and noncoherent or device mappings.

`af_access` binds domain, object, object generation, grant epoch, span, translation and route to a single grant and map. `af_bound` additionally binds the descriptor's narrowed view, row rights, resolved offset, requested kind and actual storage class. The two R1 permission inputs are derived here. Epoch is a proposed grant revocation stamp. On replacement or revocation, invalidate the old witness without wrapping its stamp. Current row lookup, reliable epoch issuance, authenticity, coherent snapshot acquisition and trusted storage classification remain runtime obligations. In particular, a null pointer cell keeps its reservation after its live tag clears.

### AT01.1 · private heap and Arc

The generic Fabric path excludes private heap storage. Preserve that exclusion. [Private heap validation](../src/anka64/fabric/heap/cells.rs) checks the owner, CPU, reservation, extent, initialization and current backing. R2 uses a **private** grant witness with an explicit atomic right. The new witness must come from protected heap policy. Ordinary RW rights alone cannot create it. Keep private objects out of public capability and placement tables.

A private object uses object generation zero in this profile. The normalized allocation identity and its slot generation are nonzero. The latter observes the current 32-bit slot ceiling. Heap owner and reservation fields stand for exact trusted identities. Physical initialization covers the whole extent, including padding. The logical view excludes padding. A load or RMW additionally needs readable operand bytes. A full store may initialize the word. The caller must update initialization tracking on successful stores.

1. `ah_begin` combines admission with one pin under a caller-selected budget. Use a fresh registry ticket and preserve its request, descriptor, owner, row and mapping.
2. `ah_close` bars new tickets. [TC107](../theories/anka107_pointer_concurrency.kleis) permits retained tickets to drain during closing. Recheck the exact binding and current grant. A revoked operation has no operand effects.
3. `ah_end` consumes a terminal success, fault or confirmed cancellation exactly once. Pending cancellation holds the pin. A stale completion cannot release a peer's pin. The permit is internal to the same transition and cannot be cached.
4. Retire only after all CPU and DMA pins drain. Scrub before reuse and refuse generation wrap. For [TC162](TC162-realloc.md) R2 conservatively refuses replacement while pinned. A prepared, authorized, copied replacement publishes a fresh identity. On refusal the original remains current. TC162 owns staging, transfer of initialized bytes and kinds, cleanup and accounting.

The model follows one ticket with aggregate peer counts. The registry must establish freshness, unique consumption, truthful ownership and a serialized snapshot. No test fabricates a public heap mapping to access an Arc counter. Future implementation must charge registry rows, reservations and scratch against configurable limits before issue, and retain charges until terminal cleanup.

### AT05 · value-level reference execution

Start with two disjoint 64-bit scalar words X and Y, each initialized at rank zero. `ax_step` consumes the next event of a CPU, interrupt handler or coherent device stream. Valid steps increment a shared rank and one stream sequence. A hardware fence occupies a rank and leaves both words intact. A read returns the current word with its writer rank. A successful CAS, exchange or arithmetic RMW returns the observed word and publishes at one rank. A failed comparison reads and advances the order while retaining the old value and writer. A fault preserves the operand state and produces no old value. The rank budget is an input to the model. Trace exhaustion must be reported separately from guest faults in a future harness.

The schedules check predecessor and successor states explicitly, including ordinary payload publication through fences, store buffering, conflicting increments, a CAS retry after interference, an interrupt and a coherent DMA completion. A separate rank projection covers independent readers observing independent writes. DMA events represent externally authorized completed reads or writes on coherent **shared** storage. Neither DMA submission nor interrupt entry supplies a fence. The private heap CAS example binds X to one designated CPU counter and combines terminal disposal with the memory decision. It uses separate private traces. Its CAS operands are immutable inputs from the instruction snapshot.

This is a finite reference model for whole scalar words under sequential consistency. The ordinary-data examples assume synchronization. Actual coherent classification, source-language race freedom, arbitrary address aliasing, narrow and overlapping operations, typed pointer values, register effects, preemption rules, compiler barriers, and progress still require independent evidence. [AT07](AT07.md) explores indivisible whole-word updates, a coherent DMA read, one interrupt and shutdown under contention. There are 75 cycles consistent with weak fairness that can prevent the allocation from draining. AT08 must compare MCPUR, MCPUR2 and standalone QEMU. Keep Rust atomic target features disabled pending AT09.

## Why a separate instruction family

At Anka 9cc3190 both [manifest admission](../src/anka64/pointer_frames.rs) and [protected execution](../src/anka64/core.rs) reject raw XCHG. Preserve both checks. [Fabric](../src/anka64/fabric.rs) executes the legacy exchange after precommit and invalidates overlapping pointer kinds. Its precommit discipline is reusable. Its untyped write effects are unsuitable for a protected pointer exchange. Likewise anka-qemu b4d2529 maps XCHG to an eight-byte AF_ATOMIC in `qemu/overlay/target/anka64/memory.c.inc`.

Use distinct protected semantic operations. Reject unknown operation, width, kind, register shape or missing ISA feature at admission and defensively at execution. Snapshot address, expected and desired operands before writing any destination. Reserve pair registers and reject illegal result overlap. Define encodings, feature negotiation, disassembly and fault precedence before implementation.

## Architectural gates

| Gate | Required behavior and evidence |
| --- | --- |
| AT01 | Validate authority and aligned spans below. Refine trusted inputs against actual descriptors, translation and storage metadata. |
| AT01.1 | Validate private heap grants, pinned completion, replacement and reuse against the registry. |
| AT01.2 | Refine domain authority, permission bits, generation and span checks against Fabric. |
| AT02 | Load observes one value. Store publishes once. Exchange returns the old value and publishes once. Check byte order, narrow zero extension, truncation and unchanged neighbors. |
| AT03 | Strong CAS returns observed old value and success. Update exactly on equality. Mismatch is a completed read with no write, tag change or write notification. Weak may initially use strong. Check success, mismatch, operand aliasing and precommit faults separately. |
| AT04 | Return old value for modular add/sub, AND, OR, XOR, NAND and signed/unsigned min/max. Check extrema and overflow for each width. Permit reviewed lock-free CAS loops for derived operations. |
| AT05 | Establish the reference order below, including fences, compiler motion and visibility of ordinary data. Check publication, store buffering, independent readers and conflicting RMWs. |
| AT06 | Define typed pointer transport, equality, null, lifetime, provenance-preserving address operations and ABI layout. Verify tag and payload as a unit. |
| AT07 | Model two cores, interrupts, DMA, cancellation, retirement and reuse as Petri nets. Check no torn observations, stale commit, duplicate completion or lost update. Separate safety from progress under stated arbitration assumptions. |
| AT08 | Run the same positive and fault vectors on MCPUR, MCPUR2 and QEMU. Compare normalized traces and permitted outcomes, then demonstrate system-wide lock-free progress and [per-request drain under contention](AT07.md#at08-acceptance-under-recurring-contention) separately. |
| AT09 | Validate compiler mappings and linked Rust programs before changing the target. Check C23 independently against the same machine operations. |

## AT01 resolution and authority

Use the [TC107 allocation predicates](../theories/anka107_pointer_metadata.kleis) and [typed storage rule](../theories/anka107_pointer_kind_abi.kleis). The existing restricted access predicate stays unchanged. The proposal takes allocation-relative positions and object-relative allocation bases. Check the whole nonempty allocation inside one object, the operand inside its narrowed view and a representable exclusive end. Require natural alignment of the resolved object offset and translated backing address. A narrowed view cannot borrow its parent's spare bytes. Do not split a request across mappings, grants or independently committed transactions.

| Operation | Descriptor rights | Fabric gate |
| --- | --- | --- |
| Load | Read | Atomic and read |
| Store | Write | Atomic and write |
| Exchange, CAS and other RMW | Read and write, even on mismatch | Atomic, read and write |

The atomic grant is independent. The model's Fabric decision includes the applicable data permissions, one current object and generation, exact translation, backing bounds, sealed-object policy and precommit checks. A store must never expose old bytes. A load must never take the legacy write path. Initially exclude MMIO and noncoherent mappings.

Scalar widths are 1, 2, 4 and 8 bytes. Reserve a distinct 16-byte aligned protected pointer cell, including canonical untagged null. This requires trusted storage classification independent of a live tag. Reject scalar overlap with a reserved cell and any partial or inconsistent pointer view. Reservation, initialization, teardown and enforcement against ordinary writers and DMA are implementation obligations. This grants no integer 128-bit operations.

The R1 spatial predicate takes authenticity, Fabric admission, storage classification and translated address as inputs. R2 derives the grant decision and backing address from the selected snapshot. Bind them to the same request and current state at linearization. Use the [TC107 lifetime protocol](../theories/anka107_pointer_concurrency.kleis) to pin backing through terminal completion and revalidate revocation under arbitration. A rejected request has no operand effect, including destination, flags, bytes and tags. Fault and audit state may change. Never expose the old value on a fault.

## Reference order and progress

Assign each completed atomic or hardware fence one point in a total order consistent with program order. Reads observe the latest preceding write to that location or initialization. An RMW reads and conditionally publishes at one point. Order conflicting coherent device transactions and interrupt observations at the same boundary. Define completion and fence scope for asynchronous requests explicitly before accepting such mappings. Submission alone does not publish data.

Initially strengthen every valid Rust order to SeqCst and constrain compiler motion accordingly. Loads allow Relaxed, Acquire and SeqCst. Stores allow Relaxed, Release and SeqCst. RMW success allows all five orders. CAS failure allows the load orders independently of success. Fences exclude Relaxed. Keep compiler-only barriers distinct. Apply C23 source rules separately before strengthening, including its CAS failure constraints.

Require progress by some active contender under fair Fabric service even if another guest context stops. No guest mutex, sleeping helper or interrupt masking as the atomic implementation. Test stalled contenders and repeated interference. A serialized simulator transition alone proves no progress property.

## Cross-project acceptance

* **Anka** owns ISA and Fabric behavior. Publish vectors with initial registers, descriptor and grant generations, bytes, tags, event schedule, returned values, fault, final memory and commit sequence. Include revocation between preparation and commit and null-cell aliases.
* **anka-qemu** must route protected operations through equivalent authority checks and one Fabric transition. Compare traces at architectural boundaries without a host RAM shortcut.
* **anka-cranelift** must preserve typed pairs through intrinsic lowering, spills, calls and CAS retries. Resolve the 64-bit logical pointer versus 16-byte protected storage layout for arrays, aggregates, foreign calls and address comparison. Distinguish pointer equality from authority transfer. Never reconstruct authority from integer bits. Keep max-atomic-width at zero and atomic-cas disabled until all exposed widths, AtomicBool, AtomicPtr and fences pass, including lock-free progress. Test Arc clone, weak upgrade, last drop and publication, then rebuild gimli. Thread creation and parallel compilation remain separate.

### Native compiler audit at anka-cranelift 3a69f1b

The backend patch in `scripts/check-rs02.py` returns through `run_anka` before ordinary AOT dispatch. `compiler/rs02/driver.rs` emits synchronous modules, bypassing the asynchronous spawn in pinned Cranelift `src/driver/aot.rs`. However it constructs `ConcurrencyLimiter::new(0)`. In `src/concurrency_limiter.rs` that constructor unconditionally requests a jobserver helper and unwraps its result. Zero jobs still reach helper creation. Provide a synchronous lifecycle with no helper, including the finish path. Separately address the scoped compilation thread in pinned `rustc_interface/src/util.rs` with initial-stack sizing and compiler-state isolation. Verify both paths on a threadless guest before claiming a single-thread bootstrap.
