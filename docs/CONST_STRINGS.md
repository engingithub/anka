# TC159 revision 3 · Const-correct string and memory interfaces

**Proposed formal gate. Laptop results pending.** TC159 specifies the migration
of 25 string.h declarations and three strings.h extensions. The package changes
the theory inventory and its checks. It leaves C headers, providers, compilers,
linker, Rust, QEMU and Cranelift sources untouched.

## Evidence and decision

The [post-TC158 laptop evidence](CONST_STRINGS_EVIDENCE.json) comes from Anka
[4640171](https://github.com/engingithub/anka/commit/4640171de97d0e2772acd734bd2114d13599e68a).
Both native producers report status 9 in the complete GNU regex translation
unit at lib/gettext.h line 467, effective byte 85771. The caller passes
a const char pointer to strlen. TC134 declares and defines `int strlen(char *)`.
The audit changed the effective input, so the old cursor is not comparable.

The qualifier family separates two questions. Would a given fixed declaration
accept the GNU argument? Does it also satisfy the new external contract?
The diagnostic variant `int strlen(const char *)` satisfies the first.
The target contract `size_t strlen(const char *)` satisfies both.
The isolated recompilation is still needed to establish causality. No host
libc, linker success or complete nano build is assumed.

## Selected C profile

The [API inventory](CONST_STRINGS_API.json) and the independent Kleis
`csi_proto` table specify these adjusted fixed prototypes. The first 25 are
from string.h. The last three use the existing C/POSIX byte-folding profile.
The list gives types for the formal model. It omits parameter names and
top-level restrict qualifiers. Existing alias and overlap obligations remain.

```c
size_t strlen(const char *);
size_t strnlen(const char *, size_t);
int strcmp(const char *, const char *);
int strncmp(const char *, const char *, size_t);
void *memcpy(void *, const void *, size_t);
void *memmove(void *, const void *, size_t);
void *memset(void *, int, size_t);
void *memset_explicit(void *, int, size_t);
int memcmp(const void *, const void *, size_t);
void *memchr(const void *, int, size_t);
void *memccpy(void *, const void *, int, size_t);
char *strcpy(char *, const char *);
char *strncpy(char *, const char *, size_t);
char *strcat(char *, const char *);
char *strncat(char *, const char *, size_t);
char *strchr(const char *, int);
char *strrchr(const char *, int);
char *strstr(const char *, const char *);
size_t strspn(const char *, const char *);
size_t strcspn(const char *, const char *);
char *strpbrk(const char *, const char *);
char *strtok(char *, const char *);
char *strtok_r(char *, const char *, char **);
char *strdup(const char *);
char *strndup(const char *, size_t);
int strcasecmp(const char *, const char *);
int strncasecmp(const char *, const char *, size_t);
char *strcasestr(const char *, const char *);
```

TC137 supplies size_t as unsigned long, distinct from int and unsigned int
even when their widths agree. Byte arguments and comparison results retain
int. Counts, lengths and spans use size_t. Object pointer conversions can add
immediate qualifiers. Discarding const or volatile, changing the depth of
the tokenizer state or qualifying a nested pointee through char ** is refused.
The TDType inputs to csi_arg are normalized data pointees after array decay.
Code pointers, raw integers and null literal recognition remain governed by
the existing compiler rules. No extension of TC127 null conversion is implied.

The actual C function symbols keep their historical pointer return types.
For C23 type-generic memchr, strchr, strrchr, strstr and strpbrk, the expression
preserves the first argument's const qualification. Calling the actual
function via its designator, or using strcasestr, has the declared result type.
Every path preserves the original storage identity, bounds and read-only bit.
A mutable expression alone cannot enable a write. A const view of mutable
storage also does not revoke rights from independent authorized aliases.

## Composition and trust boundary

| Family | Paired claims | Obligation |
|---|---:|---|
| interfaces | 307 | Check each declaration, definition, arity, fixed status, and per-position mismatches, including identically wrong declarations. |
| qualifiers | 150 | Model TC137 cv conversions, the GNU caller, and expression versus symbol return type. |
| calls | 51 | Bind exact TC144 result and parameters to type evidence. Preserve TC157 target identity, packet checks and private return state on refusal. |
| access | 110 | Recheck TC134 lifetime and BA155 direct byte authority. Preserve search aliases and handle the empty needle. |
| scanning | 102 | Account for the exact observed prefix and terminator, including zero bounds, stale views and high-bit unsigned bounds. |
| effects | 109 | Check disjoint copy, overlapping move, snapshots, explicit ordered fill, one-past memccpy, tokenizer ownership and fresh duplicate publication. |
| cranelift | 114 | Distinguish protected Rust views, integer calls, FP01 providers, the fill intrinsic and a proposed explicit C adapter. |
| resources | 131 | Separate work and byte counters, reject overflow, bind retirement and require complete compiler convergence. |
| pointers | 159 | Check scaled thin results, protected forwarding, nullable lookups, metadata composition and actual TC134 search and copy results. |
| records | 206 | Check tagged cells, copy layout, physical budgets, wrappers and partial-width casts. |

These are 1,439 positive examples paired with their exact logical negations.
They include symbolic laws and concrete observations. They do not prove that
an implementation refines every rule. No new axioms or uninterpreted functions
are introduced. The 37 imported core theories retain their prior assumptions.
The eight-byte SBWord snapshots and four catalogue slots are fixtures and API
shape respectively. They impose no production allocation or compiler limits.

* **Access.** TC134 supplies operation-specific semantics, first-match facts,
  backing identity, byte snapshots, tagged-cell exclusion and per-access checks.
  BA155 supplies the conditional direct route. Issuance, ownership, all aliases,
  mapping and tag epochs, union checks and validation through commit remain
  trusted observations. A failed direct proof cannot bypass the legacy check.
  Empty spans still require an authentic live view. Nonempty accesses require
  permission and plain bytes. Successful entry does not authorize future accesses.
* **Scans and mutations.** Snapshots begin at the observed cursor for scans.
  A bounded scan may stop before a large unsigned maximum when it reads NUL.
  It must fault on exhaustion before both NUL and the requested bound.
  Snapshot stability, the exact match and the executed read trace are evidence
  supplied by the operation. For fixed copies, validate spans before writes,
  allow overlap only for memmove and retain already committed bytes on a later
  fault. memset_explicit must really perform nonempty writes in order.
  The token state is a protected slot. A duplicate needs distinct initialized
  storage and the same process and owner context. Allocation failure returns
  null. The TC134 length, separator and duplication relations remain mandatory.
* **Calls.** CSIKeys denotes trusted, injective scoped identities for structurally
  validated pointer types. The linker must bind these to the same ATY1 evidence
  in the AOM interface and TC144 records. The caller supplies converted fixed
  argument types. A successful type check supplies no code authority. Check
  the actual target generation, executable entry, domain, return capacity and
  packet before transfer. A stale provider must be rejected in either link order.
  The transfer examples use a local binding to exercise TC157. External names
  still require normal linkage resolution. No new tags or format version.
* **Resources.** Keep C unsigned arithmetic separate from signed host transport.
  Cumulative read, write and work allowances are selected independently of
  live storage. Check required sums by subtraction and products by division
  before arithmetic. Refusal leaves counters unchanged. Retire only once using
  an authenticated owner receipt after quiescence. Never silently truncate,
  auto-grow or replay with a different policy. TC144 publication and TC158
  exact compiler object and linked-image comparison remain required.

## Cranelift consumer contract

Reviewed [793c556](https://github.com/engingithub/anka-cranelift/commit/793c5565b2f73c141ed438fd3022fd38d90a042c).
The [driver](https://github.com/engingithub/anka-cranelift/blob/793c5565b2f73c141ed438fd3022fd38d90a042c/compiler/rs02/driver.rs#L743-L827)
keeps integer C calls separate from the floating-point provider path.
[RS03.1](https://github.com/engingithub/anka-cranelift/blob/793c5565b2f73c141ed438fd3022fd38d90a042c/docs/RS03.1.md)
carries raw str and slice views as an authenticated pair and an element
count. Conversion to bytes requires a nonzero stride, no product overflow,
a validated end and a logical extent within the remaining view. Frame padding
is unavailable. The supplied stride comes from the validated element layout.
Shared and raw const borrows cannot write. Exclusive and raw mutable borrows
still need a current lease and Fabric permission. The special CLIF memset
route requires the real intrinsic, signature and bounded writable base.

Rust usize can carry a 64-bit count when the C endpoint really is size_t.
The adapter must check the full type, value and ABI. A Rust string can
contain interior zeros and has no promised trailing zero. The proposed
thin adapter for strlen requires an accessible first NUL inside the borrow.
The example with an installed adapter is hypothetical. Current wide views,
integer-only C imports, floating-point providers and a symbol named memset
cannot substitute for it. The mixed call relation combines type compatibility,
actual transfer evidence, byte scan and identical returned count. FP06/FP07
results do not establish general C pointer support. The consumer revision and
source blob IDs are recorded for review without requiring a sibling build.

## Revision 3 and RS03.1

[Changes since revision 2](https://github.com/engingithub/anka-cranelift/compare/037d3cf3736b18fd5576ebdbec120cfa18502c31...793c5565b2f73c141ed438fd3022fd38d90a042c)
supply two sets of fixtures. The pin covers 14 consumer blobs. Anka remains
authoritative for protected transfer, byte access and compiler convergence.
No Rust artifact, guest compiler or QEMU execution is required by this gate.

### Pointer results

[The pointer fixture](https://github.com/engingithub/anka-cranelift/blob/793c5565/compiler/rs031/ptr.rs)
and [linked cases](https://github.com/engingithub/anka-cranelift/blob/793c5565/compiler/rs031/scalar_test.rs#L3046-L3130)
use 16-byte elements and space for four elements. Only two belong to the
logical slice. R3 accepts offsets 0 and 16. It refuses an empty view,
index 2, index 2^60 and the unsigned maximum. Indexing checks the entire
element before multiplication. The protected pair in R0 and R1 keeps
the original identity, cursor adjustment, bounds and read-only status.
Formation reads no referent. Forwarding across a call requires a protected
save and restore. The suffix obligation in csi_forward_index is a logical
constraint for a consumer, and adds no ABI word. The current transfer
observation must include all TC144 and TC157 checks. Fresh access evidence
is required at the returned position. A forwarded Rust read path cannot
authorize a write.

Two rules specify **proposed extensions** still open in the pinned build.
CSICheckedGet represents a checked Rust lookup. An out-of-range index
on a valid view produces semantic absence without derivation or a read.
Invalid inputs still fault. SRNull here gives no C representation to Rust
Option. The metadata rule uses the observed count from a separate donor.
The base supplies the only data authority. This conservative profile requires
the full view to fit at construction. A mutable spelling never overrides a
missing lease, a shared borrow, a read-only view or missing write permission.

C results use TC134 directly. Search witnesses include memchr, strchr,
strrchr, strpbrk and strstr. A miss returns null. An empty needle returns
the original haystack. A delimiter copied into the last destination byte
permits a one-past memccpy result with no nonempty access there. This
exception does not extend to the RS03.1 thin-element result.

### Records and scalar carriers

[Record lowering](https://github.com/engingithub/anka-cranelift/blob/793c5565/compiler/rs02/record.rs)
places one aligned 16-byte protected cell per reference after the logical
record rounded up to 16 bytes. For example, the 48-byte Inner copied to
offset 8 in the 56-byte Outer needs 64 and 80 bytes respectively with
one reference apiece. The admission rule receives the frame limit, prior
use including leading alignment, and a separate meter policy. It checks
padding, product and cumulative capacity before charging. Failed admission
leaves the original meter unchanged. Cell geometry, scalar widths and
fixture dimensions are independent of deployment budgets.

The record-copy obligation applies to known constant disjoint regions.
Trusted sublayout keys bind exact normalized fields. The implementation
must establish complete field coverage, no padding reads, and PLOAD and
PSTORE for each tagged pair. Check csi_record_borrow per reference,
including the saved span and count. Raw fields, mutable borrows and
variant layouts are outside this profile. Plain C memcpy and memmove
still exclude protected cells, even for partial overlaps and stale tags.

[Wrapper and cast fixtures](https://github.com/engingithub/anka-cranelift/blob/793c5565/compiler/rs031/casts.rs)
motivate offset, size, alignment and lane checks. Normalized type evidence
includes validated primitive alignment and recursive plain-data status.
The cast relation receives a little-endian word, checks the observed logical
read width and clears unused carrier bits for widths 1 through 8. Widths
3, 5, 6 and 7 exercise rounded carriers. Matching widths cannot replace
the existing type and count checks for size_t.

## Laptop acceptance

The launcher accepts a clean TC158 baseline or unchanged TC159 revision 1
or 2 files. It checks the ZIP digest and local pins before installing.
It saves previous versions of replaced files beside the log. Repeating
the run on identical files is safe. Use --install-only to skip checks.
Set TC159_CRANELIFT_REPO to the absolute root of a local anka-cranelift
Git repository to compare the pinned commit's 14 blob IDs. This optional
check requires that commit locally and leaves the checkout unchanged.
Without it, the laptop checks the versioned manifest offline.


Run `bash scripts/check-anka110-const-strings.sh`. Set KLEIS_BIN, KLEIS_ROOT
and KLEIS_TIMEOUT_SECS as needed. The timeout defaults to 900 seconds per
theory file. The script checks deterministic rendering, nine Python integrity
and negative controls, then the repository selector `--only-const-strings`.
A hostile file requires a distinct Z3 disproof count equal to its witness count,
zero passes and the expected exit code. Unknown results, missing examples,
parse errors and timeouts fail the gate.

Use `--with-predecessors` for TC134, TC137, TC144, BA155, TC157 and TC158
formal replay. The downloadable launcher verifies baseline pins and writes
the log, exit status and manifest under target/const-strings-acceptance.
The [predecessor manifest](CONST_STRINGS_PREDECESSORS.json) uses Git blob IDs.

## Subsequent runtime evidence

Exercise both actual producers, protected reads and writes, both link orders,
old/new interface rejection and fixed-point identity on the laptop. Re-run the
pinned full GNU inventory with the actual installed headers and provider.
Track direct nano header failures separately. Check Cranelift and QEMU
consumer drift before claiming mixed-language or cross-machine acceptance.
