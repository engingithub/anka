# Strings: existing support and CPU review

Recorded 2026-12-09. This is an implementation inventory and design review, not
new compiler support or a new runtime test pass. [TC134](STRINGS.md) now uses this
review and the [actual nano call inventory](NANO_STRING_INVENTORY.md) for one
integrated strings PR. Its representation/lifetime foundation is laptop confirmed;
[literal and library contracts](STRINGS_SEMANTICS.md) now complete the named formal
scope. The combined formal gate passed 536/536. The subsequent
[runtime implementation](STRINGS_RUNTIME.md) follows this review; native diagnostics
and laptop Rust/guest acceptance passed. TC134 is merged, and both string guest
suites passed again in the TC135 integration regression run on 2026-12-12.

## Existing Anka support

Strings are not a new Anka facility. Phase 7 implemented literals and exercised
them through guest compilation and execution. Keep these regressions and reuse
their semantics and mechanisms where compatible with the current protected ABI.

| Existing evidence | What it covers |
|---|---|
| `bootstrap_tests.rs`: `p70_string_*` | Tokenization, empty literals, embedded NUL, multibyte UTF-8 and unterminated input. |
| `p71_store_literal_*`, `p71_two_literals` | Explicit byte-length header, stored bytes and multiple literal allocations. |
| `p72_deref_*`, `p72g_adversarial_large_code_with_literal` | Reading literal metadata and keeping code/literal regions disjoint as code grows. |
| `p73_write_*`, `p73g_ccb_write_izmir` | Guest output, including the six UTF-8 bytes of “İzmir.” |
| `p74_utf8_*` | Canonical CC_B validation of valid/invalid UTF-8 boundaries and exact byte preservation. |
| `p93h3_ccb_literal_artifact_runs_with_read_only_literal_authority` | Registered compiled artifact execution with RX code and READ-only literals. |

The [tests](../src/anka64/bootstrap_tests.rs) are backed by
[seed scanner/storage code](../src/anka64/guest_compiler.rs) and
[canonical guest source](../src/anka64/guest_compiler/canonical_source.rs):
`scanstring`, `storeliteral` and `validateutf8`. The frozen CC_A seed does not
perform the canonical CC_B UTF-8 validation. Phase 7 literals have an explicit
length header, accept embedded NUL and do not append a terminator; its historical
`*"hello"` reads the length header. That is not C `char *` dereference semantics.

The current [Stage-3](../userspace/system/compiler/ankacc2_stage3.c) and
[ABI-2](../userspace/system/compiler/ankacc2_abi2.c) lexers originally lacked a
C string-token path. TC134 now implements it in both protected output profiles. Protected
module execution also already presents READ-only literal backing in
[protected_modules.rs](../src/anka64/compiler_adapter/protected_modules.rs), and
[ankald.rs](../src/anka64/ankald.rs) retains literal geometry and permissions.
TC134 extends this infrastructure with C literal expressions, validated manifest
records and process-lifetime read-only pointer construction. See the runtime
ledger for the distinction between implemented code and completed acceptance.

## Apple first, then other CPUs

| Platform / source | Mechanism relevant to strings |
|---|---|
| Apple ARM64 | Apple's ABI documents one-byte `char`; its Mach-O documentation places literal bytes in read-only `__TEXT,__cstring`. Literal storage, pointer formation and library calls are separate responsibilities. [Apple ABI][apple-abi], [Mach-O][apple-macho]. |
| AArch64 reference implementation | Arm's `strlen` uses word operations and Advanced SIMD to find zero bytes, with special handling at page boundaries. This is Arm reference code, not a claim about the exact routine shipped in a particular macOS release. [Arm source][arm-strlen]. |
| x86-64 | `MOVS`, `CMPS`, `SCAS`, `LODS` and `STOS`, with repeat prefixes, provide dedicated memory-element operations. They do not provide C literal parsing, object lifetime or Unicode semantics. [Intel SDM][intel], §§5.1.8 and 7.3.9. |
| RISC-V | Byte loads/comparisons/branches can implement scans; the optional Zbb `ORC.B` instruction helps detect zero bytes across a word. The ISA manual supplies string-processing examples. [RISC-V manual][riscv], §8.2.7 and appendix D.2. |

Arm also defines MOPS memory copy/set instructions; [kernel documentation][mops]
describes their multi-instruction protocol. This review does not establish their
availability on any particular Apple chip. There is no justification here for
requiring a new Anka string opcode merely to accept a literal expression.

Anka-specific conclusion: page-safe loads are not necessarily object-bounds-safe
loads. Arm's example includes aligned accesses and is explicitly not MTE-compatible.
Any borrowed word/SIMD technique must authorize its entire access span. Do not
read before a capability's start or beyond its end, or use byte copying to
duplicate protected pointer cells. Future FPGA acceleration must preserve these
same observable rules, including faults and partial-completion behavior.

## Implementation following the formal contracts

1. Map the retained Phase 7 tests to Stage-3 and ABI-2 requirements. Preserve the
   original text profile; replace its historical integer-offset representation
   with authenticated pointer construction when adapting it to the protected ABI.
2. Implement the specified ordinary C literal bytes, escapes, adjacent literal
   concatenation, array extent and initialization. C literal arrays include a trailing zero;
   their full extent and the first-NUL string length are different quantities.
   Keep the language's object rules distinct from UTF-8 text validation.
3. Implement C-compatible literal arrays alongside the existing length-based
   text representation, following the separate payload-view contract. A character pointer must address payload bytes, not a
   length header. Literal lifetime, read-only authority, bounds and relocation
   are formalized; code generation and protected construction are supplied for laptop validation.
4. Reuse the linker, loader and protected byte-access facilities. Cover empty,
   embedded-NUL, multibyte and malformed cases, terminator capacity, rejected
   writes, out-of-bounds/stale access and resource exhaustion. Report existing
   regression results separately from new compiler and real-guest acceptance.
5. Complete the [named string/memory library families](STRINGS.md#scope-and-delivery)
   within the same PR. The nano inventory includes 17 direct byte-string/memory
   function names at 532 lexical sites. Preserve upstream helper implementations;
   track locale, wide text, formatting and other dependencies explicitly. Separate
   plain byte buffers from validated text and metadata-bearing objects.

The standing [Apple-first review rule](../DESIGN_NOTES.md#apple-first-operation-review)
applies before selecting an implementation. The semantic contracts require no
new string opcode. They distinguish CPU byte movement from object relocation,
protected pointer transport and Unicode text operations. This review itself adds
no runtime code. No Rust builds/tests were run for the formal/documentation packet.

[apple-abi]: https://developer.apple.com/documentation/xcode/writing-arm64-code-for-apple-platforms
[apple-macho]: https://developer.apple.com/library/archive/documentation/Performance/Conceptual/CodeFootprint/Articles/MachOOverview.html
[arm-strlen]: https://github.com/ARM-software/optimized-routines/blob/master/string/aarch64/strlen.S
[intel]: https://www.intel.com/content/dam/develop/external/us/en/documents-tps/253665-sdm-vol-11.pdf
[riscv]: https://riscv.github.io/riscv-isa-manual/snapshot/spec/index.html
[mops]: https://cdn.kernel.org/doc/html/latest/arch/arm64/mops.html
