# Protected atomics in the Anka reference core

PAT1 is an opt-in instruction extension for the Anka reference machine. See
[AT02–AT04](AT02-AT04.md), [AT06](AT06.md) and [AT07](AT07.md). Reference
execution, independent instruction comparison, and three-engine acceptance
are distinct milestones. The implementation does not advertise Rust atomics,
change the C ABI, modify AnkaCC output, or alter event delivery and return.

## Activation

1. The trusted machine builder calls `Fabric::configure_protected_atomics(Limits { cells, storage_bytes, ranks })` before frame admission. Ordinary Fabric construction leaves PAT1 disabled. Pick a nonzero cell count and global SC rank ceiling. `Fabric::protected_atomic_bytes(cells)` computes the requested accounting minimum. Actual vector capacity, directory and logical scratch must fit the selected byte budget. The directory has no per-instruction growth. Space is charged separately from the heap backing and the compiler service. This is a value-storage allowance, not a host stack or RSS bound.
2. Admit the sealed frame image with the current call and frame checks. The loader rejects PAT instructions on a disabled Fabric. Execution requires a live matching user frame, call depth, sealed code, current mapping, and a protected pair for the address. Raw XCHG remains forbidden. AOM version 7 and call contracts are unchanged. No guest syscall can enable PAT or manufacture its grants.
3. After the descriptor has been issued and before guest use, trusted policy calls `core.reserve_protected_atomic(&mut fabric, address_pair, bytes, Permissions(mask), initialized)`. This takes an existing typed address. Declare a fresh scalar span or zeroed 16-byte pointer cell. The flag is a trusted initialization assertion subject to the aggregate byte checks. Leave it false for an initializing store. Registration never infers a non-null reference from bytes. Frame declarations constrain pointer slots. The trusted loader must know the layout for heap and shared allocations. No automatic promotion of ordinary application storage is enabled.
4. Retain the returned epoch for `revoke_atomic_grant`. Revocation blocks subsequent access while keeping the reservation in force. No stale epoch may reauthorize use. Frame retirement and public object destruction or revocation discard the appropriate public rows and clear payloads. Private authority retirement releases rows after the existing drain. Scrub and clean release remain mandatory. Object relocation, seal, local lifetime rebinding and private realloc are refused for affected live reservations. A new trusted grant requires a new reservation after teardown.

## Encoding and outcome

The [description](../src/anka64/desc.rs) assigns six-bit opcode 0x36 to
`pat`. [Instruction](../src/anka64/atomic.rs) and `Asm64::pat` use one
32-bit R-format word. This allocation is local to Anka pending consumer review.

| Bits | Meaning |
| --- | --- |
| 31–26 | 54 |
| 25–22 | Result register or 15 |
| 21–19 | Address pair divided by two |
| 18 | Scalar 0 or typed pointer 1 |
| 17–14 | Input, desired value or count/mask register, otherwise 15 |
| 13–10 | Expected register for CAS or positive scale register for pointer displacement, otherwise 15 |
| 9–6 | CAS success register or 15 |
| 5–0 | Operation selector |

Scalar selectors use four times the zero-based ordinal plus log2 of the byte
width (1, 2, 4, 8). In order the operations are load, store, exchange,
strong CAS, weak CAS, add, subtract, AND, OR, XOR, NAND, signed min, signed
max, unsigned min and unsigned max. Pointer selectors 0 through 9 are load,
store, exchange, strong CAS, weak CAS, forward, backward, address AND,
address OR and address XOR. All other shapes fail decoding. The wire
sentinel 15 represents the absent Kleis operand 255. Address and value pairs
start at an even register R0 through R10. Word operands end at R12. Capture
precedes writeback. The address is disjoint, the CAS flag cannot destroy
a result or typed source, and scalar writes clear overlapping register tags.

All instructions have sequentially consistent ordering. Weak CAS executes
as strong. Source-order validation belongs to future language lowering.
One exclusive mutable Fabric borrow covers acquisition, current authority,
observation, staging and publication. It is the synchronous equivalent of
an uninterruptible issue-to-terminal interval. No PAT ticket escapes, so
there is no outstanding PAT pin, cancellation queue or join with a later
completion. The existing heap CPU work census excludes pre-existing private
work at registration. Its existing closure and drain checks still run.
Asynchronous implementations require additional AT01.1 ticket machinery.

Public active RAM needs one valid grant covering the request with all of
mask 9, 10 or 11 for load, store or RMW respectively. A failed CAS still
requires 11. The private route verifies live owner, process, context, CPU,
reservation, private extents, logical bounds, initialization, rights and
independent atomic policy. No public heap mapping is installed. Public
scalar sharing requires a separate authenticated descriptor and complete
grant for each participating domain. Typed cells remain domain-bound.
All reservations exclude overlapping ordinary data traffic, including DMA
at precommit. Trusted physical reads remain available for diagnostics.
Union-guarded storage and opaque values are excluded from this revision.

