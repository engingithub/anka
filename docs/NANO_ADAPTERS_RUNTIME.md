# TC139 arrays, public records and protected directory adapters

Accepted implementation scope: **2026-12-15**. Both TC139 guest suites and the
executed exact fixed point passed on the laptop. The earlier full library had
2,438 passes and one P107 failure; the corrected P107 now passes separately in
**510.11 s**, including three output retries and the corrected array fixture.
[Acceptance by run](NANO_ADAPTERS_ACCEPTANCE.md) records 262 native checks,
14 watchdog checks and the final source/log identity. This closes the reported
regressions; it does not claim a new complete release-library sweep.

The earlier [TC139 contracts](NANO_ADAPTERS.md) passed 260 positive witnesses and
260 explicit hostile disproofs on the laptop. Those theories are unchanged.
This implementation covers arrays/public records and paths/directory streams;
the broader file-stream/metadata contracts remain work to do.

## Compiler behavior

Both `ankacc2_stage3.c` and `ankacc2_abi2.c` retain array constructors in their
existing type tables. Supported forms include array typedefs, nested fixed-bound
arrays, arrays of pointers, pointers to arrays, parenthesized and abstract array
declarators, qualified array typedefs, nested array members/parameters and an
omitted outer bound completed from a supported initializer. Existing aggregate
initialization/copy and protected pointer-cell operations are reused.

```c
typedef int Row[3];
int main() {
    Row a[2] = {{1, 2, 3}, {4, 5, 42}};
    const Row *p = a;
    return p[1][2];
}
```

Array parameters adjust only the outer dimension. `sizeof` and unary `&`
preserve the array type. Ordinary decay narrows the protected view to the
selected array before returning its first-element pointer: `a[0][3]` in a
`[2][3]` object must fault even though another row follows. Initializer inference
retains parser state, charges work and checks count/extent before storage.
A zero bound, unresolved inner bound, variable-length array, incompatible
pointer-to-array assignment, array assignment or write through const elements
is refused. VLA/flexible-array and by-value aggregate call ABI work is separate.

## Public type evidence and consumers

ATY1 is now **version 3**. Header/reference/declaration/field/function record
sizes remain 40/96/112/176/560 bytes. Declaration word at offset 104 distinguishes
named records (0), anonymous records (1) and arrays (2). Array nodes retain one
`element` descriptor plus extent; an incomplete array preserves its element
identity but cannot authorize allocation or stride as a complete object.

Synthetic names beginning with `@` are translation-unit-local graph keys.
Compatibility traverses validated descriptor pairs and compares kind, public
tags where present, member names, scalar/qualifier identity, pointer levels,
array bounds, offsets, size and alignment. Equal byte sizes or equal local IDs
are insufficient. A visited-pair queue terminates recursive pointer graphs;
value-embedding ranks still reject recursive value layouts. Pairwise checks of
complete named definitions prevent an opaque declaration from hiding conflicts.

The version is emitted by both compilers and checked by Rust AOM admission,
`compiler_adapter::interfaces` and guest `ankald.c`. Old ATY1 v2 trailers are
refused; this is a coordinated current-format change. AOM v1 primitive bootstrap
modules and AOM v2 typed modules remain distinct supported formats. Protected
frame metadata versions are independent and were not relabelled as type evidence.
Type compatibility never supplies execution, memory or file authority.

Rust validation and guest graph comparison use selected `control_work`.
The host transports that value at linker control offset 120 inside the unchanged
128-byte prefix. The guest comparison queue occupies checked linker output
scratch before final serialization; exhaustion publishes no linked output.
Wire counts are bounded by admitted byte geometry rather than an extra 4096-node
metadata policy. Existing type-ID, qualifier and pointer representation bounds
still apply independently of resource selections.

## Protected paths and streams

`userspace/lib/dirent.c` implements the declarations in `dirent.h` and
`anka/path.h`. It must be linked as a real guest module with explicitly authorized
headers. `nano_adapter_probe.c` includes it for the standalone acceptance probe;
normal separate compilation/linking is also checked natively.

