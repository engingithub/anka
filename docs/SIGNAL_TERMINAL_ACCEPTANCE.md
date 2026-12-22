# TC146 / NE147 / SA148 / SM149 integrated acceptance

**Accepted on the developer laptop, 2026-12-22.** The source baseline is
Archive(20261222-212921).zip, including the
[corrected protected C fixture](SIGNAL_TERMINAL_FIX.md).
The source inventory in SIGNAL_TERMINAL_FIX_NATIVE_VERIFICATION.json
matches the supplied archive before the logging-only update.

| Evidence | Result |
| --- | --- |
| TC146 formal checked integers | 342 positive / 342 hostile |
| NE147 formal native control/events | 251 positive / 251 hostile |
| SA148 formal ordinary adapter | 213 positive / 213 hostile |
| SM149 formal session authority | 373 positive / 373 hostile |
| Terminal native PP136 / both AnkaCC paths / ankald | Four byte-identical AOMs; linked successfully; 91 predecessor pins |
| Terminal focused tests | 9 passed, 0 failed; 1 protected C test separately selected |
| Protected native-compiled C callback | Exact trusted receipt, actual native wait, service settlement and typed callback; exit 42 |
| SM149 focused runtime | 15 passed, 0 failed |
| NE147 focused runtime | 14 passed, 0 failed |
| TC145 and SA148 storage preflights | Both passed in focused and guest-only selections |
| SA148 complete-byte fixed point | 770,520-byte AOM / 500,208-byte linked image; exact comparison passed |
| Fresh guest local-adapter executions | Stage-3 = 42; ABI-2 = 42; 660.17 seconds |
| Uniform ordinary Rust regression | **2,583 passed, zero failed, 50 ignored; 3,039.10 seconds** |

The formal results are the previously accepted scoped checks, not new
solver runs. Developer evidence:
[focused and protected callback](SIGNAL_TERMINAL_LAPTOP_FOCUSED.log),
[guest fixed point](SIGNAL_TERMINAL_LAPTOP_GUEST.log), and
[full regression](SIGNAL_TERMINAL_LAPTOP_REGRESSION.log). The focused
transcript ends after the successful SM149 selection and truncates the
outer final line; all individual results are present. Both subsequent
outer selections explicitly report success. Expected panic/unwind
witnesses in the ordinary regression do not constitute test failures.

The protected C callback fixture is natively emitted by both AnkaCC
paths and linked by ankald, then executed through the actual trusted
reference terminal path. The self-host fixed-point witness is distinct:
both guest compilers rebuild the existing local adapter and return 42.
Neither proves a guest-built physical terminal driver, curses, or nano.
The 50 ordinary ignored tests are not claimed to have run in this
selection; the relevant protected C and fixed-point witnesses ran
separately as recorded above.

No compiler, Rust, native ABI, resource policy, or Kleis contract changes
were made in the acceptance recording. In the host acceptance runner
only, native/predecessor output is now mirrored from its live log in
bounded chunks while preserving the original log, subprocess exit status
and existing watchdog/deadline policy. The host-only runner tests verify
visibility before process exit, exact combined output (including split
UTF-8), nonzero exit and timeout retention. The native diagnostic also
passed with the new runner. The full regression was reported by the
developer; no Rust tests or compilation were run remotely. Repeating a
50-minute Rust suite solely for documentation/log mirroring is unnecessary.

## Next milestone

Resume the pinned GNU dependency audit. The last measured TC146 audit
reached stdcountof.h in regex and generated gettext/libiconv configuration.
Remeasure nano against the actual selected signal adapter and port choices;
do not claim POSIX compliance or enable unsupported branches merely
because signal.h is present. Then address the measured C and generated
configuration blockers, build the complete dependencies, wire a real
terminal/curses frontend and execute guest-built interactive nano
open/edit/save/close/reopen acceptance. SM149 remains protocol-independent;
HTTP and wlandd are independent future integrations.
