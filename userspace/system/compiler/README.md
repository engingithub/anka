# Anka64 guest toolchain

## Current integration status (2026-12-05)

The explicit anka boot-image command uses the existing CC2 fixed-point/rebuild path ahead of boot and retains artifact and dependency bytes. Normal anka boot requires those selected images and does not invoke the compiler.

SU116/HB117 implementation is delivered; Rust compilation and actual hosted boot
acceptance remain pending on the laptop. See [the current runbook](../../../SETUP.md#hosted-boot-runbook).
Earlier slice-specific acceptance and limitations below are historical.

These are executable Anka64 userspace tools. The host transports and validates
artifacts; it does not replace guest C preprocessing, compilation or linking.

| Source | Current role |
|---|---|
| `ankacc2_stage1.c` | Preserved Phase 10.1 bootstrap checkpoint |
| `ankacc2_stage2.c` | Preserved Phase 10.2 declarations/type/ABI checkpoint |
| `ankacc2_stage3.c` | Accepted self-hosting compiler lineage and AOM producer |
| `ankacc2_abi2.c` | Protected producer with admitted source/workspace/output regions and checked growth replies |
| `ankapp.c` | Explicit-bundle, include-only guest preprocessor |
| `ankald.c` | Guest static linker, including protected frame and typed-module evidence |

## Lineage and ordinary invocation

Phase 10.6 established the concrete `CC2_0 → CC2_1 → CC2_2` fixed-point witness.
The protected ABI-2 producer is built from the accepted lineage; it is not itself
asserted byte-identical to the legacy compiler. `ankapp` and `ankald` retain their
explicit bootstrap/tool bindings. The old Stage 1/2 grammar and resource limits
are historical checkpoints, not the current protected language specification.

```sh
cargo run --release -- rebuild --include shared.h --run main.c helper.c
```

The service freezes source/tool/plan provenance before execution. Checked output
and workspace retries retain source identity and cumulative work, wait for actual
cleanup and admit a fresh producer. Successful compilation yields an exact,
READ-only relocatable artifact/receipt; guest linking and separately authorized
execution follow. A failed attempt cannot overwrite an earlier publication.

The ordinary coordinator supports two independent active jobs. Its acceptance
passed with A exhausted, B still correct, C reusing released backing, and stale A
aliases rejected. The command currently compiles module roots sequentially and
links in argument order. It accepts up to eight roots and 256 bundle members;
canonical bundle size is at most 1 MiB. These and the finite work/quota limits
are stated service policies. Resource growth is checked, not unlimited.

## Supported language and module boundary

The current protected subset includes functions/prototypes, scalar types,
protected pointers, fixed local arrays, supported structs and member operations,
forward/self/mutual struct-pointer declarations, typed byte I/O and supported
`malloc/free`. Protected pointer pairs carry authenticated kind/lifetime state;
integer bit patterns cannot mint them. Frame and heap retirement reject stale
aliases. No host-native C ABI is assumed.

Separate protected modules carry complete/opaque type evidence. Compatible
struct-pointer interfaces can link; conflicting definitions/signatures reject.
Module-local numeric tag indices are not cross-module type identity. By-value
recursive/incomplete layouts remain invalid. This is a C subset, not a claim of
full ISO C, a GCC-compatible object format, aggregate-by-value ABI, arbitrary
mutable globals or a complete libc. Consult current compiler code and DN-71 for
profile-specific limits instead of extrapolating Stage 1/2 limits.

The [compatibility backlog](../../../DESIGN_NOTES.md#toolchain-compatibility-backlog)
tracks six open gaps: comments, short-circuit `&&`/`||`, source-order-independent
`main`, array subscripting expressions, unary minus, and `>`/`>=`. Fixed array
declarations do not imply subscripting support. Current probes use pointer
arithmetic, `(0-2)` and reversed `<` comparisons; these workarounds are not
implementation of the missing language features.

## Source bundles and preprocessing

`ankapp` supports exact quoted inclusion from an explicit immutable bundle.
There is no ambient `-I` search, host fallback, macro expansion, conditional
preprocessing, token pasting or stringizing. Active include cycles and depth
beyond 32 reject. The CLI names members by basename; the source-bundle API can
supply other exact logical names. Missing includes fail before compilation.

Preprocessor codes retain these meanings:

| Code | Meaning |
|---|---|
| 1 | Invalid manifest/root |
| 2 | Missing include target |
| 3 | Duplicate/ambiguous target |
| 4 | Active include cycle |
| 5 | Include-depth bound |
| 6 | Unsupported directive/profile |
| 7 | Output capacity exhausted; retry only after validated normal completion |
| 8 | Malformed include directive |

Source growth beyond 64 KiB and real preprocessor capacity retry are accepted.
The original fixed `SOURCE_SIZE - 8` transport remains a legacy entry point; it
is not the ordinary protected service's universal source limit.

## AOM, linking and authority

AOM v1's base geometry remains a 112-byte header, 160-byte function symbols,
48-byte relocations and eight-byte code alignment. Protected/typed profiles add
validated frame and type evidence. Unsupported profile mixing and malformed
metadata reject before execution. Current emitters can carry literal data;
mutable data is not silently placed into executable storage.

Guest `ankald` resolves ordered inputs and applies validated relocations. The
host validates exact output and publishes its receipt; it does not substitute a
host linker. Publication is READ-only. Code loading and C startup require
separate execution authority and the charged isolated-run profile.

## Acceptance and current persistence work

Phase 10.8 C2–C5 and the protected network-service rebuild are closed within their
stated profiles. The final evidence is in [DN-71](../../../DESIGN_NOTES.md#phase-108-final-evidence).
CC2 lineage confirmed again in the RR110 restart witness: CC2_0 is 168840 bytes;
CC2_1 and CC2_2 are byte-identical at 191576 bytes, entry 188888. These are lineage
artifacts, not the separately compiled protected producer image.

The accepted GA110 witness compiles a target C program and the uploader once,
exports the current linked receipt's canonical reference envelope, and sends the
actual target store all 11984 bytes through guest typed I/O, the virtual NIC and
real guarded TCP. It verifies the file bytes and recovers the original publication
after reply loss. This is focused acceptance, not a full-regression result or
stored-image execution. The host coordinates requests and supplies trusted test
evidence; no host C compilation/linking replaces guest tool execution.

```bash
bash scripts/check-anka110-guest-artifact.sh --real
```

Use focused checks during development. Ignored real witnesses must be selected
explicitly; do not count filtered or ignored tests as passes. Charged retrieval,
fresh live launch and [RR110 bounded restart](../../../DESIGN_NOTES.md#stored-restart-runtime)
are now accepted. The RR110 witness compiles and persists the pump and target once,
then drops the original compiler/lineage before independently restarting guest and
service. No compiler producer runs or publication receipt is recreated after that
boundary. The retained target exits 42 through the real socket/NIC/file path.

Run `bash scripts/check-anka110-stored-restart.sh --real` from the repository root.
The historical RR110 checkpoint passed 14 focused cases, its real witness (92.13s)
and a full release suite of 1,949 tests, with 0 failures and 20 ignored, in 317.84s.
RR110 is accepted and merged. LK110 now also passed and merged the real external
identity/holder/grant/guest/file path. The latest reported full library suite is
2128/0/22 in 270.84s at IE110 hosted inspection acceptance; see
[current evidence](../../../INSTALLATION_ENROLLMENT.md#accepted-laptop-evidence-2026-11-30).
The hosted slice is merged by user confirmation and adds no guest compiler features.
The subsequent [EP110 reference provider](../../../scripts/enrollment_provider/README.md)
implements the next local bootstrapping refinement; production integration and boot
completion still precede compiler enrichment.
Whole-machine boot and production admission/nonrollback freshness remain open. Existing
rebuild and HTTP scripts remain regression entry points.

## Development sequence — boot first, then compiler enrichment

The user confirmed this priority after LK110 merge (2026-11-28). Complete the
trusted boot milestone before broad compiler work; bootstrap verification and
credential access cannot depend on compiling or admitting the target workload.
Then close the six compatibility gaps above, improve diagnostics and explicit
headers/reusable libraries, and use measured guest workloads to improve generated
code. Preserve the real CC2 fixed point and both compiler profiles' protected ABI,
pointer/lifetime, module evidence and resource accounting. Extend the affected
Kleis contracts before semantic changes and run the corresponding hostile and
service witnesses. See [the canonical plan](../../../DESIGN_NOTES.md#boot-then-compiler-plan).
General file CRUD and thread APIs also need separately implemented OS support.

Hosted SU112 setup issuance is now accepted by the focused laptop gates and merged;
[the evidence index](../../../docs/ACCEPTANCE.md#su112-laptop-acceptance) records its scope.
All nine [real existing-Keycloak/issuer cases](../../../docs/ACCEPTANCE.md#su112-real-acceptance)
passed; exact installation publication remains pending. These host tools add no guest credentials, filesystem or boot authority.


Current hosted setup uses the accepted SU113 Rust owner continuation and SU114
local-permit adapter. SU115 adds provider checkpoints and an exact durable journal;
current live provider publication and guest boot admission remain unfinished. Guest compiler/file-CRUD scope is unchanged. See
[the current checkpoint](../../../docs/ACCEPTANCE.md#current-checkpoint) and
[Linux/macOS/native boundaries](../../../SETUP.md#hosted-and-native-platforms).

The current hosted boot integration and remaining acceptance are tracked in
[the complete boot path](../../../SETUP.md#hosted-boot-critical-path);
this directory does not supply enrollment or boot authority.