| API | Existing operation / authority used |
|---|---|
| `anka_path_resolve(scope, path)` | DR132 checked lookup, independent child delegation and retained capability breadcrumbs |
| `anka_path_open(scope, path)` | Resolve, then existing DR132 file open backed by FS129/GF130; close temporary resolver scope |
| `anka_path_limit(scope)` | Query the selected adapter path bound, including NUL |
| `opendir(path)` | Resolve under the process's supplied delegated root and open an independent DR132 scan |
| `anka_opendir_at(scope, path)` | Resolve from an existing resolver scope; same independent scan |
| `readdir(stream)` | Existing DR132 page, with per-handle cursor and allocated protected result |
| `rewinddir(stream)` | New authorized scan at a current namespace revision |
| `closedir(stream)` | Authenticated handle retirement and result cleanup |
| `anka_dir_error` / `anka_dir_clear_error` | Explicit per-stream error indicator; no invented global errno |

Absolute paths start at the delegated root, never the host root. Relative paths
require the root or a resolver-produced scope with retained breadcrumbs. Repeated
slashes and `.` are handled explicitly; `..` follows retained capabilities and
stops at the delegated root. Names preserve exact bytes, including UTF-8; Unicode
normalization and display width are not filesystem operations. A trailing slash
requires a directory. An ID, spelling or parent number is never converted into
a capability. Current authority is rechecked before a staged result is issued;
revision changes invalidate saved walks and prevent opening from stale results.

The existing typed file traps carry the adapter operations: IO 20 stages a full
checked NUL-terminated path; REF 20 consumes that exact result; REF 12 creates
an independent scan; IO 21 returns the selected path bound. Existing scan/page
17/18 now use each authenticated slot's cursor. Existing mutation opcode 12 is
in the IO family and remains file creation. No ISA instruction was added.

Each `DIR` owns its cursor and most recent record. The next read, rewind or close
frees the old record, so retained pointers become stale under existing protected
allocation lifetime rules. Reading another stream preserves that record.
`struct dirent` carries a numeric informational ID, kind and a 129-byte name
field: DR132's 128-byte name plus NUL. Its schema is not an authority object.

The library reserves a result before advancing the backend cursor. Short or
pointer-bearing transfer buffers fail preflight. EOF and error remain distinct;
EOF preserves a previous error, so callers clear the stream indicator before an
operation when distinguishing a new error. A stale scan fails until explicit
rewind; no hidden retry or reinterpretation as EOF occurs. Close still works
after read-authority revocation or work exhaustion. Guest result allocations,
opaque handles, retained capability pins and host reservations use existing
owner/context/generation accounting and cleanup.

This is a partial Anka target directory interface, not a claim of full POSIX or
ambient errno behavior. Nano's eventual browser integration must check the
explicit stream indicator and handle second-pass changes after rewind. That
source adaptation is not yet an accepted interactive nano build.

## Selected resources and source measurements

`ANKA_NANO_ADAPTERS_CONFIG` selects a complete `config/nano-adapters.conf` before
binding the application. Unknown/duplicate/missing fields, invalid values and
size overflow fail admission. Existing compiler, directory, snapshot and
application configuration selections continue to apply.

| Resource | Checked default / boundary |
|---|---|
| Complete path bytes, including NUL | 4096, configurable |
| Breadcrumb depth | 64, configurable; effective depth also obeys DR132's selected depth |
| Live resolver handles | 32, configurable; backend capability quota is independent |
| Live directory streams | 16, configurable; backend scan/capability quota is independent |
| Adapter work per binding | 100000, cumulative; spent attempts are not refunded |
| Compiler/type graph work | Existing `control_work=10000000`; same passed value reaches guest linker |
| Bootstrap output plus live scratch | `bootstrap_output_bytes=2097152` in existing compiler-run policy |
| Array/type/frame limits | Existing selected structures/compiler tables plus separately checked encoding limits |
| DR132 name/record | 128/168 bytes: wire-schema geometry, not a knob to increase independently |

The exact Stage-3 source emits an 800544-byte AOM and uses 313104 bytes of
simultaneously live scratch in the native diagnostic: 1113648 bytes total.
The former 1 MiB bootstrap arena was insufficient despite the serialized artifact
alone fitting. The selected 2 MiB arena covers both with bounded headroom. The
explicitly small-arena test still fails without publishing output or damaging
adjacent source/tables; quotas and checks were not bypassed.

