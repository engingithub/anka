# Checked addressing: focused laptop acceptance

Recorded 2026-12-17 from
`test-output-aanka110-checked-addressing-build-fix.txt.zip`. The transcript
records applying the delivered build correction, then running `--focused`.

| Check | Result |
|---|---|
| Release build of all library tests | Passed; watchdog 17.197 seconds. |
| Core regressions | **112 passed, zero failed**, 0.03 seconds; watchdog 0.244 seconds. |
| Existing spawn/mapping regressions | **17 passed, zero failed**, 0.00 seconds at test-summary precision; watchdog 0.028 seconds. |
| Eight new addressing tests | All passed within the 112 core tests. |

The new tests cover both signed displacement directions and extrema, a wrapped
but mapped/authorized destination, exact widths and destination/base aliasing,
unique whole-span mapping, virtual/object overflow, fetch boundaries, wrong and
stale authority, write-only stores, unchanged state on translation refusal, and
1,440 translation-oracle combinations. Existing scalar-read and protected
pointer/core regressions also remain in the selected core suite.

The formal/Python gate passed in the preceding supplied run: 104 positive and
104 explicitly disproved hostile witnesses, 85 gate checks and five runner
checks. Those checks were not repeated by this focused continuation. The
[build-failure record](CHECKED_ADDRESSING_BUILD_FIX.md) remains historical evidence.

[Transcript](CHECKED_ADDRESSING_FOCUSED_ACCEPTANCE.log) and
[receipt](CHECKED_ADDRESSING_FOCUSED_ACCEPTANCE.json) retain the results. Trailing
whitespace is normalized for Git; both original and normalized hashes are kept.
The source chain is the previously supplied archive plus the delivered build
correction. No new source archive accompanied this result, so a fresh whole-tree
source comparison is not claimed. This acceptance update changes documentation only.

**Subsequent full ordinary regression:** the developer reports
[2,476 passed, zero failed and 42 ignored](CHECKED_ADDRESSING_ACCEPTANCE.md)
in 2,789.68 seconds, watchdog exit 0. The separate full-run evidence closes
the remaining gate. Reproduction command:

```sh
bash scripts/check-anka110-checked-addressing-runtime.sh --full-regression
```

This focused run did not execute the full library suite, ignored guest workloads
or a compiler fixed point. The earlier header guest acceptance remains separately
recorded and does not replace that regression check for the changed CPU.
