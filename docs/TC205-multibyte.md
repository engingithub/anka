# TC205 — Protected multibyte conversion for GNU nano 9.3

## Pinned inventory

The [scan](../scripts/anka_nano_mbconv.py) checks the archive and recipe
against the dependency lock, then compares the selected profile with the
[JSON fixture](../scripts/fixtures/mbconv/nano.json). There are two active
calls and no inactive calls in the 16 editor units and two shared headers.
Both are under ENABLE_UTF8. At nano.c lines 1863–64, using_utf8 requires
successful setlocale(LC_ALL, "") and a UTF-8 CODESET. Anka selects the
provisioned locale. No host environment lookup is needed.

* **rcfile.c line 1577** — parse_rcfile calls
  `mbstowcs(NULL, argument, 0)` when using_utf8. The argument borrows
  part of the getline buffer, skips an opening quote when present and
  relies on parse_argument for termination. The caller frees the buffer
  at 1685. It needs validation only. Any (size_t)-1 triggers jot_error
  and skips that option, without inspecting errno.
* **winio.c line 1492** — parse_verbatim_kbinput enters the Unicode
  path for a hexadecimal key in UTF-8 mode. It calls
  `wctomb(multibyte, unicode)` on the assembled long, which can include
  INVALID_DIGIT (-77) or a surrogate. The local char array has MB_CUR_MAX
  bytes. Assignment to *count converts -1 to a large size_t. The check
  against MAXCHARLEN (4) clears it before the copy. The function copies
  successful bytes into a separate heap array of six ints. The caller
  frees that array at 1579. No pointer to the local array escapes.

## Target contract

[stdlib.h](../userspace/include/stdlib.h) uses the underlying Anka types
unsigned long for size_t and int for wchar_t. Both occupy eight bytes.
[mbconv.c](../userspace/lib/mbconv.c) starts each call with zeroed private
mbstate_t storage and uses the [TC142 codec](../userspace/lib/multibyte.c).
No compiler changes, host calls, heap allocations or new limits are needed.

* mbstowcs delegates to mbsrtowcs with a private cursor. Count mode ignores
  n. A real destination stops at n wide elements without reading the next
  byte. NUL is stored only if reached within capacity and excluded from the
  result. Invalid or truncated sequences return (size_t)-1 with EILSEQ.
  Completed prefix stores survive. The locale work_steps budget charges
  each input byte including the terminator. Exhaustion returns (size_t)-1
  with E2BIG. A required null source faults before it can be treated as a
  decoder reset. Zero capacity with a real destination touches neither buffer.
* wctomb delegates to wcrtomb. Both profiles are stateless, so a null
  destination returns zero regardless of the value. C accepts ASCII.
  C.UTF-8 accepts Unicode scalars through U+10FFFF excluding surrogates.
  The return is one to four bytes including one byte for U+0000. There is
  no extra terminator. Invalid values return -1 with EILSEQ before writing.
  The codec checks the actual output extent before copying. Successful
  calls preserve errno. Conversion never performs normalization or width lookup.

## Native graph review

TC204 on 75a03fe reproduced the previous digest. The complete projected
CSV diff consists of the following four changes, all with ankald status 0.

| Consumer | Symbol | Provider | Change |
| --- | --- | --- | --- |
| src/rcfile.c | mbstowcs | userspace/lib/mbconv.c | Resolved |
| src/winio.c | wctomb | userspace/lib/mbconv.c | Resolved |
| userspace/lib/mbconv.c | mbsrtowcs | userspace/lib/multibyte.c | Added |
| userspace/lib/mbconv.c | wcrtomb | userspace/lib/multibyte.c | Added |

The 75-module projection resolves 1,698 of 1,708 imports (99.41%) with
zero ABI conflicts. Missing symbols are chdir, curscr, glob, globfree,
qsort, realpath, sscanf and time. Both qsort and realpath have two owners.
The graph SHA-256 is
`0ad39c0435df7d4cbfe3967f2d5dff7cb6bb0b827ee26ffe4ab2e47a57fdc0bb`.

The direct build remains at nine units. The other seven include rcfile.c
(glob.h) and winio.c (the MB_CUR_MAX variable-length array). The existing
TC199 replacement array is diagnostic only. No upstream sources changed.
Recompiling nano.c with just the previous stdlib.h restored the old hash.
All 639 changed eight-byte words are anonymous names emitted by qaname.
The encoded descriptor indices increased by one (129 words) or two (510).
The paired native object still occupies 1,349,016 bytes, now SHA-256
`c08da015c77e8b5c0630cff8fa35146bf82207ef642475249d1781960d445b50`.
TC198 guest self-compilation has not been repeated for this header.

## Verification

Run from the repository root with ANKA_NANO_ARCHIVE pointing to the
pinned tarball and KLEIS_BIN and KLEIS_ROOT selecting matching tools.

```sh
bash scripts/check-anka110-mbconv-runtime.sh --probe
bash scripts/check-anka110-mbconv-runtime.sh --all
bash scripts/check-anka110-nano-inventory.sh --all
```

The probe runs target configuration tests, host diagnostics and paired
Stage3/ABI2 compilation for five modules, then uses the release Rust
harness. It requires protected admission and byte equality between the
guest link and native reference before publishing the guest output.
Two fresh successful launches must exit 42 around isolated protection
faults for a literal write, unterminated source, expired source, short
encoded destination, missing wide terminator space, uninitialized source
and null source. The success path also checks isolation from a pending
implicit mbrtowc sequence.

The full gate adds the pinned inventory and 63 Kleis assertions with
individually disproved negations. The examples model width, bounds,
budget ordering, store decisions, errno and access conditions. They do
not prove the C implementation. Host diagnostics use synthetic locale
selectors and a Python encoding oracle for 147,594 scalar/profile cases.
Only guest execution tests protected memory. TC199 is a native projection.
Complete editor linking and interactive acceptance remain open on MCPUR2
and standalone QEMU.

## TC142 regression finding

The broader TC142 native gate passed 235 tests, then stopped at the
checked-in stage3-lib-locale.aom comparison. Running the same fixture
check on an untouched 75a03fe reproduced the failure. Independent
generation in both trees produced 90 identical files across the two
runs. Eighteen tracked AOMs and the manifest differ from fresh output.
This patch leaves those historical fixtures untouched. The subsequent
compiler preflight passed when run separately. TC205 compiles the current
codec and locale sources directly on every probe.
