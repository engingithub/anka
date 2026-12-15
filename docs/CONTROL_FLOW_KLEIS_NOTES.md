# Kleis diagnostic: direct match on a computed TC138 result

Observed 2026-12-14 with the supplied Linux Kleis 1.0.0 build, SHA-256
`6f497a7d08aa0567e0dfa17a70c5b60bd40b09e9df2d31e1a1688bf370b089a3`.
This is the build that passed the earlier TC137 binding regression. The current
observation does not reclassify that earlier fix as failed.

The [direct example](kleis-repros/tc138-direct-match.kleis) asserts preservation
of a signed-increment destination on overflow by matching the computed
`CFUResult` inside `assert`. It reports:

```text
Assertion unknown: Could not evaluate: Non-exhaustive match: no pattern matched the scrutinee
```

The record has one constructor and the pattern names all its fields. Moving
the postcondition into the typed `cfu_fault_preserves` predicate allows the
positive claim to pass and its negation to be explicitly disproved. The named
predicate preserves every original condition and additionally requires an
invalid returned arithmetic value. It does not assume the update's result.
The arithmetic, update and commit definitions were not weakened.

See [the control](kleis-repros/tc138-predicate-control.kleis) and
[exact output](CONTROL_FLOW_KLEIS_DIAGNOSTIC.log). The internal cause has not
been established from Kleis source. This records a reproducible difference
between direct-match evaluation and a typed predicate, not an asserted solver
timeout or a demonstrated unsound proof.

From the Anka root:

```bash
kleis test docs/kleis-repros/tc138-direct-match.kleis
kleis test docs/kleis-repros/tc138-predicate-control.kleis
```

The direct example should pass once supported/corrected. On the supplied build
it exits 1 with one unknown. The control deliberately includes a false assertion
and should exit 1 with **one pass and one explicit disproof**. Neither is a
positive acceptance file. Imports resolve to the TC138/TC137 theories in this
repository; no separate standard-library checkout is required by these files.

The initial TC138 gate correctly rejected all seven affected direct-match
postconditions. The final positive/hostile suites use the named predicate and
pass without unknown results. The original diagnostic is retained for Kleis
investigation, outside the normal gate registrations.
