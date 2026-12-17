# Regex dependency audit: laptop verification

Recorded **2026-12-16** for the developer's `run-30kwlm08` output.
**The laptop reproduces the native diagnostic baseline. Regex, its libraries
and nano remain blocked; this is acceptance of the audit, not the port.**

The uploaded reports are retained unchanged as
[JSON evidence](REGEX_AUDIT_LAPTOP_RESULTS.json) and
[the readable report](REGEX_AUDIT_LAPTOP_RESULTS.md). The
[comparison record](REGEX_AUDIT_LAPTOP_VERIFICATION.json) identifies both input
archives and the comparison method. The original baseline remains unchanged.

## Verified comparison

| Check | Result |
|---|---|
| Recorded source inputs | All 102 paths and SHA-256 values match |
| Upstream archive pins | All match |
| Diagnostic limits and effective policies | All match; absolute policy paths differ by host |
| Preprocessing and compiler results | All fields match after excluding the recorded per-unit times |
| Generated Markdown summary | Byte-for-byte identical |
| Inputs stable throughout laptop run | True |
| Resource refusals / worker failures | Zero / zero |
| Native harness checks | Developer console records 12 passed in 1.454 seconds |

Only host platform/Python information, absolute policy-file paths and per-unit
timings differ. The comparison removes only those declared fields and normalizes
policy paths to unique filenames. It does not omit diagnostics, emitted status,
compiler cursors, source/member hashes, work counters, configuration selections
or resource values. No new test execution was performed during this review.
The laptop reports macOS 27.0.1 arm64 and Python 3.9.6; the comparison baseline
was produced on Linux x86_64. This verifies the reported native paths across
these two environments without claiming general platform conformance.

## Confirmed outcome

| Group | Units | Preprocessing blockers | Nonempty inputs reaching both compilers | Empty under partial config |
|---|---:|---:|---:|---:|
| GNU regex and bundled support | 47 | 47 | 0 | 0 |
| gettext runtime and support | 125 | 114 | 8 | 3 |
| libiconv/libcharset | 3 | 3 | 0 | 0 |
| Nano with the actual bundled regex header | 16 | 16 | 0 | 0 |

The 175 library/support candidates include conditional portability helpers;
this is not a directive to link them all. All 16 nano header diagnostics reach
`lib/regex.h:23`, missing `sys/types.h`. Regex's own translation unit stops at
`lib/libc-config.h:42`, missing `errno.h`.

The full gettext helper `hash-string.c` is accepted by both native AnkaCC
parsers/emitters. The other compiler-stage results and all twenty isolated
probes match the baseline: six accepted controls/forms and fourteen refusals.
Configuration-dependent empty bodies and unresolved target definitions retain
their original classification; they are not newly established language gaps.

There was no Rust build, guest library execution or library link in this audit.
The exact Anka Git commit was not supplied; the 102 matching input hashes and
recorded policies identify the compared source/configuration instead.
Production regex availability remains unchanged.

## Follow-up

No correction or rerun is required for this audit checkpoint. Commit the pins,
audit helper and retained evidence. Continue with the real target headers and
generated configuration, followed by the measured declaration/call and runtime
work in [the dependency baseline](REGEX_DEPENDENCIES.md). New semantics retain
the Kleis-first workflow; existing DR132/GF130/FS129 operations remain the file
and directory foundation.
