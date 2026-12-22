# TC145 dependency checkpoint

The refreshed pinned audit ran both actual AnkaCC C implementations through
native adapters after the TC145 overlay. PP136 outputs must be complete before
compilation. Source identities stayed unchanged during the run. No Rust build,
protected guest execution, complete dependency link or nano build was run.

Upstream base: `d311576a38933d12feac3b43d2faf12f953e7d4f`. The isolated archive checkout uses
`0f725f76d62863ba67a5603e10a41c1681b0325f` only as a local diff baseline; the raw JSON retains that
identity instead of pretending it is a remote commit. Exact source and policy
hashes, selected archive identities, physical token origins and every observed
counter are retained in `STDIO_FORMATTING_DEPENDENCY_RESULTS.json`.

| Package | Units | PP136 blockers | Compiler reached | Accepted by each compiler | Empty under partial config |
| --- | ---: | ---: | ---: | ---: | ---: |
| GNU gettext | 125 | 82 | 40 | 9 | 3 |
| GNU libiconv | 3 | 2 | 1 | 0 | 0 |
| GNU regex and selected support | 47 | 36 | 11 | 0 | 0 |
| Pinned Unicode port | 16 | 0 | 16 | 16 | 0 |
| Nano 9.3 | 16 | 16 | 0 | 0 | 0 |

This is 207 full-unit attempts and 20 additional minimized compiler probes.
Twenty-five complete units and ten probes emit on each path. All 35 accepted
Stage-3/ABI-2 artifact pairs are byte-identical. Conditional support candidates
remain identified separately from required library sources.

## Concrete blockers

| Source | First meaningful blocker | Next work implied |
| --- | --- | --- |
| regex, `lib/regex_internal.h:30` | `stdckdint.h` | Checked integer support; stdio is no longer its first missing header |
| nano, `src/definitions.h:64` | `signal.h` | Define the target event/signal contract; do not import host POSIX behavior |
| gettext, `gettext-runtime/intl/libgnuintl.h:481` | `varargs.h` in a selected fallback, affecting 18 units | Review generated configuration and route to supported typed stdarg; no obsolete varargs ABI is planned |
| libiconv, `lib/iconv.c:20`, `lib/compat.c:20` | generated `iconv.h` | Complete the version-bound generated header and target configuration |
| gettext/regex support | `uchar.h`, `stdint.h`, `assert.h`, generated Unicode declarations and other portability headers | Supply reviewed interfaces and actual implementations before enabling feature claims |
| gettext/regex compiler attempts | inline/restrict, aggregate return declarations, null-pointer casts, unresolved `_GL_*` annotations | Separate target configuration defects, C gaps and capability-incompatible forms using the recorded physical source origins |

Minimized probes still expose goto, bitfields, same-object pointer subtraction
and ordering, compound literals, static assertions and wide literals. A parsed
realloc declaration does not supply realloc semantics. Some candidate platform
helpers intentionally stop on Windows or host-private FILE assumptions; they
must not be automatically included in the Anka link. A source status at end of
input is retained as an observed diagnostic, not guessed to be a language gap.

## Observed resource usage

No preprocessing, compiler, configuration or transport resource refusals occurred.
These maxima stop at each source's first blocker; they are not forecasts for the
completed library or guest peak allocation.

| Metric | Maximum |
| --- | ---: |
| Authorized bundle bytes | 5,735,996 |
| Source bytes including generated predefines | 5,736,061 |
| Members including predefines | 300 |
| Authorized header bindings | 309 |
| Complete PP136 output bytes | 54,763 |
| PP136 workspace peak bytes | 7,946,064 |
| PP136 work steps | 985,143 |
| Emitted AOM bytes, either path | 58,208 |
| Call validation steps | 2,463 |
| Control work steps | 4,320 |
| Control / expression depth | 11 / 8 |

The JSON includes exact selected policies, transport reservations, archive
expansion and per-worker wall time/RSS. Host RSS is not a guest owner quota.
No limits were silently raised. Detailed rows are in
`STDIO_FORMATTING_DEPENDENCY_RESULTS.md`.

TC145's focused Rust checks, protected execution, exact compiler fixed point and
ordinary regression suite subsequently passed; see [the acceptance record](STDIO_FORMATTING_ACCEPTANCE.md).
This native audit remains evidence for the source/configuration identities above,
not a rerun of those guest checks. Its next concrete blockers are checked integer
support (`stdckdint.h`), generated gettext/libiconv configuration and nano's
signal/event interface. Complete upstream library links and nano acceptance
remain open.
