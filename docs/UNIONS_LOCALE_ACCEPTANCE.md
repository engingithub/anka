# TC142 accepted: unions, character classification and locale

Acceptance recorded **2026-12-18**, from the developer's laptop result.
TC142 runtime acceptance is complete; commit/push/merge are separate actions.

| Evidence | Result |
|---|---|
| Formal contract, retained earlier evidence | 311 positive witnesses; 311 hostile witnesses explicitly disproved |
| Native and protected execution, retained earlier evidence | Both compiler profiles and all 46 protected execution fixtures passed |
| Exact compiler fixed point, retained earlier evidence | CC2_1 = CC2_2; 823,248 code/backing bytes; entry 492,392 |
| Stage-3 guest library, retained earlier evidence | All 22 modules; linked application exits 42 twice in fresh instances |
| ABI-2 guest library, retained earlier evidence | All 22 modules; two fresh exits 42; transient storage refunded; 3,098.55 seconds |
| Corrected oversized-publication prerequisites | Six exact tests passed before the full regression |
| Full ordinary regression | **2,490 passed; 0 failed; 45 ignored; 3,365.09 seconds** |
| Host watchdog | Exit 0; 3,382.778 seconds |

The 45 ignored tests remain excluded from the ordinary sweep. The selected
Stage-3 and ABI-2 guest checks were run separately and have their own evidence.
This record does not claim that every ignored test was executed.

[The supplied final output](UNIONS_LOCALE_ACCEPTANCE.log) confirms the successful
full-regression selector. [The structured record](UNIONS_LOCALE_ACCEPTANCE.json)
separates these reported totals from the [previous source/log audit](UNIONS_LOCALE_PUBLICATION_FIX.json).
The complete final laptop log and result JSON have not been supplied here;
retain them with the tested source revision at:

- `target/unions-locale-acceptance/regressions.log`
- `target/unions-locale-acceptance/result-full-regression.json`

## Closed regression failures

The [publication fixture correction](UNIONS_LOCALE_PUBLICATION_FIX.md) replaces
an incidental 64-MiB fixture ceiling with the existing selected compiler-storage
profile. It preserves intentional owner refusal and adds a measured global
allowance/refund boundary test. That accounts for the additional test: the
previous sweep had 2,486 passes plus three failures; the corrected sweep has
2,490 passes and no failures.

Compiler C, production Rust, library bytes, configuration defaults and Kleis
contracts did not change in that correction. Existing successful guest evidence
therefore carries forward. This acceptance ZIP changes documentation only; no
new Rust build, test run, file timestamp workaround or guest rebuild is required.

## Next nano work

Follow the [207-unit dependency audit](UNIONS_LOCALE_DEPENDENCY_AUDIT.md) and
[current roadmap](NANO_MILESTONE_ROADMAP.md). Regex now reaches `stdio.h`; the
sixteen nano translation units still reach `signal.h`. Generated package
configuration, remaining C/call support, complete upstream dependency builds,
file integration and interactive editor acceptance remain open. TC142 acceptance
does not mean that nano or its upstream dependencies are fully built.
