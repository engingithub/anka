# TC177 — Omitted conditions and non-void fallthrough

## Reproducing the GNU failure

On TC176 main (75f4b26), both native compilers rejected the pinned nano
9.3 regex translation unit with status 4 at byte 625569. The reported
location, lib/regcomp.c line 1238, starts the declaration after postorder.
The function check in q52 consumes the closing brace before reporting
missing return evidence. The outer `for (node = root;;)` has no condition
or break targeting it. Its nested returns were valid, but qcfloop always
reported zero to the enclosing function.

Before changing the compilers, a space inserted before the brace shifted
the failure by exactly one byte. In separate in-memory copies, adding
`return 0;` or `abort();` moved the failure past preorder to offsets
626405 and 626404 respectively. The reduced program
`int main(){for(;;){return 42;}}` failed with status 4 and compiled with
a trailing return. The shipped source and preprocessor need no workaround.

## Rule and scope

A for loop supplies evidence against ordinary fallthrough when its test
is omitted and its own break list is empty. This says nothing about
whether it ever returns. For example, an empty endless loop qualifies.
An unreachable break still counts. A nested switch or inner loop owns
its own breaks. Continue goes to the iteration step. Explicit conditions,
including constant true, while and do retain the previous policy.

The Kleis model in theories/anka110_loop_termination_core.kleis builds on
TC138. Both compilers use three statement results.

| Value | Meaning |
| --- | --- |
| 0 | No evidence against fallthrough |
| 1 | Evidence depends on the new loop rule |
| 3 | Existing evidence, including return and direct abort statements |

Sequences use bitwise OR and paired if arms use AND. An absent else
leaves a path open. Switch dispatch can bypass statements, so only 3
survives the switch boundary. During existing label resolution qnamed
reports whether it processed a goto edge. If so q52 discards a result
of 1, since a jump could bypass the loop or escape it. An unused label
does not trigger this restriction. This conservative extension preserves
prior acceptance and does not attempt general control-flow analysis.

Stage3 and ABI2 inspect the existing false-branch site and current
break-fixup head. They still parse subsequent statements and emit the
usual cleanup, back edges and function epilogue. No new opcode, memory
authority, frame layout or change to scoped_pointers.rs is required.

## Resource policy

Select the compiler budget with ANKA_COMPILER_RUN_CONFIG and the
structure profile with ANKA_STRUCTURES_CONFIG. The runner also honors
ANKA_COMPILER_STORAGE_CONFIG and ANKA_COMPILER_SERVICE_MEMORY_CONFIG.
There is no new table, loop counter or fixed search limit.

The native boundary fixture measures both producers independently.
It used control_depth 6, expression_depth 2, case_labels 2,
control_fixups 25 and control_work 4. Each exact setting preserved the
AOM. One below each requirement rejected with status 34 and no output.
These are fixture measurements, not defaults. An alternate profile
passed with bootstrap_functions 384, expression_depth 128, object_bytes
524288, array_elements 131072 and nesting 32. The bootstrap preflight
passed at 257 functions and rejected ABI2 at 256 with status 28.
The default remains 512.

## Verification

The 46 Kleis assertions passed and all 46 negations were disproved
before the compiler edits. The native harness checks 51 shared cases
for matching compilation and linkage or rejection. Three additional
endless entry points are checked by following unconditional branches
to a repeated instruction without reaching the epilogue. They are never
executed. The laptop passed `TC177 --all`, verifying the exact CC2 fixed
point and all 51 cases on both Stage3 and ABI2. The two-path run took
712.60779325 seconds. The focused Rust test finished in 712.62 seconds
with 1 passed, 0 failed and 2,739 filtered out.

Both compilers now pass postorder and preorder on the same effective
input (SHA-256 `3d53d8139cc7da3ee3641b191786d4e8bde2b7b4df84c77d4b6b623197f590e7`).
The next stop is status 9 at byte 671331, lib/regcomp.c line 2054,
where `FALLTHROUGH;` leaves `_GL_ATTRIBUTE_FALLTHROUGH ;` in the
effective input. The GNU diagnostic gate checks progress on this unit.
Full regex compilation remains open.

Run from the repository root. The GNU diagnostic is separate from
the focused laptop suite.

```sh
bash scripts/check-anka110-loop-termination-runtime.sh --formal
bash scripts/check-anka110-loop-termination-runtime.sh --native
bash scripts/check-anka110-loop-termination-runtime.sh --gnu
bash scripts/check-anka110-loop-termination-runtime.sh --all
```
