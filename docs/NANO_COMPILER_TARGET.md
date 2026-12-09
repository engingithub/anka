# GNU nano 9.3 as the protected C compiler target

## Decision and order

Compile the supplied upstream nano 9.3 code, with explicit adaptations only where
required by demonstrated protection conflicts or the Anka runtime interface.
Do not replace the target with a small editor written for the present compiler.
Do not silently discard a feature because its C constructs are unsupported.
A reduced build can help isolate failures; it is not the final target.

The directory prerequisite has passed Kleis and focused laptop runtime acceptance
in [DR132-R1](DIRECTORIES_RUNTIME.md). The nano compiler campaign is the next
compiler target in [the roadmap](ORDINARY_FILES_ROADMAP.md); nano has not been compiled.
The previously proposed browser/HTTP terminal remains the interactive direction;
no monitor/GPU rendering prerequisite is introduced by choosing nano.

## Evidence inspected

Source: the developer-supplied `nano-9.3.tar.xz`.
SHA-256: `a9affc52c9596ee0682bcdd4ceb3c0b235eb221d83d733dfd9b0dff45897cb0d`.
This is an initial source review, not a compilation attempt, complete dependency
inventory, or proof that any listed operation violates a gate. Source locations
refer to the unmodified supplied archive.

| Source | Observed requirement | Classification / work |
|---|---|---|
| `src/definitions.h:22–107` | Conditional inclusion, function-like macros, casts, sizeof, division/remainder and compound assignment | Ordinary preprocessing/operator coverage; unsupported forms are compiler gaps. |
| `src/global.c:32` onward | Global objects, static initialization, typed scalar and pointer state | Implement protected per-instance global storage and correct initialization/linkage. |
| `src/definitions.h:472` | `linestruct` stores text pointers and linked-list pointers | Typed layouts, allocation, assignment and lifetime must preserve pointer metadata. A pointer field is not itself a gate violation. |
| `src/definitions.h:621–643` | Key/function records contain `void (*func)(void)` | Function-pointer types and authenticated indirect calls; establish execution authority rather than rejecting all callbacks. |
| `src/browser.c:37–101` | Two directory passes, pointer-array allocation, and qsort with a comparator | Bounded directory observation plus pointer-preserving collection/sort support. A byte-swapping qsort implementation cannot blindly copy protected pointer cells. |
| `src/files.c:2369–2390` | Completion grows a `char **` collection through nrealloc | Audit typed allocation/relocation and alias invalidation; separate from plain-byte realloc. |
| `src/utils.c:294–324` | Generic realloc wrapper and byte-string copy helpers | Classify actual allocations and callers. Byte-string copies are not evidence that every memcpy conflicts with protection. |
| `src/winio.c:2318`, `src/prompt.c:611` | Variadic formatting | Typed variadic transport and bounded formatting; libc integration is separate from recognizing the syntax. |
| `src/browser.c:56,84,401`, `src/files.c` | readdir/opendir, metadata queries, file operations and unlink | Map selected names and metadata to explicit directory/file authority; no ambient host filesystem fallback. |
| `configure.ac:416–469` | Curses detection and dependency | Library/terminal integration, separate from compiler acceptance. |

A callback, a struct containing pointers, realloc or qsort is not automatically
incompatible. The actual operation matters: integer fabrication of a pointer,
untyped copying of protected cells, stale alias use, bounds/custody violations
and unauthorized lookup must still fail. Where standard semantics can be supported
without violating these invariants, extend the implementation. Where they cannot,
record the smallest concrete conflict and a named protected replacement.

## Acceptance approach following the accepted directory baseline

1. Pin the archive and an explicit configuration, including every enabled or
   disabled feature. Keep the full source inventory visible.
2. Run the actual preprocessing/compiler path against upstream translation units.
   Extract minimal failing cases from nano itself and retain them as regressions.
3. Track each failure as ordinary language support, library/runtime dependency,
   resource bound, or a demonstrated protection conflict. Include source location,
   diagnostic, required behavior and its acceptance test.
4. Keep an exception ledger for every changed upstream site: invariant, evidence,
   replacement and retained functionality. Do not call rejected standard behavior
   full C conformance; keep the broader C23 roadmap intact.
5. Report preprocessing, compilation, linking and protected execution separately.
   Report both supported compiler profiles separately. Stubs or host preprocessing
   may diagnose a problem but cannot count as completed guest acceptance.
6. Establish interactive acceptance separately: open a file selected through a
   delegated directory, edit, save through existing storage plus any required
   explicit namespace operations, close and reopen with exact retained contents.

This review does not promise a schedule or claim nano already compiles. It replaces
an open-ended series of hand-selected examples with an externally defined source
target. Small tests still serve the large target and preserve its protection rules.
