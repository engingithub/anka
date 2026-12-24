# TC154 — selected C23 Unicode character interface

2026-12-24. See the [runtime implementation](UCHAR_RUNTIME.md) and [laptop acceptance](UCHAR_ACCEPTANCE.md). Formal-stage contract following the accepted combined TC153 and
BA155 work. This is not a new codec, kernel facility, integer ABI, or
compiler fixed-point acceptance. See the [TC153 pinned dependency
audit](NLS_DEPENDENCY_AUDIT.md), [TC142](UNIONS_LOCALE.md),
[TC152](INTEGER_HEADER.md), [TC134](STRINGS.md) and
[BA155 acceptance](BYTE_ACCESS_ACCEPTANCE.md).

## Source-derived scope

The prior pinned audit stops in GNU regex at
`lib/regex_internal.h:127` (`#include <uchar.h>`). A bounded fresh lexical
[source inventory](UCHAR_SOURCE_INVENTORY.json) verifies the original
nano 9.3, gettext 1.0 and libiconv 1.19.1 archive hashes before scanning
their relevant C sources and header templates. It does not rerun the
native dependency build audit or select conditional branches.

| Archive scope | C/header/template files | Files with selected tokens | Non-template files with `mbrtoc32` | Non-template files with `c32rtomb` |
|---|---:|---:|---:|---:|
| nano `lib/`, `src/` | 397 | 44 | 7 | 2 |
| gettext `gettext-runtime/intl/` | 237 | 25 | 2 | 0 |
| libiconv `lib/`, `include/` | 290 | 4 | 0 | 0 |

In the non-glibc, non-avoidance branch, regex's header aliases the wide
character spelling to `char32_t` (line 129) and uses `mbrtoc32` and
`c32rtomb` (160–161). `lib/mbiterf.h:143`, `lib/localeinfo.c:44,101`,
`lib/btoc32.c:76` and the conversion source units also exercise C32.
The same branch needs gnulib's classification, mapping and descriptor
extensions (`c32_type_test_t`, `c32_get_type_test`, `c32_apply_type_test`,
`c32isalnum`, `c32tolower`, `c32toupper`, `btoc32`).
These are not ISO C `uchar.h` declarations; their generated wrapper
configuration and implementation remain separate source-port work.
Do not select `_REGEX_AVOID_UCHAR_H` to bypass the blocker.

No non-template file in this inventory contains a C8/C16 conversion
entry point. Templates list `char8_t`, `char16_t` and a conditional
`mbrtoc16` declaration; that is not an active call. TC154 selects the
three character types and the two C32 conversion entry points only.
UTF-16 surrogate-pair/pending-output and UTF-8 code-unit APIs remain
separate C23 work unless a later source audit requires them. Do not
advertise complete C23 `uchar.h` support or literal-prefix support on
the evidence of these declarations.

## ABI and declarations

Use the existing target-owned canonical types, not host `sizeof` or
exact 32-bit assumptions.

| Type | Canonical type | Bytes |
|---|---|---:|
| `char8_t` | `unsigned char` | 1 |
| `char16_t` | `uint_least16_t` / `unsigned short` | 2 |
| `char32_t` | existing `uint_least32_t` / `unsigned int` | 8 |
| `wchar_t` | existing signed `int` | 8 |
| `mbstate_t` | existing TC142 structure | 64 (align 8) |

Keep one canonical provider for `char32_t` and `mbstate_t` so `wchar.h`,
`uchar.h`, and `anka/locale_types.h` agree in both inclusion orders.
The selected header has the two interfaces (shown without optional
qualifier spelling; preserve correct const and pointer types):

```c
size_t mbrtoc32(char32_t *pc32, const char *s, size_t n, mbstate_t *ps);
size_t c32rtomb(char *s, char32_t c32, mbstate_t *ps);
```

The 64-bit `char32_t` carrier can hold unsigned values outside Unicode;
validate the full value before a signed conversion, narrowing or
publication. Equal geometry of `wchar_t` and `char32_t` does **not**
make their pointers type-compatible. Use typed scalar temporaries or
another checked implementation, not a pointer reinterpretation.
The target has no new exact-32 integer type.

## C32 restartable conversion

Reuse TC142's `mx_step`, `mx_resume`, `mx_status`, `mx_encode_ok`
and TC134 UTF-8 geometry/packing. C selects ASCII; C.UTF-8 selects
Unicode scalar UTF-8. A reachable noninitial partial state is valid
only for the same selected encoding profile. Zero state binds to the
current profile; noncanonical or profile-mismatched state is refused.
State is ordinary protected data, never a capability.

| `mbrtoc32` result | Required effect |
|---|---|
| 0 | NUL produced; initial/reset state |
| 1..4 | Complete scalar; count only bytes examined in this call; reset state |
| `(size_t)-2` | No complete scalar; retain reachable state and partial profile; no output |
| `(size_t)-1` | Encoding failure; EILSEQ, reset per TC142, no output |
| Protection fault | No C success/error return or speculative output; never translate a protection failure into EILSEQ |

The native selected codecs cannot produce a pending additional scalar
(`(size_t)-3` is not a result of this selected C32 interface).
A nonnull source with n=0 does not read input or write output.
A null source is equivalent to conversion of a synthetic NUL with
n=1 and null character output; it does not dereference caller input.
If a pending state cannot accept NUL it is an encoding error.
A null output does not suppress conversion or state advancement.
A null state selects a private per-process-incarnation C32 decoder or
encoder state, separate from each other and from existing wide defaults.
Explicit states may be used sequentially with the same codec when their
representation/profile is valid; concurrent mutation is not authorized.

