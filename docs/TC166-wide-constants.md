# TC166 R1 — Wide character constants

Proposed Kleis specification for AnkaCC. Verification awaits the laptop run. This package adds only theories, documentation and a checker. It can coexist with the TC165 runtime worktree.

## Evidence and scope

The TC165 laptop replay `20261228-103237-bCxYRG.zip` used Anka HEAD `27a94b0263a1e6d4f93d538f8167c6e18493687e` with the TC165 working files. Their recorded input manifest has SHA-256 `099e2c0df9c3f06b24ea8c543b1855baae1788b834be4cbb2b980243483128b1`. The two guest runs with that manifest passed 20 cases per compiler. Their exact compiler fixed point is predecessor evidence.

Both native paths passed the jump at line 328 and the destination at line 366. The first stock diagnostic is status 9 at effective cursor 356392. It maps to `lib/regex_internal.c` line 510, physical offset 15095.

```c
wc = L'\0';
```

The pinned nano 9.3 archive SHA-256 is `a9affc52c9596ee0682bcdd4ceb3c0b235eb221d83d733dfd9b0dff45897cb0d`. The effective regex SHA-256 is `52396358322971102a34699ceb0c7e4cf6f01943dc790fca8c497c93379ef707`. The recorded cursor is a diagnostic position. Locate the literal from its actual bytes and origin map before evaluating progress.

## Proposed Anka subset

* Recognize exactly one uppercase ASCII L immediately followed by a single-quoted body in a single effective preprocessing token. Preserve physical source mapping after splicing, macro substitution and valid paste. If expansion produces a separate identifier L and an ordinary character token, preserve their separation when serializing. A longer identifier must remain intact.
* Use an unescaped canonical UTF-8 scalar, one supported simple escape, one octal escape of one through three digits, a nonempty greedy hexadecimal escape or a fixed-width universal character name. Reject empty, multiple and malformed bodies. Raw zero, CR, LF, quote and backslash require another spelling. The double quote is valid raw content.
* R1 selects the Unicode scalar range for **all** successful wide values, including numeric escapes. This is a deliberate restriction of the Anka profile. It excludes surrogate code points, out-of-range values and WEOF even when the signed storage type could hold them. U+10FFFF is a scalar. Numeric escapes produce a value directly. For example, `L'\400'` yields 256, while an ordinary byte decoder would overflow. Never reject a surrogate-valued intermediate hexadecimal prefix when another digit could extend it to a valid scalar.
* For backslash-u and backslash-U, keep the existing [TC134 sl_ucn rule](../theories/anka110_strings_literals_core.kleis), including its restriction below 160 except 36, 64 and 96. Thus `L'\0'` and `L'\x0'` succeed, while `L'\u0000'` fails this selected profile. This is a compatibility decision for R1, with no claim of complete C23 literal support. Other prefixes, wide strings, concatenation, multicharacter packing, named escapes and delimited escape syntax remain separate.
* Use the [Anka typedefs](../userspace/include/anka/locale_types.h) and [TC142 model](../theories/anka110_wide_character_core.kleis). Both wchar_t and wint_t resolve to signed TDInt with eight-byte storage. The unsigned char32_t remains distinct. No host locale, case table, mbstate, allocation, errno or runtime conversion is involved.
* The result is a signed integer constant expression. Preserve the full value through preprocessing, initializers, switch conversion and calls. Zero remains an ordinary scalar during evaluation. Any contextual null conversion belongs to the existing typed conversion rules. Evaluating this token cannot create a pointer, mint a call target, access a private continuation or allocate a literal pool entry.

## Six Kleis suites

| Selector | Assertions | Contract |
|---|---:|---|
| tokens | 32 | Whole-token boundaries, rescan, origins, malformed spans and adjacency |
| escapes | 64 | TC134 simple escapes, checked digit fold, lengths, UCN restrictions, sticky refusal and overflow |
| utf8 | 61 | Inverse decode and canonical re-encoding, malformed bytes, scalar and Rust comparison boundaries |
| values | 39 | Signed ICE, switch equality after conversion, plain argument, TC144 signature, preserved packet and return state |
| limits | 53 | Source, per-token and work policy, shared frontier, publication, full TC163 replay evidence |
| gnu | 42 | Composed effective tokens, five-byte GNU null assignment and independent progress gate |
| **Total** | **291** | Plus 291 generated whole-assertion negations |

The core files contain definitions. Example files use concrete vectors and quantified laws. The checker verifies names, positive results and explicit disproofs of each negation, recording the selected executable, prelude and recursive Anka import hashes. A negative file must parse and check successfully before its test is interpreted. Timeouts, unknown answers and missing examples cannot count as disproofs.

The numeric state is an internal fold. The producer must call `wl_start` on the byte after the slash, `wl_push` on each remaining digit, and `wl_finish` with the exact consumed body size. Several boundary tests start at a specified partial accumulator to isolate the last transition. Arbitrarily supplied fold states do not certify source bytes. The unescaped body is packed low-byte first and checked by exact re-encoding with TC134. UTF-8 uses at most four bytes per scalar. Escaped source spellings may be much longer.

