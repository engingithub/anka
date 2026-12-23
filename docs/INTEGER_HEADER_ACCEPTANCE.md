# TC152 — completed integer-header acceptance

2026-12-23. The developer supplied the selected `--guest-only` console log,
the later `--full-regression` summary and corresponding source archives.
The current source archive matches all 37 delivered runtime-packet files,
all 1,943 native verification source hashes, 268 audit input hashes and 21
exact predecessor pins. Archive member names, sizes and CRC values match
the archive supplied after guest acceptance. This is a source comparison,
not an assertion about the hash of the running laptop binary or a merged
TC152 commit.

| Evidence | Result |
| --- | --- |
| Kleis gate (developer laptop) | 652 positive / 652 explicitly disproved hostile, ten Python checks |
| Native diagnostics and preflight | 127 tests across eleven suites, plus preflight, passed |
| Rust release library build (developer laptop) | Host watchdog exit 0, 18.993 s |
| Exact storage preflight | 1 passed, 0 failed, 0.02 s |
| Exact compiler fixed point | 777,896-byte AOM; 506,448-byte linked compiler image; complete byte equality asserted across successive generations |
| Protected ABI-2 producer | Linked image 3,622,936 bytes |
| Protected header probe and reverse include order/constant prescan | Both cases passed through Stage-3 and ABI-2 |
| Fresh execution | Eight returns of 42; no byte output (asserted by test) |
| Malformed constants | Four actual guest PP136 refusals asserted before compiler admission |
| ABI-2 custody | Zero transient retention after both cases |
| Exact guest witness | 1 passed, 0 failed, 621.86 s; host watchdog exit 0, 621.889 s |
| Full ordinary Rust regression (separate selection) | 2,591 passed, 0 failed, 53 ignored, 3,160.26 s; host watchdog exit 0, 3,160.310 s |

The exact protected guest witness checks both complete AOM and complete
linked image bytes, not simply size. Both sizes remain the same as the
accepted TC151 witness. It requires four malformed constant refusals from
the actual guest-built PP136 image and both protected application cases
run twice per compiler path. ABI-2 uses the prepared producer and separate
publication custody; final transient retention is zero in each case.

- [Developer laptop guest console](INTEGER_HEADER_LAPTOP_GUEST.log)
- [Developer-reported full regression summary](INTEGER_HEADER_LAPTOP_REGRESSION_SUMMARY.log)
- [Combined acceptance evidence summary](INTEGER_HEADER_ACCEPTANCE_VERIFICATION.json)
- [Original Kleis verification](INTEGER_HEADER_VERIFICATION.json) and [laptop formal log](INTEGER_HEADER_LAPTOP_KLEIS.log)
- [Native verification](INTEGER_HEADER_NATIVE_VERIFICATION.json) and [implementation](INTEGER_HEADER_RUNTIME.md)

Repeated console tails from the runner are not counted as distinct test
executions. The raw laptop runner result JSON and full regression log were
not supplied; the JSON linked above is an explicitly derived evidence
summary, and the full regression result is the developer's reported
console summary. The 53 ignored ordinary tests are not claimed as executed;
the separately selected exact guest witness passed. No compiler source,
theory, test or resource policy was changed in this documentation update,
and no Rust compile or tests ran remotely.

**TC152 compiler and runtime acceptance is complete.** It preserves the
existing integer ABI and pointer protection, all configurable resource
policies and exact compiler fixed point. The C23 header version macro
remains withheld pending complete header review; exact 32-bit and
pointer-integer names remain deliberately absent.

The [pinned native dependency audit](INTEGER_HEADER_DEPENDENCY_AUDIT.md)
is a separate native source sweep, not a full guest dependency build.
The next actual selected regex blocker is authorized `libintl.h` at
`lib/gettext.h:26`. Three gettext printf-support candidates refuse the
assumed exact `int32_t` in both compiler paths. The 25 previously accepted
dependency artifacts retain identical hashes across both paths and the
previous audit. Generated package configuration, typed callback and
gettext wire/source adaptations, complete dependency libraries, curses and
interactive nano acceptance remain on the docket.
