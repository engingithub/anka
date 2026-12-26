# TC159 runtime for Kleis revision 3

This overlay targets TC158 plus the [R3 contract](CONST_STRINGS.md).
The formal package records the pre-migration evidence. Keep that evidence
and its pins unchanged when comparing the next GNU audit.

## Source and binary boundaries

* The [inventory](CONST_STRINGS_API.json) covers 25 string.h and three strings.h
  declarations. Both headers include the target stddef.h. Bundles must give
  each header its own authorized angle include edge. The standalone provider
  uses the target spelling unsigned long for size_t. Rebuild callers and the
  provider together. A stale signed length, signed count or mutable input
  declaration is a link error.
* ankapp supplies the reserved feature macro `__ANKA_C23_SEARCH__`. The five
  search macros expand each operand once. Stage-3 and ABI-2 look up the real
  function and check its fixed signature. Only the expression result takes
  its const bit from the first pointee. Taking the address, calling through a
  function pointer, parenthesizing the designator or undefining the macro
  selects the actual function. strcasestr is an ordinary extension.
* Assignment and fixed argument conversion still reject implicit removal of
  const. Equality can compare compatible views in either order. An explicit
  cast from const char pointer to char pointer passes through the same protected
  pair. A cast to void pointer from an integer requires the existing literal
  null proof. Neither operation grants write access or changes lifetime.
* Calls use the declared TC144 type for target and converted arguments.
  The register, packet, private return and pointer result conventions are
  unchanged. ankald and Rust admission require both peers to supply evidence
  when a signature carries qualifiers. The mixed legacy check charges work
  per reference. No untyped legacy peer can attest to a const parameter.
* A bound on a string scan stays unsigned, even when it exceeds the signed
  service range. A scan can finish at an early NUL. Complete byte counts
  and the TC134 memchr and memccpy bounds must fit the signed transport.
  The maximum signed word is a representation boundary. Actual available
  storage, work and span rights still come from the selected policies and
  the live protected views. memcpy checks both spans and disjointness before
  writes. memmove retains direction-aware handling of overlaps. A zero
  count still authenticates the view.

## Cranelift follow-up

The [three commits after the R3 pin](https://github.com/engingithub/anka-cranelift/compare/793c5565b2f73c141ed438fd3022fd38d90a042c...346b76ba9f2d8394bf07b08deda569bb01a2fe3b)
extend nullable reference and mutable slice results. The C guest cases adapt
the bounded hit, miss, forwarding, mutation and unchanged-neighbor checks.
For C, a miss returns the null pair and a hit retains the original backing
and authority. Rust's R2 presence flag stays on the Rust side.

[346b76ba](https://github.com/engingithub/anka-cranelift/commit/346b76ba9f2d8394bf07b08deda569bb01a2fe3b)
adds CLIF Memcpy with dynamic byte counts and mutable scalar C arguments.
The new C tests adapt the memargs fixture's 0 through 8 prefix lengths,
unchanged suffixes, independent source and destination overrun faults and
required replaceword / viaword out-parameter call. The C provider keeps
TC134 backing identity, overlap and protected-cell preflight. The standalone
Cranelift loop relies on the caller for non-overlap and lacks those services.
A raw loop would weaken C enforcement. A shared borrow must never supply
the writable operand.

The required integer pointer uses the ordinary even tagged pair. Cranelift
optional arguments need a separate presence word that may spill to a packet.
No such word is added to any C library argument or result. These cases use
C producers exclusively. They do not demonstrate new cross-language binary
interoperability or QEMU parity. The Cranelift report describes two subsequent
blockers in its own guest build, mutable two-pointer iterator records and
the mixed u128 to f128 signature. Neither determines the next GNU nano
diagnostic. That requires a separate pinned dependency audit.

## Laptop acceptance

Use the matching launcher and ZIP together. The launcher checks the archive,
predecessors and local file contents before writing. It saves changed originals
under the result directory's before/ tree. It makes no Git changes to the
index, branch or remotes. Repeating a run accepts already installed files.

| Mode | Scope |
| --- | --- |
| `--install-only` | Install without running diagnostics |
| `--native` | R3 inventory, native library and guest tools, both producers, header authority, all 28 signatures, call mutations and bootstrap preflight |
| `--focused-only` | Rust storage, admission, protected calls and null provenance |
| `--guest-only` | TC159 compiler convergence and 19 guest cases through both paths |
| `--all` | Native, focused and guest checks |
| `--full-regression` | All of the above plus BA155, TC158 and TC144 guest suites and the full non-ignored Rust library suite |

The guest harness requires identical successive AOM bytes and exact linked
compiler identity before accepting programs. It checks both link orders for
multi-module inputs, rejection without publication, and process results.
The runtime runner rechecks R3 generation and inventory. To rerun the Kleis
solver separately, use `bash scripts/check-anka110-const-strings.sh`.

The launcher honors ANKA_ROOT, TC159_RUNTIME_ZIP, CARGO_TARGET_DIR,
ANKA_COMPILER_RUN_CONFIG, ANKA_STRUCTURES_CONFIG, ANKA_COMPILER_STORAGE_CONFIG,
ANKA_EXECUTION_DEBUG and ANKA_DEBUG_TIMEOUT_SECS. It defaults to the existing
large compiler storage profile and a 1200 second debug timeout. No automatic
limit increases or retries are requested. Logs, a manifest and a result ZIP
go under target/const-strings-runtime-acceptance/. Runtime acceptance and
compiler convergence are pending the laptop run.
