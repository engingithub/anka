# TC206 — protected qsort for GNU nano 9.3

Base commit `fad8491`. The pinned nano archive calls qsort with
`sizeof(char *)` and `diralphasort` in browser.c line 100 and files.c
line 2578. The comparator at files.c line 2334 dereferences both slots,
checks directories with stat and orders names with mbstrcasecmp and strcmp.
The probe uses a smaller comparator with the same signature and indirection.

## Contract

[The provider](../userspace/lib/qsort.c) uses iterative heapsort with
constant auxiliary space and O(n log n) comparisons. It passes original
element addresses to the comparator. Equal elements can change order.
There is no allocation, recursive sift, global state or new array limit.
Counts below two return immediately. With two or more elements, zero width
and extents exceeding the signed 64-bit span range fault before access.
A sift descends only from a node below floor(n/2), so its left child
is in range. The right child is compared only if present.

* Plain records use checked byte reads and writes. The provider checks
  both permissions on the full span before the first callback.
* For pointer-sized records, SYS_BYTE_CHECK operation 6 takes exactly
  16 bytes and checks the current read and write mappings. Zero means a
  plain span. One requests typed validation of an aligned slot. No bytes
  or authority are returned. This uses one slot at a time so the heap
  application transfer limit does not constrain the array length.
* If any slot requires typed access, every slot must load as a data
  pointer or null before sorting. Swaps use typed loads and stores, never
  scalar payloads. All accesses still use current authority. The caller
  must supply a consistent comparator and keep the array live and unchanged
  during callbacks. A late fault does not roll back earlier exchanges.
* Scope covers plain records and arrays of data pointers. Mixed structures
  containing protected pointers and arrays of function pointers are outside
  this subset. Other runtime implementations need matching operation 6
  support before running this provider on pointer-sized records.

## Evidence and checks

The native inventory covers 76 modules and 1,708 projected imports.
Only the two qsort edges changed from TC205. Both resolve with group
status zero, giving 1,700 compatible references and eight unresolved
references to seven symbols. The graph digest is
`0b96f728aeb721e1ddb2ca8234b0ebe25b4557c0bf3b814dc33d797fdcc642ff`.
Nine editor units compile directly. Browser now stops at realpath and
files still needs sys/wait.h. Both use diagnostic overlays. The new
stdlib.h declaration changes the paired native nano.c object digest to
`d5f937e7b91953882222b516a7ee3c426a2cec9ecb321ecdbdb150716559a9a3`.
Guest self-compilation of nano.c and interactive nano remain open.

Run from the repository root with the usual TC205 tool configuration.

```sh
bash scripts/check-anka110-qsort-runtime.sh --probe
bash scripts/check-anka110-qsort-runtime.sh --all
```

The native stage checks target configuration, compares 9,911 host arrays
against sorting and permutation oracles, compares Stage3 and ABI2 objects,
checks protected control flow and verifies native linking and missing-provider
rejection. The host mock supplies the path selector. Only the guest checks
actual pointer protection. The Rust harness compares guest-linked bytes
with the reference before publication. It expects two exits of 42 around
isolated protection faults for a null comparator, literal write, short
integer array, null base, zero width, overflow, freed array, partial pointer
access, short pointer array, invalid selector length and stale element.
The full run adds the pinned native inventory and 14 Kleis examples with
negations for extent, child selection and access decisions. These examples
cover local decisions only. They do not establish full sorting correctness.
