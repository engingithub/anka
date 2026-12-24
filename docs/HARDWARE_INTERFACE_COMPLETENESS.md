# Hardware Interface Completeness (HI01–HI07)

Decision, 2026-12-24. Shared architectural workstream agreed across the
Anka, Anka-QEMU and Anka-Cranelift discussions. This is a development
decision, not an accepted ISA change or a claim that native kernel
execution already works.

## Keep nano on the critical path

GNU nano 9.3 remains the immediate implementation milestone in Anka.
Finish the selected TC154 acceptance, investigate the observed PP136
workspace consumption and continue the pinned dependency audit, actual
library builds and interactive nano acceptance as recorded in the
[nano roadmap](NANO_MILESTONE_ROADMAP.md). HI01 and HI02 may proceed as
independent research in Anka-Cranelift against an explicitly pinned Anka
source revision. Do not require those investigations for nano, modify the
canonical Anka runtime from that research track, or introduce a competing
ISA/Fabric definition. Reconcile their results against the then-current
Anka source after nano, before accepting new architectural contracts.

The existing hosted Rust reference remains a first-class development and
regression environment. Move appropriate work onto standalone Anka64,
initially MCPUR and subsequently QEMU, as the required architectural
capabilities are accepted. The choice is component-dependent, not a
wholesale abandonment of host Rust development.

## The question to answer

Does Anka64 already expose every hardware operation needed by its own
native operating system? This is different from asking whether another
Rust crate can reuse MCPUR implementation methods.

Separate four cases:

1. An architectural mechanism already implemented by MCPUR.
2. A mechanism accessible to native Anka64 instructions through the
   documented ISA or an existing Fabric interface.
3. A hosted Rust kernel operation whose hardware-enforced effect needs
   an accessible privileged architectural interface.
4. Pure kernel software, which should execute as native Anka64 code
   without adding a hardware operation.

The first and second cases are distinct: implementing a mechanism in
Rust does not demonstrate that guest code can invoke it. Existing
TRAP, ERET, PREAD, PWRITE, protected calls and Fabric authority supply
substantial foundations, but architectural completeness remains unproven.

## Repository responsibilities

