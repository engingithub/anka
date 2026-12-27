# TC163 protected C32 character classification

This implementation targets [Kleis R1](TC163-c32.md) on the TC162 tree at
`7f4435f624a85f85fd4fc25e18319d7116bc0a34`. Full guest acceptance is pending the storage retry. The formal files and their checker are unchanged.

## Provider selection

* Include `<uchar.h>` for the selected Gnulib extension. A predicate has type
  `int (*)(wint_t)`. The signed argument preserves WEOF. The existing
  `<wchar.h>` declaration and TC142 `multibyte.c` definition supply `mbsinit`.
* Link `c32_class.c` and the TC142 locale, errno, ctype, wctype and Unicode
  modules for either configuration. All twelve functions have distinct
  addresses and evaluate the active locale on every call. The digit and
  hexadecimal classes retain the TC142 ASCII rules.
* Standalone programs also link `c32_name.c`, `c32_lookup.c` and `c32_apply.c`.
  The scanner reads each byte once using the protected byte service. It
  observes a terminator even on an unknown long name. It packs up to six
  bytes in little-endian order and keeps the length separately. Only exact
  matches select a declared function. An unknown name returns typed null.
  The input remains subject to the ordinary C string lifetime and stability
  contract. The current single-threaded guest needs no shared mutable cache.
* For GNU regex, omit those three standalone modules and use the two pinned
  GNU helper units and TC159 `string.c`. The PP136 binding for the get
  helper extends its target `string.h` with a private `static inline` comparison
  using `strcmp`. No ambient streq macro, host headers or modified GNU sources
  are involved. The target header receipt includes provider identities.

## Protection and resource policy

The Stage-3 and ABI-2 parsers recognize an explicit integer literal zero in a
function-pointer cast. Numeric, character and Boolean tokens share a lexer
category, so the check excludes character spellings and Boolean type 5.
Automatic casts retain the existing null-marker conversion. Static casts
require a compatible destination and produce no target relocation. Code
retyping and object-to-code casts remain refused. The TC160 object-pointer
rules still apply to data. No call, packet, metadata or return ABI changes.

Get uses the TC144 code pair in r0:r1. Apply passes wc in r0 and the
predicate in r2:r3. The normal indirect call lowering restores r8:r9 and
uses the empty packet in r10:r11. The caller receives the original integer.
No name or address bypasses entry, generation, signature or frame checks.
The Cranelift review recorded in R1 at `2b132f4` informed the wrong-role,
retired-token and displaced-cell controls. These use Anka's own capabilities.
The cell test checks all 128 bytes and the tag map after short, split and
scalar-shaped copies. The live guest control transports a callback through
a nested record and an array.

The guest gate rebuilds the tools from source. It checks exact AOM equality
and complete linked compiler bytes, code size, literal boundary and entry
before compiling fresh cases. It uses the existing ankapp and ankald
implementations. Both compilers exercise 19 cases including single evaluation,
unsupported casts, link refusals, member-address state, string comparison,
locale changes, UTF-8 continuation, faults and a 26-module application.
Multi-module links run in both orders. ABI-2 reruns each admitted program,
discards the linked receipt, drains under the configured cleanup budget and
checks storage accounting and retained module receipts.

## Laptop acceptance

Run `bash scripts/check-anka110-c32-runtime.sh --all` after installation.
The external installer also archives logs under `target/c32-runtime-acceptance`.
A failure stops the selected sequence. Run individual modes for diagnosis.

| Mode | Work |
| --- | --- |
| `--native` | R1, PP136, paired native AOM comparison, ankald, predecessor checks and bootstrap preflight |
| `--gnu` | Digest-checked GNU helper compilation and link, then the stock regex cursor in the same replay |
| `--preflight-only` | Isolated input checks and the cumulative reservation check without guest execution |
| `--focused-only` | Rust call, token, cell and storage checks |
| `--guest-only` | Exact fixed point and protected guest execution |
| `--all` | Native, GNU, focused and guest gates, including both preflights |
| `--remaining` | TC162 full predecessor chain, including the ordinary release library regression |
| `--full-regression` | Both `--all` and `--remaining` |

