# Anka64 register conventions

Reference for programmers, compiler authors and reviewers. It is written to move
into the Anka64 manual. Each rule says where it comes from, and rules that are
not implemented yet are marked **Proposed**.

Status labels used on this page:

| Label | Meaning |
|---|---|
| **Implemented** | The Rust machine or the AnkaCC emitter does this today. |
| **Specified** | A Kleis theory states it. It may or may not be enforced yet. |
| **Proposed** | A design decision that is not implemented. |

## 1. The register file

Sixteen 64-bit registers, `r0` to `r15`
([`src/anka64/isa.rs`](../src/anka64/isa.rs:13)).

| Register | Name | Role |
|---|---|---|
| `r0`–`r11` | | General purpose. Six of these also form pointer pairs (section 2). |
| `r12` | | General purpose, scalar only. It can never start or join a pointer pair. |
| `r13` | `fp` | Frame pointer. |
| `r14` | `lr` | Link register. `CALL` writes the return address here. |
| `r15` | `sp` | Stack pointer. |

`fp`, `lr` and `sp` are ordinary architectural registers that the convention reserves.

## 2. Pointer pairs

**Implemented** (`pointer_pairs: [Option<ScopedPointer>; 6]` in
[`core.rs`](../src/anka64/core.rs:207); [`anka107_pointer_kind_abi.kleis`](../theories/anka107_pointer_kind_abi.kleis:5)).

A protected pointer is 16 bytes: a handle word and a byte-position word. Held in
registers it occupies a pair that starts on an even register:

```
r0/r1   r2/r3   r4/r5   r6/r7   r8/r9   r10/r11
```

- A pair starts at `r0`, `r2`, `r4`, `r6`, `r8` or `r10`. No other start is valid.
- The kind and bounds of the pointer live in trusted side state, not in the
  register words. Application code cannot read, copy or set them.
- **Writing either half of a pair clears its pointer** (`write_register`,
  [`core.rs`](../src/anka64/core.rs:303)). Any integer write to `r8` or `r9`
  turns that pointer into plain integers.
- A plain integer move cannot copy a pointer. Only the pointer operations
  (`PMOV`, `PLOCAL`, `PLOAD` and so on) transfer one.

## 3. Calling convention

**Implemented** for up to 8 lanes; see section 4 for the lane rule.

### 3.1 Passing arguments

Arguments go in `r0` to `r7`, assigned left to right. These eight registers are
the **argument lanes**.

| Parameter | Lanes used |
|---|---|
| Integer, `char`, `_Bool`, any scalar | one lane |
| Pointer | **two lanes, starting on an even lane** |

If a pointer would start on an odd lane, that lane is skipped and stays unused.

### 3.2 Returning results

| Result | Register |
|---|---|
| Scalar | `r0` |
| Pointer | `r0`/`r1` |

### 3.3 Who preserves what

**All of `r0` to `r12` are caller-clobbered.** There are no callee-saved
registers. A caller that needs a value after a call keeps it in its frame.
A live pointer is kept in a typed 16-byte spill cell, so that its tag survives.

This is why AnkaCC evaluates every argument into a frame slot first and loads the
argument registers only just before `CALL`.

### 3.4 What `CALL` and `RET` do

`CALL` writes `lr` and pushes a return authority on a protected return stack.
It does not change `r0`–`r12`. `RET` is checked against that stack, so a forged
`lr` cannot redirect control.

## 4. The lane rule

The limit is **eight register lanes, not eight arguments.** Pointers use two.

| Signature | Lanes | Fits |
|---|---|---|
| eight `int` | 8 | yes |
| four pointers | 8 | yes |
| pointer, pointer, pointer, `int`, `int` | 8 | yes |
| nine `int` | 9 | no |
| four pointers and an `int` | 9 | no |
| `regexec`: pointer, pointer, `int`, pointer, `int` | 9 (lane 5 is skipped) | **no** |

The compiler rejects a function with more than eight lanes (status 12).
The last row is the real signature of GNU `regexec`, the case that drove TC144.

