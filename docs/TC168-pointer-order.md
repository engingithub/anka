# TC168 R2 — ordering protected data pointers

Based on Anka 985ea8f. The operation compares unsigned logical byte positions
within a single authenticated allocation and exact protected view. R2 replaces
the proposed R1 array witness. No new pointer field, opcode or quota is needed.
The existing two-register ABI and scoped_pointers.rs are unchanged.

## Language boundary

Both application compilers check compatible complete object pointees with
top-level pointee qualification removed. They evaluate each operand once and
preserve the existing expression sequencing rules. A successful comparison
produces an int 0 or 1. Integer versus pointer, void pointers, function
pointers and incompatible object types are rejected. Existing pointer equality
and inequality lowering is unchanged. TC168 makes no new assertion about
authentication by equality.

A view is the exact stored lower bound, upper bound and union guard identity.
Even overlapping views or a root sentinel and a narrowed full-length view
can differ. Equal payload words do not override the protected metadata.
A position may equal the end of the allocation or view. This permits ordering
one-past without granting any access there.

The distinction is operational. In the native cast probe, casting a structure
pointer to a byte pointer directly or via its initial int member produces
identical AOMs. The conversion alone supplies no new subobject boundary.
A source language requiring a stronger rule must check that separately.
This operation cannot provide a total order across Rust raw pointers.
Keep the Rust backend's common-root checks for protected cursors. No Rust
backend changes are included.

## Enforcement

Stage3 qcfbinary and ABI2 qbinary restore the left pair in R6:R7 and the
right pair in R4:R5. PMOV copies the left pair to R2:R3. The application
uses SYS_AGGREGATE (33) with R1 selecting 10 for <, 11 for <=, 12 for >,
or 13 for >=. The handler uses the saved syscall context. It checks both
private kinds against their words before comparing. R0 carries the scalar
result, copied to R4. A failed check follows the existing protection fault
path without committing a Boolean. The compiler-service syscall allowlist
is unchanged.

Anka64Core::protected_pointer_order holds one immutable Fabric borrow.
It rejects opaque handles, authenticates each local or heap token and checks
the current union ancestry. Local read_span with length zero checks context
ownership without dereferencing. Heap authentication checks the agent, live
owner and reservation. The first word contains slot plus one and generation.
Registry slots fit the existing 32-bit encoding. The second word is position.
Checked subtraction and addition of the backward and forward room recover
the exact private endpoints. Using u64::MAX for atomic_room avoids clipping
the root sentinel to the current allocation length. Actual extent checks
are independent. The result depends only on the two unsigned positions
after all eligibility checks. No address or grant is returned.

## STRIDE review

| Threat | Control and residual risk |
| --- | --- |
| Spoofing | Require a current protected syscall image and two matching private data kinds. Copying payload words cannot mint a kind. |
| Tampering | Validate both operands under one shared Fabric borrow. No guest memory or pointer descriptor is modified by comparison. |
| Repudiation | Existing traps and test logs support diagnosis. TC168 adds no durable per-operation audit trail or nonrepudiation guarantee. |
| Information disclosure | Return one relational bit only on success. Neither physical placement nor cross-view order is returned. Success versus fault remains observable. No constant-time claim is made. |
| Denial of service | No new dynamic table. Union checks use the configured nesting limit and existing view tables. Traps consume execution resources. The native tests cover exact and one-short compiler work budgets. |
| Elevation of privilege | No pointer issuance, authorization for dereference, view widening or new compiler-service dispatch. Inactive union ancestry and opaque handles fail closed. |

## Verification and limits

Kleis 1.0.0 passed 45 assertions and Z3 disproved all 45 matching negations.
These include relocation invariance, endpoint recovery and denial when bounds
or guards differ. The pure model treats type checking, authentication and
the current guard judgment as inputs. It does not verify Rust or machine code.

Native checks compared entire AOMs across both paths for 20 accepted inputs
and confirmed seven matching compile rejections. They also checked each
selector's instruction sequence, equality controls, work limits, construction
capacity and earlier cast and discard behavior. The [shared case inventory](../src/anka64/userspace_rebuild/pointer_order_tests.rs)
defines the expected outcomes for both compiler paths.

### Laptop acceptance

The developer reported that `TC168 --all` passed. The runner confirmed the
exact CC2 fixed point, three focused Rust tests and the storage preflight.
Stage3 and ABI2 each matched the expected outcome for all 27 cases.

| Outcome per compiler path | Cases |
| --- | ---: |
| Exited with status 42 | 12 |
| Raised the expected protection fault | 8 |
| Rejected during compilation | 7 |

The final Rust test combined the fixed-point check and both guest paths.
It finished in **657.69 seconds** with 1 passed, 0 failed, 0 ignored and
2,712 filtered out. This timing covers that test alone. The targeted run
excluded the full library regression.

### Separate GNU replay

The pinned nano 9.3 native replay advanced from lib/regex_internal.c:701 to
line 720, cursor 362068, status 9 in both compilers. The next expression
is `raw + pstr->len - p`. DN-71 and the earlier pointer work support signed
displacement via PADD, including subtracting an integer offset. Subtracting
two pointers to compute a signed element count remains separate. The earlier
end calculation can also fault before the comparison if it leaves the view.
The replay establishes compiler progress only.

## Laptop checks

From the repository root use the existing Kleis settings and run

    bash scripts/check-anka110-pointer-order-runtime.sh --all

This checks formal and native evidence, three focused Rust tests, storage
preflight and the exact CC2 fixed point with both protected guest paths.
It excludes the full library regression. Use --focused-only or --guest-only
for staged verification. The latter repeats the focused checks. --quick
stops before guest execution. --formal and --native isolate those stages.
The optional --gnu replay uses the pinned nano archive via ANKA_NANO_ARCHIVE
or the existing archive lookup. Set TC168_RESULTS_ROOT to move the logs.
The runner selects TC163 storage and service profiles unless overridden.
