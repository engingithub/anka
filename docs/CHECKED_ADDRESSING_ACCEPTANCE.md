# Checked addressing: full ordinary regression accepted

Recorded 2026-12-17 from the developer's supplied test summary:

```text
test result: ok. 2476 passed; 0 failed; 42 ignored; 0 measured; 0 filtered out; finished in 2789.68s
[host watchdog] exit=0 elapsed=2789.724s log=/Users/enginatik/git/cee/anka/target/checked-addressing-acceptance/regressions.log
Selected checked-addressing checks completed (--full-regression). Retain logs with this source revision.
```

This closes the last outstanding ordinary-regression gate for checked
addressing. The run took about 46 minutes 30 seconds. **The 42 ignored tests
were not executed by this command.** The complete transcript and a new source
archive were not attached to this report; no per-test timing analysis or fresh
whole-tree hash comparison is claimed. Keep the named laptop log with the commit.

Earlier evidence remains distinct:

| Check | Accepted result |
|---|---|
| Checked-addressing Kleis gate | 104 positive witnesses, 104 explicit hostile disproofs; 85 gate checks and five runner checks. |
| Corrected Rust build and focused run | [112 core plus 17 mapping tests](CHECKED_ADDRESSING_FOCUSED_ACCEPTANCE.md), including all eight new addressing tests. |
| Dependency-header continuation | [Exact fixed point and both guest paths](DEPENDENCY_HEADERS_LAPTOP_ACCEPTANCE.md) pass in 498.57 seconds; 116 native checks and 235/235 header witnesses were recorded separately. |
| Full ordinary regression | 2,476 passed, zero failed, 42 ignored; 2,789.68 seconds, watchdog exit 0. |

[Implementation scope](CHECKED_ADDRESSING.md) and
[structured result](CHECKED_ADDRESSING_ACCEPTANCE.json) retain the contract and
acceptance boundary. This update changes documentation only. The branch is
ready for PR and merge review; merge has not yet been confirmed.

After merging, resume the measured nano dependency blockers: protected unions,
character classification, locale/multibyte state and generated package contracts.
Full regex/gettext/libiconv builds and interactive nano remain open. Post-quantum
migration remains documented future work, with nano the current priority.
