# TC145 fclose capability-lifetime correction

**Accepted follow-up, 2026-12-22:** the positive close control and hostile stale
reuse check passed in the 27 focused tests. Both complete guest compiler paths,
the exact fixed point and ordinary regression also passed; see
[TC145 acceptance](STDIO_FORMATTING_ACCEPTANCE.md). The original diagnosis and
delivery-time checks below remain historical evidence.

## Supplied result and exact cause

The supplied archive matches the preceding trace-handoff patch. The laptop
Rust build completed in 18.38 seconds; twenty of 21 focused tests passed.
The six-module guest link completed successfully in 19.271 seconds. Trace
handoff retired 34,155 completed records from a 262,144-record allocation and
reserved the selected 16,384 records. All new configuration, accounting,
cleanup and refusal tests passed.

The sole failure then occurred in the application: `ControlFlowViolation`,
with `missing pointer kind` at PC `0x5740`. The original stdio AOM places
`fclose` at `0x551c`. Its retirement syscall is at `0x5640`. At `0x573c` it
loads the address of the FILE parameter's local cell; `0x5740` then tries to
load the retired FILE token from that cell while evaluating `stdin==stream`.
The core correctly rejects the revoked opaque capability.

The original function retired the public token before all three standard-stream
comparisons. Native C addresses in the algorithm harness do not carry Anka's
revocable pointer kind, so that harness could not expose the protected load
fault. The generated-code inspection in the JSON companion records all three
post-retirement parameter loads in the original AOM, and none in the corrected
AOM. This inspection is not a Rust execution result or a general compiler proof.

## Correction and preserved behavior

`fclose` now computes three scalar binding decisions while the FILE token is
live. It then performs the same public retirement operation. Only successful
retirement clears the matching standard-stream bindings. Private state remains
available for flush, receipt observation and final reclamation. The library
never reads the public token after successful retirement.

Failed retirement preserves the bindings. Closing one stream preserves bindings
to another stream. An uncertain write still keeps the exact private state and
charge until the existing receipt observation resolves it. No retry, backend
operation or capability authority is added.

The successful-use stdio probe also contained an invalid expectation: a second
`fclose` on a stale alias had to return EOF. Loading or passing an already
retired opaque token can fault before the function is entered. That misuse now
has a separate protected test rather than being part of the successful probe.
The successful probe binds all three standard streams to the live stream and
requires all three to be null after close, then still reopens and reads the
saved file and checks retained accounting.

`stdio_close_probe.c` supplies a positive close control and a hostile suffix,
selected by `ANKA_STDIO_REUSE_CLOSED` during fixture generation. The paired Rust
test must first return 42 after a successful close with all three bindings.
Only then does it run the independently linked hostile variant, which must
produce `ProtectionFault` on stale reuse. Thus an earlier fault inside `fclose`
cannot be mistaken for success of the hostile test. Both inputs pass ordinary
preprocessing, both actual compiler paths and both native link orders.

## Resource and fixed-point checks

No resource default or selection changed. The regenerated fixture preflight
checks all eight modules before guest execution. Publication producers still
use exactly 360 code bytes plus each module's payload.

| Input | AOM bytes | Publication fixture bytes |
| --- | ---: | ---: |
| stdio | 275,024 | 275,384 |
| format | 328,240 | 328,600 |
| dirent | 52,624 | 52,984 |
| errno | 5,224 | 5,584 |
| locale | 62,248 | 62,608 |
| primary probe | 167,952 | 168,312 |
| close control | 77,616 | 77,976 |
| closed-token hostile probe | 77,952 | 78,312 |

All fit the selected 1,048,576-byte output reservation and 2,097,152-byte
bootstrap-image ceiling. The main linked image is 627,488 bytes, including
175,052 code bytes. The close control/hostile linked images are 566,728 and
567,024 bytes. Complete native compiler/workspace/call-work measurements are
in the regenerated fixture manifest and `STDIO_FORMATTING_PREFLIGHT.json`.

Compiler, linker and preprocessor implementation sources, ISA, pointer
validation and opaque-token retirement code are unchanged. Current AOM v6 and
protected metadata v7 remain unchanged. The original verification report's
AOM-v4 label was a documentation error, corrected against the actual parser
and emitted artifacts. The exact compiler fixed-point comparator is untouched;
full AOM/image equality is still mandatory in the guest witness.

## Checks and remaining acceptance

Executed for these changes:

- 26 native algorithm/compiler tests, including all binding combinations,
  unrelated bindings, retirement refusal/retry and pending-close observation.
- Five publication-fixture diagnostics across all eight modules.
- Ten runner tests; whole-tree checking of all 22 exact focused function names
  and Python 3.9 syntax for the changed Python scripts.
- Read-only regeneration check: identical outputs on both AnkaCC paths and
  successful native linking in both orders for all three programs.
- The unchanged TC145 formal contracts: ten gate tests, 328 positive witnesses
  and 328 explicitly disproved hostile witnesses, using the updated Kleis build.

Native algorithm tests use explicit typed/file doubles. **No Rust compilation,
protected execution or exact guest fixed-point run was performed remotely for
this correction.** The 20 laptop passes belong to the supplied pre-correction
source. Corrected protected close behavior, both guest-built library paths and
the ordinary full regression were still required at delivery and have since
passed, as recorded in the accepted follow-up above.

## Historical laptop continuation

Apply over the existing TC145 work with its previous corrections:

```bash
cd /Users/enginatik/git/cee/anka &&
unzip -o "$HOME/Downloads/anka110-stdio-close-lifetime-fix.zip" -d . &&
bash scripts/check-anka110-stdio-runtime.sh --guest-only
```

The runner refreshes ZIP-overlay compilation inputs, checks fixture freshness,
builds once, runs all 22 focused tests and starts the slow exact guest witness
only after those pass. `--focused-only` is available if only the protected
boundary checks are wanted. After guest acceptance succeeds, run
`bash scripts/check-anka110-stdio-runtime.sh --full-regression` once and retain
both result JSON files with this source revision.
