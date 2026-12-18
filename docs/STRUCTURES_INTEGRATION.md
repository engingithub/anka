# TC135 concrete integration contracts

TC142 updates the current public type wire to version 4 and static manifest to
version 5 for union kinds, initialization and member-guard relocation recipes.
[Implementation and validation status](UNIONS_LOCALE_RUNTIME.md) supersede the
wire descriptions below; earlier acceptance remains evidence for its own revision.

**Proof-version note, 2026-12-13:** the TC135 transport pair below still models
profile 2/1,088 bytes. It records the earlier accepted contract, not the current
wire format. TC137's source-transport pair models policy/lineage equality across
the path; current Rust/C validation requires profile 3/1,152 bytes. See
[TC137 contracts](TYPES_INTEGERS.md) and [runtime evidence](TYPES_INTEGERS_RUNTIME.md).
These distinct proof scopes must not be reported as a reproof of the new wire size.

**TC137 format update, 2026-12-13:** the delivered request is now profile 3,
1152 bytes, with the full source policy bound through loading and publication.
ATY1 type evidence is version 2. [Current format and passed local acceptance](TYPES_INTEGERS_RUNTIME.md)
supersede the profile-2 geometry described in the historical TC135 record below.


Added 2026-12-12 after auditing the structures implementation. These extend the
existing six structures theory pairs. They do not replace them, implement the
runtime, or establish that the Rust/C code satisfies the contracts.

| New pair | Obligations and regression cases |
|---|---|
| `structures_transport` | Only profile 2 is accepted; obsolete profiles are rejection witnesses. Exact producer/consumer, allocation and self-reference lengths; 256-byte directory separate from the extension; reserved zeros; selected policy equality across bootstrap, request, runtime and receipt; rejection without changing published bytes or kinds. Includes the 1,088-byte producer/1,024-byte consumer failure. |
| `structures_bootstrap` | BT121 extended table geometry and page rounding; preserve caller budget when adding structure tables; selected symbol base/count reaches the actual consumer; exact 32/33-slot boundary; simultaneous frame bytes, local identities and call depth. |
| `structures_accounting` | Count descriptor, decoded leaves, staged bytes/tags and replacement map in the same scratch peak; retained global bytes plus concurrent temporary peaks; reserve before use; owner-bound release; refusal preservation and repeated-release idempotence. |

The shared policy datatype contains the five compiler geometry values. It checks
the current representation ceilings, independently of a selected larger budget.
The bootstrap pair imports the existing BT121 definitions. The other pairs reuse
CF119/TC135 checked arithmetic and resource guards. No axioms are added.

The model treats request fields as decoded values. Authentication and directory
validity remain evidence from existing trusted validators; they are not flags
accepted from guest input. Publication byte/kind fields are abstract observations,
not serialized pointer authority. Policy equality compares complete modeled
descriptors; a constant identifying the ABI family is insufficient evidence of
the selected configuration. Selected-policy transport is mandatory; the
extension flag cannot enable an obsolete request format. See the
[current-request decision and correction](COMPILER_REQUEST_CURRENT.md).
Stack/table and other operational settings still
require their own binding in the concrete implementation.

Accounting inputs are allocated/reserved capacities, including allocator costs
where relevant. The arithmetic cannot discover a missing real allocation: the
implementation must supply all simultaneously live capacities. The reservation
model has one outstanding operation per modeled account and preserves its prior
retained usage. It is not a proof of the complete concurrent heap allocator.

## Run

```bash
# Only the three added pairs, with fail-closed gate-runner checks:
bash scripts/check-anka110-structures-integration.sh

# Existing six pairs plus these three:
bash scripts/check-anka110-structures.sh
```

`KLEIS_BIN`, `KLEIS_ROOT` and `KLEIS_TIMEOUT_SECS` select the tool, standard-library
root and deadline per file. Unknown, timeout, import/parse failures, missing
positive witnesses and missing explicit hostile disproofs fail the gate. The
Python gate tests simulate solver output and must not be counted as proofs.

## Concrete follow-through, 2026-12-12

TC135 merged into `main`, as confirmed by the developer. The subsequent
[implementation correction](STRUCTURES_INTEGRATION_IMPLEMENTATION.md) covers
caller-limit preservation, loader-to-receipt policy binding, complete aggregate
scratch reservations, retained tracking and configurable simultaneous frame
limits. It adds direct boundary tests and two shared nested-structure guest cases.

The current-request correction passed 157 native tests, then full laptop
acceptance: 2,400 library tests and all ten explicit guest tests, zero failures.
[Final evidence](STRUCTURES_WORK_STATUS.md#final-laptop-acceptance) includes the
request/retry/publication checks and both 13-case TC135 paths. At that TC135 checkpoint the revised
transport pair required profile 2; all 73 integration witnesses and 73 hostile
disproofs passed again. The following hash/log retain the original formal-delivery
record and are not attributed to the later revised transport bytes.

## Verification recorded for this delivery

All three new pairs passed locally: transport 33/33, bootstrap 21/21 and
accounting 19/19 positive/explicit-hostile results (73/73 total). The 53 Python
gate-runner tests passed, including exact/exclusive selection, registration once
and refusal of incomplete or uncertain results for every structures pair.
The original six theory files are unchanged; their earlier 167/167 acceptance
was supplied by the user and was not rerun for this addendum.

Kleis executable SHA-256:
`1c4af4ced450f5df7a71e43d5d1bba707a40680def583e05250e7eadf74bef0a`.
[Recorded new-pair results](STRUCTURES_INTEGRATION_KLEIS.log).
