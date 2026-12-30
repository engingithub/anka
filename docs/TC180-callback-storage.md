# TC180 — Protected callback storage

## Why GNU regex failed

On `cbb23f8`, both native compiler paths stopped at cursor 745012 with
status 9 in the [TC179 protected-index variant](TC179-regex-index.md).
The diagnostic maps to the first argument of the expanded `re_realloc`
call at `lib/regcomp.c:3510`. In this configuration GNU uses
`c32_type_test_t` for `wctype_t`. The effective declaration and call are
equivalent to the following reduced example.

```c
typedef int (*W)(wint_t);
W *grow(W *cells, size_t count) {
    return (W *)realloc(cells, count * sizeof(W));
}
```

A value of type `W` can designate a function. A value of type `W *`
addresses an object that stores such a value. Both paths rejected
`return cells;` in a function returning `void *` even without a call
to the allocator. In separate diagnostic copies of the preprocessed
unit, passing either `(void *)mbcset->char_classes` or zero advanced the
failure to the following comparison with `(void *)0`. Neither probe
changed the pinned input.

## Conversion and protection

In Stage3 and ABI2, `q42` used `q19` to obtain the immediate pointees
and passed those to `qctype`. That helper can peel another pointer
level, so it classified a pointer to a callback cell as a code pointer.
The implicit `void *` compatibility check now passes the original
pointer types to `qctype`. The immediate pointees still determine
qualifier preservation and whether either side points to void.

The conversion preserves the protected pair. Direct callback conversions
to or from `void *`, qualifier loss and implicit integer address creation
remain rejected. [TC162 replacement](../theories/anka110_realloc_core.kleis)
still requires an authorized allocation base and enforces bounds and
lifetime. A successful resize preserves complete pointer cells in the
copied prefix and retires the old allocation. Indirect calls still require
a live authorized target. TC180 changes no relocation format, ISA, Fabric
operation, runtime service or `scoped_pointers.rs`.

## Verification

Before compiler edits, Z3 verified all 20 [Kleis assertions](../theories/anka110_callback_storage.kleis)
and explicitly disproved all 20 negations. The [model](../theories/anka110_callback_storage_core.kleis)
covers the implicit void-pointer rule and protected views. Native checks
and guest execution separately exercise the implementation.

The [shared corpus](../src/anka64/userspace_rebuild/callback_storage_tests.rs)
contains 10 programs that exit with 42, four expected protection faults
and ten compile refusals. Native Stage3 and ABI2 emitted identical AOM
bytes for all 14 admitted programs. All linked. Both paths refused the
other ten with status 9 and no output. The growth case required 348
preprocessed bytes, expression depth 5 and control work 4 on both paths.
Each exact setting passed and each one-short setting refused without output.

The developer laptop passed `TC180 --all`, including the exact CC2 fixed
point and all 24 cases on each protected compiler path. The two-path run
took 671.384719125 seconds. The focused Rust test finished in 671.40 seconds
with one passed, zero failed and 2,745 filtered out.

## GNU nano 9.3 diagnostic

| Source | Status | Cursor | First remaining diagnostic on both paths |
| --- | ---: | ---: | --- |
| Stock | 9 | 688480 | `lib/regcomp.c:2614`, `uintptr_t` |
| Protected index, revision 1 | 4 | 855449 | `lib/regexec.c:2011`, `while (ent++->more);` |

The protected-index input still uses the [TC179 manifest](../third_party/gnu-regex/index-port.json).
Its PP136 output SHA-256 is
`e4c4e9e87c86f024f48be53ee660b42f0437dad9efde4372b8ec4579750f5881`.
The new diagnostic identifies where compilation stopped. Its cause and
full regex compilation remain open.

After the conversion fix, Stage3 exhausted its original 256 type records
at cursor 801753. ABI2 uses an independent workspace. The [GNU diagnostic
profile](pp136-workspace/diagnostic-compiler-run.conf) now selects 512
records through `bootstrap_aliases` within the existing table byte budget.
With 272 records Stage3 reached the same diagnostic as ABI2. At 271 it
returned status 8 at cursor 832369 without emission. The ordinary profile
is unchanged. Set `ANKA_COMPILER_RUN_CONFIG` to select a different complete
profile.

## Focused checks

Run the laptop suite from the repository root. The GNU archive is only
needed for the separate diagnostic probe.

```sh
bash scripts/check-anka110-callback-storage-runtime.sh --all
ANKA_NANO_ARCHIVE=/path/to/nano-9.3.tar.xz bash scripts/check-anka110-callback-storage-runtime.sh --gnu
```
