# Anka64 CPU execution profiles

**Status** — Architecture documentation and coordination decision.
No CPU implementation, ISA change, acceleration implementation or
new acceptance requirement is introduced by this document.

## 1. Purpose

Anka64 development currently involves four related execution profiles.
They share architectural ancestry and substantial implementation
knowledge, but their execution contracts and acceptance evidence differ.

A successful program execution on one profile does not automatically
establish compatibility with another.

**The immediate milestone is GNU nano 9.3 on both MCPUR2 and standalone
QEMU.** Each target needs its own guest build and interactive acceptance run.
Execution acceleration is a separate decision informed by measured
development costs and the remaining nano dependency work.

Related Anka documents

- [Development methodology](DEVELOPMENT_METHODOLOGY.md)
- [Hardware interface completeness](HARDWARE_INTERFACE_COMPLETENESS.md)
- [Host execution acceleration](HOST_EXECUTION_ACCELERATION.md)
- [Nano milestone roadmap](NANO_MILESTONE_ROADMAP.md)
- [Nano gaps](NANO_GAPS.md)
- [Acceptance portability audit](ACCEPTANCE_PORTABILITY_AUDIT.md)

## 2. Execution profiles

| Profile | Project | Primary responsibility |
|---|---|---|
| MCPUR | anka | Canonical hosted reference execution |
| MCPUR2 | anka-cranelift/mcpur2 | Standalone Rust machine, architecture research and nano delivery |
| Hosted QEMU | anka-qemu | QEMU execution integrated with Anka's Rust Fabric and kernel |
| Standalone QEMU | anka-qemu | Independent TCG machine and nano delivery |

### 2.1 MCPUR — canonical hosted reference CPU

The Rust Anka64 processor in this repository supplies the hosted reference
for AnkaCC and nano development. Anka owns the architectural contracts.

Relevant implementation areas

- [CPU implementation](../src/anka64/core.rs)
- [Protected calls](../src/anka64/core/calls.rs)
- [Fabric](../src/anka64/fabric.rs)
- [Hosted kernel](../src/anka64/os.rs)
- [Compiler fixed point](../src/anka64/cc2_fixed_point.rs)
- [Userspace rebuild](../src/anka64/userspace_rebuild.rs)

MCPUR implements architectural instruction execution, protected
pointers, event frames, Fabric authorization and the hosted execution
environment used by existing regression suites.

Its protected execution contracts include authenticated pointer
transport, typed calls, protected return authority, validated
publication and resource accounting.

The hosted Rust kernel supplies operating-system policy for the
existing development environment.

This remains the reference against which any acceleration of current
Anka regression workloads must be evaluated.

### 2.2 MCPUR2 — experimental standalone CPU

