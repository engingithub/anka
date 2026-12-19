# TC144: Extended Calling Convention (5+ Fixed Arguments)

> Register roles, the lane rule and the proposed overflow block are documented in [`REGISTER_CONVENTIONS.md`](REGISTER_CONVENTIONS.md). That page is authoritative where it differs from the "8 arguments" wording below: the limit is eight register lanes, and a pointer uses two.

**Feature Goal:** Support extended fixed parameter lists (up to 8 fixed scalar/pointer arguments) across compiler frontends, ABI, caller lowering, and callee frame binding.

## Context and Motivation
On the upstream nano 9.3 milestone roadmap ([`docs/NANO_MILESTONE_ROADMAP.md`](NANO_MILESTONE_ROADMAP.md:1)), GNU regex and nano require functions with more than 4 parameters (e.g. `regexec` in `lib/regexec.c` takes 5 arguments: `int regexec(const regex_t *preg, const char *string, size_t nmatch, regmatch_t pmatch[], int eflags)`).

The existing baseline in Stage-2 / Stage-3 (`q48`, `q40`, `q52`, expression calls in `ankacc2_stage3.c` and `ankacc2_abi2.c`) enforced a hard 4-argument limit (`r0`..`r3`).

## Architectural Scope

1. **Parameter and Arity Capacity:**
   * Extend maximum fixed argument arity from 4 to 8.
   * Parameter register allocation: `r0` through `r7` for scalar/pointer arguments in ABI-2 / Stage-3.
   * Function descriptor table entries: expanded to record up to 8 parameter types.
   * Parameter collection buffers (`61800` type array, `61832` name array, `61864` length array, `61900` local slot array): expanded to hold up to 8 parameters.

2. **Caller Lowering:**
   * Evaluates each argument expression in sequence.
   * Preserves intermediate results across argument evaluation without register clobbering.
   * Moves evaluated arguments into registers `r0`..`r(k-1)` immediately prior to `CALL`.

3. **Callee Lowering:**
   * Receives arguments in `r0`..`r(k-1)` upon entry.
   * Stores / binds arguments into their allocated frame local slots.
   * Preserves parameter types, qualifiers, and pointer bounds metadata.

4. **Safety & Rejection Invariants:**
   * Reject declarations/definitions with arity > 8.
   * Reject calls where argument count does not match prototype parameter count.
   * Reject incompatible argument-to-parameter type conversions.
   * Void parameter `(void)` remains supported as 0 arguments.

5. **Explicitly Deferred:**
   * Variadic arguments (`...`, `va_list`).
   * Struct / aggregate passing by value.
   * Authenticated function pointers / indirect calls (handled in subsequent step).

## Kleis Formalization Contract

* `theories/anka110_extended_calls_core.kleis`: Axiom-free definitions of calling convention, arity limits, register mapping, caller evaluation order, and signature matching.
* `theories/anka110_extended_calls.kleis`: Positive witnesses for 0 through 8 arguments, prototype compatibility, and boundary conditions.
* `theories/anka110_extended_calls_false_witnesses.kleis`: Hostile companion asserting forbidden states (e.g. 9 arguments accepted, arity mismatch allowed, register clobber), disproved by Z3.
