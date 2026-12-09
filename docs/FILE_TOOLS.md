# FT131: bounded `cat` and byte/newline `wc`

Formal specification, 2026-12-08; now laptop accepted (186 positive / 186 hostile).
[FT131-R1](FILE_TOOLS_RUNTIME.md) implements the guest C clients against these
contracts. The separate [FT131-R1 runtime](FILE_TOOLS_RUNTIME.md) passed its focused
laptop acceptance gate and is merged by developer confirmation.

## Behavior selected for the first tools

Each invocation receives one explicitly selected file scope, opens one read-only
snapshot through GF130, and uses its separately authorized typed output channel.
There is no pathname argument, ambient host lookup, standard-input fallback,
multi-file concatenation, option parser or implied POSIX compatibility.

| Tool | Successful result |
|---|---|
| `cat` | The snapshot's exact bytes, in order, with no header, escaping, conversion, terminator or appended newline. |
| `wc` | ASCII decimal `<newlines> <bytes>\n`, with one space, no leading zeros except `0`, and no filename. |

`wc` counts every byte, including NUL and bytes above 127. A newline is exactly
byte `0x0a`. CRLF contributes two bytes and one newline; CR alone contributes no
newline. An unterminated final fragment does not add a newline. UTF-8 characters
are counted by their encoded bytes. Word counts, character counts, locale rules
and the usual `wc` command-line switches are outside this first named subset.
An empty file produces no `cat` output and `0 0\n` from `wc`.

This is a useful, deliberately small interface that the later shell can invoke.
Broader command-line compatibility can be added with its own behavior tests.

## Reuse review

| Existing mechanism | How FT131 uses it |
|---|---|
| GF130 opaque scopes/handles and `userspace/include/anka/file.h` | Open, sequential read, result observation and close; no new handle representation. The tool binding is attenuated to READ; the supplied scope retains only the lookup/read authority needed to open. |
| FS129 independent snapshot handles | One fresh open at cursor zero pins the selected version. An unrelated writer's later publication does not change this invocation's input. |
| GF130 `gf_complete` | Validate exact request/completion, current read authority, plain-byte destination and custody before consuming bytes. |
| Protected `write_bytes` / `SYS_WRITE` | Emit the checked byte prefix through the current typed output path. No new output syscall or stream service. |
| Existing heap admission, opaque retirement and runner teardown | Charge finite scratch, close the backend handle, retire aliases, scrub/release storage and release the runner's scope. |

The existing bounded application output capture has a 4,096-byte per-call bound
and a 65,536-byte total bound in `os/application_run.rs`. A tool must respect the
selected runtime profile; adding `cat` is not permission to raise those limits or
turn the capture into an unbounded terminal queue. The current output syscall is
atomic per call: full-count success or failure with no output from that call.

## Bounded reader contract

The model starts after an authorized fresh backend open. `ft_can_start` composes
`gf_owned`, `gf_linked` and `gf_current`; `ft_start` refuses bad configuration,
missing authority, unpaid scratch, zero work and exhausted read serials.
Neither function creates a grant, opens a host file or bypasses the existing
runner. Implementation must use the supplied GF130 scope to obtain that open.

One reusable plain-byte buffer is enough. Its selected window is positive and
must fit both the file transfer profile and output transfer profile. Each read
requests that positive window, including the final EOF probe. Consume only the
reported prefix; stale bytes beyond it never reach output or counters.

Each completion must belong to the same handle/actor, snapshot version and
revision, next request serial and next sequential offset. The file length in
`FTBinding` is specification/adapter knowledge of the pinned snapshot, not a new
guest `stat` API or permission to read metadata from another file. The runtime
refinement must explain how it establishes the snapshot and resource bounds
without inventing an ambient metadata path.

A short positive read is data, not EOF. Continue after consuming it. EOF requires
a successful positive request returning zero bytes with EOF set. A zero-length
request, error, missing reply or revoked read cannot stand in for EOF. No implicit
reopen or fresh request retries an uncertain operation.

`cat` drains each received chunk before admitting another read. `wc` accumulates
byte/LF counts and does not publish its report until verified EOF. Checked bounds
prevent wrapping counters, offsets and request serials. The mathematical counters
are unsigned 64-bit values with an explicitly selected ceiling; this does not
claim that every existing guest C type or decimal operation already implements
that representation. The implementation must choose and test a compatible
bounded representation, without relaxing compiler protection.

## Output, progress and failure

`FTWriteReceipt` is an abstract observation of synchronous output, not a serialized
guest token. It binds the exact sink incarnation, output-attempt serial, emitted
offset, offered prefix bytes and accepted count. Current output permission and
source custody are checked independently of file read authority.