The exact ABI-2 source is larger than a stale 128 KiB diagnostic assumption.
The current selected producer source limit was already 262144 bytes, including
the eight-byte envelope. The fixture now uses that policy instead of a duplicate
constant. [Preflight measurements and exact hashes](NANO_ADAPTERS_PREFLIGHT.json)
record source lengths, selected policy and producer local-frame counts.
Those original native measurements do not establish an executed self-hosting
fixed point. The later laptop log does: CC2_1 and CC2_2 both report code/backing
670792 and entry 440144. The correction changes only ABI-2 failure reporting;
its producer passed the final focused P107 guest rerun.

## Verification and laptop run

[Original native log](NANO_ADAPTERS_NATIVE.log): 18 suites / 254 tests passed.
[Correction native log](NANO_ADAPTERS_OUTPUT_RETRY_NATIVE.log): 19 suites / 260
checks passed, including the complete P107 native capacity sequence and each
scratch/literal allocator boundary. The fixture correction then passed 262
native checks; the laptop repeated all 262, passed 14 watchdog checks and
completed P107 in 510.11 s. [Acceptance by run](NANO_ADAPTERS_ACCEPTANCE.md)
keeps the earlier guest suites and final continuation distinct.
Coverage includes all 13 baseline declarator sources, exact guest fixture
compilation/linking in both profiles, compatible cross-module graphs with different
local IDs, incompatible dimensions/member names/pointees, opaque-bridge conflicts,
small graph-work failure, full compiler/bootstrap source checks, strings,
structures, integer/control-flow/P107 source regressions and header authorization.

The [refreshed nano audit](NANO_ADAPTER_TARGET_AUDIT.md) records 35/45 paired
compiler probes accepted, and all 16 unmodified nano translation units now blocked
at `src/definitions.h:63`, `<regex.h>`. The pinned nano source and full editor,
UTF-8 and NLS intent are unchanged. The old audit files remain historical evidence.

```sh
# Fast host diagnostics only:
bash scripts/check-anka110-nano-adapters-runtime.sh

# Reproduce the accepted focused continuation:
bash scripts/check-anka110-nano-adapters-runtime.sh --p107-only

# Full laptop gate: compile all Rust tests before any long guest run, then focused checks,
# exact fixed point + Stage-3, real ABI-2 service, and full release library:
bash scripts/check-anka110-nano-adapters-runtime.sh --rust
```

The gate uses the existing watchdog/logging and selected phase deadlines. It
stops on the first failure. Logs go to `target/nano-adapters-acceptance/`.
`--stage3-only`, `--abi2-only`, `--regressions-only` and `--p107-only` select
deliberate follow-up runs. The P107 continuation includes native preflight,
Rust build, the existing fixed-point witness and complete retry/publication test;
it does not rerun the already-passed 26-minute TC139 ABI-2 suite. Preserve the first failing assertion and selected configuration; do not
replace diagnosis with repeated long runs or automatic limit escalation.

New Rust checks cover graph validation, exact names, path boundaries, independent
cursors, EOF/error, stale revisions, revocation/close and small policy selections.
The two ignored guest suites test actual protected lowering and the library,
including stale results after next-read/rewind/close and row/member bounds.
The real ABI-2 service also compiles, publishes, links and executes cross-module
anonymous record graphs in both link orders, retaining receipt/accounting checks.
Each independent program uses a fresh test realm to avoid accidentally testing
unbounded retained publications against a finite owner quota.

## Remaining backend and library gaps

Existing file save/write remains implemented. This patch does **not** substitute
cursor-based writes for atomic append, overwrite for truncation, or unlink/move
for replacement rename. **Truncation, atomic append and replacement rename are
three distinct backend gaps**, requiring their own semantics and acceptance.
File streams (`stdio`), guest seek/metadata exposure, complete errno behavior,
regex and other target dependencies, globals/static objects, callbacks/variadics
and the interactive terminal remain on the nano roadmap.
