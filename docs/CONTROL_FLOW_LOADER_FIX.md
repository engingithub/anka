# TC138 request-profile correction

> Historical correction checkpoint. [Final TC138 acceptance, 2026-12-14](CONTROL_FLOW_ACCEPTANCE.md) records both guest suites and the successful focused P107 rerun. Pending results below describe the delivery stage of this correction.

2026-12-14. Source: `Archive(20261214-213545).zip`.
Archive SHA-256: `e5e2f2c9c54d0633ed40c840897c016a16b00c0456c43d741be49baff9119fb0`.
The supplied test transcript SHA-256 is
`7a4b7ca0b962875eae815814162a13cc117f23baa131114b7a3f27f85039ae88`.

## Observed failure

`c23_exact_five_region_directory_and_authentic_self_reference` failed at
`src/anka64/os/compiler_retry/loader/tests.rs:169`. The actual header ended in
`128, 1216, 128, 4`; the expected header ended in `128, 1216, 128, 3`.
The loader emitted the correct TC138 request. One independently written expected
array retained the TC137 profile number. This was an integration-fixture omission,
not resource exhaustion or a control-flow execution failure.

The same-path audit found another stale value: `CompilerReplyContext::request_header`
returned profile 2, while the loader overwrote the profile with 4 before publishing
the executable request. `publication_plan_words` uses the shared header directly,
so those frozen plans retained 2. Producer and verifier both reconstructed that
old plan, which is why their agreement alone did not expose the inconsistency.

## Correction

- `COMPILER_REQUEST_PROFILE = 4` lives beside the exact request-size definition.
- The shared header builder emits that profile from the start; publication plans
  inherit it. The loader no longer repairs the profile afterward.
- Fabric validates against the same current profile. Obsolete profile fixtures
  remain rejection cases, including exact-size inputs carrying an old number.
- The failed loader expectation now explicitly requires 4. A new Rust regression
  independently requires profile 4 and size 1,216 in both the header and frozen
  publication plan, keeping ABI version 2 distinct from request profile 4.

No resource limits or guest C source changed in this correction. Native acceptance
of profile 4 and rejection of profiles 0–3 was rechecked with:

```bash
python3 scripts/test_anka110_structures_compiler.py \
  Structures.test_abi2_refuses_obsolete_request_formats_before_emission
```

That check passed. It is a native diagnostic, not Rust or guest-runtime evidence.

## Evidence and next run

| Stage in supplied laptop transcript | Result |
|---|---|
| Native diagnostics | 138 passed in 14 suites |
| Watchdog checks | 14 passed |
| Rust compilation | Succeeded |
| Focused TC138 checks | 9 passed; 2 long guest tests ignored |
| Request validator checks | 3 passed |
| Loader checks | 12 passed; 1 stale expectation failed |
| Full publication, Stage-3, ABI-2 and full regressions | Not reached |

After applying this correction, run:

```bash
bash scripts/check-anka110-control-flow-runtime.sh --rust
```

This uses the existing `CARGO_TARGET_DIR` when supplied. The inexpensive prefix
checks the changed request/plan path before the still-unrun guest stages. The new
Rust test is selected by the existing `tc138_` filter. The correction has not been
compiled or tested with Rust here; the developer continues to run Rust locally.