`c32rtomb` validates the full scalar, excludes surrogates and values
above U+10FFFF, and uses 1–4 bytes in UTF-8 (1 ASCII byte in the C locale).
A null destination ignores the supplied scalar and behaves like encoding
NUL to private storage, resetting a valid initial state and returning 1.
A noninitial or malformed encode state is rejected according to TC142.
Invalid encoding leaves the caller destination untouched. The selected
byte count is not a licence to write to inaccessible storage.

## GNU compatibility boundary

The pinned `lib/mbrtoc32.c` and `lib/c32rtomb.c` contain conditional
gnulib C-locale byte-preservation branches: bytes 0x80..0xFF can be
represented by surrogate-range tokens U+DF80..U+DFFF. TC142's native
Unicode scalar contract rejects those values, and TC154 preserves that
behavior. Do not weaken it or mistake such GNU byte tokens for Unicode.
Whether and how the GNU replacement route is selected needs actual
generated configuration and protected source-port witnesses. In
particular, native C32 support alone does not establish the GNU
`HAVE_WORKING_MBRTOC32` / `HAVE_WORKING_C32RTOMB` semantics.
Keep native and replacement symbol publication unique; never allow
recursion through unresolved redirects. Do not make up a host feature
macro, turn off NLS/UTF-8, or select a fake replacement provider.

## Protected effects and resource accounting

Check the entire 64-byte readable/writable state and any typed
8-byte destination against current bounds, permissions, lifetime,
plain-byte exclusion and alias constraints; use TC134/BA155 checked
accesses for bytes actually consumed. Stop at n, first scalar,
first invalid byte, or denied access. No whole-n input validation is
required when only one scalar is examined. A nonnull encoding destination
must admit the complete byte span before publishing any of it.
No output on incomplete/error, no destination bytes outside the
admitted span, no partial scalar writes, and no state publication on
a rejected protected commit. The abstract effect model takes trusted
observations of current access/commit exclusion; it is not a proof of
the future implementation's Fabric scheduling or alias handling.
Do not introduce extra authority, raw access, POSIX kernel semantics, or
new instructions. BA155's marked byte sites may be used only under its
existing eligibility and per-access enforcement.

Four bytes is the codec's maximum scalar geometry, not an operator
limit or cap on caller n. State size and scalar widths are ABI geometry.
All real storage/work/deadline limits remain configurable through the
selected existing profiles. Reserve the private state and temporaries
before use, charge only admitted work and release precise owned storage.
Refusal/exhaustion must not silently enlarge limits or change a
protection failure into an encoding result.

## Truthful configuration and acceptance

Use TH141 checked header evidence for `HAVE_UCHAR_H`; a physical file
or an unverified target identity is insufficient. Runtime capability
facts need actual linked protected conversion witnesses, not declaration
probes, source presence, or host configuration. Do not advertise the
complete C23 header version, literal syntax or C8/C16 conversion support
from the selected subset; keep generated gnulib selections and actual
NLS/Unicode policy distinct.

The six Kleis families model canonical type identity, restartable
decoding, encoding, protected effects, configuration and resources.
They import 17 exact transitive predecessor theories with no new
axioms/assumptions. Their generated positive and exact negated hostile
assertions are checked independently by the established runner. Python
checks verify the paired assertions, predecessor identities, source
inventory and independently derived UTF-8 boundaries (all 65,536 two-byte
prefixes plus randomized cases). The initial Python incremental oracle
deferred rejection of ED A0; the final oracle checks strict decoding
of each prefix and a second byte-range decoder confirms early rejection.
No predecessor contract was modified.

Final Kleis results: **342 positive / 342 explicitly disproved hostile**,
11 supporting Python tests passed. The entire unchanged TC142 gate
also passed again (311 positive / 311 hostile), using the same
Kleis binary and prelude identity as the accepted BA155 formal check.
See [TC154 log](UCHAR_KLEIS.log),
[TC142 recheck](UCHAR_TC142_RECHECK.log), and
[verification manifest](UCHAR_VERIFICATION.json).

```sh
bash scripts/check-anka110-uchar.sh
```

Kleis executable/root and timeout use `KLEIS_BIN`, `KLEIS_ROOT`,
`KLEIS_TIMEOUT_SECS`. For new source inventory, use the exact pinned
archives and optional existing `--policy` / audit environment overrides:

```sh
python3 scripts/audit-anka110-uchar-sources.py \
  --nano-archive /path/to/nano-9.3.tar.xz \
  --gettext-archive third_party/distfiles/gettext-1.0.tar.xz \
  --libiconv-archive third_party/distfiles/libiconv-1.19.1.tar.gz \
  --output /tmp/anka-tc154-inventory.json
```

### Runtime docket after Kleis

1. Implement the target header and checked C32 adapters over TC142,
   through both AnkaCC paths. Exercise repeated inclusion/order,
   canonical identities, rejected pointer reinterpretation, complete
   return/status/errno behavior, byte/sentinel boundaries, restart,
   profile changes, null arguments, stale/read-only/undersized
   destinations and invalid serialized states. Keep TC134, BA155 and
   TC142 unchanged.
2. Check real compiler/linker dependencies and compiler exact complete-
   byte fixed point on the laptop; do not substitute native diagnostics
   for protected guest execution. Follow the change-impact policy:
   use focused native and guest gates for header/libc changes, and
   broaden only if compiler/kernel/protection changes or integration
   actually warrants it. No remote Rust compilation/tests.
3. Reaudit the pinned GNU sources after implementation to identify the
   next actual blocker. No premature claim of gettext/regex/curses
   builds, real translation runtime or nano milestone.
