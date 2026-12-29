# TC170 — protected by-value aggregate parameters

Based on Anka `d4f41c9`. Stage3 and ABI2 accept complete struct and union
values in fixed parameter positions, including calls through compatible
function pointers. An array parameter still adjusts to a pointer. A record
can be a named parameter before an ellipsis. Passing a record in the
unnamed tail and returning a record remain unsupported.

## What a call copies

```c
struct Item { int count; int *total; };

int consume(struct Item item) {
    item.count = 1;
    *item.total = 42;
    return item.count;
}
```

The caller keeps its own count. Both copies of the pointer refer to the
same total with the original bounds, generation and rights. An address
taken of the callee's count expires on return. A stale pointer inside a
record stays stale.

The design follows the separate bounded storage used in
[anka-cranelift's frame planner](https://github.com/engingithub/anka-cranelift/blob/1342e3b3e620c83f9c173a85923c42fecbe286b7/backend/plan.rs#L116)
and [owned input handling](https://github.com/engingithub/anka-cranelift/blob/1342e3b3e620c83f9c173a85923c42fecbe286b7/compiler/rs02/calls.rs#L5918).
AnkaCC uses its existing typed copy services and compiler storage profiles.
No Rust backend files, ISA operations or scoped pointer definitions changed.

1. Each compiler evaluates an argument once in its existing evaluation
   order. At that point `qapcopy` registers a private caller-frame temporary
   and copies the value into it. A later argument can change the original
   object without changing the snapshot. C programs should not depend on
   a portable argument evaluation order.
2. The call carries the temporary's protected pair. `qaplane` selects
   physical transport while the call site retains the declared type.
   The pair occupies an even register pair or a 16-byte-aligned TC144
   packet slot. The existing spill rule applies to following arguments.
3. The callee uses PARG and copies into a distinct parameter local in its
   own frame. Both transfers use SYS_AGGREGATE registration and typed
   copy, including TC135 ordinary shapes and TC142 union descriptors.
   Active selection follows the copy. Uninitialized required leaves or
   invalid source views can fault before the function body executes.
4. Frame retirement revokes addresses into the parameter. A caller's
   hidden temporary belongs to its frame and can be reused on a later
   execution of the same call site.

## Signature and enforcement

AOM symbol parameter 4 denotes a record with pointer depth zero. A pointer to
a record remains 1004. A value parameter requires a complete
record declaration. Pointers to incomplete records remain legal.
The linker and Rust validators check declaration kind, completeness and
signature compatibility. A record value cannot replace a pointer, a
function type, an array descriptor or a return type. The aggregate carrier
does not qualify as a promoted pointer for variadic transport.

For a record argument, the core checks that the authenticated root belongs
to the active caller frame, starts at zero, has exactly the declared size
and is readable by the current owner. It rejects a shared allocation with
another argument or the spill packet. The compiler supplies the fresh
snapshot and the private parameter assignment. Machine-level checks cannot
recover a source expression's evaluation history. No byte copying or
permission upgrade is used to manufacture a pointer.

### STRIDE review

| Threat | Control or limit |
| --- | --- |
| Spoofing | Check the complete declaration graph, authenticated pair and current local generation. |
| Tampering | Require an isolated temporary and perform both copies through checked descriptors. |
| Repudiation | Retain runner logs and input hashes. The runtime adds no durable per-call audit record. |
| Information disclosure | Enforce initialization, active union ancestry, source extent and tag checks. |
| Denial of service | Charge frame slots, descriptor construction, type work, local scans and packet capacity to existing limits. |
| Elevation of privilege | Preserve embedded capabilities and reject stale uses. Changes to parameter fields stay in the callee frame. |

The ABI2 producer uses 255 of the configured 256 bootstrap function entries.
Two unused helpers, `q22` and `qsglocaltype`, were removed in both compiler
sources. The selected policies and all resource limits remain unchanged.

## Verification

Before implementation, the Kleis suite passed 43 assertions and Z3
disproved all 43 generated negations. The model in
`theories/anka110_aggregate_parameters_core.kleis` reuses the typed image
and union value definitions. It models transfer eligibility, distinct
object generations, active selection, transport geometry and retirement.
It abstracts authorization and resource availability as premises.

The native suite compares output bytes and diagnostics from both paths.
It checks the two copy sequences, rejects substituted symbol tags, checks
exact and one-step-short work budgets and links multi-module inputs in
both orders. Native storage preflight passed, along with 17 structure and
union tests, seven call tests and the TC169 native suite.

Both compilers passed the pinned nano 9.3 by-value `re_token_t` parameter
at `lib/regex_internal.c` line 1385. They next stopped at the `calloc`
call at line 1606, cursor 387668, status 7. The GNU check measures compiler
progress only. The complete regex translation unit still fails to compile.

## Laptop acceptance passed

The developer laptop reported `TC170 --all passed`. The run verified the
exact CC2 fixed point. Stage3 and ABI2 each matched all 34 expected
outcomes in the [shared inventory](../src/anka64/userspace_rebuild/aggregate_parameter_tests.rs).

| Observed outcome | Cases per path |
| --- | ---: |
| Exit 42 | 21 |
| Protection fault | 4 |
| Compiler rejection | 7 |
| Link rejection | 2 |

The runner reported 747.983067 seconds through completion of both paths.
Cargo recorded 748.01 seconds for the combined fixed-point and guest test,
with one test passed, zero failed, zero ignored and 2,723 filtered out.

## Reproducing the checks

Run from the repository root with Kleis configured.

    bash scripts/check-anka110-aggregate-parameters-runtime.sh --all

The runner includes Kleis, native checks, focused Rust tests, storage
preflight, the exact CC2 fixed point and both protected guest paths.
It excludes the full library regression. The optional `--gnu` replay
uses the pinned nano archive through `ANKA_NANO_ARCHIVE` or the existing
lookup. Use `--guest-only` for storage, focused checks and guest acceptance
after a successful formal and native run. The other modes are `--formal`,
`--native`, `--focused-only` and `--quick` (through focused Rust).
Logs go to `target/aggregate-parameters-acceptance` unless
`TC170_RESULTS_ROOT` is set.