| Repository | Responsibility |
| --- | --- |
| [anka](https://github.com/engingithub/anka) | Authoritative ISA, Fabric and protection contracts; Kleis acceptance; MCPUR reference; AnkaCC and nano. Review/accept architectural changes here. |
| [anka-cranelift](https://github.com/engingithub/anka-cranelift) | HI01–HI02 research inventory and classification, experimental MCPUR2 reuse and protected native kernel compilation. Propose changes upstream with source-pinned evidence. |
| [anka-qemu](https://github.com/engingithub/anka-qemu) | Independent emulator and differential acceptance; eventual bridge-free native kernel execution implementing the same contract. |
| [anka-wland](https://github.com/engingithub/anka-wland) | Independent experimental display service consuming common native session and process authority; not a nano dependency. |
| FPGA | Independent RTL implementation and hardware conformance after the machine contract is established. |

Shared contract, not shared implementation: MCPUR/MCPUR2 can implement
machine semantics in Rust; QEMU can implement those semantics independently
in C/TCG; FPGA can implement them in RTL. A native kernel must not depend
on host Rust kernel policy or privileged host callbacks. Hardware-emulation
helpers are legitimate when they implement only the documented hardware
mechanism. Retain the hosted execution path to protect existing
acceptance and enable comparisons.

## HI01: inventory before design

Inventory every interaction between the hosted Rust kernel and the
simulated CPU/Fabric, including indirect calls, direct field mutation,
initialization and boot, device/interrupt callbacks, error and unwind
paths. Pin the exact Anka revision and effective configuration used;
identify file/function and call site, including any transitive trusted
helper. Do not treat a list of public methods as a complete inventory.

Each row records:

- Operation and caller/use, source revision, and direct/indirect route.
- Current mechanism and whether native instructions can actually reach it.
- Invoker, target identity/generation, required authority, and affected
  resources (including address maps, protected metadata and tags).
- Preconditions, requested effects, commit semantics, failure/rollback,
  revocation, replay, cleanup and resource accounting.
- Existing ISA/Fabric and Kleis contracts and their exact scope.
- Preliminary hardware/software classification, missing interface and
  evidence required. Identify unknowns explicitly rather than treating a
  host call as an already accepted architectural operation.

Cover boot and trusted kernel resource admission, context creation and
selection, address translation and protected stacks, code/manifest admission,
typed syscall result delivery, TRAP/ERET and interrupts, protected frame
retirement, Fabric domains/grants/revocation, device/DMA authority, blocked
operations, process death and cleanup, and resource/work limits.

## HI02: separate the mechanism from policy

| Kernel software decides | Hardware enforces |
| --- | --- |
| Which eligible process to schedule | Authenticity, admissibility and atomic activation of the selected context |
| Which program to admit and start | Sealed code/metadata binding, protected stack and entry authority |
| How to service a syscall | Authorized modification of the precise saved event/result; typed capabilities cannot be forged from scalar bits |
| Which delegation to create or revoke | Fabric authority, generation, bounds, permissions and revocation semantics |
| Which process or operation to terminate | Exact-incarnation retirement, protected frame/context cleanup and isolation |

For example, current MCPUR methods such as admit_pointer_program,
select_pointer_process_launcher, write_syscall_result and
retire_all_pointer_frames describe useful mechanisms, but a one-to-one
mapping from Rust methods to privileged instructions is not a design
requirement. Separate policy/metadata interpretation that can safely run
in guest software from validation and protected state changes that must
be enforced by the machine.

Rust pub(crate) visibility is an implementation encapsulation issue for
cross-crate reuse, not an architectural restriction on QEMU or FPGA.
Preserve it during HI01–HI02. Do not solve architectural reachability by
making internal Rust methods public or by adding unrestricted access to
Fabric, register banks, pointer tags or authority tables. An appropriate
narrow simulation API may eventually be designed alongside the
architectural contract.

Select among privileged instructions, protected control registers,
Fabric commands or a combination only after HI01–HI03 establish the
required transitions. Prefer existing mechanisms and a coherent
privileged interface over instruction proliferation; no new instruction
is pre-approved by this decision.

## Workstream and acceptance gates

| Stage | Scope and exit evidence |
| --- | --- |
| HI01 | Source-pinned interaction inventory in Anka-Cranelift; distinguish implemented mechanisms from native reachability. |
| HI02 | Classify each interaction and resolve unknowns; reconcile research inventory against post-nano Anka; identify the minimal architectural operations needed without prematurely choosing encodings. |
| HI03 | Anka Kleis contracts for the missing privileged transitions; prove authority, exact identity/generation, state/effect, rejection atomicity, bounded configurable resources, revocation and cleanup. Preserve existing contracts and pin predecessors. |
| HI04 | Implement the agreed contract in authoritative MCPUR, preserving hosted reference operation and existing kernel, Fabric, ISA/ABI and exact compiler fixed-point acceptance. Use change-impact-based checks and hostile witnesses. |
| HI05 | Minimal native kernel boot, protected process launch, guest-owned syscall handling through TRAP/ERET, preemption/resumption and retirement. Demonstrate at least two isolated preemptible processes and bounded lifecycle control. |
| HI06 | Independent QEMU implementation; same machine-code inputs and architectural observations as MCPUR, including rejection and cleanup, with no host Rust kernel-policy bridge on the accepted path. Enable suitable guest-development tasks as capabilities mature. |
| HI07 | FPGA conformance to the agreed architectural contract, including hardware-specific timing, isolation, device and resource obligations. Emulator success alone does not establish hardware proof. |

This table coordinates the earlier MCPUR-01–07 post-nano plan; it does not
replace individual proofs or add a second independent roadmap. HI01–HI03
cover its boundary audit and formal design (MCPUR-01); HI04 covers
protected resources, TRAP and ERET (MCPUR-02–04); HI05 covers guest boot,
syscall handling and isolation (MCPUR-05–07); HI06/HI07 cover independent
machine conformance.

The related-project discussion reports K4L.3b and the MCPUR2 reuse audit
complete as research checkpoints, not native architectural acceptance.
SH02–SH04 (protected kernel authority and TRAP/ERET), FM10–FM16 (Fabric
migration, revocation and retirement), K4P/K4B (preemption and blocked
syscalls), and K4L.1–K4L.3b remain useful inputs; integrate their current
source-pinned evidence at HI01–HI03. Do not treat the research branch
results as acknowledged production behavior in Anka. K4L.3b's resource
command port remains an experimental proposal, not a canonical ISA or
Fabric interface. K4L.3c native launch/execution awaits the architectural
decisions and fits HI05.

## Architectural acceptance criterion

> A native Anka64 kernel can admit, execute, interrupt, resume and retire
> protected processes using only the documented Anka64 architectural
> interfaces, without calling host Rust kernel functions.

The criterion concerns native ownership of OS policy and authoritative
hardware transitions, not the language in which an emulator is written.
Verify the same protected process and syscall behavior across machines:
exact authority and identity, tags, bounds, memory effects, success,
rejection/containment, ordering and cleanup. Distinguish hosted guest
execution, native guest-kernel boot, independent emulation and RTL
conformance. Preserve NE147 native events, SM149 protocol-independent
sessions and the existing file/AOM authority contracts; do not introduce
POSIX semantics into the kernel. Preserve configurable resource policies,
the exact compiler fixed point, Kleis-first development and
[change-impact-based testing](DEVELOPMENT_METHODOLOGY.md#change-impact-based-testing-effective-2026-12-23).
Host Rust compilation and tests remain developer-machine activities
unless explicitly changed.

No implementation, gate acceptance or new privileged interface is
asserted by this documentation decision.
