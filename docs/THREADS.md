# Anka64 threads — proposed architecture and Kleis roadmap

**Status** · Design proposal for future work. No thread syscall, ABI extension, new Kleis proof or deadlock-freedom claim is introduced here. The [nano roadmap](NANO_MILESTONE_ROADMAP.md) remains independent.

**Design rule** · A thread owns its execution lifetime. The kernel tracks each allocation, grant, scope and outstanding operation independently. A thread can stop executing while the system still owes a result, a device completion or a scrub.

The first target is two schedulable contexts in one process on the sequentially consistent reference machine. Give each a private stack and a protected entry point. Allow an explicitly shared object and a single joiner. Model failure, contention and teardown before adding parallel hardware execution or a general threading library.

[Identities](#identity-and-authority) · [Lifecycle](#execution-and-lifetime-protocols) · [Petri nets](#kleis-verification-and-petri-nets) · [Acceptance properties](#acceptance-properties) · [Roadmap](#implementation-sequence-and-exit-criteria) · [Compiler agreement](#compiler-and-runtime-agreement)

## Starting point and project boundaries

Anka defines protection, instruction semantics, the ABI, runtime policy and acceptance. The source references below describe the TC162 working tree over Anka `6ee9992ae1f94d660c8605dc5493e2c57ea0c7ed`. The Cranelift review uses [`443d6c9db589`][cl]. These are review snapshots. Record fresh pins for any implementation.

| Existing mechanism | Reuse and remaining work |
|---|---|
| [ProcessKey and DelegationId](../src/anka64/state.rs), [process lifecycle](../src/anka64/os.rs) | Reuse incarnation-qualified lookup and exact completion matching. Split execution state from process resources. Today's process exit closes the process heap, retires frames and handles orphans. Calling that path on every thread exit would destroy surviving siblings' state. |
| [Scoped pointers](../src/anka64/scoped_pointers.rs), [heap ownership](../src/anka64/scoped_pointers/heap.rs) | Preserve per-scope validity and exhaustion rules. Today `AllocationOwner` binds a process key, context and domain. A sibling needs an explicit grant and an owner-aware access check. Removing the context check would grant too much. |
| [Protected events](../src/anka64/core.rs), [native waits](../src/anka64/os/native_events.rs) | Extend the saved image, one-use reply and bounded wait patterns to the exact waiting thread and operation. |
| [Multicore reference](../src/anka64/multicore.rs), [memory model](../theories/anka64_memory_model.kleis) | Start with interleaved, sequentially consistent commits. The existing scheduler model has CPU0, CPU1 and DMA0. Thread scheduling, preemption, memory ordering on hardware and fairness need their own arguments. |
| [TC162 replacement](TC162-runtime.md), [Kleis R2.1](TC162-realloc.md) | Reuse fresh publication, old-identity closure, retained charges and authenticated deferred cleanup. R2.1 models a serialized operation. Shared mutation during copy needs a new exclusion rule. |
| [Protected calls](CALLS_RUNTIME.md), [AOM](../src/anka64/aom.rs) | Anka Object Module describes code and metadata. Loading an admissible module and granting authority to start a thread are separate decisions. |

[anka-cranelift][cl] supplies lowering experiments, protected value fixtures and protocol models. [anka-qemu](https://github.com/engingithub/anka-qemu) is a differential execution target. A host thread, a translated block, a guest thread and a physical execution agent each have different identities. No consumer may invent a weaker permission check.

## Identity and authority

The following keys describe required distinctions. Their encoding and widths remain open. A key locates a protected record. Possession of its integer fields never grants rights.

| Lifetime | Proposed identity | What invalidates it |
|---|---|---|
| Process | Existing `ProcessKey(slot, generation)` | Process termination closes admission. Slot reuse requires a fresh incarnation. |
| Thread | `ThreadKey(process, slot, generation)` | Exit closes execution. A retained result can still be collected for that incarnation. |
| Dispatch | `(ThreadKey, run_epoch, agent)` | Deschedule, migration or fencing ends that agent's right to execute the context. |
| Storage | Registry identity, allocation slot and generation, or canonical Fabric object lifetime | Closure denies new access. Movement can change placement while preserving logical identity. |
| Delegation | Issuer, recipient, protected grant incarnation and parent lineage | Drop, revocation, transfer or expiry according to the grant's policy. |
| Stack or TLS | Thread incarnation and scope or local allocation incarnation | End of the relevant scope or thread. A still-live stack does not keep a returned frame alive. |
| Wait, I/O or cleanup | Thread or retained owner, operation ticket, target lifetime and relevant lease/version | Exactly one authenticated terminal transition or fenced handoff. |
| Optional authority group | Local group key and policy epoch | Group closure prevents new grants and dispatches under that epoch. |

Issue fresh identities without wraparound. Retire an exhausted slot or refuse admission. A delayed wake, join, DMA reply or worker receipt must never select a replacement occupant. A stale guest operation may be rejected while the original internal ticket still authorizes settlement of an old obligation.

### Example — one thread exits

A group owns buffer X at generation 42. Thread A holds a management grant, B and C each hold separate read grants. B has a pending read when it faults.

1. Stop B's dispatch and close B's grants. Preserve the outstanding read ticket under B's old identity.
2. Keep X at generation 42. A and C retain their original rights. B's replacement cannot receive the old reply.
3. Complete or conclusively cancel the read. Settle its pin exactly once even if nobody can receive the value.
4. Reclaim B's private storage when safe. Keep its exit result until collection or an authorized detach.
5. If A later closes X, deny new access through **all** grants to X. Reclaim its backing only after X's own obligations finish.

This example should become a three-thread composition check. A model with only a creator and one borrower cannot demonstrate the survival of an unrelated grant.

## Execution and lifetime protocols

### Spawn, run and stop

A process supplies the protection domain and resource accounts. A thread carries a program counter, registers and hidden pointer kinds, protected frames and call metadata, saved events, stack, thread-local storage (TLS), wait state and scheduler identity. Access to process services, globals, shared handles and entry data follows an explicit launch policy. Threads sharing a domain must still be distinguishable at every authority check, including fast paths and restored register images.

| Transition | Required effect |
|---|---|
| Reserve | Authenticate spawn and entry rights. Reserve a thread slot, private backing, frame and event capacity, scheduling and result records, cleanup work and any transfer slots before exposing the child. |
| Publish | Validate the admitted entry signature and argument grants. Atomically publish a runnable child, its initial rights and the caller's control handle. Failed spawn leaves no runnable child or lost parent grant. Cancel private reservations or retain attached cleanup debt. |
| Dispatch and suspend | At most one agent holds a current run permit. Save the complete protected image before another agent may resume it. Validate the incarnation, epoch and permissions again on return. Quarantine ambiguous ownership after a fault. |
| Park and resume | Bind the pending event and wait ticket to the exact incarnation. One terminal outcome consumes the ticket. A wake grants eligibility to run, never ownership of a lock. |
| Exit or fault | Close new dispatch, settle or transfer outstanding responsibilities, run permitted bounded TLS cleanup and publish one immutable result. A fault must have a kernel cleanup path independent of guest destructors. |
| Join or detach | Separate the rights to observe, collect, cancel, suspend and supervise. A single collection right selects one successful join or detach. Reject self-join and stale or duplicate collection. Detach relinquishes collection while execution may continue. |
| Reuse | Return a slot only after the old context cannot run, collection is resolved and every residual obligation has finished or moved to independently identified, charged custody. Issue a fresh generation. |

Model join arriving before and after exit, a dying joiner, simultaneous join and detach, owner death while holding a lock, and process shutdown during spawn. The initial profile uses cooperative cancellation at defined safe points. A cancellation request alone provides no evidence that a running thread stopped. For a scoped child, the scope cannot return, detach or transfer its obligation past the borrowed lifetime.

A process shutdown first closes its spawn gate, then fences and settles its members. Define last-thread exit, explicit process exit and supervisor death separately. Group revocation needs a bounded membership index and cleanup work proportional to outstanding obligations even when closing the admission gate takes one step. Keycloak may inform provisioning. Dispatch, revocation checks and recovery use local trusted records and must work offline.

### Sharing and memory lifetime

Every access checks current execution authority, a valid grant to this subject, the target lifetime, scope, direction, rights and bounds. Preserve protected tags, narrowed views and active union guards across spill, transfer and restoration. Revalidate cached grants, or prove that a fence prevents their later use.

| Operation | Contract |
|---|---|
| Borrow | Derive a bounded, expiring view. Enforce the selected read or exclusive-write policy. A scope return must exclude further use and drain outstanding access. Initially reject cross-thread stack escape. |
| Share | Create an independently revocable grant. Shared read/write access requires an explicit synchronization contract. A valid pointer alone does not prevent a data race. |
| Move | Close the sender's transferable rights and account for derived aliases, saved images and admitted work. Publish exclusive receiver authority at one commit point. Refuse when exclusivity cannot be established. Attenuation alone leaves the source usable. |
| Revoke | Specify whether the target is a single grant, its descendants, a group or the object itself. Preserve independent grants when revoking a branch. Require management authority to destroy the object. |

Separate **who pays**, **who can access** and **who can destroy**. Private allocations may close on thread exit. Process or group allocations survive the allocating thread. For a move, specify whether funding follows ownership and reserve any new charge before release of the old one. A library reference count can implement ownership policy only if all participating references and their synchronization are accounted for.

For the first implementation, refuse shared `realloc` while conflicting grants, waits or work remain. A future shared operation must establish exclusive mutation and a stable copy interval, then recheck authority and publish atomically. On refusal retain the old allocation and its contents. Success preserves only authenticated whole pointer cells within the retained prefix. Old aliases and self-references keep their old identity. Never redirect a waiter to replacement storage.

### Drain, reclaim and recover

Treat these as separate facts in the model, even where one implementation step establishes several.

1. **Close admission.** Deny new access and retain the old identity in a cleanup record.
2. **Drain.** Settle accepted CPU, DMA and wait operations using matching tickets and final evidence. Track required agent or translation invalidations. An ordinary memory-ordering fence alone cannot prove device cancellation.
3. **Retire.** Require current custody, no conflicting mappings and no outstanding use. A missing acknowledgement, lost worker or expired timer may require quarantine.
4. **Scrub.** Clear all rounded backing, pointer shadow and other protected metadata under a current worker lease. Fenced recovery invalidates stale snapshots and restarts untrusted progress.
5. **Release.** Confirm the full scrub and both placement returns, then refund exactly once. Record outstanding debt across failure. A timeout, a clean flag in isolation or an editor observation cannot return credits.

Only agents that could retain authority need acknowledgement if the implementation proves its holder tracking complete. Otherwise use a conservative fence. Preserve both safety and the cost of a permanently silent participant in the model.

### Synchronization and progress

Use a canonical wait key derived from the underlying storage lifetime, absolute byte offset and supported word width. Check alignment, range and wait or wake rights through each caller's view. Two authorized aliases of the same word must meet. Reuse of an address or slot must yield a distinct key.

The compare-and-park operation must serialize checking the expected value, registering the waiter and losing runnable status against wake, cancellation, timeout and object closure. A changed value returns without sleeping. A wake racing registration is either reflected in the condition check or finds the registered waiter under the documented protocol. Callers recheck their predicate after waking. Require exactly one disposition for each ticket, including when several events race.

[Protected atomics](ATOMICS.md) can proceed before thread creation. TH08 integrates that contract with the scheduler. Specify visibility at spawn, successful join, lock release/acquire and atomic publication. Start with sequential consistency. Define supported widths, alignment, read-modify-write atomicity, pointer-tag effects and compiler ordering before exposing language atomics. Waking alone supplies no implicit data publication guarantee. Model interrupts, callbacks, I/O and DMA even with one CPU.

Use a common order or all-or-nothing reservation for internal resources. A blocked job must release its worker. Reserve independent stack and completion capacity for progress under saturation. Model priority inversion separately, including bounded donation through wait chains and withdrawal on cancellation. No scheduler can guarantee freedom from arbitrary application lock cycles.

## Kleis verification and Petri nets

### What to reuse from anka-cranelift

The [Graph Editor collection][nets] pairs small, inspectable experiments with [guarded theories][theories] and [independent checkers][scripts]. Reuse the method and preserve the limits of each experiment.

| Example | Thread experiment to derive |
|---|---|
| [Kernel entry][entry] and [trap return][return] | Freeze, authenticate, validate, stage and publish a context. Change the binding after staging. Prove that a rejected return cannot resume a replacement thread. |
| [Migration admission][admit] and [recovery][recovery] | Close the gate with in-flight work. Withhold the final event, exhaust ordinary credits and verify that timeout retains the pin. Repeat with an independent retirement credit. |
| [Migration contention][contention] | Make two spawners acquire stack and slot in opposite orders. Preserve the circular wait as a negative control. Compare a uniform order and atomic reservation. |
| [Migration publication][publish] and [teardown handoff][handoff] | Race migration, exit and reset around publication. Prove unique run authority and one surviving cleanup owner on both sides of the decision. |
| [Teardown identity][identity] and [reclamation][reclaim] | Reuse the same slot and backing. Replay an old completion. Suppress one of two invalidation acknowledgements and forbid early release. |
| [Teardown quota][quota] and [service][service] | Hold A's debt indefinitely while B completes. Then keep A runnable while B wins every dispatch. Distinguish isolation, progress and starvation. |

Use three complementary representations for each slice.

1. **Guarded Kleis theory.** Define identities, arithmetic, authority, enabled transitions and effects once. State frame conditions for unrelated threads, grants and meters. Include invalid requests, proof obligations and deliberately false witnesses. Check the expected disproofs individually. Unknown, timeout and tool failure remain inconclusive.
2. **Kleis Graph Editor net.** Save a `petri_net` graph with stable component IDs, explicit initial tokens, unit arcs, named source and observation sink where appropriate. Record the mapping from concrete states to markings, omitted guards and environmental actions. Split finite identities into distinct places or enumerate their valuations in the checker. A single token for “some grant” cannot establish recipient identity.
3. **Independent exploration.** Adapt [the signed-arc reader and token firing code][reader]. Read the saved graph, validate components and arcs, explore enabled transitions from the initial marking and compare **both directions** of the labelled successor relation against the guarded model for each bounded configuration. Reject unsafe duplication, missing or extra edges, wrong outcomes and unreachable required actions. For a witness-only projection, check that each path lifts to the full model and run the completeness analysis on the full model.

Proposed Anka paths are `theories/threads/<case>.kleis`, `theories/threads/<case>_false_witnesses.kleis`, `theories/graph-editor/threads/<case>.kleis` and `scripts/threads/check_<case>.py`. Keep the models and review evidence under version control. These paths are planned deliverables.

For visual review, serve a copy of a saved net under the Kleis project's `examples/petri-nets/graph-editor/` directory, open `/static/graph_editor.html?domain=petri`, load the net, enable **Show component IDs** and choose **Simulate → Explore from start**. Inspect the marking immediately before each observation. Follow the [trap-entry walkthrough][trap] for the reference workflow. Include the saved graph and trace with any screenshot.

### Worked specification — a lost wake

Start with one waiter, one notifier, one live object and one synchronized condition word initially zero. The notifier publishes one and notifies exactly once. This small experiment combines publication and notification into a single abstract action. Later refine them into separate steps under the chosen synchronization discipline.

Each row consumes the input places and produces the output places. Unmentioned tokens persist. The initial marking is `{start}`.

| Transition | Inputs | Outputs |
|---|---|---|
| begin | start | ready, zero, notify_credit |
| register_if_zero | ready, zero | parked, zero |
| publish_first | ready, zero, notify_credit | ready, one |
| see_change | ready, one | changed |
| publish_to_waiter | parked, zero, notify_credit | parked, one, wake_ticket |
| resume | parked, one, wake_ticket | woken |
| observe_change | changed | observed |
| observe_wake | woken | observed |

The expected traces include `begin → publish_first → see_change` and `begin → register_if_zero → publish_to_waiter → resume`. Both must end with exactly one outcome and no outstanding ticket before observation. The self-loop on `zero` tests the value while registering the waiter.

**Required failing mutation.** Split registration into `read_zero` and an unconditional `park_later`. Let publication also run while the waiter is between them. The trace `begin → read_zero → publish_in_gap → park_later` leaves `{parked, one}` with no wake ticket and no notifier credit. The checker must report this deadlock. Adding a timeout to hide it invalidates this control.

Next add cancellation, an old ticket, object closure, a second waiter and a competing timeout. Model the fate of every losing event. A stale wake can discharge its own bookkeeping but must never resume a new occupant. Include a separate experiment where the environment never notifies.

### Acceptance properties

A green editor run alone cannot establish the properties below. Report them separately for finite workflows and repeating services.

| Property | Required analysis |
|---|---|
| **Workflow soundness** | For a one-source, one-sink workflow, check structural coverage, the option to reach completion from every reachable marking, proper completion with only the sink token, and no dead transitions. Reverse-search from the final marking. Check actual release and result obligations **before** observation. |
| **Deadlock freedom** | Enumerate all reachable nonterminal markings with no enabled transition. Classify completed outcomes, genuine internal deadlocks and dependencies on external evidence. Disable environmental events in separate runs. A stalled, quarantined job remains outstanding even when its containing service can run. |
| **Safety and boundedness** | Check one-safety for exclusive places, capacity bounds for counted places, unique dispatch and grant ownership, exact ticket consumption, no stale access and no partial publication. Use place invariants for conservation and explicit search for ordering. |
| **Livelock and starvation** | Inspect reachable strongly connected components, including cycles with exits. Search for an infinite execution that avoids a required outcome while other work advances. Save a prefix and repeating cycle. Distinguish continuous enablement from repeated enablement and state weak or strong fairness assumptions explicitly. |
| **Conditional progress** | Prove eventual service under the stated dispatch, evidence and recovery assumptions, or exhibit a counterexample. Bound response in scheduler steps only if the policy supplies a bound. Show safety under permanent silence separately. |
| **Composition** | Compose spawn, wait, transfer, exit and cleanup through the same finite accounts, queues, locks and workers. Check resource order, wait-for cycles, orphaned obligations and competition for the last credit. Separate passing component nets do not establish system progress. |

An observation sink closes a recorded experiment. It has no power to revoke a grant, acknowledge DMA, scrub memory or erase debt. Report success, refusal, fault and quarantine separately. For persistent schedulers define legal idle markings, allowed recurring cycles and per-request progress properties. A path to completion establishes possibility. Fair termination needs its own argument.

An exhaustive result applies only to the recorded finite model and assumptions. Report cutoffs, truncated search and solver uncertainty. General claims need a parametric proof, justified cutoff or induction over composition. Do not infer freedom from deadlock in arbitrary user programs.

### AT07 and shutdown progress

The [AT07 Petri-net analysis](AT07.md) gives TH08 a concrete regression case. After CPU A pins an allocation and admission closes, repeated bus acquisition and release by another requester can indefinitely delay A. The combined search found no nonterminal deadlock, yet 75 cycles admit that behavior under weak transition fairness. Scheduling A regularly cannot force a Fabric grant.

When composing TH06, TH08 and TH10, retain the outstanding ticket across suspension and migration. Record which core can complete it, which authority is current and when the request becomes eligible again. Show that handoff cannot discard its place in the arbitration policy or release its pin twice. The [AT08 replay plan](AT07.md#at08-acceptance-under-recurring-contention) separates admission, bypass, terminal completion and retirement. AT07 itself covers a single non-nested interrupt and no migration.

### Concrete obligations for the first checker

Use these as mathematical review criteria. The Kleis definitions must derive the predicates from protected state. Here `AG` means every reachable state, `EF` means some continuation eventually reaches the condition, and `AF` means all admitted continuations eventually do so.

| Obligation | Proposed predicate or graph check |
|---|---|
| Unique dispatch | For each thread incarnation, the sum of current run permits across agents is at most one. Every permit matches the active run epoch. |
| Ticket conservation | For each issued wait, count exactly one of pending, won by wake, won by cancellation, won by timeout or closed. Preserve the winning outcome in the trace after record reuse. |
| No premature release | Each release edge requires a closed gate, zero pins, all required invalidations, complete scrub and current return authority in its source state. Each job has at most one refund edge along a trace. |
| Option to complete | `AG EF observed` for a closed finite workflow, plus proper final marking and at least one reachable firing for each required transition. |
| No internal deadlock | Every reachable marking outside the declared terminal and environmental-wait sets has an enabled internal transition. For each excluded wait, name the supplying agent and rule out a circular dependency on the waiting service. |
| Progress per request | For every admitted ticket, under the recorded fairness and environmental assumptions, `AG(pending(ticket) → AF settled(ticket))`. Include cancellation and fault outcomes in settlement. A timeout retaining a physical pin can settle a guest wait while leaving a separate cleanup obligation. |

Use explicit reachability and cycle analysis for temporal properties when the selected Kleis fragment only checks state and step formulas. Do not translate an eventuality into a one-step implication. A repeating dispatch cycle that starves A while always leaving an exit to A can satisfy the option to complete and still violate progress.

### Capacity and failure matrix

For each independently metered resource, account in its own units. At every transition partition the selected capacity into free, reserved, live and retained cleanup amounts, counting each unit once. Treat reserved progress capacity as a separate pool or an explicitly identified subset. Include fixed tables and scratch storage in global accounting. Nested class usage is a subset of owner usage.

Configure thread and group counts, stack and TLS bytes, protected frame depth, saved events, grant and wait slots, pending operations, cleanup leases, worker stacks, reply credits, scheduler work and analysis budgets. Record defaults, minima, alignment, overflow behavior and the selected profile. Reserve cleanup and completion capacity before admitting work that can consume ordinary capacity. No fallback to an unbounded host queue.

Exercise a single slot, competing requests for the last slot, sufficient capacity, one unit short, a saturated counter, partial reservation failure and repeated reuse. Vary agent count, wake order, worker death and evidence availability independently. Add a mixed-order lock acquisition, lost wake, skipped generation comparison, duplicate refund, premature scrub and unfair worker as negative controls. Require the expected counterexample for each mutation.

## Implementation sequence and exit criteria

TH identifiers are local to this proposed thread track. Complete the model and its controls before implementing each corresponding runtime transition. Run contention analysis from the first finite pool onward.

| Stage | Deliverable | Evidence required to advance |
|---|---|---|
| TH01 | Thread identities and control rights | Reused slot rejects an old handle, reply and join. Exhaustion never wraps. |
| TH02 | Admission and spawn | Two spawners contend for one budget. Refusal leaks no authority or credit. |
| TH03 | Protected context switching | Interrupt before and after publication. One runnable image survives and stale return fails. |
| TH04 | Stack, TLS and scopes | No access after scope exit or TLS reuse. A scoped borrower prevents premature return. |
| TH05 | Borrow, share, move and revoke | Three-thread example, derived aliases and interrupted transfer preserve independent grants and exclusive ownership. |
| TH06 | Shared lifetime and replacement | Compose TC162 with pins, waiters and teardown. Preserve the original on refusal and refund once after scrub. |
| TH07 | Exit, join, detach and fault | Race collection, cancellation, orphaning and shutdown. No double collection or premature reuse. |
| TH08 | Memory ordering and atomics | Use [AT01–AT08](ATOMICS.md) for atomic access and order. Check spawn, join, locks and publication across context switches against that order. |
| TH09 | Wait, wake and locks | Reproduce the lost-wake mutation. Cover aliases, owner death, timeout and cancellation races. |
| TH10 | Multiple agents and migration | Fenced handoff with delayed CPU and DMA evidence, reset, quarantine and stale completion. |
| TH11 | Scheduler and recovery service | Expose starvation and resource cycles. Demonstrate conditional progress with bounded recovery capacity and a declared fairness policy. |
| TH12 | C and Rust bindings | Matched positive and rejection cases through both AnkaCC producers and the Rust consumer, with reference and differential evidence. |

**First review package.** Start TH01–TH02 with a reusable thread slot, two launch attempts, one result record and a cleanup credit. Include a normal join, rejection at capacity, a fault before publication, one stale join after reuse and a negative net that loses the cleanup credit. Keep the model independent of new opcodes. The first implementation decision is whether the process can host separately authenticated sibling contexts without widening access through the shared domain.

## Compiler and runtime agreement

- **AnkaCC.** Exercise Stage-3 and ABI-2, `ankapp`, `ankald`, typed entry calls and loader admission. Distinguish a native capability-based entry API from a future C threads or POSIX compatibility profile. Specify shared globals, pointer arguments, TLS, return values, process exit and error behavior before claiming compatibility.
- **Rust.** Reuse [RS03.1][rust] cases for closure environments, aggregate reborrows, protected pairs, narrowed extents and qualified iterator cursors. Across suspension preserve pointer kind, bounds, mutability, direction and lifetime through registers, packets, spills and restored frames. Exercise a moved closure, a rejected stack escape and a scoped join before borrowed storage expires. Rust `Send` and `Sync` constrain source programs. The runtime must still enforce authority for unsafe code and foreign callers. Specify atomics and allocation lifetime before relying on `Arc` or `std::thread`. The Anka-side TC162 layout boundary alone does not establish Rust allocator integration.
- **Execution.** Compare reference and QEMU traces at the same scheduling decisions. Include authority, first fault, unchanged state on rejection, wait outcome, visible bytes, hidden tags and credit balances. Identify actual guest execution, host assistance and fallback paths. A simultaneous hardware implementation needs a refinement argument to the permitted ordering.
- **Compatibility.** Preserve current protected call contracts. Version any future ABI change explicitly across emitters, serializers, validators, loader, runtime and consumers. Retain the exact compiler fixed point on the same effective input, including full AOM equality, linked bytes, code size, literal boundary, entry and publication provenance.

For each milestone retain source revisions and local changes, Kleis and solver versions, graph and theory digests, initial marking, bounds, assumptions, explored states and edges, terminal classes, unreachable actions, counterexamples, mutation results and runtime traces. Record model evidence separately from laptop runtime results. A mismatch should yield a minimal replay in the project that owns the failing contract.

[cl]: https://github.com/engingithub/anka-cranelift/tree/443d6c9db5897b5290f949760e20e0915411ff8b
[nets]: https://github.com/engingithub/anka-cranelift/tree/443d6c9db5897b5290f949760e20e0915411ff8b/theories/graph-editor
[theories]: https://github.com/engingithub/anka-cranelift/tree/443d6c9db5897b5290f949760e20e0915411ff8b/theories
[scripts]: https://github.com/engingithub/anka-cranelift/tree/443d6c9db5897b5290f949760e20e0915411ff8b/scripts
[entry]: https://github.com/engingithub/anka-cranelift/blob/443d6c9db5897b5290f949760e20e0915411ff8b/docs/Kernel-entry.md
[return]: https://github.com/engingithub/anka-cranelift/blob/443d6c9db5897b5290f949760e20e0915411ff8b/theories/graph-editor/trap_return.kleis
[admit]: https://github.com/engingithub/anka-cranelift/blob/443d6c9db5897b5290f949760e20e0915411ff8b/theories/graph-editor/migration_admission.kleis
[recovery]: https://github.com/engingithub/anka-cranelift/blob/443d6c9db5897b5290f949760e20e0915411ff8b/theories/graph-editor/migration_recovery.kleis
[contention]: https://github.com/engingithub/anka-cranelift/blob/443d6c9db5897b5290f949760e20e0915411ff8b/theories/graph-editor/migration_contention.kleis
[publish]: https://github.com/engingithub/anka-cranelift/blob/443d6c9db5897b5290f949760e20e0915411ff8b/theories/graph-editor/migration_publish.kleis
[handoff]: https://github.com/engingithub/anka-cranelift/blob/443d6c9db5897b5290f949760e20e0915411ff8b/theories/graph-editor/teardown_handoff.kleis
[identity]: https://github.com/engingithub/anka-cranelift/blob/443d6c9db5897b5290f949760e20e0915411ff8b/theories/teardown_identity.kleis
[reclaim]: https://github.com/engingithub/anka-cranelift/blob/443d6c9db5897b5290f949760e20e0915411ff8b/theories/graph-editor/teardown_reclamation.kleis
[quota]: https://github.com/engingithub/anka-cranelift/blob/443d6c9db5897b5290f949760e20e0915411ff8b/theories/graph-editor/teardown_quota.kleis
[service]: https://github.com/engingithub/anka-cranelift/blob/443d6c9db5897b5290f949760e20e0915411ff8b/theories/graph-editor/teardown_service.kleis
[reader]: https://github.com/engingithub/anka-cranelift/blob/443d6c9db5897b5290f949760e20e0915411ff8b/scripts/check_entry_net.py
[trap]: https://github.com/engingithub/anka-cranelift/blob/443d6c9db5897b5290f949760e20e0915411ff8b/docs/Trap-entry.md
[rust]: https://github.com/engingithub/anka-cranelift/blob/443d6c9db5897b5290f949760e20e0915411ff8b/docs/RS03.1.md