Every success advances the rank. The cell's writer stamp and aggregate
write count advance only for publication, including a same-value success.
`last_atomic_event()` is a single observation slot. Sample it after each
step and check the rank for freshness. A store returns no old value.
A mismatch returns the old value and false, preserving bytes and tags.
Exhausting the configured rank yields `AtomicRankExhausted`. A denial
changes no operand, PC, register, reservation, rank or event. Instruction
fetch and fault reporting have their existing separate accounting.

The reserved typed tag lives in the PAT directory. Both 64-bit words must
match its protected value or be canonical null. Null retains the reservation.
A store can replace an expired referent. Observations reauthenticate the
old value. CAS validates both inputs on a miss. TC107 slot and generation
identify the allocation. Narrower views keep that identity and compare by
position while the observed token retains its actual bounds. Pointer
arithmetic checks remaining view distance before multiplication. Address
masks apply to the logical address. No operation manufactures a token.

## Laptop checks

Run `bash scripts/check-protected-atomics-runtime.sh --quick` first. The
runner records source hashes and writes a ZIP under
`target/atomic-runtime-acceptance`. It reads the sibling Rust target if
available and rejects capability drift. Set `ANKA_CRANELIFT_DIR` for another
checkout. AT09 remains closed even if every reference test passes.

| Mode | Evidence |
| --- | --- |
| `--quick` | Descriptor and generated theory consistency, encoding, deterministic register and memory checks, heap, calls, frames, two CPUs, prepared DMA, and the independent reference differential |
| `--reference` | Repeat the instruction differential only |
| `--formal` | R4.1 Kleis suite, negations and AT07 exploration using the installed formal package |
| `--fixed-point` | Concrete P106 generation chain including exact linked bytes and geometry |
| `--full-regression` | Reference differential plus the non-ignored Rust library, including the concrete fixed point. This excludes historical ignored guest suites |
| `--profiles` | Fresh reference comparison followed by two required external adapters |

The two-CPU test repeats a scheduled handoff, with an interrupt suspending
A while B publishes. Set `ANKA_AT08_ROUNDS` to choose the finite repeat
count. A separate case prepares a DMA write before registration and requires
zero partial effects on denial. These cases cannot establish lock freedom,
arbitration fairness, unbounded drain or asynchronous cancellation.

## AT08 adapter contract and outstanding work

The independent Python producer sends 415 tab-separated scenarios. Each line
has an ID, an eight-digit hex instruction, initial value, input and extra
operand. Numbers other than the word are decimal. Use a fresh 64-byte frame
at 0x8fc0 with R0 pointing to its first 16 bytes and R2 pointing to a
32-byte referent at 0x8fd0. Use the selected width, mask 11 and a fresh
uninitialized reservation. Initialize via a PAT store. Execute the supplied
word with R6 input, R8 extra and R12 flag initially 9. For pointer values,
UINT64_MAX means null and other values are offsets in the R2 allocation.
Count and scale registers are ordinary words. The exporter checks the
observed register tag, backing words, storage tag and denial snapshot.

The output has eight tab-separated fields in original order. Emit ID,
status (`ok` or fault name), old value, CAS flag, final memory value, rank,
last writer rank and cumulative publications. Use `-` for absent results,
`null` for a null pointer, decimal offsets for other pointers and unsigned
decimal words for scalars. The setup store counts as rank 1. Only the input
corpus goes to adapters. Set `AT08_MCPUR2_RUNNER` and `AT08_QEMU_RUNNER` to
executable paths accepting input and output paths as their two arguments.
`AT08_PROFILE_TIMEOUT_SECS` defaults to 900 per adapter. The runner will
fail if either adapter is absent. Adapter hashes identify supplied binaries
but cannot prove which engine produced a trace.

The reviewed anka-qemu generator (b4d2529) derives the decode table from
Anka. Review its ISA baseline change and implement protected execution in
the standalone engine before accepting a replay. MCPUR2 needs its own
instruction and memory integration. Keep TRAP and ERET conventions specific
to each profile. The reviewed anka-cranelift target (3a69f1b) retains
`max-atomic-width = 0` and `atomic-cas = false`. Neither companion is patched.

Even identical instruction traces leave the [AT07 recurring contention and
drain obligations](AT07.md#at08-acceptance-under-recurring-contention) open.
Capture actual per-request eligibility, bypasses, cancellation outcomes,
grant epochs, pins, terminal events and scrub-before-reuse on each backend.
The reference serializes one request at a time and supplies no lock-free
guarantee. Resolve the Rust pointer layout, provenance, wrapping address and
progress contracts and obtain AT09 acceptance before enabling Rust atomics.
