# TC165 R1 — Protected goto and C labels

**Proposed formal contract. Laptop verification pending.** This revision adds six Kleis definition/example pairs and one checker. It changes no compiler, CPU, linker, header, configuration or predecessor theory.

## The GNU transfer that motivates the contract

The laptop probe `20261227-205134-zRFvWq.zip` recorded [Anka 9de30a7](https://github.com/engingithub/anka/tree/9de30a7f9c95989521ea1a04fda2e83526899db3) with the TC164 working files. Both native compiler adapters agreed on 35 inputs. All six ordinary controls produced matching objects. The invalid declaration `int goto=7;` also compiled. All 18 valid label and jump inputs were rejected. The regex effective SHA-256 was `52396358322971102a34699ceb0c7e4cf6f01943dc790fca8c497c93379ef707`.

| Effective input | Both compilers reported 9 at | Interpretation |
|---|---|---|
| Stock | 351239, regex_internal.c line 328 | `goto offsets_needed;` |
| Jump blanked | 352361, line 366 | `offsets_needed:` |
| Label blanked | 351239, line 328 | Jump still blocks |
| Both blanked | 356392, line 510 | Wide character constant candidate only |

Only stock counts for GNU progress. The 76 lexical jump candidates and 14 distinct spellings span the translation unit. Neither number is a per-function allocation limit.

In `build_wcs_upper_buffer`, the fast path sets `src_idx = byte_idx` and jumps across the conditional into the other arm's `for` body. Preserve outer state, bypass the fast-path return, skip the loop initializer and initial test, and establish separate lifetimes for the destination's `wc` and `p`. The later break and continue use the destination's lexical loop. The value 7, overwriting initializer 99 and false first test in the model distinguish correct landing from entering the loop header.

## Checking R1

From the Anka checkout, run the downloaded installer with its matching ZIP alongside it. For an installed tree, use the repository checker directly.

```bash
bash scripts/check-anka110-goto.sh
TC165_SUITE=paths bash scripts/check-anka110-goto.sh
```

The installer records the checkout HEAD, installed file hashes, Kleis executable and prelude identities, transitive Anka imports, timeout, example names, generated negations and logs under `target/goto-kleis-acceptance/`. The per-run ZIP includes the logs and generated negations. Positive examples stay in the installed theories. Set `KLEIS_BIN`, `KLEIS_ROOT`, `KLEIS_TIMEOUT_SECS` (default 900 per invocation) or `TC165_LOG_DIR` (direct checker) as needed. The runner needs Bash, Python 3.8+ and the installed Kleis/Z3 setup. It invokes no Cargo, native compiler, GNU build or guest test.

| TC165_SUITE | Assertions | What the model checks |
|---|---:|---|
| names | 44 | Keyword, statement lookahead, label grammar, function-local bindings and use counts |
| paths | 40 | Common ancestry, ordered exits and entries, visibility, loop phase and index |
| life | 49 | Generations, permissions, initialization, typed cells, partial failure and teardown |
| branches | 42 | Encoding, patch authority, protected frame boundaries, skip and return discipline |
| limits | 55 | Separate budgets, scratch collision, work, exact replay and publication |
| gnu | 24 | Combined observation and one-change failures of the projected GNU transfer |
| targets | 35 | Existing TC138 targets including deeper switch entry and restricted exit |
| all | 289 | 254 new assertions and 35 predecessor assertions |

Each selected core and example file must pass Kleis checking. Every example must pass by name. The checker negates the entire assertion, checks that file and requires an explicit Z3 disproof of every negation. A timeout, parse failure, solver unknown or missing case cannot satisfy the gate. The default run reports TC138 separately from TC165. Focused runs provide only the selected evidence.

## Model boundaries

### Binding and lexical identity

`gj_keyword` observes the exact lower-case bytes and whole token length after preprocessing. The lexical input to `gj_identifier` already excludes other reserved tokens. At statement start, recognize identifier-colon before a typedef-led declaration. Preserve conditional expressions, case/default dispatch and nearest-else parsing. Labels may share a spelling with ordinary identifiers. Permit chains, unused definitions, and C23 labels before declarations or at the end of a compound block. Exclude computed jumps, label addresses, asm goto and nonlocal transfers.

Fold every use and definition, including unreachable ones, into the projection for its function and spelling. The identities stand for exact checked interning. A runtime implementation must compare full spellings and reset bindings per function. Duplicate labels poison the row. A closure check disallows missing definitions. Expression, tokenization and parse-tree correctness still require implementation tests.

### Scope transfer and fault handling

The path projection assigns one bit to each observed lexical block, with root at bit zero and parents ordered before children. The input tree is independently validated. The intersection must be a common prefix. Retire the highest source-only bit first, then activate the lowest target-only bit. Same-path jumps require neither. Track variably modified declaration visibility independently. A jump cannot acquire new VM visibility, even within one block. This adds no VLA support.

For the GNU example, the source path is 127 and destination 385. The common root is 1. Exit bits 64, 32, 16, 8, 4 and 2 in order, then enter loop 128 and body 256. This is a bounded observation of representative blocks. Production uses stable parent identities, not a 64-block cutoff. Keep TC138 break and continue exit rules intact.

The separate slot mask is a projection of a validated ordered plan. Slot bit 1 is retained, 2 departs, 4 and 8 arrive. The final mask is 13. If the second activation fails, the actual mask is 5. Only authenticated, quiescent teardown of that state can close this failed batch. Reject retry and destination execution after failure. A single-slot refusal leaves that slot unchanged. Prior successful steps remain committed.

TC138 represents generations in a widened word. [ScopedPointer and Slot](https://github.com/engingithub/anka/blob/9de30a7f9c95989521ea1a04fda2e83526899db3/src/anka64/scoped_pointers.rs#L28-L105) use u32. R1 requires a nonzero representable generation. Activation can increment 4294967294 once. At 4294967295 retirement remains possible and activation fails. A matching pair of out-of-range values cannot grant access.

The slot model concerns lexical lifetime of tracked nested locals. Keep all locals from the completed block list, including declarations after an early jump. Skipping an initializer performs no store. Passing backward over a declaration in a retained block preserves the lifetime. Executing its initializer again performs an ordinary assignment. Root-local zero fill and aggregate registration retain their existing separate rules. The modeled pointer observes a 16-byte region and an 8-byte scalar access. This is a fixture. A real access needs its own width, type and authority. Syscall 33 modes 5 and 4 remain the existing retirement and activation operations.

### Branches, calls and cross-project reuse

Anka defines the ABI. Reuse TC143's checked signed 22-bit word displacement from the current PC, covering byte deltas −8388608 through +8388604. Reuse TC144 control, packet and return checks. Require a uniquely owned unsealed placeholder, resolved legal continuation and a source and target strictly inside the same frame. The label never becomes an import, callable address or relocation. Ordinary fallthrough must bypass synthesized lifetime operations. Keep the terminal PUNFRAME/RET and the authenticated exit list. R1 observes adjacent decoded terminal opcodes in a compact fixture.

At [anka-cranelift e4ac96c, edge](https://github.com/engingithub/anka-cranelift/blob/e4ac96c759e760e61639049f07ac067f06790b90/compiler/rs02/calls.rs#L2360-L2378), protected references travel separately from scalar parallel moves. [Back-edge validation and finalization](https://github.com/engingithub/anka-cranelift/blob/e4ac96c759e760e61639049f07ac067f06790b90/compiler/rs02/calls.rs#L11181-L11203) check retained stack fields, patch final targets and keep a structural exit even on trap-only paths. R1 adapts those invariants for an unchanged retained reference. Ordinary C assignments may change a variable's value. CLIF block arguments do not define C lexical scope. No MCPUR2 TRAP/ERET or QEMU changes follow from these checks.

The combined fixture uses illustrative PCs. Site 24 branches to 96. Normal flow at 92 bypasses the stub to 160. Three local transitions occupy 60 bytes. The branch at 156 targets 80, followed in layout by the structural exit at 160 and 164. The accepted observation binds the label, path, slots, branch words, retained index, PC, return state and packet. It is a finite observation, not a proof that every instruction sequence or guest execution realizes that observation.

### Resource and fixed-point preflight

| Quantity | Treatment |
|---|---|
| Named definitions, branch fixups, live nesting and cumulative work | Explicit policy values. Charge each lookup and comparison, including unsuccessful searches, path visits, local transitions, patches and validation. Keep spent work charged on later denial. |
| Compiler output and scratch | Reuse TC163 shared-frontier arithmetic. Model four bytes per branch and twenty per protected slot operation. The exact 4096-byte fixture starts with 1004 front and 3000 scratch, adds 52 and 32 and leaves the 8-byte safety gap. The gap is reserved once. |
| Native diagnostic observations | Stock ABI-2 ended with 601240 front and 927600 scratch bytes in 8388608 bytes. The synthetic line-510 observation ended with 617140 and 953640. These are final positions before rejection. Production peaks, code growth and self-compilation margins are unmeasured. |
| Protected lifetime authority | Authenticated owner, domain, suspended image, manifest index, backing, pending-overlap exclusion, tracking reservation and non-wrapping generation and revision remain mandatory. |
| Exact compiler replay | Inherit TC163 `cct_exact` with independent Stage-3 and ABI-2 evidence. Reject byte, length, code, literal boundary, entry, format, input, policy, metadata, lineage, freshness or publication drift. The fixture uses symbolic byte stores. Actual CC2 equality requires the laptop rebuild. |

No new runtime defaults are selected. Carry real budget selection through both compiler transports and their admission and retry paths in the implementation milestone. The 64-bit projections and tiny exact-fit examples are proof bounds. The instruction format is architectural. Runtime budgets remain configurable.

## Runtime acceptance still required

1. Exercise the actual ankapp token stream, malformed cases, both AnkaCC paths and ankald admission. Keep label spelling and location evidence. Test normal entry alongside the jump, a backward jump into an if body, many sources, siblings, loop continue, declaration bypass, stale pointers and partial faults.
2. Check unchanged protected call contracts and the exact compiler fixed point. Keep guest, native diagnostic, MCPUR2 and standalone QEMU evidence distinct.
3. Replay untouched GNU regex. Retain the TC164 provider conditions and revise its pinned line-328 expectation only with reviewed stock evidence beyond the target. Confirm the next stop independently. Wide-character constants remain outside this revision.
