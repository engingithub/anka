# BA155 — protected byte-instruction runtime

2026-12-24. [Laptop acceptance](BYTE_ACCESS_ACCEPTANCE.md). **Native,
focused Rust, exact guest fixed-point, both guest paths and broad
integration regression passed** (2,595 passed, 0 failed, 55 ignored).
Measured performance comparison remains separate.
The formal BA155 and TC134 theories are unchanged.

## Selected refinement

Both AnkaCC producers lower the canonical protected byte intrinsic as follows:

| Request | Lowering |
|---|---|
| Known mode 2, known numeric operand 1 | byte-width PREAD, result in the existing scalar expression lane |
| Known mode 3, known numeric operand in 0..255 | byte-width PWRITE, then scalar zero |
| Known mode 3, dynamic numeric operand | unsigned <=255 check; byte-width PWRITE and zero on the valid arm, existing SYS_BYTE_CHECK TRAP on the invalid arm |
| Other modes, unknown mode, unknown mode-2 count, invalid constant, unrelated intrinsic | existing checked lowering |

The operands are evaluated by the existing expression machinery once; the
range branch uses the saved operand, not a reevaluation. Unevaluated
expressions do not publish sites. No new ISA instruction, syscall,
pointer format, plain-memory flag, POSIX semantics or guest-authority
source has been introduced. The string library algorithms are unchanged.

### Why ordinary PREAD/PWRITE are insufficient

TC134 excludes even partial intersections with stale or live protected
pointer cells. Ordinary scalar instructions do not have that same
contract. BA155 therefore uses the existing sealed TC144 site-record
geometry to bind a stricter access to an exact PREAD/PWRITE instruction:
record kinds 2 (read) and 3 (write), no arguments or packet, canonical
scalar descriptor, exact byte-width opcode/register encoding. The C
linker checks the record and rebases the usual module site table; the
Rust validator checks the exact word, frame, uniqueness, layout and
record/index correspondence against the sealed program. Older consumers
that reject these previously unused kinds fail closed; this is a
coordinated compiler/linker/MCPUR change, not a new ISA encoding.

On each marked instruction, the core verifies current sealed-program
identity/mapping and scalar argument tags and values, authenticates the
pair, then executes the original TC134 `string_byte` operation under a
single exclusive Fabric borrow. This is dynamic enforcement, not a cached
claim of object plainness. It checks current context and backing,
bounds, user permissions, physical/shadow pointer-cell exclusion, heap
ownership where applicable, and union access and commit. No byte or
success result is published on rejection. Normal unmarked PREAD/PWRITE,
PLOAD/PSTORE, span/pair/cursor operations and all other services retain
their existing semantics.

When a marked request cannot satisfy the access guard, the shared TC134
checked operation refuses it, with the same terminal ProtectionFault
classification through the existing instruction-fault path. No unchecked
access or retry occurs. This is the semantic legacy refusal, not a
second literal TRAP. The faulting instruction PC, scratch registers,
exact diagnostic record and timer/interrupt opportunities can differ
from the old multi-instruction TRAP sequence; C-visible results and
protection effects, not per-instruction trace identity, are the required
refinement. The existing per-instruction boundary is retained; this is
not a bulk access, preauthorization TRAP, new scheduler, or
whole-library-call atomicity.

### Expected byte-service TRAP reduction

These counts describe the successful source-derived path, not a measured
speedup. All span/pair/cursor checks remain. The dynamic byte-write
branch retains the original fallback in the emitted code but does not
take it for the library's masked byte values.

| Routine, successful complete path | Before | After |
|---|---:|---:|
| strlen, N nonzero bytes and NUL | N+2 | 1 |
| strnlen, N-byte bound without NUL | N+1 | 1 |
| memset, N bytes | N+1 | 1 |
| memmove, N bytes | 2N+1 | 1 |
| memcmp, N equal bytes | 2N+2 | 2 |

Pointer arithmetic, byte checks inside PREAD/PWRITE, dispatch,
preemption, heap and Fabric validation remain. The native tests count
static service TRAPs in the actual marked library functions (zero in
the read helper, one invalid-value fallback in the write helper).
End-to-end retired instruction/trap counts, latency and throughput still
need laptop measurement before a performance claim; no speed-up ratio
is asserted.

## Resource policy

No runtime ceiling was increased. The byte-site records consume the
existing configurable compiler/linker output, scratch, signature and
validation budgets. The new sorted lookup index reserves one 16-byte
entry per existing BA155 128-byte wire record; count is bounded by the
selected call-validation work budget, allocation is fallible, and empty
programs allocate no byte index. No per-byte descriptor or authorization
cache is allocated. The same configured dispatch, quantum, application
round, storage, memory and trace limits apply. All supplied policy files
and external overrides remain operator-selectable; the only new
configuration is the existing-style configurable acceptance watchdog
profile. No fixed-point comparison is weakened.

