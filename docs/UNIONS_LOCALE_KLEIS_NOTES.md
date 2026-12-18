# TC142: supplied-build Kleis diagnostic cases

Recorded 2026-12-17, separately from Anka formal acceptance. No Kleis source was
changed or inspected to diagnose the mechanism. These observations are specific
to the available `kleis 1.0.0` Linux binary, SHA-256:

`6f497a7d08aa0567e0dfa17a70c5b60bd40b09e9df2d31e1a1688bf370b089a3`

## Closed incremental state lets

[Original](kleis-repros/tc142/multibyte-original.kleis) computes the two UTF-8
bytes C4 B0 using consecutive `let` bindings and the real TC142 decoder.
It reports **unknown**, with `Non-exhaustive match: no pattern matched the
scrutinee`. This is not a counterexample to the UTF-8 result.

[Control](kleis-repros/tc142/multibyte-control.kleis) quantifies the initial
state and constrains it to the exact initial constructor, then computes the same
transitions using `let ... in`. It passes and obtains U+0130. No intermediate
state or decoded result is assumed. TC142 uses that symbolic form, including the
six-byte İzmir case. This records an evaluator/translator path discrepancy; it
does not establish its cause or claim a fix to Kleis.

## Parameterized bit-vector operation argument

[Original](kleis-repros/tc142/wide-operation-original.kleis) declares an operation
with a `BitVec(256)` argument and asks a simple implication under equality. The
log declares that argument as **Int**, then reports unknown. [Control](kleis-repros/tc142/wide-operation-control.kleis)
wraps the same 256-bit value in an explicit datatype. Its operation signature uses
the datatype, and the assertion passes. All 256 identity bits remain present;
the contract does not shrink an identity to 64 bits or turn it into an integer.
The Unicode-table observation interface uses this wrapper.

These are diagnostic files, intentionally outside the default positive/hostile
gate sweep. They are not alternative ways to count an unknown as success. The
[recorded output](UNIONS_LOCALE_KLEIS_DIAGNOSTICS.log) retains exit codes and
messages for both original/control pairs. Run from the Anka root:

```bash
kleis test docs/kleis-repros/tc142/multibyte-original.kleis
kleis test docs/kleis-repros/tc142/multibyte-control.kleis
kleis test docs/kleis-repros/tc142/wide-operation-original.kleis
kleis test docs/kleis-repros/tc142/wide-operation-control.kleis
```

The originals express true claims, so a corrected Kleis should pass them as well.
Acceptance separately requires every TC142 positive to pass and its exact negation
to be explicitly disproved. This preserves the project's priority: correctness
before solver/translation performance.
