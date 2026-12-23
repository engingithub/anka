# TC152 — target integer header implementation

2026-12-23. Selected C23 header implementation atop TC151 and the
[TC152 Kleis contract](INTEGER_HEADER.md). Both native AnkaCC paths
passed the selected diagnostics. **[Developer laptop acceptance](INTEGER_HEADER_ACCEPTANCE.md)
is complete:** exact self-hosted compiler fixed point, both protected guest
paths and full ordinary Rust regression passed. No Rust compile or tests
were run remotely.

## Implementation and protection boundary

- `userspace/include/stdint.h` supplies exact 8/16/64, least and fast 8/16/32/64,
  and max-width aliases. Signed/unsigned types and canonical ranks match
  TC137. The 32-bit least types are 64-bit int/unsigned int; the fast
  types use that same register-sized pair. The exact 64-bit and maximum-width
  types use long/unsigned long. `inttypes.h` includes the single owning
  header, preserving the prior TC145 max-width ABI and include guards.
- Minimum, maximum and width macros use actual representations, with
  promoted narrow limit expressions of type int. SIZE, PTRDIFF,
  SIG_ATOMIC, WCHAR and WINT follow the current target providers.
- `INTn_C` and `UINTn_C` select promoted least-width constant expressions.
  PP136 (`ankapp.c`) handles the internal reserved marker `__anka_ic`
  after ordinary argument prescan. It requires one unsuffixed pp-number,
  reuses its checked integer scanner in unsuffixed mode, validates the
  destination-specific maximum using unsigned word comparison, then appends
  only the selected U/L/UL suffix. A decimal unsigned maximum is permitted
  only in the appropriate unsigned constant form. Invalid, negative, multi-token,
  already suffixed or out-of-range arguments fail before publication.
  Ordinary number evaluation retains its prior suffix and signedness handling.
  The result is an ordinary integer token for both compiler paths and for #if.
  No compiler parser/emitter or kernel change was needed.
- Exact `int32_t`/`uint32_t`, pointer integer typedefs and their associated
  macros are absent. Existing pointer authority, conversion restrictions and
  sixteen-byte descriptors remain unchanged. The C23 header version macro
  is intentionally withheld as specified by the formal gate, pending complete
  header review. No complete inttypes formatting/scanning library is claimed.
- TH141 selected target facts now include HAVE_STDINT_H=1 with the
  checked target-owned header. Revision 5 validates the deterministic
  canonical header and its shared inttypes alias provider, pins reviewed
  existing canonical limit/type provider bytes, and includes source identities
  in generation receipts. The nano target profile removes the former
  absent-header decision. No host header or configure result is used;
  no new runtime capability is advertised.
- Existing stdio bundles explicitly authorize the new transitive
  inttypes -> stdint include. The native host-only stdio test adapter
  gives target aliases distinct names before translating raw integer
  types; it never substitutes host stdint for target compilation.

## Configurable resources

No production capacity was raised or hard-coded. Native preflight
measures the revised PP136 at 111,272 bytes and 83 functions; the
Stage-3 native linked image and AOM remain 506,448 and 777,896 bytes,
respectively, matching the TC151 native geometry. These are observations,
not the guest fixed-point proof. PP136 uses the existing
selected expansion-depth, token-byte, workspace and work reservations:
the added scan charges each digit, copies charge their actual bytes,
suffix bytes are checked and charged before allocation, and failures cannot
publish partial preprocessed output. The selector values and integer maxima
are representation invariants. Generation uses existing TH141 selected
policy; the exact header is reviewed against canonical bytes. Compiler
geometry remains under existing selected profiles. The test harness reuses
the compiler-run, preprocessing, structures, application, compiler/linker,
compiler-service and storage profiles, the target-header and regex audit
policies, and configurable watchdogs. The laptop selected acceptance timeout
is in `config/integer-header-acceptance.json` (override via
`ANKA_TC152_ACCEPTANCE_CONFIG` or `ANKA_DEBUG_TIMEOUT_SECS`).
The existing large compiler-custody profile is selected by the acceptance
runner unless overridden. Ordinary default storage policy is unchanged.

## Verification

The [laptop formal log](INTEGER_HEADER_LAPTOP_KLEIS.log) confirms all
652 positive / 652 explicitly disproved hostile and ten Python checks. The
earlier remote Kleis results and 21 exact predecessor hashes remain intact.
Native checks exercise the actual PP136, Stage-3 and ABI-2 C sources,
the preceding CC_B bootstrap parser/emitter and native protected artifact
linker. In particular, all 24 canonical alias ranks, maximum/minimum/width
facts, ten constant macro forms at boundaries across decimal/hex/octal/binary
and digit separators, macro prescan and #if, hostile arguments, false names,
pointer round-trip refusals, selected budgets, generated-provider mutation
refusals and the guest witness's exact byte-matching native AOM/link
are covered. The final native selection passed 127 tests across eleven suites plus
native preflight. TC145 stdio, TC146 checked integers, TC151 countof, prior
integer, preprocessing, target profile and pinned audit regressions run
in the same native acceptance selection.
See [native log](INTEGER_HEADER_NATIVE.log),
[native result](INTEGER_HEADER_NATIVE_VERIFICATION.json) and
[preflight](INTEGER_HEADER_PREFLIGHT.json).

The guest test executes the protected witness twice through each path
using one exact compiler lineage; it also tests reverse header order
and macro prescan, checks actual guest PP refusal, requires the **entire**
AOM and linked compiler bytes to match at stages 1 and 2, and verifies
zero transient ABI-2 retention after independent launches.
The default guest exit is 42 with no byte output. There is no old-size
shortcut for convergence. The separate developer laptop witness passed with complete byte equality
(777,896-byte AOM and 506,448-byte image), all eight fresh launches
returning 42, all four malformed constant refusals, and zero transient
retention in both ABI-2 cases. See the acceptance record for evidence scope.

## Developer laptop acceptance

```bash
bash scripts/check-anka110-integer-header-runtime.sh --guest-only
bash scripts/check-anka110-integer-header-runtime.sh --full-regression
```

Optional native-only recheck (no Cargo):
`bash scripts/check-anka110-integer-header-runtime.sh --native`.
The `--rust` selection also reruns native diagnostics before the guest.
Logs, full verification records and per-phase outputs are in
`target/integer-header-acceptance/`. The selected test runner streams
output; the required ignored guest witness is separate from the full
ordinary Rust suite. Both selections passed on the developer laptop:
the guest witness in 621.86 s and the ordinary Rust regression with
2,591 passed, zero failed and 53 ignored in 3,160.26 s.
The [developer laptop acceptance record](INTEGER_HEADER_ACCEPTANCE.md)
preserves the supplied guest console and reported full-regression summary.

## Pinned GNU/nano audit

See the [new dependency audit](INTEGER_HEADER_DEPENDENCY_AUDIT.md).
The next selected regex failure is missing authorized libintl.h.
Three gettext printf-support translation units now reach both compiler
paths and refuse an assumed exact int32_t. Do not create a false exact-width
typedef to move the audit. Port the affected source/configuration explicitly,
and retain the TC152 Kleis typed callback and four-octet wire contracts for
later actual upstream adaptations. All sixteen nano units remain blocked
at curses.h. Full links and interactive nano are not established.