An accepted prefix advances output once. A partial acknowledgement retains the
remaining suffix; it neither rereads the file nor duplicates the emitted prefix.
A verified blocked result has zero effect and consumes one work unit and attempt
serial. The buffer stays bounded and no next input chunk is admitted while it is
pending. Replaying that acknowledgement is rejected. Finite work prevents endless
busy retries; a future asynchronous sink would need an explicit wait/wakeup
refinement rather than interpreting this contract as permission to spin.

The existing atomic output call is the simpler refinement: acknowledge the whole
offered chunk on success, otherwise stop with failure. Partial and blocked cases
specify reusable client behavior, not newly implemented backpressure support.
An unknown output effect is terminal for this invocation: never replay output
that may already have been accepted. The model's emitted count tracks known
acknowledged bytes, not an assertion that unknown output had no external effect.

No I/O error is silently treated as successful completion. Diagnostics must use
a separately permitted diagnostic path, if available; they must not be injected
into `cat` data or the `wc` result. Failure/cancellation returns a non-success
outcome. Exact numeric exit-code assignments remain a runtime binding choice.
Previously emitted bytes remain observable even when a later operation fails.
A failed report write can therefore leave a partial `wc` report; it is not a
successful result and no rollback or atomic whole-report promise is made.

File revocation blocks subsequent reads under GF130's current-evidence rules.
Bytes already disclosed into the tool's private buffer cannot be recalled by
file revocation. Further output still requires current output authority. Explicit
cancellation stops new reads and output; terminal states cannot be resumed.

## Lifetime and accounting

The model has one owned input handle, one input window, bounded decimal rendering
state, one synchronous operation at a time and a finite work allowance. No buffer
grows with file size, no handle is retained for each chunk, and no whole-file
materialization is required. Decimal output needs at most 42 bytes for two
unsigned 64-bit numbers, the space and final LF; it can be emitted in window-sized
pieces. FT131 models those pieces directly rather than allocating a new string
for every read.

`ft_cleanup` composes the existing exact GF130 close transition with a trusted
backend-close observation. It requires an idle, unheld GF lane and scrubbed
scratch before marking the reservation refunded. An admitted I/O obligation must
first finish or be cancelled through the lower layer; a timeout alone is not
quiescence. Cleanup remains possible after revocation or work exhaustion and
cannot refund twice. Failed/cancelled invocations remain failed/cancelled after
cleanup. Success requires EOF, fully drained output, close and scratch release.
Runner-owned scope teardown remains the existing GF130 responsibility.

These flags are observations of real teardown/accounting in the implementation,
not a second allocator or alternative storage ledger. Persistent snapshot payloads
remain governed by FS129 reclamation; closing a tool does not delete its input.

## Model and evidence limits

The core imports GF130, which imports FS129/OF128 and the existing protected-value
models. It adds no axioms. Trusted `authentic`, `verified`, `authorized`, `custody`,
`charged`, `backend_closed` and `scrubbed` observations must be derived by the
existing adapters, never accepted as guest assertions. File payload verification
retains GF130's lower-layer trust boundary; FT131 is not a disk-integrity proof.

The finite byte window is 1–8 bytes; the main lifecycle witnesses use a ten-byte
binary file and four-byte window, including three reads and a separate EOF probe.
These are proof fixtures, not production transfer limits. Positive assertions
and deliberately false companion assertions cover exact bytes, LF counting,
decimal output, snapshot/request substitution, replay, pointer-cell/custody
refusal, partial output, resource exhaustion, cancellation and cleanup.
Selected universally quantified arithmetic/byte laws supplement the finite
witnesses. This is not an unbounded trace induction, full POSIX proof, C compiler
refinement, scheduler, terminal frontend or completed guest implementation.

## Run the formal gate

From the checkout, with the existing laptop Kleis installation:

```bash
bash scripts/check-anka110-file-tools.sh
```

Override `KLEIS_BIN` and `KLEIS_ROOT` if needed. The wrapper runs the shared Python
gate-runner checks and only the FT131 positive/hostile pair. It runs no Rust build,
guest tool, provider, issuer or installed boot operation. Unknown/import errors,
missing witnesses, generic failures and timeouts never count as hostile disproofs.

Files: `theories/anka110_file_tools_core.kleis`,
`anka110_file_tools_fixtures.kleis`, `anka110_file_tools.kleis` and
`anka110_file_tools_false_witnesses.kleis`. The shared runner also registers this
pair exactly once in its default sweep, selected alone with `--only-file-tools`.

See [acceptance evidence](ACCEPTANCE.md#file-tools) for observed delivery checks
and the separate laptop gate. The bounded reader/output helper and two guest
C clients are now supplied by [FT131-R1](FILE_TOOLS_RUNTIME.md).
[DR132-R1 directories](DIRECTORIES_RUNTIME.md) subsequently passed focused laptop
acceptance; shell navigation/redirection remain open.
