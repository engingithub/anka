# FT131-R1: guest `cat` and byte/newline `wc`

The FT131 formal gate passed on the developer's laptop: 37 runner tests,
186 positive witnesses, and 186/186 hostile assertions explicitly disproved.
This packet implements the guest clients. Focused laptop Rust/runtime acceptance
passed and FT131 is merged by developer confirmation.
[Evidence](ACCEPTANCE.md#file-tools-runtime-accepted): 14 native/compiler checks,
two FT131 Rust tests, 13 GF130 regressions, release build and five subprocess tests.
The later DR132 gate also passed both FT131 Rust tests and nested-file cat/wc.
Neither focused gate establishes a new full-library pass or ABI-2 guest execution.

`userspace/bin/cat.c` and `wc.c` call the shared helper in
`userspace/include/anka/file_tools.h`. They use existing GF130 scope/open/read/
result/close operations and protected `write_bytes`; there is no new syscall,
file handle representation, file backend, terminal or directory implementation.

Each invocation opens the one explicitly supplied file snapshot at offset zero.
The runner supplies READ|LOOKUP only. `cat` emits exact bytes, including NUL and
high bytes. `wc` emits `<newlines> <bytes>\n`; only byte 10 counts as a newline.
Neither tool accepts paths, options, standard input or multiple files yet.

## Bounds and failure behavior

- One reusable 256-byte heap buffer, a 24-byte report array and fixed decimal
  rendering scratch. No allocation or retained handle per chunk.
- At most 8,192 read attempts, each requesting 256 bytes. The selected FS129
  profile must have `window >=256`. Backend work and payload bounds still apply.
- Counts are checked against 2,147,483,647, a selected ceiling within the existing
  guest integer model. LF count cannot exceed byte count. Decimal rendering uses
  ten fixed positions and at most nine subtractions each; no division/remainder
  compiler feature is needed. This is a bounded refinement of FT131's u64 model.
- Every read validates status, count and EOF before consuming bytes. Short reads
  continue; only a successful zero-byte result with EOF completes the input.
  GF130/FS129 binds the exact request, actor, cursor and pinned snapshot inside
  the synchronous protected operation; the client introduces no untrusted receipt.
- The existing atomic output operation either accepts the complete chunk or fails.
  No output retry occurs. `cat` can expose a prefix before a later error. `wc`
  writes its report only after EOF. Both return failure on output or close error.
- The existing application capture remains 65,536 bytes. A larger `cat` fails
  when capture fills; `wc` can count larger files within the other limits.
- Open handles close on allocation/read/output failures as well as success.
  Scratch is scrubbed before release; existing runner teardown handles abnormal
  process termination. Cancellation is process termination through the existing
  runner, not a new asynchronous guest cancellation API.

Guest return codes: 0 success, 1 scope/open failure, 2 allocation failure,
3 read/completion failure, 4 output failure, 5 close failure, 6 count/work bound.
The host command returns 1 for a failed guest and reports its result on stderr.
Already captured guest bytes are written to stdout even on guest failure.

## Build and test on the laptop

```bash
bash scripts/check-anka110-file-tools-runtime.sh --rust
```

The gate runs native behavior tests, both compiler-profile checks, the focused
real guest FT131 test, GF130 regressions, a release binary build, and subprocess
checks for the new commands and the original lifecycle. All stores are temporary;
installed identities, selections, boot images and existing stores are untouched.
The already accepted formal theory is unchanged and need not run again here.

Observed here: eight native behavior tests and six compiler test methods passed.
The latter compile all four guest file programs in protected and ABI-2 profiles.
Native doubles exercise client logic only; they do not count as Fabric execution.
No Rust build or Rust tests were run here. The real guest tests use the existing
protected Stage-3 rebuild path; ABI-2 execution is not claimed by parser checks.

## Run against the retained demo file

After the build, use the same store directory and exact profile that were used by
`guest-files-demo exercise`. `cat` and `wc` reopen it; they never provision it.

```bash
target/guest-files-build/release/anka guest-files-demo cat \
  --directory /path/to/existing/guest-store \
  --profile config/ordinary-file-snapshots.conf --lab-authority

target/guest-files-build/release/anka guest-files-demo wc \
  --directory /path/to/existing/guest-store \
  --profile config/ordinary-file-snapshots.conf --lab-authority
```

The selected file is still `guest-note.txt`, bound by the trusted runner. The
standard lifecycle fixture gives `Anka64\n` and `1 7\n`, respectively. Tool stdout
contains only guest bytes; command errors go to stderr. The runner recompiles the
C application through the existing guest compiler before execution. This is the
explicit synthetic-authority development path, not installed shell commands or
production trust-anchor integration.

[DR132-R1](DIRECTORIES_RUNTIME.md) now provides accepted directory operations and
runs these unchanged tools on a capability-resolved nested file. Shell navigation
and redirection remain open. See [contracts](FILE_TOOLS.md) and
[roadmap](ORDINARY_FILES_ROADMAP.md).
