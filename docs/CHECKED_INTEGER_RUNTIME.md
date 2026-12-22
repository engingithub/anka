# TC146 — checked integer implementation and native evidence

**State (2026-12-22): implemented through Stage-3 and ABI-2, native diagnostics
passed, pinned dependency audit refreshed. The [developer laptop guest
acceptance](CHECKED_INTEGER_ACCEPTANCE.md) passes the complete-byte
fixed point and both protected guest paths. Full ordinary Rust regression
is not shown.** The developer confirmed
the formal gate: 342 positive witnesses and 342 explicit hostile disproofs,
plus all eight Python contract tests. See [the contract](CHECKED_INTEGER.md).

## Implementation

- Target `/include/stdckdint.h` exports function-like `ckd_add`, `ckd_sub`,
  `ckd_mul` macros and the header version. The macros invoke typed reserved
  AnkaCC intrinsics rather than host builtins, fallback macros, or an implicit
  conversion to a common operand type.
- Both `ankacc2_stage3.c` and `ankacc2_abi2.c` recognize tokens 102–104.
  `qckkind` restricts participation to the ten selected standard integer
  kinds. An internal enum type marker 15 now survives declaration and lvalue
  conversion until promotion; enumerator constants remain int in the selected
  profile. Enum size, integer promotion and external type tag remain those
  of the existing signed-int representation. This is not an expansion to
  arbitrary enum underlying types or full enum-tag identity at the ABI.
- `qckparse` evaluates and snapshots the destination protected pointer and
  each operand once. This lowering chooses left-to-right evaluation; this is
  not a guarantee of a C-mandated evaluation order. The existing effect
  merge diagnoses known conflicting unsequenced local accesses, not arbitrary
  pointer aliasing. The destination type (not an operand rank) determines
  8-, 16- or 64-bit width and upper/lower representability.
- It first emits raw word add/sub/mul into r2. Signedness is decoded separately
  for the two operands, obtaining nonnegative unsigned magnitudes with
  two's-complement masks. Subtraction flips the second sign after determining
  its magnitude; negative zero is harmless. Same-sign addition checks
  `am <= limit` and then `bm <= limit-am`; opposite signs reduce to the
  magnitude difference and its sign. Multiplication takes the zero fast
  path before dividing the destination sign-dependent limit by nonzero bm.
  The emitted arithmetic never traps merely for mathematical overflow.
- The emitted result is a canonical boolean in r4. The cached typed pointer
  is loaded via the existing protected pointer path and the low word in r2
  is committed by **one** width-correct protected scalar store, on either
  overflow outcome. No read of the designated storage is emitted by the
  intrinsic itself; evaluation of the argument expressions may read objects.
  The protected store is responsible for authority, generation, bounds,
  scalar layout and write rights. An invalid access is a protection fault,
  not an arithmetic overflow return.
- These are protected application compiler intrinsics (profiles >=2), not
  a new facility in the restricted raw bootstrap language. No ISA change,
  AOM/frame wire-format change, runtime service, host dependency, or changed
  `cc2_fixed_point.rs` comparator. No new production resource policy or
  implicit change to package feature selections.

## Selected limits and observed native preflight

All production resource policies retain their established configuration paths.
The lowering allocates through the normal frame slot interfaces, charges
branches via the control fixup policy, and emits through the normal output
writer. Selected expression depth, work, workspace, source, frame, storage,
dispatch and transport limits apply; a refusal is not hidden by raising them.
The diagnostics explicitly force a one-fixup ceiling and a one-page output
ceiling, observe both compilers refusing, and restore the selected limits.
The existing output and workspace refusal/retry suites also pass.

| Measured native geometry | Bytes/count |
|---|---:|
| Stage-3 source | 121,600 |
| ABI-2 source | 187,335 |
| CC_B complete Stage-3 bootstrap code | 331,832 |
| CC_B function entries | 234 / 256 |
| Linked Stage-3 native AOM | 759,880 |
| Linked Stage-3 native image | 490,704 |
| Protected ABI-2 producer AOM | 3,757,048 |
| Protected ABI-2 linked image | 3,474,880 |
| Producer simultaneous output/scratch | 6,454,224 / 8,388,608 |
| Remaining simultaneous headroom | 1,934,384 |
| Protected producer functions | 242 / 256 |