The GNU fixture uses a small projected interval. Its assignment binds the five bytes, answer, three consumer observations, work charge and preserved protection state. The progress predicate separately requires identical nonresource stops, complete token consumption, unchanged provider selection and trusted source evidence. A later diagnostic alone does not prove semantic correctness. The actual AOM comparison and source provenance must be supplied by runtime checks.

## anka-cranelift review

Reviewed [anka-cranelift 2270be6](https://github.com/engingithub/anka-cranelift/commit/2270be6114831e56ff7bcde150cff6f53b6b2830). Its [RS03.1 ledger](https://github.com/engingithub/anka-cranelift/blob/2270be6114831e56ff7bcde150cff6f53b6b2830/docs/RS03.1.md#L283-L294) and [linked scalar test](https://github.com/engingithub/anka-cranelift/blob/2270be6114831e56ff7bcde150cff6f53b6b2830/compiler/rs031/scalar_test.rs#L15497-L15536) exercise U+1F980, U+10FFFF, both surrogate endpoints and U+110000. R1 carries all five into the scalar and UTF-8 fixtures. The [strict UTF-8 comparison](https://github.com/engingithub/anka-cranelift/blob/2270be6114831e56ff7bcde150cff6f53b6b2830/compiler/rs031/scalar_test.rs#L15042-L15061) motivates rejection of invalid sequences before use. The [WTF-8 fixture](https://github.com/engingithub/anka-cranelift/blob/2270be6114831e56ff7bcde150cff6f53b6b2830/compiler/rs031/scalar_test.rs#L11093-L11094) deliberately allows a lone surrogate and is unsuitable for this decoder.

Rust char validation and canonical bytes are useful differential observations. Check the entire Anka value before comparing with Rust's u32 input. For example, 0x100000041 must never become A by narrowing. Anka owns C tokenization, numeric escape rules, signed integer width, typed calls and diagnostic behavior. The Rust fixture's allocation requests and guest fault are specific to its collector. No Cranelift checkout, guest rustc, MCPUR2 or QEMU change is required to check these theories.

## Resources and runtime follow-up

1. In ankapp, `tokenlen` already recognizes an L prefix. Check the existing token kind 259 and spelling again in `charvalue`. Its current ASCII ceiling of 127 is too narrow for wide constants. Preserve ordinary policies, token separation, location records and macro denial semantics. Test both direct and pasted input and the same value in a preprocessing condition.
2. In both `ankacc2_stage3.c` and `ankacc2_abi2.c`, classify a wide token before the identifier path in `q14`. The current `qlliteral` character path requires one byte and masks to 255. Reuse checked digit and UTF-8 rules without routing wide values through that mask. Use the existing integer token 4 and signed kind 1. Test duplicate case labels after promotion, enums, file and block initializers, arguments, results, invalid sources, and identical effective cursors on both paths.
3. Select byte and work budgets explicitly for each scanner, and account for rescans and failed prefixes. The meter charges actual successful reads. A refused extra read preserves earlier charges. Stop on denial. The token budget can derive from the selected source policy. The TC134 fixed ordinary output guard of 65534 bytes must not cap a wide digit run. The 70000-digit fixture models a reachable leading-zero prefix, without requiring that much scanner storage. Keep source, work, output and scratch reservations independent. Apply the existing configurable transport and growth mechanisms. Preserve one eight-byte frontier gap.
4. The TC165 diagnostic ended with 617272 front bytes on both paths in an 8388608-byte reservation. Stage-3 had scratch offset 7442960 and ABI-2 had 7434896. These final positions at a rejected source are neither peak measurements nor new defaults. Measure fresh headroom before guest bootstrap. Inherit TC144 admission and packet checks, ankald typed linkage, sealed publication and clean rejection. Preserve exact AOM and linked compiler equality with independent inputs, lineage and freshness evidence.
5. Replay the unmodified GNU input with TC164 provider checks and TC165 jump progress intact. Record the effective hash and origin of the next diagnostic. An edited probe cannot establish progress. The standalone Kleis result establishes none of the runtime, guest, fixed-point or nano acceptance results.

## Laptop use

Run the downloaded installer from the Anka checkout. The default installs missing files and runs all six suites. It refuses to replace different files. Use `--install-only` to defer checks and `--check-only` to require an exact installed bundle.

```bash
bash ~/Downloads/run-anka110-tc166-r1.sh
TC166_SUITE=escapes bash ~/Downloads/run-anka110-tc166-r1.sh --check-only
```

For development after editing the installed theories, run `bash scripts/check-anka110-wide-constants.sh` directly. Set `KLEIS_BIN`, `KLEIS_ROOT`, `KLEIS_TIMEOUT_SECS` or `TC166_LOG_DIR` as needed. The installer selects a fresh log directory under `target/wide-constants-kleis-acceptance` and archives the results even after a failed check. A focused run reports evidence only for its selection.