## Evidence and change-impact test selection

- Laptop formal report supplied by the developer: 243 positive and
  243 explicitly disproved hostile BA155 witnesses, nine Python checks.
  Existing TC134 recheck: 536 positive and 536 hostile witnesses
  (historical evidence from the formal checkpoint).
- Formal source SHA observations are not silently overwritten; the
  separate runtime source ledger identifies the four exact changed
  source observations and binds the two extra implementation files.
  No Kleis theory or predecessor source is changed.
- Native tests exercise both actual C producers and the C linker,
  including byte-identical AOMs, exact instruction width, malformed
  records, relocation, ordinary instructions, range and mode fallback,
  TC134 library and negative C sources. The fixture used by the focused
  Rust test is reproducible by both native paths.
- Laptop first attempt: Rust build, storage preflight and
  `ba155_atomic_byte_rules_and_unchanged_scalar_access` passed.
  `ba155_sealed_instruction_sites_execute_without_trap` incorrectly used
  an array-decay fixture that requires an existing array-view TRAP.
  The bare-core test cannot resume it and faulted at the default vector.
  The corrected scalar-address fixture uses the same byte intrinsics,
  preserves both exact marked instructions and contains **no TRAP of any
  kind**. Both native producers must reproduce it; the Rust test also
  checks every word and refuses unexpected event entry. This correction
  changes no production compiler, instruction, protection or policy code.
  The corrected fixture allows guest acceptance to proceed.
- The subsequent laptop guest run reached the application phase but hit
  the host silence watchdog at round 250. The current pointer identity
  stayed constant while its offset decreased from 4674 to 2713,
  indicating genuine traversal progress, not a demonstrated cycle.
  Retained transaction records grew from 1,003,883 to 1,388,197;
  scheduler rounds progressively slowed from about 43 to 58 seconds.
  The cause is BA155's selection of the generic development receipt
  runner instead of the existing TC134 bounded application realm.
  The Stage-3 acceptance now uses TC134's protected rebuild and
  accounted C execution path, with the same source bundles, authority,
  complete-byte fixed point and configured limits. Each result also
  checks monotonic transaction progress and retained records within the
  selected capacity. The existing TC134 trace-retention regression is
  a focused acceptance prerequisite. ABI-2 already uses its accounted
  publication runner and is unchanged. The corrected laptop execution passed all eight cases on each path;
  one trace record was retained after each Stage-3 case, with the
  complete TC134 witness processing 1,757,172 transactions in 1.718s.
  No timeout or capacity was increased.
- Native bootstrap preflight passes under the unchanged selected
  compiler, service, structure and linker-memory policies
  ([geometry evidence](BYTE_ACCESS_PREFLIGHT.json)). This is **not**
  a guest fixed point or protected runtime result.
- Focused laptop tests explicitly exercise per-access revalidation and
  physical partial-pointer-cell rejection, unchanged ordinary reads,
  actual sealed PREAD/PWRITE execution without a TRAP, TC134
  predecessor checks and storage preflight.
- Guest acceptance compares complete compiler AOM and linked-image
  bytes, runs both Stage-3 and ABI-2 against the real string library,
  TC134's existing comprehensive positive witness, single-evaluation
  and byte boundaries, and explicit negative programs for pointer-cell
  access, read-only storage, one-past, stale heap and invalid write.
- CPU execution, protection and executable-site validation are broad
  impact. Run the focused laptop checks and exact guest witness first;
  run the full regression once before the BA155 integration merge.
  The developer completed this selection on 2026-12-24 (2,595 passed,
  0 failed, 55 ignored). The acceptance runner does not silently run
  full regression by default.

```sh
bash scripts/check-anka110-byte-access.sh
bash scripts/check-anka110-byte-access-runtime.sh --native
python3 scripts/preflight-anka110-byte-access.py
bash scripts/check-anka110-byte-access-runtime.sh --focused-only
bash scripts/check-anka110-byte-access-runtime.sh --guest-only
# Broad integration checkpoint, only after focused and guest success:
bash scripts/check-anka110-byte-access-runtime.sh --full-regression
```

No remote Cargo, Rust compile or tests were run. The next pinned GNU
dependency blocker remains `uchar.h` (TC154); BA155 changes byte-access
lowering, not the availability of that header or the nano milestone.