[MCPUR2](https://github.com/engingithub/anka-cranelift/tree/main/mcpur2)
is developed in the Anka-Cranelift project.

Its purpose includes identifying and implementing architectural
mechanisms required to execute a native guest kernel independently of
the hosted Rust kernel-policy implementation.

The project investigates the following mechanisms.

- Trusted reset and boot.
- Independent supervisor execution resources.
- Protected context transitions.
- Atomic TRAP entry.
- Validated ERET and containment.
- Hardware Fabric operations.
- Timer-driven preemption.
- Guest-controlled scheduling and process lifecycle.
- Protected context retirement and reuse.

MCPUR2 introduces experimental architectural behaviors that require
independent review before adoption in canonical Anka.

Track hosted regression results separately from MCPUR2 delivery evidence.
An MCPUR2 result must identify the machine profile and guest image.

See the [MCPUR2 boot plan](https://github.com/engingithub/anka-cranelift/blob/f5c1fe3c3aa37a8981ff7b5659770f521b81d59b/mcpur2/os-boot-plan.md).

### 2.3 Hosted QEMU — Rust Fabric and kernel bridge

The [Anka-QEMU project](https://github.com/engingithub/anka-qemu)
provides an experimental QEMU execution environment using Anka's
Rust implementation for architectural operations and protected
authority.

Depending on the selected execution mode, QEMU TCG performs selected
instruction computations while Rust retains responsibility for
authorization, protected effects, instruction validation and scheduling.

Hosted integration covers these operations.

- Scalar execution and differential checking.
- Protected memory operations.
- Protected calls and returns.
- Guest ankald integration.
- Compiler fixed-point experiments.

Relevant references

- [Q05 protected memory](https://github.com/engingithub/anka-qemu/blob/b4d2529e07b2e4a0a547e1f3847650871f1d5218/docs/Q05-protected-memory.md)
- [Q06 kernel interface](https://github.com/engingithub/anka-qemu/blob/b4d2529e07b2e4a0a547e1f3847650871f1d5218/docs/Q06-kernel-interface.md)
- [C03.15 compiler fixed point](https://github.com/engingithub/anka-qemu/blob/b4d2529e07b2e4a0a547e1f3847650871f1d5218/docs/C03.15-cc2-fixed-point.md)
- [Execution resource profiles](https://github.com/engingithub/anka-qemu/blob/b4d2529e07b2e4a0a547e1f3847650871f1d5218/docs/run-profiles.md)

This profile is a candidate for accelerating existing hosted workloads
when architectural equivalence and a measurable performance benefit
have been established.

Existing QEMU execution does not establish that the complete ABI-2
compiler rebuild service can already be accelerated.

### 2.4 Standalone QEMU — independent machine execution

Standalone QEMU implements selected Anka64 machine behavior without
depending on the hosted Rust kernel-policy bridge.

It provides an independent implementation for comparison with
standalone machine experiments and guest kernel development.

Existing checkpoints

- [K2 bridge-free execution](https://github.com/engingithub/anka-qemu/blob/b4d2529e07b2e4a0a547e1f3847650871f1d5218/docs/K2-bridge-free.md)
- [K3 supervisor service](https://github.com/engingithub/anka-qemu/blob/b4d2529e07b2e4a0a547e1f3847650871f1d5218/docs/K3-service.md)
- [K4 protected contexts](https://github.com/engingithub/anka-qemu/blob/b4d2529e07b2e4a0a547e1f3847650871f1d5218/docs/K4-contexts.md)
- [K4P protected preemption](https://github.com/engingithub/anka-qemu/blob/b4d2529e07b2e4a0a547e1f3847650871f1d5218/docs/K4P-switches.md)
- [K4B protected WAIT and POST](https://github.com/engingithub/anka-qemu/blob/b4d2529e07b2e4a0a547e1f3847650871f1d5218/docs/K4B.md)
- [K4L.2 protected launch](https://github.com/engingithub/anka-qemu/blob/b4d2529e07b2e4a0a547e1f3847650871f1d5218/docs/K4L.2.md)
- [K4L.3b machine resources](https://github.com/engingithub/anka-qemu/blob/b4d2529e07b2e4a0a547e1f3847650871f1d5218/docs/K4L.3b.md)
- [FP07 linked replay](https://github.com/engingithub/anka-qemu/blob/b4d2529e07b2e4a0a547e1f3847650871f1d5218/docs/FP07.md)

These are bounded execution profiles with specific supported
instructions, resource configurations and acceptance fixtures.

Successful standalone execution of a test image does not establish
general hosted application compatibility, complete native kernel
execution or compiler-service equivalence.

## 3. TRAP and ERET architectural differences

### 3.1 Current MCPUR behavior

The canonical CPU implements TRAP through event delivery.

For a synchronous syscall, the processor records the continuation PC,
return privilege and interrupt state. Protected execution also preserves caller registers
and protected frame state.

Entry selects supervisor privilege, masks interrupts and transfers
control to the trap vector.

Entry does not independently install a private supervisor stack and map.

The `event_return` operation checks the protected event identity,
context, domain, saved header, mode and frame consistency before
consuming the saved event.

On success it restores the caller context and applies authorized scalar
syscall results.

The return operation does not perform the complete SH04 destination
fetch and stack preflight before consuming the event. Subsequent
instruction fetch remains subject to Fabric authorization.

### 3.2 MCPUR2 experimental behavior

MCPUR2 investigates a stronger separation between user and supervisor
execution resources.

The SH03 entry design captures an authenticated caller image before
publishing an independently authorized supervisor execution bank.

The SH04 return design validates the destination and authorized results
before publishing the restored caller state and consuming the event.

| Property | MCPUR hosted reference | MCPUR2 SH03/SH04 design |
|---|---|---|
| Caller preservation | Protected event and optional register image | Frozen and authenticated caller image |
| Supervisor entry | Privilege transition and vector transfer | Atomic selection of supervisor resources |
| Address map | Existing execution mapping | Independently selected supervisor mapping |
| Stack | No independent stack switch in event entry | Private supervisor stack |
| First supervisor store | Uses the active stack and mappings | Uses independently admitted supervisor resources |
| Return identity | Protected context and event validation | Event, launch incarnation, bank and context validation |
| Return PC | Restored after event validation | Destination fetch authority checked before publication |
| Return stack | Restored context with existing checks | Explicit destination stack preflight |
| Result delivery | Explicit scalar result overlay in protected mode | Policy-authorized staged result lanes |
| Invalid destination | A later fetch can fault after return | Return rejected before caller publication |
| Containment | Existing hosted fault and event rules | Explicit quarantine for applicable failures |

The MCPUR2 descriptions apply to the documented experimental profiles.
Their coverage must be reviewed separately for scalar, protected,
preemptible and multi-process execution.

### 3.3 Concrete behavioral divergence

Consider a user process whose executable mapping is revoked while
a syscall is being serviced.

Under the observed hosted behavior, ERET can restore the caller PC
and consume the event. The next instruction fetch then rejects the
stale mapping.

Under SH04, ERET checks the complete continuation fetch and a writable
stack word at SP minus eight before publishing the restored caller.
A revoked destination prevents publication of the staged result. The
protected event remains in quarantine.

Both behaviors can prevent execution of revoked code. They differ in
the timing of failure, event lifetime, visible state and recovery
obligations.

An accelerated implementation of current MCPUR must preserve the
currently accepted failure ordering. Adopting SH04 requires a separate
architectural change.

## 4. Kleis formal models and Petri-net analysis

### 4.1 Existing Anka event model

The [Anka interrupt theory](../theories/anka_interrupts.kleis)
models precise timer delivery, protected event frames, masked
interrupts, pending events and ERET.

The single-core timer model includes seven places and four transitions.

| Transition | Effect |
|---|---|
| post | Record a pending timer event |
| deliver | Enter the handler and establish the protected event |
| handler | Complete service and enable return |
| eret | Consume one event and restore ordinary execution |

Its six reachable markings cover events posted before delivery and
while the handler is active.

The model carries these obligations.

- ERET requires an outstanding protected event.
- ERET consumes exactly one event.
- A timer posted while masked survives return.
- Pending events remain deliverable after restoration.

This model does not by itself establish the complete SH03 supervisor
resource switch or SH04 return-destination validation.

### 4.2 SH02 — kernel authority

[SH02 kernel authority](https://github.com/engingithub/anka-cranelift/blob/f5c1fe3c3aa37a8981ff7b5659770f521b81d59b/docs/Kernel-authority.md)
examines the requirements for independently authorized supervisor resources.

Changing privilege alone cannot establish an independent kernel stack,
mapping, execution domain or safe return path.

### 4.3 SH03 — atomic TRAP entry

- [Design and evidence](https://github.com/engingithub/anka-cranelift/blob/f5c1fe3c3aa37a8981ff7b5659770f521b81d59b/docs/Trap-entry.md)
- [Kleis theory](https://github.com/engingithub/anka-cranelift/blob/f5c1fe3c3aa37a8981ff7b5659770f521b81d59b/theories/trap_entry.kleis)
- [Kleis Graph Editor Petri net](https://github.com/engingithub/anka-cranelift/blob/f5c1fe3c3aa37a8981ff7b5659770f521b81d59b/theories/graph-editor/trap_entry.kleis)
- [MCPUR2.05 implementation](https://github.com/engingithub/anka-cranelift/blob/f5c1fe3c3aa37a8981ff7b5659770f521b81d59b/mcpur2/trap.md)

The entry model orders seven steps.

1. Freeze the caller.
2. Reserve protected event resources.
3. Capture a complete caller image.
4. Validate supervisor resources.
5. Publish supervisor authority.
6. Fetch the handler vector.
7. Execute the first protected stack store.

A failed reservation creates no image. A failed capture scrubs the
partial copy and releases its reservation. Once a complete image exists,
a later failure retains it for containment. A failed first store writes
no bytes.

The published entry net has 13 places, 15 transitions and 40 unit arcs,
10 reachable markings and 15 edges. The reported exploration found
no active deadlocks or cycles.

The model's observation transitions record outcomes. They do not
release real quarantined resources.

### 4.4 SH04 — authenticated ERET

- [Design and evidence](https://github.com/engingithub/anka-cranelift/blob/f5c1fe3c3aa37a8981ff7b5659770f521b81d59b/docs/Trap-return.md)
- [Kleis theory](https://github.com/engingithub/anka-cranelift/blob/f5c1fe3c3aa37a8981ff7b5659770f521b81d59b/theories/trap_return.kleis)
- [Kleis Graph Editor Petri net](https://github.com/engingithub/anka-cranelift/blob/f5c1fe3c3aa37a8981ff7b5659770f521b81d59b/theories/graph-editor/trap_return.kleis)
- [MCPUR2.06 implementation](https://github.com/engingithub/anka-cranelift/blob/f5c1fe3c3aa37a8981ff7b5659770f521b81d59b/mcpur2/eret.md)

The return model orders six steps.

1. Freeze the service context.
2. Authenticate the saved event and caller.
3. Validate the destination and return authority.
4. Stage authorized results privately.
5. Revalidate authority before publication.
6. Publish the restored caller and consume the event exactly once.

A failed check retains the protected image for containment. A change
after staging must not expose the staged result.

The published exploration found eight markings and 11 edges, including
two observation edges, with one terminal marking, zero
deadlocks and no cycles.

### 4.5 Soundness and limits of the models

Future architectural reviews should examine the following properties.

- Reachability of successful service and return.
- Absence of unintended active deadlocks.
- Proper completion with no residual execution authority.
- Conservation of event and caller-image ownership.
- Absence of duplicate return and double consumption.
- Failure containment without partial publication.
- Revocation at every relevant boundary.
- Progress and recovery from quarantined states.
- Resource reclamation and bounded exhaustion.
- Interrupt preservation and permitted nesting.
- Interactions with scheduling and multiple cores.

A quarantine outcome is an intentional containment state. An editor
observation transition does not prove that a real machine can reclaim
the quarantined event or resume service.

Finite reachability results establish properties of the selected
model and its assumptions. They do not automatically establish
whole-system soundness, fairness, multicore progress or freedom from
deadlock in a complete operating system.

Preserve the distinction between formal obligations, graph exploration,
hosted CPU regression evidence and independent machine execution.

## 5. Regression acceleration boundaries

### 5.1 Architectural equivalence

A future execution accelerator for existing Anka workloads must
preserve the selected hosted architecture.

Required observations

- Instruction results, PC, flags and defined register effects.
- Pointer tags, generations, permissions and ownership.
- Fabric authorization and memory effects.
- Protected frames, calls, returns and result contracts.
- TRAP entry, event identity, ERET and interrupt delivery.
- Fault location, fault ordering and unchanged state on rejection.
- Scheduler-visible behavior and resource accounting.
- Publication identity, lifetime and cleanup.

Translation must respect every observable architectural boundary.
A translated block must leave execution at the appropriate boundary
when authorization changes, an event becomes deliverable, a budget
expires or an operation faults.

Any fallback to Rust execution must preserve exactly-once effects.

### 5.2 Changes outside acceleration scope

The following changes require separate architectural review.

- Independent supervisor map and stack selection.
- Replacement of existing event-return semantics with SH04.
- New privilege or Fabric authorization rules.
- Changed protected pointer representations.
- Changed calling conventions or metadata formats.
- New scheduler, interrupt or thread semantics.
- Changed compiler output or guest ISA semantics.

Do not combine these changes with an acceleration acceptance result.

### 5.3 Compiler fixed point

Preserve the existing exact compiler fixed-point predicate.

- Identical effective compiler inputs under the selected policy.
- Actual generation-one and generation-two compilation.
- Exact AOM equality where required by the gate.
- Complete linked-image byte equality.
- Equal code size, literal boundary and entry.
- Authenticated publication and current provenance.
- Successful compilation and execution of a fresh independent program
  where required.

A cached result cannot serve as evidence that an unexecuted generation
actually converged.

### 5.4 Reuse and caching

Existing validated producer reuse is a useful starting point.

Future reuse of additional artifacts requires explicit identities for
source bytes, headers, preprocessing bindings, compiler generations,
configuration, dependency versions and relevant execution policies.

Cached bytes carry no authority. Admission, publication and current
lifetime validation remain mandatory.

Keep an independent uncached reference path for acceptance.

### 5.5 Configurable resources

Execution acceleration must preserve the meaning of independently
configured resource policies across these areas.

- Compiler and preprocessing storage.
- Source, output and workspace capacities.
- Retained and transient accounting.
- Linker memory and module counts.
- Execution and dispatch budgets.
- Call and protected frame limits.
- Trace storage and cleanup allowances.
- Translation-cache capacity and invalidation, if introduced.

Do not silently increase limits or substitute host resource measures
for guest accounting.

## 6. Nano milestone and acceleration decision

### 6.1 Current priority

Deliver configured upstream GNU nano 9.3 on **MCPUR2 and standalone QEMU**. The
[nano roadmap](NANO_MILESTONE_ROADMAP.md#nano-milestone-acceptance)
defines the shared workload. Keep the host kernel bridge disabled.
The guest OS controls application launch, scheduling, file operations
and process cleanup. The emulator enforces the machine contracts.

On each machine the selected source must be guest preprocessed,
compiled, linked, loaded and executed.

An authorized interactive session must demonstrate opening a file,
editing ordinary and multibyte text, saving through durable storage,
closing and reopening the exact saved contents.

Required terminal input, resize behavior, authority isolation,
lifetime enforcement and failure preservation remain part of acceptance.

### 6.2 TC163 evidence snapshot

The developer laptop guest run 20261227-131730-ynSR1T completed all
19 TC163 cases through both compiler paths on the hosted reference.

| Observation | Result |
|---|---:|
| Exact compiler AOM | 857056 bytes |
| Linked compiler image | 573112 bytes |
| Entry | 339864 |
| Literal boundary | 0 |
| Guest acceptance elapsed | 5538.48 seconds |
| ABI-2 phase including orchestration, approximately | 4589 seconds |
| Sum of logged tc163-abi2 execution scopes | 4280.93 seconds |
| ABI-2 Unicode module compilation | 2942.35 seconds |

All 26 modules in the final case completed. Both link orders restored
the measured pre-link storage accounting.

The earlier pinned GNU replay advanced both compiler cursors to
`c32toupper(ch)` at `lib/regex_internal.c:300` (effective byte 350400,
status 7). See the [TC163 record](TC163-runtime.md). This is a lead
for a fresh pinned audit. The hosted results do not
establish completion of the nano build or the remaining regression
suite, or a standalone run on either machine.

### 6.3 Determine distance to nano

Track compiler dependencies and standalone readiness together.

1. Complete the outstanding TC163 regression evidence.
2. Repeat the pinned GNU dependency audit with the unchanged target
   configuration and explicitly recorded resource selections.
3. Record accepted, rejected and resource-blocked units independently.
4. Identify common causes across blocked units.
5. Measure the remaining regex, gettext, Unicode, terminal and curses
   dependencies.
6. Re-run the sixteen nano translation units and record their first
   unresolved dependencies.
7. Establish the remaining link, startup and interactive integration work.
8. Compare machine support for protected entry, guest services, terminal
   input and durable storage against the [portability audit](ACCEPTANCE_PORTABILITY_AUDIT.md).
9. Estimate the number and cost of remaining acceptance cycles.

The fraction of accepted dependency units is not a percentage of
milestone completion. One missing header may block many units, while
one remaining runtime integration problem may require substantial work.

### 6.4 Decision point

| Evidence | Recommended action |
|---|---|
| Remaining work is bounded and interactive integration is approaching | Continue directly to nano and defer acceleration work. |
| Multiple substantial compiler or runtime milestones remain and regression cost dominates development | Evaluate compatible host acceleration before nano. |
| Remaining distance is uncertain | Improve dependency and integration evidence first. |

Any acceleration proposal should compare its estimated implementation
and verification cost with the measured cumulative time it is expected
to save over the remaining development cycles.

No speedup target or implementation schedule is adopted here.

## 7. Cross-project responsibility

| Project | Responsibility |
|---|---|
| Anka | Authoritative hosted semantics, architecture review, AnkaCC, Kleis acceptance and nano |
| Anka-Cranelift | Compiler backend research, MCPUR2 experiments, Petri-net models and candidate hardware contracts |
| Anka-QEMU | Translation, hosted integration, differential execution and independent machine experiments |

The HI01–HI07 roadmap remains the coordination framework for future
architectural convergence.

Experimental results should be brought back to Anka with pinned
sources, explicit assumptions, formal evidence and implementation
coverage.

## 8. Source review snapshot

The original review used these revisions. The repaired SH03 and SH04
references use the Anka-Cranelift snapshot from the portability audit.

| Repository | Revision |
|---|---|
| Anka | [7f4435f](https://github.com/engingithub/anka/commit/7f4435f624a85f85fd4fc25e18319d7116bc0a34) |
| Anka-Cranelift | [207336c](https://github.com/engingithub/anka-cranelift/commit/207336cf8fbb227afc994c530cae6c0b9dc7c7ca) |
| Anka-QEMU | [b4d2529](https://github.com/engingithub/anka-qemu/commit/b4d2529e07b2e4a0a547e1f3847650871f1d5218) |

The TC163 laptop run used Anka HEAD a484f54cd091 with the runtime and
storage changes identified by its installation manifest.

These revisions are historical evidence. Refresh source identities
before making implementation or compatibility decisions.

## 9. Present decision

Anka64 must support a native guest OS independently of host kernel policy.
**QEMU integration is therefore an architectural delivery objective in its own right.**
MCPUR2 is an equal delivery target. Both machines must independently
complete the same guest build and interactive nano scenario.
A successful run on one machine leaves the other open.

Maintain MCPUR as the canonical hosted regression reference.

Use separate evidence for hosted MCPUR, hosted QEMU, MCPUR2 and
standalone QEMU. Keep proposed TRAP and ERET transitions explicit
until accepted against the Anka architecture and Kleis contracts.

This decision sets delivery priorities. It changes no emulator behavior.
