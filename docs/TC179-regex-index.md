# TC179 — Protected GNU regex callback index

## What GNU needs

On af6e6f2 the selected nano 9.3 regex translation unit has exactly two
uses of `uintptr_t`. Both occur in lib/regcomp.c. At lines 2614–2615 GNU
copies a subexpression index from the token, casts it to a pointer and
passes it to postorder. At line 3742 mark_opt_subexp converts the argument
back to an index. It sets opt_subexp only on matching SUBEXP nodes and
preserves previously set flags. No code here inspects a storage address.
Postorder calls its visitor synchronously and never retains the argument.

Both compilers reported status 9 at cursor 688480 on stock GNU. Replacing
only the integer type with Idx moved the failure to the cast on line 2615.
Separate probes rejected both directions of the integer/pointer conversion.
This ruled out a missing typedef as a sufficient fix.

## Explicit source variant

The stock recipe and dependency lock retain revision 0. The optional
protected-index variant has its own revision 1 manifest in
third_party/gnu-regex/index-port.json. The shared source adapter validates
the recipe, upstream member and resulting member hashes. It rejects
unrecognized or already ported inputs. It changes only the in-memory
copy of lib/regcomp.c, preserving line numbers and license notices.

The caller stores a snapshot in a local with the original field type.

```c
Idx subidx = elem->token.opr.idx;
postorder (elem, mark_opt_subexp, &subidx);
```

The visitor reads that live local through the existing data pointer.

```c
Idx idx = *(Idx *) extra;
```

Zero remains an ordinary index. The separate local captures the value
even if the source node changes. Its lifetime encloses every visit.
A future asynchronous or retaining traversal would require a new lifetime
analysis. This change introduces no uintptr_t typedef, integer-pointer
casts, compiler special cases, new ABI, or changes to scoped_pointers.rs.

To use the variant, pass the files returned by the locked archive reader
and the stock recipe to `anka_regex_index.protected_index_sources`. Use
the returned file map with `make_bundle` for lib/regex.c and retain the
second return value as the source receipt. The stock path remains the
default. Both Stage3 and ABI2 consume the same PP136 output.

## Verification

The Kleis model imports protected storage and models a fresh Idx local,
a typed pointer copy, a checked read and conditional marking. The caller
supplies authentication, read authority and liveness. The model checks
the exact cell and view for this protocol. Its 23 assertions passed and
all 23 negations were disproved before the port was implemented.

The 31 shared cases cover 18 successful executions, four expected
protection faults and nine required compile refusals. Native checks
compare AOM bytes, link accepted modules and verify refusal without
emission. The laptop passed `TC179 --all`. The exact CC2 fixed point
matched, and Stage3 and ABI2 each passed all 31 cases. The two-path
run took 687.68481475 seconds. The focused Rust test finished in 687.70
seconds with 1 passed, 0 failed and 2,743 filtered out.

The separate GNU gate records both results.

| Source | Status | Cursor | lib/regcomp.c |
| --- | --- | --- | --- |
| Stock | 9 | 688480 | 2614, uintptr_t |
| Protected index | 9 | 745012 | 3510, re_realloc expansion |

The full unit stops before the visitor definition. A separate fixture
extracts the actual postorder and ported mark_opt_subexp definitions
and sender with reduced surrounding declarations. Both compilers emitted
the same 19,112-byte AOM. A host reference run also exercised both stock
and ported traversal on four-node trees with zero, small and wide indices.
Full regex compilation and diagnosis of the next failure remain open.

## Running and configuring the checks

```sh
bash scripts/check-anka110-regex-index-runtime.sh --all
ANKA_NANO_ARCHIVE=/path/to/nano-9.3.tar.xz bash scripts/check-anka110-regex-index-runtime.sh --gnu
```

The focused laptop suite does not require the archive. The GNU gate
uses the existing diagnostic profile. ANKA_COMPILER_RUN_CONFIG,
ANKA_STRUCTURES_CONFIG, ANKA_PREPROCESSING_CONFIG and ANKA_PP_* overrides
remain available, as do the compiler storage and service memory profiles.
No table or resource limit was added.

The match fixture required 324 output bytes and expression depth 4.
Its control work was 13 on Stage3 and 16 on ABI2. Each exact setting
passed. One unit below rejected without output, with PP136 status 7 or
compiler status 34. These measurements describe a single test case.
An alternate profile also passed with 384 bootstrap functions, expression
depth 128, object size 524288, array capacity 131072 and nesting 32.
