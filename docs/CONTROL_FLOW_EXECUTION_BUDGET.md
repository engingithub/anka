# TC138 producer construction: execution-budget correction

> Historical correction checkpoint. [Final TC138 acceptance, 2026-12-14](CONTROL_FLOW_ACCEPTANCE.md) records both guest suites and the successful focused P107 rerun. Pending results below describe the delivery stage of this correction.

> Subsequent laptop evidence, 2026-12-14: construction now succeeds with
> 1,175,000,000 charged compiler dispatches, a 1,600,496-byte module, and
> 431,600,000 linker dispatches. This confirms the budget correction. The first
> service compilation then reaches the separate
> [compiler dispatcher omission](CONTROL_FLOW_COMPILER_DISPATCH.md). Unmeasured
> and pending statements below describe the earlier delivery checkpoint.

2026-12-14. Source: `Archive(20261214-224813).zip`. Laptop evidence:
`test-output-e-fix.txt(1).zip`.

## Observed result

All 14 actual Stage-3 guest cases pass in 237.96 seconds. The expanded short
preflight and request/loader/publication checks also pass. Both self-hosting
rebuilds close at 637,312 code/backing bytes, entry 438,288.

The ABI-2 test then fails inside `RebuildService::new`, while constructing its
protected compiler with the authenticated Stage-3 lineage. It has not submitted
the first service job. `ExecutionBudgetExhausted` reports exactly
1,000,000,000 charged dispatches across 10,000 rounds. The last periodic record,
at 971,900,000 charged dispatches, has source cursor 122,042/125,122,
output cursor 975,624/4,194,304, 175 functions and compiler error 0.

| Producer observation | Charged dispatches | Source cursor | Output cursor |
|---|---:|---:|---:|
| 5.003 s | 81,100,000 | 12,436 | 73,992 |
| 30.021 s | 486,300,000 | 58,408 | 504,680 |
| 55.036 s | 891,000,000 | 110,023 | 902,776 |
| 60.039 s | 971,900,000 | 122,042 | 975,624 |

The refusal is the configured execution allowance, with continuing source
progress. It is not an output-buffer refusal or a watchdog timeout. These
observations establish that one billion is insufficient; they do not establish
the successful total or exclude a later failure. The test ends after 295.37 s.

## Audited path and selected correction

The checked-in `compile_dispatches` becomes 4,000,000,000. This is selected
headroom for the larger producer, including final module serialization, not a
claim that a successful four-billion run has been observed. It remains finite
and configurable through the complete `ANKA_COMPILER_RUN_CONFIG` file.
An explicitly selected alternate file remains authoritative.

| Stage or resource | Evidence / selection | Handling |
|---|---|---|
| Producer source | 125,122 payload bytes plus 8-byte envelope; ceiling 262,144 | Fits; unchanged |
| Producer output | Native adapted compiler emits 1,600,496 module bytes; selected arena 4,194,304 | Fits native preflight; unchanged |
| Bootstrap output | Native self-source module 759,144 bytes; arena 1,048,576 | Fits native preflight; actual fixed point passes |
| Producer construction execution | One billion charged and exhausted with progress | Select four billion; successful consumption still unmeasured |
| Producer linker execution | Independent four-billion allowance | Existing selection retained; not reached for this producer in the failed run |
| Service submissions | Test-only `WORK=1_000_000_000` bypassed the selected default | All 15 references now read their service realm's selected compiler allowance |
| Service retries/coordinator | Submitted cumulative ledger and selected cleanup allowance | No budget reset or automatic enlargement |
| Compiler live local registry | Native complete-probe estimate 4,873 plus 5 ABI identities; selection 16,384 | Native estimate fits; no new registry increase |
| Preprocessing | Separate configured work account | Preserved; successful Stage-3 cases exercise preprocessing |
| Application execution | Separate two-billion dispatch allowance | Preserved; all 14 Stage-3 cases pass |

Construction continues through the existing protected module validator and
guest linker before publication. Authorization, source/output geometry, guest
compiler code and instruction semantics are unchanged. The existing small-work
refusal tests retain their deliberate budgets. No compiler cache or reuse of an
unvalidated artifact is introduced.

Compiler exhaustion diagnostics now retain source/output cursors, function count
and compiler error state alongside the selected/spent allowance and final PCs.
Terminal compile/link debug messages report the charged allowance on completion,
including early error exits. Existing result validation still decides success.
Charged scheduler slices can include an unused tail after a process exits, so
these counters are not exact retired-instruction counts.

## Verification and continuation

All 141 native tests in 14 suites pass after this correction. Native preflight
was regenerated against the current sources and selected policy:
[CONTROL_FLOW_RESOURCE_PREFLIGHT.json](CONTROL_FLOW_RESOURCE_PREFLIGHT.json).
The native log is [CONTROL_FLOW_NATIVE.log](CONTROL_FLOW_NATIVE.log).
No Rust compiler or Rust/guest test was run in delivery. The existing bounded
compiler/linker tests exercise exact allowance exhaustion; their semantics are
unchanged. ABI-2 construction, service execution and full regression acceptance
remain to be established on the laptop.

After applying the ZIP, force Cargo to notice the changed Rust/include inputs
even if an extracted file timestamp is older than a local build. Resume after
the accepted Stage-3 checkpoint:

```bash
touch src/anka64/compiler_run_config.rs src/anka64/dev_compiler.rs \
  src/anka64/ankald.rs src/anka64/os/compiler_retry/service.rs \
  src/anka64/os/compiler_retry/service/tests.rs \
  src/anka64/os/compiler_retry/service/frame_port/tests.rs
bash scripts/check-anka110-control-flow-runtime.sh --abi2-only &&
bash scripts/check-anka110-control-flow-runtime.sh --regressions-only
```

ABI-2 still constructs its own authenticated lineage. Its terminal logs will
establish the actual successful producer allowance consumed, if it completes.
The full regression continuation runs only after ABI-2 succeeds. A custom
`ANKA_COMPILER_RUN_CONFIG` must carry the intended `compile_dispatches` selection;
the wrapper does not overwrite it.

Source archive SHA-256:
`85fb2e25ee9ab13ff95d41bce72014187cf0565cf6e92f665ab20993c6cda968`.
Input log ZIP SHA-256:
`b0da85fce5fd3b9779324de5bf89ef3ec6438e549004248579d0e59d505eee44`.
Extracted transcript SHA-256:
`6cfb73cb0e552e336ed7962ce0de2cbdba0e7fe2cf9613a70164905442fc77e8`.
