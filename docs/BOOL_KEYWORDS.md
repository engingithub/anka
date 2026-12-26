# TC158 · C23 bool, true and false

The [laptop transcript](BOOL_KEYWORDS_VERIFICATION.json) records two successful
formal runs on 2026-12-25 at checkout 73905b569b4e with the TC158 overlay.
The standalone run passed 539 positive assertions, explicitly disproved their
539 negations and passed seven Python checks. The expanded run included the
five predecessor suites for 2,108 positive results and 2,108 disproofs overall.
[Runtime implementation and acceptance](BOOL_KEYWORDS_RUNTIME.md) are separate.

## Motivation

The supplied post-TC157 laptop audit at 73905b569b4e records six pinned GNU
translation units reaching `static inline bool` in `lib/malloc/dynarray.h:117`.
For `lib/regex.c`, both paths reported status 10 at byte 50480, up from
50323 with identical effective source. See BOOL_KEYWORDS_SITES.json for the
selected observations and source hashes. They motivate this scope. A successful
formal check alone does not establish that any GNU translation unit now builds.

## Contract

Language references are WG14 N3096 §§6.4.1, 6.4.4, 6.3.1.2, 6.6, 6.7.2,
6.10 and the specification of <stdbool.h>. The scope is the existing Anka
integer and guarded pointer profile. Floating and complex types are outside it.

| Family | Contract | Pairs |
| --- | --- | ---: |
| tokens | Match complete, case-sensitive identifier tokens after splicing and rescan. Reject incomplete evidence. Longer identifiers retain ordinary name checking. | 56 |
| preprocessing | Expand macros first. In a conditional, a remaining `true` becomes 1 and other remaining identifiers, including `false`, become 0. `defined` queries the macro table. With a clean table, C23 <stdbool.h> retains `__bool_true_false_are_defined` as 1 and defines none of the three keywords. | 85 |
| surface | `bool` and `_Bool` select one TC137 type. Preserve qualifiers. `true` and `false` are non-lvalue integer constant expressions of type `bool`. Only the zero constant qualifies as a null pointer constant. Runtime zero alone is insufficient. | 107 |
| values | Convert full-width integers by comparison with zero. Test authenticated pointers for null without dereference or authority creation. Promote to int for arithmetic, preserve short circuiting and require both operand types to be valid. | 80 |
| storage | The target scalar uses one byte with canonical values 0 and 1. Deny invalid reads and preserve the old cell on rejected writes. Reuse TC156 one-bit field layout and masked updates. | 96 |
| calls | Reuse TC144 signature identity, fixed bool arguments, int promotion in variadic tails and TC157 inline linkage. Require protected target, signature, packet and reservation checks. | 58 |
| resources | Independently supplied source, token, live memory and work budgets. Reject overflow atomically. Require exact object bytes, linked image, inputs, lineage and ABI evidence for compiler convergence. | 57 |

The seven core theories consume evidence from their predecessor models. Token
boundaries, expansion, type context, pointer validity, binding of metadata and
release receipts must come from authenticated producers. The finite examples
use small fixtures and selected policy values. They impose no runtime ceilings.
The fixed-point witnesses specify acceptance criteria. Establishing an actual
compiler fixed point remains a separate runtime obligation.

## Laptop verification

Run `bash scripts/check-anka110-bool.sh` from the checkout. Add
`--with-predecessors` to replay preprocessing, types, calls, bit fields and
inline functions. Set KLEIS_BIN, KLEIS_ROOT and KLEIS_TIMEOUT_SECS as needed.
The timeout defaults to 900 seconds per file. Python 3 and an installed Kleis
with Z3 support are required.

The runner compares generated files byte for byte, checks the predecessor
import closure and audit records, exercises gate failure handling and runs
`--only-bool`. Each positive file must pass in full. Its paired file contains
the exact negation of every claim and must report explicit Z3 disproofs for
all examples. Missing evidence, unknowns, timeouts and parser errors fail.
After editing the generator, regenerate using
`python3 scripts/generate-anka110-bool.py --write` and review both sides.
Historical compiler hashes document the audit baseline only.
