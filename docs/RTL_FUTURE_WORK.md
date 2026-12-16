# Future work: native Anka64 RTL

**Status: planning only. Recorded 2026-12-14.** TC138 laptop acceptance is
complete; the immediate priority remains the native compiler and runtime for
the [nano milestone](NANO_MILESTONE_ROADMAP.md).
This note preserves the RTL discussion for later work; it starts no hardware
implementation, tool installation or board purchase and sets no delivery date.

This is a companion implementation plan to the existing
[FPGA architecture and proof obligations](../ARCHITECTURE.md#future-fpga) and
[DN-70](../DESIGN_NOTES.md#dn-70). Those documents remain authoritative for trust
regions, non-bypass, timing/cache obligations and the deferred hardware scope.
Native RTL means an Anka64 core executes instructions in FPGA logic. Running
the Rust emulator on an auxiliary ARM processor is a different deployment.

## Relationship to host execution acceleration

The [JIT/QEMU evaluation](HOST_EXECUTION_ACCELERATION.md), recorded 2026-12-16,
can improve development throughput while preserving the original Anka64 images.
Retain the Rust interpreter and existing Kleis contracts as reference evidence.
A host translator is another implementation to validate; its elapsed time and
host instruction count do not establish FPGA cycles, contention, area or power.

Use matching architectural observations and ordered external events across
interpreter, translator and RTL. Exercise outstanding fabric transaction stages
when testing hardware interleavings; block-level functional agreement alone is
insufficient. Hardware timing and timing-channel obligations remain separate.
No RTL work or translator implementation starts through this documentation.

## Starting approach

Use synthesizable SystemVerilog, a serialized multi-cycle controller, small
on-chip storage and Verilator simulation. Build a bounded fabric with a synthetic
requester before attaching a minimal native core. Once a small increment works,
synthesize it early to check inferred resources and timing. Expand instruction
coverage and system integration through subsequent conformance gates.

External DDR, caches, speculation, pipelining, DMA and multiple cores remain
later extensions. The initial single-request design is a proposed way to reduce
concurrency during bring-up, not an architectural restriction on future Anka64.

## Corrections specific to Anka64

| Concern | Required interpretation |
|---|---|
| Instruction width | The ISA has fixed **32-bit instructions** and sixteen **64-bit registers**. Decode from the current instruction description; do not confuse instruction width with register width. |
| Instruction fetch | The current CPU fetches four bytes through the fabric. A BRAM-backed prototype must preserve instruction-fetch authorization. |
| Memory access | BRAM supplies storage. Object authority, generation, bounds, permissions and placement remain part of the access path. |
| Pointer representation | A pair of register words depends on protected kind/descriptor state. Copying the 128 visible bits does not reproduce authority. Core and fabric responsibilities must both be preserved. |
| Execution phases | Fetch/decode/execute/writeback are useful logical phases. They do not imply four cycles: metadata lookups, memory and arithmetic can require request/wait/commit steps. |
| Fault handling | Architectural effects must follow each instruction's existing commit/fault rules. In particular, checked arithmetic faults preserve destination words, kinds, flags and PC. |
| Reference model | Rust supplies executable behavior for comparison. Kleis supplies independent contracts; agreement between two implementations alone is not a complete correctness proof. |

Sources inspected in the supplied archive:

- [Instruction description](../src/anka64/desc.rs) and
  [decoder/assembler](../src/anka64/isa.rs): use the same opcode, operand,
  reserved-bit and legality definitions. A hardware subset must explicitly
  reject unsupported instructions rather than silently treating them as no-ops.
- [CPU](../src/anka64/core.rs): `step`, authorized fetch, protected register
  kinds, frame/call/event state, and the current fault behavior.
- [Fabric](../src/anka64/fabric.rs): authorization, translation, transaction
  progression and `validate_precommit` revalidation before payload mutation.
- [Machine state](../src/anka64/state.rs): request identities, capabilities,
  lifecycle, transaction states and fault records.

Ordinary load/store instructions are rejected in the current protected-frame
mode. The prototype must declare its supported execution profile and use that
profile's actual access instructions. Supporting a bootstrap subset does not
establish protected C program execution.

## Kleis work before RTL

Refine the existing architectural transitions into an explicit clock-level
protocol. A ready/valid request and response interface is a candidate, with
one outstanding request initially; the signal layout is not yet selected.

| Obligation | Questions the contract must settle |
|---|---|
| Acceptance | At which edge is a request accepted? What fields must remain stable while waiting? How is repeated acceptance of a held request prevented? |
| Issuing context | Capture trusted requester/domain identity, authority context and transaction identity. A guest-supplied identifier cannot replace trusted ingress identity. |
| Authorization and preparation | Specify checks and protected metadata accesses, then resolve physical placement. Identify exactly which state may change before payload commit. |
| Commit ordering | Define the point at which the access takes effect relative to grant/revoke, sealing, retirement and placement changes. Check-then-commit must not leave an intervening authorization race. |
| Backpressure and response | Retain a completed response until delivery under the chosen handshake. A delayed response must not repeat a committed store or attach to a different request. |
| Cancellation and reset | Distinguish uncommitted work from committed effects. Specify abort/drain behavior and stale-response rejection after context change or reset; cancellation does not retroactively undo a committed store. |
| Metadata and payload | Preserve protected pointer-cell metadata and payload consistency, including invalidation caused by overlapping ordinary writes. |
| Faults | Bind the fault to the issuing instruction/request. Verify both the prohibited effects that must not occur and any diagnostic state changes explicitly allowed by the contract. |
| Progress | State response/fairness assumptions. A stalled device and a successful instruction are different outcomes; watchdog expiration cannot count as completion. |

The existing observer and timing/cache requirements remain in force. A cache-free
prototype can still expose latency and contention. Functional conformance,
clock timing closure and timing-channel confidentiality require separate
evidence; no clock target or confidentiality guarantee is established here.

## Proposed implementation increments

| Increment | Deliverable | Exit evidence |
|---|---|---|
| 0 — protocol contracts | Kleis cycle-level transitions, hostile witnesses, observer assumptions and architectural refinement relation | Accepted requests, commit, denial, stalls and lifecycle changes have specified outcomes; no RTL correctness claim yet. |
| 1 — fabric prototype | Small protected metadata tables, BRAM payload storage, serialized transaction controller and synthetic requester | Authorized access succeeds; bounds/rights/generation failures cause no prohibited payload effect; revocation ordering holds under inserted delays. |
| 2 — minimal core | Register/decode/control logic for a declared ISA subset with authorized instruction fetch and the selected memory-access profile | The same instruction images produce matching architectural outcomes in Rust and RTL, including failures and metadata effects. |
| 3 — broader protected execution | Additional instructions, frame/return/event machinery and the required privileged management interface | Protected pointer and lifecycle programs pass; delayed arithmetic/memory completions cannot update a retired issuing context. |
| 4 — physical and system expansion | Board integration, then selected external memory, peripherals and concurrency extensions | Target-specific synthesis/place-and-route, on-board tests and the corresponding new formal/conformance obligations pass. |

Synthesis is an early feedback activity within these increments, not something
to defer until the complete ISA or operating system works. A board need not be
connected for synthesis/place-and-route, but a concrete part, clocks and realistic
constraints are required for meaningful reports. A suggested value such as
100 MHz is an experiment until the selected implementation meets its constraints.

The initial acceptance demonstration is:

1. An authorized request reads/writes the expected object bytes.
2. A forbidden request leaves protected payload and metadata unchanged except
   for explicitly permitted fault bookkeeping.
3. A request paused before commit, then ordered after revocation, is denied.
4. A request committed before revocation remains a completed operation; the
   ordering is recorded rather than pretending its effects were rolled back.
5. Backpressure and repeated clocks cannot cause duplicate commit.

## Differential verification

Compare architectural completion events, not a fixed number of RTL clock ticks
per Rust step. The observation record should cover, as applicable:

- Issuing context, instruction identity, PC before/after and success/fault/halt.
- Register and flag effects, including protected pointer-kind changes.
- Memory write spans, bytes and protected metadata changes.
- Fault reason and context; destination/state preservation required on denial.
- Protected frame, return and event-context effects as those features enter
  the declared subset.

Rust maps and RTL tables need not share internal layouts. Define a projection
from each implementation into the same architectural observations. Supply the
same initial object/authority state and ordered external events to both models.
For changes occurring during an outstanding access, exercise Rust's fabric
transaction stages explicitly; a single opaque CPU `step` is not enough to
represent every hardware interleaving.

Use directed hostile cases and reproducible randomized instruction/request
sequences. Vary response delays and revocation/reset timing. Preserve the seed,
image, configuration, last accepted/committed transaction and waveform on
failure. Set configurable cycle and progress deadlines so a broken handshake
produces a useful failure instead of an indefinitely running test.

## Capacities and implementation boundary

Carry forward the resource-limit lesson from the native compiler. Table depths,
queue slots, BRAM size and implementation widths must be explicit parameters
with validation and exhaustion behavior. Distinguish:

- **Architecture:** instruction encodings, value representation and protected
  semantics. Changing these is an architecture change, not a capacity override.
- **Hardware capacity:** elaboration/synthesis parameters determine the actual
  circuitry. A runtime setting cannot create additional physical table entries.
- **Operating policy:** admitted objects, requests and per-owner use may be
  selected within the implemented hardware capacity.

Measure payload and metadata storage, lookup cycles, arbitration, LUTs, registers,
BRAM usage and critical paths. Do not infer a million-object capacity or parallel
single-cycle pointer checking from the software representation.

Before translating management functions, define the hardware enforcement
boundary and the privileged command interface for grant/revoke, seal, placement
and lifecycle changes. Software collections and service bookkeeping need not
all become circuitry. Boot, debug, maintenance and any auxiliary ARM access must
be included in the non-bypass design.

## Tools and work still deferred

SystemVerilog is the preferred starting language for typed records, enums and
explicit sequential/combinational logic. `always_ff` and `always_comb` express
intent; complete assignments, lint and synthesis inspection are still required
to avoid unintended storage. BRAM latency depends on the chosen primitive,
registering and surrounding control; use the request/response contract instead
of assuming a universal one-cycle response.

Verilator can compile SystemVerilog into a C++/SystemC model for a simulation
harness. Plan simulation development on the Mac and a supported x86-64
Linux/Windows host for Vivado. AMD's current supported-host list does not include
Apple Silicon macOS. Confirm the chosen release, target part and any IP licensing
when hardware work starts; no tool, board or license is acquired by this note.

Official references checked 2026-12-14:

- [Verilator overview](https://verilator.org/guide/latest/overview.html).
- [Verilator warning reference](https://verilator.org/guide/latest/warnings.html#latch).
- [AMD Vivado synthesis guide](https://docs.amd.com/r/en-US/ug901-vivado-synthesis).
- [AMD Vivado supported operating systems](https://docs.amd.com/r/en-US/ug973-vivado-release-notes-install-license/Supported-Operating-Systems).

Next action when this direction is resumed: specify the minimal fabric protocol
and its architectural observation record in Kleis. The immediate Anka task
remains completing the native compiler and runtime needed for working nano.

## Later numerical and symbolic workloads

The long-term workload list includes **Kleis, Z3 and LAPACK**. This is a reason
to investigate memory capacity, cache behavior and numerical acceleration after
the nano milestone; it is not a board requirement or an RTL implementation
commitment today.

LAPACK provides single/double precision real and complex routines and depends on
BLAS. FP64 is a useful future target for Engin's numerical workloads. Profile the
actual algorithms before choosing scalar instructions, a vector unit or a BLAS
accelerator. Z3/Kleis also require measurement: heap allocation, pointer access,
branching and working-set size matter, but no universal memory requirement or
bottleneck is established. The earlier Kleis UTF-8 timeout was repeated symbolic
translation before the final Z3 check; faster hardware would not correct that
expansion strategy.

Three deployment paths need separate contracts:

| Path | What must be implemented |
|---|---|
| Native Anka64 floating point | Define precision, rounding, exceptional results, traps, register/kind rules and ABI, then implement and verify the unit. Review Apple Silicon/Arm behavior before selecting semantics. |
| FPGA numerical accelerator | Define bounded matrix buffers, authorized transfers, completion identity, cancellation and numerical behavior. Existing integer DSP slices are building blocks; they do not by themselves implement a complete FP64 unit. |
| Auxiliary ARM numerical service | Cross an explicit service/ABI boundary with authorized input/output buffers. The ARM processor's FPU does not execute Anka64 instructions or automatically provide Anka64 pointer protection. |

A Zynq-family device can be a candidate because it combines programmable logic,
a hard processor system and external-memory interfaces. Zynq-7000 and Zynq
UltraScale+ have different processor architectures and resources. Evaluate the
specific part and board after synthesis and workload measurements. There is no
claim here that a particular board has enough logic for the complete protected
core, metadata, caches and an FP64 accelerator. Board prices and availability
must be checked when purchasing is actually proposed.

AXI is a candidate transport **behind Anka's authorization and commit checks**.
It does not supply those checks itself. ARM, DMA, accelerators, debug masters and
caches must either pass through the protected boundary or have a narrowly defined
trusted role. Define ordering, burst boundaries, error propagation and metadata
consistency explicitly. Zynq UltraScale+ HP and HPC connections have different
coherency properties; attaching an AXI port is not a proof of coherent or
capability-safe shared memory.

Do not reserve an FP register file, custom opcodes or a coprocessor protocol solely
from this discussion. First specify the numerical contract, protection boundary
and measured workload, then compare implementation alternatives. Nano and the
native C compiler remain the immediate milestones; LLVM and native RTL remain
future work.

Primary references for that later investigation:

- [LAPACK project](https://netlib.sandia.gov/lapack/): precisions and BLAS dependency.
- [AMD K26 processing system](https://docs.amd.com/r/en-US/ds987-k26-som/Processing-System).
- [AMD KV260 product details](https://docs.amd.com/r/en-US/ds986-kv260-starter-kit/Product-Details).
- [AMD K26 data sheet](https://www.amd.com/content/dam/xilinx/support/documents/data_sheets/ds987-k26-som.pdf).
- [AMD Zynq UltraScale+ technical reference](https://docs.amd.com/r/en-US/ug1085-zynq-ultrascale-trm/Functional-Description).
