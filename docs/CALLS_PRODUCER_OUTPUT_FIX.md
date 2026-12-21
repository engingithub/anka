# TC144 P107 producer output policy correction

**Laptop follow-up:** all 47 focused checks and P107 passed; P107 finished in
694.46 seconds. This closes the output-policy failure described below. The
separate frame-loader checks, ordinary full regression and dedicated TC144 guest
witness have subsequently passed; see [final acceptance](CALLS_ACCEPTANCE.md). The earlier measurements below retain their original scope.

2026-12-21. Apply this overlay to the current TC144 checkout in the same PR.
Integration acceptance remains incomplete; nano remains the current priority.

## Observed result

The supplied `test-output-atc144-regression-fix.txt.zip` records **all 46 focused
Rust checks passing**. P107 constructs CC2_1 and CC2_2 with identical 470,344-byte
images and entry 261,376, passes the exact fixed-point witness, and reaches the
direct protected producer probes. P107 then fails after **629.67 seconds** at
`producer_tests.rs:229` with `adequate-output observer unexpectedly needs capacity`.
The repeated console tails are duplicates, not additional test runs.

The failing source is the 65-function table probe. Its Rust invocation still
supplies 65,536 output bytes, while its native diagnostic had already been changed
to use the default 1 MiB application arena. The native test also bypassed the
selected policy file and was absent from the TC144 runner. This mismatch allowed
a fast native success and a much later guest capacity refusal for the same source.
The earlier realm/stack and wire-format corrections passed their focused checks.

## Measurement and correction

The actual ABI-2 C producer reports:

| Output capacity | Result |
| --- | --- |
| 65,536 bytes | `NeedOutputCapacity`; no artifact; first hint 65,540 bytes |
| 131,072 bytes | `NeedOutputCapacity`; no artifact; first hint 131,076 bytes |
| 1,048,576 bytes | Success: 141,296-byte AOM, 65 symbols, 2,600 retained tail bytes |
| 2,097,152 bytes | Success: byte-identical AOM |

A capacity hint covers the failed allocation, not all subsequent work. Output
serialization and live tail scratch must fit together. Raising the literal to
128 KiB would still fail. The existing configured 1 MiB default is sufficient;
this correction changes no configuration default.

- Rust and native checks now consume the same `fixtures/producer_tables.c` source.
  It contains 65 definitions to cross the former 64-function boundary. The count
  is a regression condition, not a new compiler ceiling.
- Ordinary direct-producer observations take their output capacity from
  `application_output_bytes` in `ANKA_COMPILER_RUN_CONFIG` (or its default file).
- Direct and publication retry policies use the selected `application_output_bytes`,
  `service_retries` and `compile_dispatches`. Their previous fixed maximum and
  retry count are removed. Deliberately small initial retry/capacity-independence
  cases retain their explicit boundary values.
- Unexpected growth now reports the probe label, selected capacity and complete
  pending retry proposal. Failure still refuses acceptance; it is not hidden by
  an automatic retry in the success observer.
- Every TC144 selection runs the native output preflight exactly once, before
  Cargo build and guest execution. It checks the real shared source, deliberate
  small-arena refusals and selected-file overrides. A failed/empty preflight stops
  the run. The focused Rust set grows from 46 to **47** with a policy-boundary test.

The remaining P107 continuation uses the existing configured rebuild paths. Its
runtime results remain pending; a source audit cannot establish those results.
Compiler/linker C sources, production Rust implementation, ISA, Kleis theories,
configuration defaults and the exact fixed-point comparator are unchanged.

## Verification

**21 Python/native C checks pass:** output/retry (7), acceptance runner (10), and
service preflight geometry (4). The native test verifies both 64/128 KiB refusals,
selected 1/2 MiB successes, exact output equality, untouched output guards,
publication retry/capacity independence and preservation of source-error status.
Runner tests verify that failed or missing preflight evidence stops before Cargo,
all focused results are collected, and exact P107 success is required.

See [native transcript](CALLS_PRODUCER_OUTPUT_FIX_NATIVE.log) and
[source/evidence manifest](CALLS_PRODUCER_OUTPUT_FIX.json).
Rust compilation and execution of this overlay have **not** been run here. The
new policy-boundary test, corrected P107 and full regression require the developer
machine. The separate ignored TC144 guest acceptance remains required evidence.

## Run

```bash
unzip -o "$HOME/Downloads/anka110-tc144-producer-output-fix.zip" \
  -d /Users/enginatik/git/cee/anka &&
cd /Users/enginatik/git/cee/anka &&
bash scripts/check-anka110-calls-runtime.sh --regression-fixes-only
```

No manual `touch` is needed. This selection runs native preflight, builds once,
runs 47 focused checks and then P107. It does not repeat the ignored TC144 guest
acceptance or the full regression. Retain the new native preflight log, focused
logs, `regression-p107.log` and `result-regression-fixes-only.json` under
`target/calls-acceptance` with this source revision.

After the focused continuation passes:

```bash
bash scripts/check-anka110-calls-runtime.sh --full-regression
```

Do not merge on native evidence alone or record the earlier P107 run as a pass.
