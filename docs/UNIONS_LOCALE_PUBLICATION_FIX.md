# TC142 oversized-publication fixture correction

**Acceptance update, 2026-12-18:** the corrected full regression passes
2,490 tests with zero failures and 45 ignored in 3,365.09 seconds. See
[the final acceptance record](UNIONS_LOCALE_ACCEPTANCE.md). The failure evidence
and original pre-laptop verification JSON below remain historical snapshots.

Evidence reviewed: **2026-12-18**. [The source/log hashes and measurements](UNIONS_LOCALE_PUBLICATION_FIX.json)
bind this correction to `Archive(20261218-085936).zip` and the supplied deadline-fix
runtime log. [Verbatim excerpts](UNIONS_LOCALE_PUBLICATION_FIX_LAPTOP.log) retain the
important outcomes without reproducing the entire 3.45-MB transcript.

## The guest build passed; the quoted preprocessing terminated

The ABI-2 continuation compiled and published **all 22 modules**, linked them,
and ran the application twice with exit status 42. It passed in **3,098.55 seconds**.
Transient service storage returned to zero. The exact compiler fixed point closed
at 823,248 code/backing bytes and entry 492,392. Stage-3 had already passed on the
preceding source revision; the deadline correction left compiler/library bytes
unchanged.

The previously questioned preprocessing trace belongs to
`ft131_real_guest_tools_binary_eof_authority_output_and_cleanup`, during its
compiler fixed-point construction. It **completed successfully in 146.754 seconds**:
status 0, 106,433 output bytes, 2,186,900,000 charged dispatches, 1,027,750 semantic
work steps and a 23,244,920-byte workspace peak. This particular run was not an
infinite loop. Periodic preprocessing reports still lack the source/output
cursors; the completion record establishes termination here, whereas the earlier
PC samples alone could not.

The ABI-2 phase timings also confirm that a 300-second generic deadline was too
small for at least one terminating workload: `tolower.c` completed in **325.093
seconds**. `toupper.c`, compiled first this time, completed in 208.143 seconds.
These wall times are host measurements, not deterministic instruction or RTL
latencies. No further deadline increase is part of this correction.

## The three full-suite failures

The ordinary regression ran to completion: **2,486 passed, 3 failed, 45 ignored**
in **2,828.53 seconds**. All three failures use the same oversized-publication
fixture:

| Test | Intended boundary | Observed failure |
|---|---|---|
| `c26_oversized_capture_still_validates_last_symbol_and_refunds_stage` | Reject a malformed final symbol, then refund staging | Expected admission rejection was not reached |
| `c26_oversized_closed_capture_excludes_unused_arena_tail` | Capture exactly the declared AOM bytes | `Heap(Capacity(GlobalBytes))` |
| `c26_oversized_publication_exact_bytes_independent_capacities_and_read_only` | Publish identical read-only bytes from two arena capacities | `Heap(Capacity(GlobalBytes))` |

The fixture hardcoded a **64-MiB global quota** while provisioning a **16-MiB
private heap pool**. The pool requires **1,048,576 protected shadow cells**, each
charged as `Option<ScopedPointer>`. TC142 added a protected `union_guard` field;
that larger host representation increases the fixed shadow-table reservation.
The fixture retained its older global quota.

The unchanged large AOM is **264,360 bytes**. The production capture formula
requires **8,463,616 logical staging bytes**, rounded to **8,466,432 bytes** by the
shared ledger. Capture reserves that charge before copying or validating the
AOM. The old global quota consequently refuses staging before the final-symbol
validator can run. This explains why increasing the output arena or weakening
admission assertions would not fix the failing boundary.

## What changed

- The oversized fixture obtains its global ceiling from the existing
  `CompilerStorageProfile::from_environment()` selection. The controlling setting
  is `ANKA_COMPILER_STORAGE_CONFIG`. The existing default is 512 MiB; the TC142
  acceptance runner already explicitly selects the existing 1-GiB large profile.
  No production profile default or compiler resource limit changes.
- The fixture's successful-case owner limit remains 16 MiB. The deliberate
  1-MiB owner-denial case remains small, and its assertion now requires
  `OwnerBytes` specifically so an unrelated global refusal cannot count as that
  witness passing. Pool size, source bytes and both output capacities remain
  unchanged.
- Valid and malformed-AOM controls perform a cheap real reserve/refund preflight
  using the production capture-charge calculation. Diagnostics print requested
  staging bytes, actual host shadow-cell size, live/global usage and the setting
  responsible for the ceiling. No quota is enlarged after construction.
- A new test derives the page-aligned global requirement from actual fixed/live
  accounting, then runs the real capture path at that allowance and one page
  below it. Exact allowance must admit the valid AOM; the smaller explicit
  allowance must report `GlobalBytes`. Both paths must leave staging refunded,
  owner/global accounting preserved and publication epoch unchanged. These
  explicit boundary controls are independent of the selected successful-fixture
  profile; no fixed host pointer size is assumed.
- `--regression-fixes-only` builds the Rust test target and runs those six exact
  oversized-publication checks. It performs no guest bootstrap, compiler fixed
  point, Stage-3 build or ABI-2 build. The same six checks now precede the long
  guest selections and full regression, so these failures surface early.

All production Rust, compiler C, library C, generated execution fixtures, Kleis
contracts and existing configuration files are byte-for-byte unchanged by this
correction. The source edits are confined to test helpers and the acceptance
runner. Existing successful guest evidence therefore remains relevant; no guest
rerun is requested.

## Original validation and continuation

**Ten Python acceptance-runner checks pass here**, including exact focused
selection, failure/empty-filter stopping before the long suite, preservation of
operator policies and Python 3.9 syntax. [Check output](UNIONS_LOCALE_PUBLICATION_FIX_CHECKS.log)
labels the inert Cargo stubs. The six Rust selectors resolve uniquely in current
source. These checks do not substitute for compilation or execution of Rust;
those were delegated to the developer's laptop and are now covered by the
accepted continuation linked above.

The original continuation commands were:

```sh
cd /Users/enginatik/git/cee/anka &&
touch src/lib.rs &&
python3 scripts/test_anka110_unions_locale_runtime.py &&
bash scripts/check-anka110-unions-locale-runtime.sh --regression-fixes-only &&
bash scripts/check-anka110-unions-locale-runtime.sh --full-regression
```

Touching `src/lib.rs` avoids stale Cargo reuse after archive extraction. The
focused selector stops on any incorrect result, missing exact named pass or
failed build. The full-regression selector also gates its long sweep on the six
fast checks. Keep both result JSON files and logs with this source revision.
The developer has now completed the corrected full regression successfully;
TC142 acceptance is closed. The final documentation-only update needs no rerun.