These are **native observations**, not guest high-water marks or dispatch/
owner quota measurements. The source envelopes include the existing 8-byte
header. No memory, table, work, frame, storage or output limit was raised.
See [machine geometry and source identities](CHECKED_INTEGER_PREFLIGHT.json).
`ANKA_COMPILER_RUN_CONFIG`, `ANKA_STRUCTURES_CONFIG`,
`ANKA_PREPROCESSING_CONFIG`, `ANKA_COMPILER_MEMORY_CONFIG`,
`ANKA_LINKER_MEMORY_CONFIG`, `ANKA_COMPILER_SERVICE_MEMORY_CONFIG`,
`ANKA_COMPILER_STORAGE_CONFIG`, `ANKA_APPLICATION_RUN_CONFIG` and
`ANKA_REGEX_AUDIT_CONFIG` remain selectable. The acceptance wrapper also
allows `ANKA_TC146_ACCEPTANCE_CONFIG` and `ANKA_DEBUG_TIMEOUT_SECS` for the
wall-clock allowance, separately from machine dispatch fuel.

## Native verification

On the exact overlaid compiler sources, the new native suite proves
diagnostic agreement, not the guest VM itself:

- 3,000 operator/destination/operand-kind combinations (three operators and
  all ten kinds independently at each of the three positions). Entire AOMs
  from actual Stage-3 and ABI-2 C emitters are byte-identical.
- 519,000 boundary/random cases execute the actual emitted arithmetic
  instruction region and compare the boolean, destination width and low bits
  with Python's arbitrary-precision integer oracle. The region starts with
  already-canonical operand snapshots and stops at the protected store; it
  deliberately does not simulate capability authentication or claim guest
  execution.
- Real PP136 authorizes/expands the target header, both compilers compile
  the full guest probe and separate null, one-past and retired-during-operand
  sources, and the native linker accepts the resulting modules. Wrong
  arity, noninteger/const destination, unsupported operand kinds and
  conflicting local effects refuse emission.
- The complete native selection passed **64 tests** plus the compiler/placement
  preflight. This includes bootstrap source, integer types, control flow,
  output bounds and retry, workspace retry, and TC144 call regression.

See [selected native verification](CHECKED_INTEGER_NATIVE_VERIFICATION.json),
[runner log](CHECKED_INTEGER_NATIVE.log) and
[complete selected test output](CHECKED_INTEGER_NATIVE_TESTS.log).

## Laptop acceptance (do not substitute native diagnostics)

From the repository root, with the previously accepted formal packet
applied:

```sh
bash scripts/check-anka110-checked-integer-runtime.sh --guest-only
bash scripts/check-anka110-checked-integer-runtime.sh --full-regression
```

The default or `--native` selection runs no Rust. `--rust` adds the native
suite before the build-first guest selection. The two commands above reuse
the remote native evidence while independently rerunning current preflight;
`CARGO_TARGET_DIR` can explicitly select the previous build directory.
Logs and exact selected source/policy hashes are in
`target/checked-integer-acceptance/result-*.json`. A zero-test Rust filter
cannot pass the dedicated acceptance witness.

The ignored `tc146_guest_fixed_point_and_both_compilers` test keeps the
unmodified complete-byte AOM **and** executable fixed-point equality.
It separately constructs each real probe through the linked Stage-3 and
prepared ABI-2 paths, links and launches twice, requires exit 42 for the
arithmetic/effect probe, and requires actual architectural protection faults
for null, one-past and retired-during-evaluation destinations. It checks
fresh publication cleanup. The positive probe includes unsigned/signed
boundaries, overflow writeback, narrow neighbors and narrowly typed operands,
calls and increments, aliasing, short-circuit and sizeof, volatile and const
pointer qualification, heap storage and nested intrinsics. The developer has now run these guest checks successfully; the complete
ordinary regression requires separate evidence. No Rust compiler or Rust
test was run in the remote implementation/formal sessions.

## Pinned dependency audit

The exact nano 9.3 archive was recovered from the developer's existing
Library and its hash verified against the unchanged lock
(`a9affc52c9596ee0682bcdd4ceb3c0b235eb221d83d733dfd9b0dff45897cb0d`).
The original gettext and libiconv archives in the supplied source tree were
also verified by the existing audit. The full source-stable
[post-TC146 audit](CHECKED_INTEGER_DEPENDENCY_AUDIT.md) and
[JSON evidence](CHECKED_INTEGER_DEPENDENCY_AUDIT.json) cover 207 source units
and the separate probes; no resource refusal occurred. Regex passes the
checked-integer include and stops at **`stdcountof.h`, lib/regex_internal.h:31**.
Five dynarray candidates reach both compilers and stop at
`lib/malloc/dynarray.h:109` (`static inline size_t`, status 10);
the gettext stdio-consolesafe candidate now reaches both compilers and
stops at line 38 (status 9). Do not infer why from the cursor alone.
All 16 nano translation units still stop at signal.h. Gettext portability
configuration and generated libiconv iconv.h remain open.

No complete dependency library or nano build is claimed. The next scoped
formal/compiler dependency work is the source-derived array count contract
for stdcountof.h. In parallel, the native [NE147 contracts](NATIVE_EVENTS.md)
separate process/event semantics from the future signal.h adapter. The following regex include is stdint.h;
the audit must identify the subsequent actual diagnostic.
