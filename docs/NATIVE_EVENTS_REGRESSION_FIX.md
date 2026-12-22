# NE147 — laptop regression evidence and storage-selection correction

## Observed acceptance, 2026-12-22

The developer supplied `test-output-nka110-native-events-runtime.txt.zip`
and the source archive `Archive(20261222-152947).zip`. Both laptop Rust
library test builds completed successfully. The focused selection passed
14/14 twice, including the real legacy/protected trap witnesses. Ordinary
regression reported **2,557 passed, 1 failed, 48 ignored** in 2,887 seconds.
The source archive matches all 14 recorded NE147 runtime source, policy and
harness hashes from the original implementation checkpoint.

There is exactly one failed test:
`anka64::userspace_rebuild::stdio_tests::tc145_stdio_storage_and_current_module_preflight`.
The failure is the existing TH141 storage preflight, before AOM validation;
it does not exercise the new native event service.

| Accounted quantity | Bytes |
| --- | ---: |
| Default custodian total | 268435456 |
| Retained | 127348736 |
| Available owner capacity | 141086720 |
| Requested transient | 147232171 |
| Page-rounded transient | 147234816 |
| Exact missing capacity | 6148096 |

The quota refusal is correct. The acceptance runner omitted the established
compiler-storage selection used by TC145 and TC146. The unchanged
`config/compiler-storage-large.conf` allows 536870912 custodian owner bytes,
402653184 retained bytes, 268435456 transient bytes and 1073741824 global
bytes, with an unchanged compiler-owner ceiling of 268435456. At the
observed usage, it leaves 409522176 custodian owner bytes and 818543392
global bytes; these exceed the recorded transient requirement. This is
accounting arithmetic, not evidence that the rerun passed.

## Correction

The NE147 runner now defaults to the existing large development profile
through `ANKA_COMPILER_STORAGE_CONFIG` (including for full regression).
Both the native event and compiler-storage profiles retain independent,
explicit operator selection; missing, empty or malformed explicit storage
selections fail preflight rather than silently changing policy. The runtime
parser and actual reservation remain authoritative. The runner records both
paths, SHA-256 hashes and parsed policies.

The new `--storage-preflight-only` mode selects precisely the failed ordinary
test with Cargo's `--exact`, release library profile and serial execution.
It reuses the existing, configurable target directory and watchdog, checks
the named test and one successful result (not a zero-test result), and
writes separate `storage-preflight.log` and
`result-storage-preflight-only.json` files under
`target/native-event-acceptance/`. It does not overwrite the old full
regression evidence.

## Developer exact rerun (2026-12-22)

The developer reported the exact test under the corrected profile: **1 passed,
0 failed, 0 ignored, 2605 filtered out**, in 0.01 seconds; watchdog exit 0.
Six TH141 source preflights completed with 409522176 owner bytes and
818543392 global bytes remaining. This closes the isolated failure; the
original regression remains a different selection and is not rewritten.
See [supplied result](NATIVE_EVENTS_STORAGE_RERUN.log).

## Local continuation

```sh
cd "$HOME/git/cee/anka" &&
bash scripts/check-anka110-native-events-runtime.sh --storage-preflight-only
```

A deliberate operator override of `ANKA_COMPILER_STORAGE_CONFIG` is respected.
No installed storage selection, native event policy, kernel/Rust source,
compiler path, C/header implementation, formal witness or ABI is changed.

The successful exact rerun closes the isolated test failure with the
corrected acceptance profile. It would not turn the original console log
into a single passing 2,558-test run: the ordinary regression was performed
under a different default selection. For a uniform full-regression record,
run `bash scripts/check-anka110-native-events-runtime.sh --full-regression`
locally under the intended profile. The previously ignored witnesses are
not included in either ordinary selection.

Remote verification is limited to the Python runner/mock tests and
structural preflight; no Rust compile and no Rust tests run remotely.
Optional upcalls, native terminal/service adapter integration, admission of
actual native application capabilities and a separately specified user-space
signal adapter remain open. No POSIX semantics are introduced into the
kernel. The independent TC146 audit still identifies `stdcountof.h` for
regex, `signal.h` for nano and generated package configuration gaps. This
correction performs no new dependency audit or compiler fixed-point run.