References: [`ankacc2_abi2.c`](../userspace/system/compiler/ankacc2_abi2.c:1955)
(`q52`, callee) and `:2813` (call site);
[`anka110_extended_calls_aom_core.kleis`](../theories/anka110_extended_calls_aom_core.kleis)
(`ea_next_lane`).

## 5. Registers the compiler uses itself

**Implemented** (AnkaCC emitter, [`ankacc2_abi2.c`](../userspace/system/compiler/ankacc2_abi2.c)).
Application code compiled by AnkaCC can rely on none of these surviving any operation.

| Register | Compiler use |
|---|---|
| `r4`/`r5` | Expression accumulator (`r4`) and second operand (`r5`). Scalar operations use `r5`/`r4`. A pointer expression temporary is the `r4`/`r5` pair. |
| `r8` | **Destination of `PLOCAL` on every local load or store** (`q61`, `q62`). Clobbered by every parameter store in a function prologue. The docs call it emitter scratch ([`STRINGS_RUNTIME.md`](STRINGS_RUNTIME.md:690)). |
| `r10`, `r12` | Short-lived scratch inside some expansions (scaling, comparisons). |
| `r11` | Save register in `qtregconvert`, which narrows a sub-64-bit integer in place. |

The compiler also keeps each function's local slots in the `PFRAME` frame and
reaches them through `PLOCAL`, never through raw `fp` arithmetic.

## 6. Syscalls

**Implemented** ([`os.rs`](../src/anka64/os.rs:2820)).

| Register | Role |
|---|---|
| `r0` | Syscall number on entry. Primary result on return. |
| `r1`–`r3` | Arguments. Additional results are returned here (for example `SYS_RECV` returns a tag in `r1`). |
| `r1`–`r8` | `SYS_SPAWN` takes up to eight (code, grants, maps, layout). |
| `r10` | `SYS_WAIT` returns its structured tag here. |

Protected applications make syscalls through the protected image: the kernel
reads the registers together with their pointer kinds (`protected_syscall_image`)
and rejects a pointer where it expects an integer, or the reverse.

## 7. Overflow arguments: the argument block

**Proposed** (TC145 candidate). Not implemented. The compiler still rejects any
signature over eight lanes.

A parameter that does not fit the remaining lanes **spills**, and so does every
parameter after it. This follows the CHERI purecap ABI, which passes overflow
arguments through memory behind one bounded capability.

| Rule | Value |
|---|---|
| Spill rule | The first parameter that does not fit, and all later ones, go in the block. |
| Block location | A frame local of the caller. It is **not** on the shared stack. |
| Slot layout | Scalar: 8 bytes, 8-aligned. Pointer: 16 bytes, 16-aligned (a typed cell). Length rounds up to 16. |
| Size limit | 128 bytes. |
| Pointer register | **`r10`/`r11`.** |
| Callee view | Exactly the block, read-only. |
| Entry rule, every call | `r10`/`r11` are **set on every call**. No spill: null, meaning untagged with both words zero, so a stale pointer from an earlier call cannot pass for a live block. Spill: a tagged pointer naming exactly this caller's block, with matching identity and generation. |
| Capture | The callee reads `r10`/`r11` before it writes any register, because `qtregconvert` clobbers `r11`. |
| Lifetime | The block dies with the caller's frame. A stale or escaped pointer faults. |

Why `r10`/`r11`: `r0`–`r7` are lanes, and `r8` is the `PLOCAL` destination that
the emitter clobbers on every local access. `r10`/`r11` is the only pair left.
The caller loads it last, right before `CALL`. The callee must capture it before
any other use, because `qtregconvert` clobbers `r11`.

The callee copies spilled parameters into its own frame on entry, as it already
does for register parameters. A C function can therefore still modify its
parameters while the caller's block stays read-only.

Variadic functions are out of scope.

Theories:
[`anka110_extended_calls_block_core.kleis`](../theories/anka110_extended_calls_block_core.kleis),
[`anka110_extended_calls_block.kleis`](../theories/anka110_extended_calls_block.kleis),
[`anka110_extended_calls_block_false_witnesses.kleis`](../theories/anka110_extended_calls_block_false_witnesses.kleis).
The threat model for the block is in
[`anka110_extended_calls_block_threats_core.kleis`](../theories/anka110_extended_calls_block_threats_core.kleis)
and its two companions.

