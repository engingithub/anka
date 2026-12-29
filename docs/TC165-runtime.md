# TC165 protected goto and labels

This implements the [R1.1 contract](TC165-goto.md) on the two AnkaCC paths. The limits fixture retains the corrected 3032 scratch bytes. The runtime acceptance record comes from the laptop. This document makes no pass claim.

## Acceptance

From the Anka root, run each stage once and inspect any failure before proceeding.

```bash
bash scripts/check-anka110-goto-runtime.sh --quick
bash scripts/check-anka110-goto-runtime.sh --guest-only
bash scripts/check-anka110-goto-runtime.sh --remaining
```

* `--quick` runs the Kleis checker, native compiler construction and storage preflight, native test cases and control/call regressions, pinned GNU replay and focused Rust tests. It requires the existing pinned GNU inputs and Kleis checkout. The individual selectors are `--formal`, `--native`, `--gnu` and `--focused-only`.
* `--guest-only` uses the existing exact CC2 witness and both compiler paths. The witness compares the complete AOM bytes and linked compilers and checks distinct sealed publications. The test uses the same 20 cases as the native diagnostic, reverses multi-module link order, requires refusal to leave the publication epoch unchanged and exercises ABI-2 cleanup. Look for both the exact fixed point and the 20-case completion in `guest.log`.
* `--remaining` runs TC164 native and guest gates then the TC164 predecessor chain, including the release library regression. It does not launch the ignored TC165 guest test again. The library includes nonignored focused tests. Earlier guest milestones perform their own rebuilds and can take hours. The standalone `--library-only` covers just the release library.
* `--all` combines quick and guest. `--full-regression` combines all three stages. Choose the separate stages or a combined run.

Every invocation creates a fresh directory and sibling ZIP under `target/goto-runtime-acceptance` or `TC165_RESULTS_ROOT`. Start with `run.log` and the failing stage log. Keep `inputs.sha256`, `head.txt` and selected policies with the results. Rerun affected stages if the sources or profiles change between runs.

## Binding and control flow

ankapp retains identifier tokens through macro replacement and token paste. Output separates adjacent identifier tokens, including across replacement boundaries, and keeps the existing physical origin map. Only the C lexers classify the whole spelling `goto` (token 109). The statement parser recognizes an identifier followed by a colon before the typedef path. It accepts chains and compound-block labels before declarations and closing braces. The existing return requirement for nonvoid functions still applies. Computed jumps, label addresses and variably modified types remain outside the language subset. The constant-expression array bound check still rejects VLA declarations.

Both compilers use `qnamed` for definition (0), use (1) and finalization (2). The unused ABI-2 `q67` statement parser was removed to reuse its function table slot. Workspace word 69728 holds the head, reset for each function. A zeroed 48-byte row holds next, spelling offset and length, destination PC, lexical block and use list. Uses reuse 24-byte TC138 records with next, branch site and source block. Full spelling comparison includes the last byte. Duplicate and missing definitions fail even in unreachable statements. Labels have no global symbol, address, call type or relocation.

Finalization runs after all declarations are known and before the structural exit. A use owns one unconditional TC143 B placeholder. The resolver validates the site, its unpatched instruction and the aligned destination against the function range. It uses the existing signed 22-bit displacement from the current PC. Same-block edges go directly to the destination. A trailing root label lands at the ordinary continuation. The first cross-block edge inserts a skip over all out-of-line transfers, which end in a branch to their original label. Ordinary flow continues to PUNFRAME and RET.

The scratch allocator descends. Every child block has a lower address than its parent, with zero representing the root. Advancing the newer non-root block on either path finds the common ancestor without recursion or a bit-mask limit. Source-only blocks retire inside out, newest slot first. After parsing, the direct-entry flag at block offset 16 is available for threading the reversed destination path. Destination blocks enter outside in. Reversing and restoring each declaration list activates slots in declaration order. The complete lists include declarations after an early exit. Retained blocks keep their generations. A jump over an initializer performs no store, while a backward edge that reaches the initializer executes it again.

The emitted transitions use the existing authenticated syscall 33 modes 5 and 4. A refused step must fault before destination execution. Earlier successful steps stay committed. The Fabric test denies the second activation, checks the actual live set and stale identity, then tears down the actual frame. Guest cases also cover uninitialized scalar and pointer reads and escaped aliases. Root-local initialization follows the existing frame policy.

ankald checks B targets against the frame identified by the validated PFRAME during the code scan and rejects entry, RET and out-of-frame landings. It cannot reconstruct C lexical scope from an object. The compiler owns the lexical plan. Existing TC144 packet, protected call, relocation, type, return and publication checks remain in force. There is no new instruction, execution profile or CPU behavior.

## Limits and evidence

The v5 compiler policy already transports the TC138 budgets to both paths. Each distinct function-local spelling consumes one shared `case_labels` unit on first encounter. Every emitted jump including skips and stub branches consumes `control_fixups`. Lookup, byte comparisons, row and edge validation, path walks, list reversal and slot operations consume `control_work`. The linker charges its existing work budget for branch admission. Statement nesting remains subject to `control_depth`. The model's path masks and GNU counts impose no runtime limits.

Rows and uses share the descending scratch area with existing records. Each B costs four front bytes and a protected slot operation costs twenty. New operations reserve the eight-byte frontier gap once. Stage-3 refuses exhaustion and ABI-2 uses its existing output growth reply. Native checks include exact and one-short selections, a deliberately undersized output, and a decoded six-slot transfer with an early exit. The compiler construction preflight records headroom for the actual sources.

Override `ANKA_COMPILER_RUN_CONFIG`, `ANKA_COMPILER_STORAGE_CONFIG`, `ANKA_COMPILER_SERVICE_MEMORY_CONFIG`, `ANKA_PREPROCESSING_CONFIG` and the existing PP and audit environment settings as needed. The TC163 storage and service profiles apply locally to focused, guest and native preflight stages. The larger pinned replay settings stay inside the GNU stage. No repository resource defaults change.

The GNU stage preserves the TC164 provider checks and its original historical replay option. The new `--tc165-gnu` option requires the unedited effective regex hash from R1.1, the call, the jump at line 328 and the later destination. It records compiler evidence in `stock-regex.json`. The earlier edited probe suggested a wide character constant at line 510. The new gate requires that precise later diagnostic on both paths or matching complete compilation. Review any other stop before updating expectations. Passing this stage alone cannot establish guest execution, full regex support, nano delivery, MCPUR2 or standalone QEMU acceptance.