Set `ANKA_NANO_ARCHIVE` to the pinned nano archive if it is outside the
previous audit caches, third_party/distfiles and Downloads. There is no
download fallback. The native GNU replay checks both original helper units
and links them with the actual providers. The guest suite executes the
standalone implementation and the string extension. A later matching
language diagnostic in regex is reported as progress only. A resource
refusal or failure to pass the old field and state call stops the gate.
Repeat the full pinned dependency audit separately. No nano build or
complete GNU regex acceptance is implied.

The GNU subshell defaults to the previous laptop transport profile with
64 MiB preprocessing workspace, 393216 location records, 2 MiB source
and 8 MiB output. The native backing comes from the selected audit policy.
Override with `ANKA_PP_WORKSPACE_BYTES`, `ANKA_PP_LOCATION_RECORDS`,
`ANKA_REGEX_AUDIT_COMPILER_SOURCE_BYTES`, `ANKA_REGEX_AUDIT_COMPILER_OUTPUT_BYTES`
and `ANKA_REGEX_AUDIT_NATIVE_MEMORY_BYTES`. The script honors
`ANKA_COMPILER_RUN_CONFIG`, `ANKA_COMPILER_STORAGE_CONFIG`,
`ANKA_EXECUTION_DEBUG`, `ANKA_DEBUG_TIMEOUT_SECS`, `CARGO_TARGET_DIR`
and the R1 Kleis settings. The TC163 guest profile is described below. Production defaults and admission checks are unchanged.

## Storage retry for the 26-module link

Laptop run `20261227-120334-fQH1bs` at `a484f54cd091` passed the R1
checks, native diagnostics, GNU helper links and focused checks. The compiler
fixed point had 857056 AOM bytes, 573112 linked bytes and entry 339864.
Stage-3 completed all 19 cases. ABI-2 completed 18 cases. In the last case
17 modules completed before submission of module 18 failed. The failed run
cannot establish full runtime acceptance.

The custodian had retained 401461248 of 402653184 bytes. Its total allowance
had 135409664 bytes free. The next preprocessing request needed 146396756
bytes, rounded to 146399232. The transient class and global quota had room.
The original isolated check simulated 127348736 retained bytes. It missed
the accumulated charge for keeping immutable module receipts live.

The new batch check uses the selected service realm and actual quota ledger
before bootstrap. Its input is the largest case. The compile estimate keeps
the measured charge above the old 70 MiB boot, adds 16 MiB per outstanding
module, and requests the largest current PP136 quote. The link estimate
adds 64 MiB for staging and related retained costs. The observed 1039728
AOM bytes alone require 33271296 bytes at the 32x staging factor. The run
estimate exercises another 176 MiB of transient usage for the isolated
machine, image expansion and trace/report space. Both phases require exact
refund. These are planning estimates for this workload, not upper bounds on
future inputs. The normal admission and execution checks remain authoritative.

The script selects two test profiles only inside the focused and guest
subshell, including the preflights. Explicit environment settings take
precedence. No fallback on rejection or changes to production profiles.

* `ANKA_COMPILER_STORAGE_CONFIG` defaults to `config/compiler-storage-tc163.conf`
  with 1024 MiB custodian, 768 MiB retained, 256 MiB transient, 256 MiB
  compiler and 1536 MiB global. An explicit `ANKA_SERVICE_REGISTRY_BYTES`
  must agree with the global selection.
* `ANKA_COMPILER_SERVICE_MEMORY_CONFIG` defaults to
  `config/compiler-service-memory-tc163.conf`. The separate sealed provenance
  arena gets 32 MiB for the bundles, inputs, maps and plans. This is
  precautionary headroom. The observed denial was in the owner ledger.
  The heap and reserve are unchanged. The extra RAM is charged at boot.

Use `--guest-only` to repeat both preflights and the intact fixed point and
19-case guest test. The failed process left no reusable guest receipts.
`--remaining` is a separate regression step after guest success.

The pinned replay reached `c32toupper(ch)` in both compilers at effective
byte 350400, status 7, corresponding to `lib/regex_internal.c:300`. This is
a separate case-conversion dependency. No case-conversion API is added here.