### 7.1 Decision: the block register is set on every call

**Decided** (2026-12-19, developer acceptance). **Proposed** as implementation.

Every call sets `r10`/`r11`, including the large majority of calls that spill
nothing:

| Call | `r10`/`r11` on entry |
|---|---|
| Spills nothing | Null: untagged, both words zero. |
| Spills | A tagged pointer to this caller's block. |

The compiler emits this unconditionally. It does not track whether the pair
might already hold zero.

**Why.** A callee must be able to trust the pair without inspecting history. If a
non-spilling call left a stale pointer in `r10`/`r11`, a callee could mistake an
old block, possibly from a retired frame, for its own. Zeroing on every call
removes that class of error.

**Precedent.** The CHERI purecap ABI makes the same rule: "If there are no
on-stack arguments, callers are responsible for ensuring that `c13` contains a
zero capability" (CTSRD-CHERI `CompilerDoc`, `ABI/ABI.tex`, section "The purecap
ABI"). CHERI's compiler also zeroes the register on every call without stack
arguments, and its source notes this as overhead.

**Cost.** Two extra instructions per call, in emitted code and in the
interpreter. This has not been measured. It is small next to what a call already
does (`PLOCAL` plus a store per parameter, `CALL`, `PFRAME`).

**Deferred optimisation.** CHERI's source suggests forwarding the register or
making it callee-saved, so the null value survives across calls. Anka has no
callee-saved registers (section 3.3), so that route does not exist here. The
alternative is for a later optimizer to omit the zeroing when it can prove the
pair is already null. The compiler does not do this: it always emits the reset,
and the optimizer decides what to drop. That optimizer belongs to the post-nano
work in [`NATIVE_COMPILER_OPTIMIZATION.md`](NATIVE_COMPILER_OPTIMIZATION.md). It
needs a theory witness that each omitted case is safe, and measurement on a real
workload such as nano.

**Implemented: the reset.** In the protected profile (`*68480>=2`) the compiler
emits `movi r10,0` and `movi r11,0` after the last argument-lane load and
immediately before `CALL`, in both
[`ankacc2_abi2.c`](../userspace/system/compiler/ankacc2_abi2.c) and
[`ankacc2_stage3.c`](../userspace/system/compiler/ankacc2_stage3.c). The two
instructions come before the code position is recorded for the call relocation.
The legacy profile (`<2`) does not emit them. The ordering rule is
`eb_set_last_ok`, with hostile witnesses `FALSE-EB-37` to `FALSE-EB-41`. The
spill case, where the pair holds a block pointer, is still **Proposed**.

Specified by `eb_entry_pair_ok` in
[`anka110_extended_calls_block_core.kleis`](../theories/anka110_extended_calls_block_core.kleis);
hostile witnesses `FALSE-EB-28` to `FALSE-EB-36` cover a stale pointer, leftover
bits, a null pair on a spilling call, a wrong allocation, an old generation and a
late capture.

## 8. Quick reference

```
r0..r7    argument lanes (pointer = even pair), r0 = scalar result, r0/r1 = pointer result
r4/r5     compiler expression temporaries
r8        compiler scratch: PLOCAL destination, clobbered on every local access
r10/r11   (proposed) block pointer, set on EVERY call: null when nothing spilled (7.1)
r12       scalar-only scratch
r13 fp    frame pointer
r14 lr    return address
r15 sp    stack pointer

pointer pairs start at r0, r2, r4, r6, r8, r10
r0..r12 are all caller-clobbered
```

## 9. Known gaps in this page

- `r9` has no named compiler role in the emitter that I found. I counted literal
  register operands, which misses registers passed as variables, so treat
  "unused" as unverified.
- The syscall table in section 6 lists the conventions I read in `handle_syscall`.
  Other syscalls may use registers differently.
- The per-call cost of section 7.1 is an estimate, not a measurement.
- Section 7 is a proposal. Do not rely on it until the theory gate and the
  implementation land.
