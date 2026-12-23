# Development methodology: from hosted reference to standalone Anka64

Decision, 2026-12-23. This is a future development direction, not a change
to the current nano acceptance contract or a commitment to a particular
hardware delivery date.

## Immediate milestone

Finish GNU nano 9.3 on Anka64 using the existing Kleis-first, hosted Rust
reference and self-hosted C toolchain workflow. The milestone requires
actual AnkaCC dependency builds and a guest-built editor that opens, edits,
saves, closes and reopens files with protected operations. Do not defer
that result until QEMU, standalone boot, a guest kernel or FPGA is ready.
The [nano roadmap](NANO_MILESTONE_ROADMAP.md) remains authoritative for
that docket.

Starting with the Rust reference made it possible to develop the machine,
authority model, operating-system services and compiler together without
having to solve a second emulator and guest bootstrapping problem first.
The reference is a valuable executable specification, not a disposable
prototype.

## Post-nano: progressively move development onto Anka64

The long-term direction is to develop Anka64 system and application software
on Anka64, including on a standalone QEMU implementation when ready. This
is a staged change in the development environment, not abandonment of Rust
or a wholesale rewrite. Choose the environment according to the component
being developed and the authority boundary under test.

The Rust emulated processor in this repository (MCPUR) is a natural first
standalone machine. It can implement architectural hardware semantics
without requiring a second emulator first. A guest kernel should execute
Anka64 machine code and own operating-system policy. The machine implements
the ISA, protected context transitions and Fabric enforcement; the kernel
decides which authorized process or service to run. Hosted dispatch is
useful during development but is not evidence of standalone guest-kernel
execution. The guest kernel may use Rust when an appropriate target/codegen
path is ready or other supported guest languages where suitable. Moving
execution into the guest and moving compilation into the guest are separate
steps; neither requires prematurely rewriting existing Rust components.

The [SH01–SH04 research](https://github.com/engingithub/anka-cranelift/blob/main/docs/Anka64-self-hosting.md)
in the related repository supplies candidate contracts, experiments and
acceptance plans; it is not current Anka64 runtime acceptance.

In particular, [SH02 kernel authority](https://github.com/engingithub/anka-cranelift/blob/main/docs/Kernel-authority.md)
identifies the difference between changing privilege and entering an
independent supervisor domain with its own resources.
[SH03 TRAP entry](https://github.com/engingithub/anka-cranelift/blob/main/docs/Trap-entry.md)
and [SH04 TRAP return](https://github.com/engingithub/anka-cranelift/blob/main/docs/Trap-return.md)
are the starting point for a later MCPUR architectural refinement:

- Pre-admit protected kernel execution resources at trusted boot.
- TRAP must save the authenticated caller context and atomically select
  authorized kernel execution resources, including a supervisor stack/map;
  first handler execution must not depend on caller resources.
- ERET must authenticate the active handler and the destination bound to
  the saved event, validate destination PC, stack and authorized results
  through Fabric, then commit the restored context without a partial
  transition. Invalid returns must take a specified containment path.
- Preserve event identity, nesting, privilege, protected metadata,
  revocation, bounded accounting and existing NE147 contracts. Do not
  replace the existing domain equality guard merely with a permissive
  supervisor bypass. No POSIX kernel semantics.

These are proposed architectural behaviors, not approved code or evidence
that all SH obligations already hold. A future gate must review them against
the then-current Anka architecture and formalize their refinement before
editing MCPUR. Exact API signatures, resource policies and failure handling
are separate design decisions.

| Stage (post-nano) | Evidence required before moving on |
| --- | --- |
| MCPUR-01 | Audit machine/software boundary and formalize entry/return, resource and failure contracts in Kleis; pin predecessors. |
| MCPUR-02 | Introduce independently admitted protected kernel resources; prove ordinary user effects cannot substitute them. |
| MCPUR-03/04 | Validate atomic TRAP entry and authenticated ERET, including hostile destination, stale/replayed events and containment. |
| MCPUR-05/06 | Boot a minimal guest kernel; show a complete guest-controlled syscall through actual TRAP and ERET, with no Rust hosted syscall-policy dispatch on that path. |
| MCPUR-07 | Guest-owned scheduling of two isolated preemptible processes, cancellation and bounded lifecycle/resource transitions. |
| QEMU | Independently implement the same machine contracts (see [anka-qemu](https://github.com/engingithub/anka-qemu)), run the same guest machine-code acceptance inputs, and compare architectural observations and adverse cases. Move appropriate guest software development onto Anka64 on QEMU. |
| FPGA (separate track) | Implement the agreed architectural behavior and verify hardware-specific timing, isolation and device obligations. Emulator success alone does not prove these. |

Stages describe intended evidence, not necessarily one PR each. Keep hosted
execution working as a reference/regression path. Guest-first development
can begin on MCPUR before the independent QEMU path is ready; the gradual
QEMU transition should follow capability and evidence, rather than a date.

## Which environment?

| Work | Preferred development and verification |
| --- | --- |
| ISA, Fabric, traps, privileged context, placement, machine/device models | Rust MCPUR on the host plus Kleis; later compare independent QEMU/RTL. |
| Guest kernel policy, drivers, services, terminal/session adapters | Guest code on the standalone machine as its required capabilities mature; use host Rust reference wherever useful for modeling and diagnostics. |
| AnkaCC, preprocessor, linker, target libraries and user programs | Continue native diagnostic checks, exact self-host compiler fixed point, then guest builds and execution; increasingly develop within Anka64. |
| Tooling, inspectors, verification, test harnesses and reference experiments | Host Rust/Python/Kleis where natural. Guest tools where they provide value and can be independently checked. |

## Acceptance discipline

Keep Kleis-first contracts, hostile witnesses, pinned sources and
configurable limits. Choose the smallest relevant test layer, then advance
through the applicable implementation diagnostics, exact artifact/ABI and
compiler convergence checks, protected guest execution, standalone boot
and independent machine comparisons. Report these layers separately. A
native diagnostic is not a proof of guest execution; a hosted guest exit is
not a standalone boot; QEMU success is not hardware proof. The exact
compiler fixed point continues to mean complete AOM and linked image
equality within one selected compiler lineage, not equality to the prior
release's file size.

Host Rust compilation and regression remain developer-machine activities
unless explicitly changed by the developer. Keep the existing formal and
runtime gates reproducible and resource limits policy-selected as the
development environment evolves.
