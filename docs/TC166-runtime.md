# TC166 wide character constants

This implements the [Kleis R1 profile](TC166-wide-constants.md) on the TC165 runtime. The R1 laptop run `20261228-113613-cAI2lR` passed 291 assertions and disproved 291 negations. Runtime and fixed-point acceptance require fresh laptop evidence for these compiler sources.

## Laptop runs

Install with the paired ZIP and installer from the repository root. The installer checks both the existing TC165 content and the R1 inputs. It stores backups and a manifest under `target/wide-constants-runtime-install`. Use a checkout where no other acceptance job is reading the compiler files.

```bash
bash ~/Downloads/run-anka110-tc166-runtime.sh --quick
bash scripts/check-anka110-wide-constants-runtime.sh --guest-only
bash scripts/check-anka110-wide-constants-runtime.sh --remaining
```

Run each stage after the preceding stage succeeds. Each creates a fresh directory and sibling ZIP under `target/wide-constants-runtime-acceptance`. The combined log is `run.log`. Compare `head.txt`, `inputs.sha256` and the policy copies before combining staged results. Changing the source or the selected limits calls for fresh evidence.

| Mode | Evidence |
|---|---|
| `--install-only` | External installer only. No tests. |
| `--quick` | R1, native construction and module checks, stock GNU progress and focused Rust checks. |
| `--formal`, `--native`, `--gnu`, `--focused-only` | Individual components of quick acceptance. |
| `--guest-only` | Storage and compiler construction preflight, the exact CC2 witness and all 18 cases through both protected compiler paths. |
| `--remaining` | TC165 guest cases followed by its TC164 and earlier chain, including the release library. Older ignored suites rebuild their own compilers. |
| `--library-only` | Release library alone. |
| `--all` | Quick plus guest. |
| `--full-regression` | Quick, guest and remaining in one run. |

The GNU check needs the pinned nano archive already used by TC165. Set `ANKA_NANO_ARCHIVE` to its local path if needed. The earlier TC165 GNU selector intentionally expects the old line 510 rejection. The TC166 gate checks the earlier jump and label on the same source, then checks the wide assignment. It does not invoke the obsolete expectation.

## Representation and boundaries

After splicing, ankapp lexes a contiguous uppercase L and single quote as one kind 259 token. It relexes pasted tokens, preserves replacement origins and separates an identifier ending in L from an independent ordinary character token. In preprocessing expressions `widevalue` requires the complete spelling, reports invalid values through the existing diagnostic path and clears the unsigned flag on success.

Both versions of `q14` check adjacency before identifier dispatch. The wide path in `qlliteral` uses 76 as the internal prefix selector. It consumes the token once per scan and returns the existing signed integer token 4, kind 1. There is no literal pool entry, relocation, cast or helper call in the compiled program. Ordinary byte character decoding and the handling of strings stay separate. The scanner expects effective bytes from ankapp. Other prefixes, wide strings and multicharacter packing are outside R1.

The three readers share the following state numbering. Each iteration snapshots the starting state in `ws`, so one consumed byte drives exactly one transition.

| State | Input |
|---|---|
| 0, 1 | L and opening single quote |
| 2 | Single ASCII character, UTF-8 lead or escape introducer |
| 3 | Simple escape, first octal digit, x, u or U |
| 4 | Up to two further octal digits |
| 5 | Nonempty greedy hexadecimal run |
| 6 | Four or eight UCN digits, subject to TC134 |
| 7 | UTF-8 continuation bytes with lead-specific bounds |
| 8, 9 | Require the closing quote, then finish |

The pre-multiply hexadecimal bound is 0x11000, the first accumulator that would make every next digit exceed U+10FFFF. The final scalar check excludes surrogates. A longer valid number can pass through a surrogate-valued prefix. Octal `L'\400'` is 256 and `L'\0'` is zero. The UCN spelling `L'\u0000'` remains invalid. UTF-8 rejects overlong, truncated and surrogate encodings.

## Protection and limits

Wide arguments use the existing signed scalar lane and return convention. ankald checks each TC144 call's packet presence against its declared argument layout. Typed pointers align to even lane pairs, binary128 occupies two lanes, and the first overflow or variadic tail forces a packet. Register-only sites must use the absent sentinel. Existing frame admission validates the packet local and its extent. The linker has no need to identify source spelling. Native checks compare complete objects to signed decimal references, inspect the type of the supplied argument, and mutate packet presence and signedness to require rejection without an image.

The lexer uses the supplied source extent as an upper bound and the existing v5 control work counter for each consumed wide byte, including rescans. Malformed constants use status 30. Exhausted compiler work uses status 34. ankapp uses its existing per-token byte and work selections, with an independent charge for preprocessing expression evaluation. The scanner has constant local storage. It does not reserve output or scratch proportional to the number of digits. The existing shared output frontier, eight-byte gap, ABI-2 growth protocol and linker work policy remain in force. The 70,000 leading zeroes are a test input.

Use `ANKA_PREPROCESSING_CONFIG`, `ANKA_PP_TOKEN_BYTES`, `ANKA_PP_WORK_STEPS`, `ANKA_COMPILER_RUN_CONFIG`, `ANKA_COMPILER_STORAGE_CONFIG` and `ANKA_COMPILER_SERVICE_MEMORY_CONFIG` for policy selection. The runner scopes TC163 storage profiles to the relevant stages. The GNU replay uses overridable PP workspace and map sizes, audit source and output capacities, and the existing diagnostic compiler policy. `TC166_RESULTS_ROOT` selects the log root. No machine or repository resource defaults change.

## Reading the results

* `preflight.json` measures the selected compiler construction, frame and service geometry before guest bootstrapping. Native evidence alone cannot establish execution or self-hosting.
* `stock-regex.json` records the pinned effective digest, exact mapped token in lib/regex_internal.c at line 510, provider selection and both compiler stops. A later matching R1 diagnostic without publication is progress. It leaves the next blocker open. Successful compilation requires equal complete AOM bytes.
* `guest.log` must show the exact fixed point and both paths completing 18 cases. The shared harness requires byte-identical compiler AOMs, distinct sealed publications and exact linked compiler equality. It checks execution results, both orders for multiple modules, unchanged publication epochs on refusal and ABI-2 reclamation. No CPU, MCPUR2, QEMU or Rust target changes are involved.
