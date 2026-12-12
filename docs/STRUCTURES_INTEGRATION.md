# TC135 concrete integration contracts

Added 2026-12-12 after auditing the structures implementation. These extend the
existing six structures theory pairs. They do not replace them, implement the
runtime, or establish that the Rust/C code satisfies the contracts.

| New pair | Obligations and regression cases |
|---|---|
| `structures_transport` | Exact legacy/profile-2 lengths; matching consumer version/size; allocation and self-reference lengths; 256-byte directory separate from the extension; reserved zeros; selected policy equality across bootstrap, request, runtime and receipt; rejection without changing published bytes or kinds. Includes the 1,088-byte producer/1,024-byte consumer failure. |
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
the selected configuration. The extension requirement applies to selected-policy
transport; legacy structure operations retain their existing frozen-profile
admission. Stack/table and other operational settings still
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

## Required runtime follow-through

- Validate the delivered request-profile correction on the laptop.
- Review `BootstrapTables::with_structures` against the caller-limit contract.
- Trace the selected policy into ABI-2 publication evidence and every consumer.
- Include already-live descriptor/leaf allocations in the copy scratch account.
- Verify nested stack/identity peaks and failure cleanup in both guest paths.

No Rust/C behavior is changed by this formalization. The larger structures PR
still needs real guest acceptance and its required regressions before merging.
The accompanying audit checkpoint records the exact earlier evidence and open
questions.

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
