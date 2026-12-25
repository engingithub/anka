# TC157 inline function linkage

## Full regression on 2026-12-24

The developer reported that `--full-regression` passed in laptop run
`20261224-193319-87764`. The runner repeated the focused checks, including
the TC157 fixed point and both protected compiler paths, then ran the
dedicated TC144 and TC156 guest tests before the ordinary Rust library suite.

| Ordinary library suite | Result |
| --- | ---: |
| Passed | 2,601 |
| Failed | 0 |
| Ignored | 59 |
| Measured | 0 |
| Filtered out | 0 |
| Elapsed | 2,622.92 s |

The duration covers the library suite alone. The guest tests run separately
with explicit selectors. The pinned GNU dependency audit remains pending.

## Focused laptop acceptance on 2026-12-24

The developer reported that `--all` passed in run
`20261224-191835-81741`. The [formal gate](INLINE_FUNCTIONS.md) records the
language contract and its separate Kleis results.

| Check | Result |
| --- | --- |
| Native preflight | Both producers and ankald, TC144 calls, extended calls, bit-fields and bootstrap checks passed |
| Focused Rust checks | Storage preflight, module admission, call mutations and limits, and TC156 metadata compatibility passed |
| Exact compiler fixed point | Complete AOM and linked image bytes matched across generations, including linked entry and segment geometry |
| Protected guest test | Stage-3 and ABI-2 completed all 13 cases. The final Rust invocation reported 1 passed, 0 failed, 2,659 filtered out in 536.31 s |
| ABI-2 accounting | The transient usage checkpoint returned to zero |

The guest test exercises independent private functions and static state, canonical
external addresses, variadic calls, both module orders, protection faults and
refusals without publication. The 536.31 s duration covers the guest test alone.
The run did not include the full Rust regression, the standalone TC144 and
TC156 guest reruns or a fresh pinned GNU dependency audit.

## Reproduce on the developer laptop

From the repository root, run the focused sequence with

```bash
bash scripts/check-anka110-inline-functions-runtime.sh --all
```

Use `--full-regression` for the same sequence plus the TC144 and TC156
guest witnesses and all non-ignored Rust library tests. The narrower modes
are `--native`, `--focused-only` and `--guest-only`. Logs go under
`target/inline-functions-acceptance/` by default.

The runner respects existing policy selections. Its storage fallback is config/compiler-storage-large.conf. ANKA_DEBUG_TIMEOUT_SECS selects the diagnostic timeout in seconds and ANKA_EXECUTION_DEBUG controls host progress reports. CARGO_TARGET_DIR selects the build directory. Compiler, linker, call, workspace and retry limits remain under their existing policies.

## Implementation

Both AnkaCC paths track lexical visibility separately from translation-unit identity. The last word of each existing function slot records internal linkage, inline declarations, ordinary or extern file declarations, restricted body operations, file visibility, evaluated use, replay suppression and prior declaration in bits 0 through 7 respectively.

A complete declaration fold precedes publication. If an inline-only external body exists, one replay checks the same group order and names, validates bodies and discards their code, fixups, literal sites, static access sites and call sites. Branch, case, semantic and TC144 work counters carry across replay. The compiler reuses the selected function table and bounded scratch space. No new policy ceiling or optimization pass is required.

Used external functions retain ordinary typed imports. AOM v6 symbol kind 3 carries an unused inline-only signature with undefined section, import binding, zero value and an ATY1 entry. This record cannot be targeted by a relocation or used as an entry point. It permits a missing provider while retaining type checks against public peers. Deploy both compilers, ankald and the Rust readers together. Ordinary records and TC144 invocation, argument, packet, frame and return checks retain their existing representation.
