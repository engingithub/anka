# TC171 — protected calloc

Stage3 and ABI2 recognize the direct application intrinsic declared in
`userspace/include/stdlib.h`.

```c
void *calloc(unsigned long count, unsigned long size);
```

Both operands use the target's unsigned 64-bit `size_t` representation.
The compiler evaluates each integer operand once and checks for conflicting
unsequenced effects. The builtin has no addressable library symbol.
The existing `malloc(int)` declaration is unchanged.

## Allocation and protection

A zero factor returns canonical null. For a nonzero size the generated code
compares count with `INT64_MAX / size` using unsigned division and comparison.
Only a product within the transport range reaches multiplication. This
prevents a large request from wrapping into a small live object. Zero and
oversize requests send zero through the existing no-reservation path.

Both compilers emit `SYS_MALLOC` (21) with the request in R1, clear R2–R5
and move the result as a protected pair. The kernel verifies the saved
syscall image, argument kinds and current owner. Invalid authority faults.
Quota or staging failure yields null. Staging charges can remain until
cleanup. TC171 makes no errno guarantee.

Fabric zeroes the backing and clears pointer metadata before publication.
The live length is the exact product. Page padding remains inaccessible.
Zero bytes in an aligned pointer cell represent null and grant no authority.
The existing generation checks apply after free or replacement. No new
syscall, pointer representation or change to `scoped_pointers.rs` was needed.

## Selecting limits

The checked-in bootstrap profile now allows 512 functions. This leaves
264 entries after Stage3 and 257 after the ABI2 producer. The function
directory and frame directory grow together. The default byte reservation
stays at 1 MiB. To select a different complete v5 profile from the repo root,
run the following example.

```sh
sed -e 's/^bootstrap_functions=.*/bootstrap_functions=384/' \
    -e 's/^bootstrap_table_bytes=.*/bootstrap_table_bytes=339968/' \
    config/compiler-run.conf > /tmp/anka-run-384.conf
ANKA_COMPILER_RUN_CONFIG=/tmp/anka-run-384.conf \
    bash scripts/check-anka110-calloc-runtime.sh --native
```

Each of `bootstrap_functions`, `bootstrap_fixups`, `bootstrap_aliases`,
`bootstrap_locals` and `bootstrap_enums` must fit the BT121 encoding
(1 through 4096). In that order, the minimum byte reservation is
`round_up(128 + 144*f + 32*r + 48*a + 40*l + 40*e, 4096)`.
The selected `bootstrap_table_bytes` must be page aligned and fit the
16 MiB mapped ceiling. Rust policy parsing and native preflight reject
invalid combinations. Neither silently increases a budget. The compiler
memory profile must also accommodate the reservation.

| Functions | Reserved bytes | Native preflight |
|---:|---:|---|
| 254 | 1,048,576 | ABI2 exhausted the function directory, status 28 |
| 256 | 1,048,576 | Passed with one producer entry free |
| 384 | 339,968 | Passed, required 323,584 |
| 512 | 339,968 | Rejected before compilation |
| 512 | 1,048,576 | Passed, required 344,064 |

Application heap budgets remain independent. Use `ANKA_APP_HEAP_OWNER_BYTES`,
`ANKA_APP_HEAP_POOL_BYTES` and the [TC162 application settings](TC162-runtime.md)
to configure storage and claims. The signed transport ceiling is an ABI
constraint. There is no separate calloc quota.

## Verification

The initial Kleis suite ran before compiler edits. Four additional policy
checks bring the suite to 51 assertions and 51 disproved negations. The
model in `theories/anka110_calloc_core.kleis` treats authorization, fresh
identity, zeroing, cleared metadata and publication readiness as premises.

The native suite preprocesses the target header and uses the same 34 cases
as the guest suite. Both producers emitted identical AOM and linked for 25
programs, including four expected runtime faults. Nine invalid inputs were
rejected without output. The diagnostic interpreter checked 143 combinations
of factors against an arbitrary-precision product oracle at the syscall.
The two compilers also passed their individual exact and one-step-short
work budgets.

The separate GNU probe passed the former calloc stop in
`lib/regex_internal.c` at line 1606. Both paths now stop at the function
parameter declarator in `lib/regcomp.c` line 42, status 10, cursor 394906.
The new header declaration appears three times in the pinned input. Removing
only those lines for comparison recovers the previous hash. Both compilers
receive the complete input.

## Laptop acceptance

The developer reported `TC171 --all passed` on branch `tc171-calloc`.
The run covered formal, native and focused Rust checks, the exact CC2
fixed point and all 34 cases on both protected paths, Stage3 and ABI2.

The two-path harness reported 651.9256395 seconds. The final focused
Rust test finished in 651.94 seconds with one pass, zero failures, zero
ignored, zero measured and 2,726 filtered out.

To repeat the focused suite, run
`bash scripts/check-anka110-calloc-runtime.sh --all`.
The separate `--gnu` probe uses the diagnostic compiler profile unless a
profile is explicitly selected. Logs go under `target/calloc-acceptance`
by default.
