# SM149 — selected developer-laptop runtime acceptance

**2026-12-22.** The supplied [developer terminal output](SESSION_AUTHORITY_LAPTOP_RUNTIME.log) records successful `--focused` and `--guest-only` selections.
This confirms the selected reference runtime checks and preservation of the
existing protected compiler witness. It does not establish the full ordinary
Rust regression or real terminal/HTTP/window-service integration by itself. The subsequent [integrated SA148/SM149 acceptance](SIGNAL_TERMINAL_ACCEPTANCE.md) passes the reference terminal and full ordinary regression; HTTP/window-service integration remains separate.

## Evidence

| Selection | Result |
| --- | --- |
| [SM149 formal contract](SESSION_AUTHORITY_LAPTOP_KLEIS.log) | 373 positive / 373 explicitly disproved hostile witnesses |
| Source preflight | 91 exact predecessor/compilation files; 15 SM149 and 14 NE147 tests registered |
| Release library test binary construction | Exit 0 in both selections |
| SM149 focused runtime | 15 passed, 0 failed, 0 ignored |
| NE147 focused regressions | 14 passed, 0 failed, 0 ignored |
| TC145 and SA148 storage preflights | Each passed in both selections |
| SA148 exact fixed point and both protected guest compiler paths | 1 passed, 0 failed; 669.10 seconds |
| Complete compiler AOM / linked image | 770,520 / 500,208 bytes; exact comparator passed |
| Fresh local-adapter guest launches | Stage-3 = 42; ABI-2 = 42 |
| Full ordinary Rust regression | Not part of this earlier selection; see integrated acceptance |

The successful commands were run on the developer laptop. The runner
reported both `Selected SM149 runtime checks passed: --focused` and
`Selected SM149 runtime checks passed: --guest-only`. It wrote
`target/session-authority-acceptance/result-focused.json` and
`result-guest-only.json`; those JSON files are not included in the supplied
terminal output. The log documents resource-profile selection and the
existing exact predecessor/compilation-source preflight in each selection.
The recorded byte lengths are supplementary to the exact complete-byte
comparison, not a replacement for it.

The log is copied byte for byte from
`test-output-nka110-session-authority-runtime.txt.zip`,
member `test-output-nka110-session-authority-runtime.txt`.
SHA-256: `a3da6c2062590c8cc5d4b9e0caa1a239238337e07ac309e3e9407f8fc97a844e`.

## Boundary and next work

SM149 implements a trusted, protocol-independent session registry with sealed
NE147 backing. No POSIX kernel semantics, terminal protocol, HTTP session
service or wlandd implementation is implied. The unchanged compiler witness
demonstrates regression preservation, not trusted session-triggered signal
dispatch in nano.

The later [integrated acceptance](SIGNAL_TERMINAL_ACCEPTANCE.md) confirms
trusted reference-terminal admission, safe-point receipt consumption, native
wait/cancellation/commit settlement and the full ordinary regression. Next:
rerun the pinned dependency audit.
See [SM149 runtime](SESSION_AUTHORITY_RUNTIME.md),
[SA148 runtime](SIGNAL_ADAPTER_RUNTIME.md) and
[the nano roadmap](NANO_MILESTONE_ROADMAP.md).

No Rust compilation or tests were run remotely for this documentation update.
