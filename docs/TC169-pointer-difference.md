# TC169 — protected pointer difference

Based on the TC168 merge at `c340a35`. Both application compiler paths now
lower `p - q` to a signed element count. For example, if `p = a + 1` and
`q = a + 4` in a four-element array, `q - p` gives 3 and `p - q` gives
−3. The one-past endpoint needs no dereference. The existing `p - n`
operation still uses PADD to produce a pointer.

## Contract

* Stage3 and ABI2 require compatible complete object pointees after removing
  top-level pointee qualifiers. The two sizes must agree and be nonzero.
  Function, void and incompatible pointer pairs fail compilation. Each
  operand is evaluated once under the existing sequencing rules.
* The result type is signed 64-bit `long`, the Anka definition of `ptrdiff_t`.
  Subtract the logical byte positions and divide exactly by the pointee size.
  A remainder or a quotient outside [−2⁶³, 2⁶³−1] causes a protection fault.
  The core uses a signed 128-bit intermediate so a wide byte gap can still
  yield a representable element count.
* Both data pointers must authenticate in the current context and refer to
  the same live allocation generation and exact protected view. TC168 and
  TC169 share the read-only check for ownership, bounds, view endpoints,
  union guard and active ancestry. Null, stale, opaque and foreign operands
  fail. A root and a narrowed full-length view remain distinct. Adjacent
  members can have coincident endpoints without sharing a view.
* This is the provenance visible to Fabric. Source array distinctions erased
  before code emission cannot be recovered from identical protected pairs.
  C type compatibility belongs to the compiler. The service can check
  divisibility of the gap but cannot infer the original type from a stride.
  Dereference permissions and alignment checks remain separate.

## Application ABI

The existing SYS_AGGREGATE service (33) uses selector 14 in R1. Stage3
`qcfbinary` and ABI2 `qbinary` copy the left pair into R2–R3 and the right
pair into R6–R7 with PMOV before loading the full stride into R4 and
clearing R5. The handler verifies the protected syscall image, data tags and
exact saved words. R4–R5 must be untagged with R4 nonzero and R5 zero.
On success the kernel writes a scalar to R0 and generated code copies it
to R4. Failure takes the existing ProtectionFault path without committing a
difference. No new opcode, pointer field, service permission or resource
limit is required. `scoped_pointers.rs` and the Rust backend are unchanged.

## STRIDE review

| Threat | Control or limit |
| --- | --- |
| Spoofing | Authenticate both saved pairs and their live owners, including at one past. |
| Tampering | Check exact words, protected view and active union ancestry before arithmetic. |
| Repudiation | Existing traps and acceptance logs support diagnosis. No new durable audit trail is provided. |
| Information disclosure | Reveal a relative count within one view. Relocation leaves it invariant. No physical address or cross-allocation distance is exposed. |
| Denial of service | Reject zero scale, fractional results and overflow. Arithmetic has fixed width and requires no allocation or walk over the span. |
| Elevation of privilege | A caller-supplied scale grants no authority. The result is a scalar and the operation changes no pointer metadata. |

## Verification

The Kleis model in `theories/anka110_pointer_difference_core.kleis` imports
the TC168 eligibility predicate. Before implementation, Kleis passed all
51 assertions in `theories/anka110_pointer_difference.kleis` and disproved
all 51 generated negations. The model uses unsigned magnitude, exact division
and separate positive and negative limits. This checks the specification
independently of the Rust arithmetic.

Native checks passed static storage preflight and compared both compilers
on the shared 29 cases. The 22 admitted inputs produced byte-identical AOMs
and the seven rejected inputs agreed on status 9 and cursor with no output.
The suite checks the instruction sequence through the 18-bit immediate
boundary and verifies exact and one-step-short work budgets. The former
TC168 deferred subtraction case now expects success.

The pinned nano 9.3 replay passed `raw + pstr->len - p` in
`lib/regex_internal.c` at line 720 (previous cursor 362068). Both paths
stopped at line 1385, cursor 380313, status 12, on the by-value
`re_token_t token` parameter of `re_dfa_add_node`. The replay accepts this
specific diagnostic only at the pinned site. It establishes compilation
progress. GNU regex execution remains unverified.

### Laptop acceptance passed

The developer laptop reported `TC169 --all passed`. Formal and native
checks, focused Rust tests, storage preflight and the exact CC2 fixed point
passed. Stage3 and ABI2 each completed all 29 cases with the expected
outcomes. Fifteen programs exited with 42, seven raised a protection fault
and seven were rejected at compile time.

The fixed-point and guest test reported 607.979744417 seconds through
completion of both paths. Cargo recorded 607.99 seconds for that test,
with one passed, zero failed and 2,718 filtered out. The focused suite
excludes the full library regression.

### Reproducing the checks

Run from the repository root with Kleis configured.

    bash scripts/check-anka110-pointer-difference-runtime.sh --all

Use `--guest-only` to run
preflight, focused Rust and guest checks without repeating Kleis and native
tests. `--formal`, `--native` and `--focused-only` isolate individual stages.
The separate `--gnu` replay uses the existing archive lookup or
`ANKA_NANO_ARCHIVE`. Logs default to `target/pointer-difference-acceptance`
and can be redirected with `TC169_RESULTS_ROOT`.
