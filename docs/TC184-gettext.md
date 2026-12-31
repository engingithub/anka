# TC184 — Native gettext with linked GNU MO catalogs

The developer laptop passed `TC184 --all` on `tc184-gettext`. Stage3 and
ABI2 each passed seven cases and the exact CC2 fixed point matched. The
separate native linker audit resolved all 37 imports of the protected-index
GNU regex unit with both C32 provider selections.

## Why the GNU runtime stopped

At main commit `fabb336fcd14252db0480ec1aeb992575d83cdeb`, the
[TC183 folding selection](TC183-case-folding.md) left three public
[libintl entry points](../userspace/include/libintl.h) unresolved.
`libintl_gettext` uses the current domain. `libintl_dcgettext` takes a
domain and category. `libintl_dcngettext` also takes the plural original
and an unsigned long count. None requires an application-visible GNU
catalog counter or a separate pgettext provider.

PP136 returned status 2 at zero-based byte 18,141 in the generated
`gettext-runtime/intl/libgnuintl.h`. The byte is the opening `<` of
`<varargs.h>` at line 481, column 12. The selected C profile lacks
`__STDC__`. The conditional therefore skips the authorized `<stdarg.h>`
include. It does not consult `HAVE_STDARG_H`, which was already defined.

A diagnostic definition of `__STDC__=1` let all three wrappers preprocess.
Both compilers then stopped with status 10 near `struct mo_file_header`.
The shared implementation in `dcigettext.c` needed `<search.h>`, and
`loadmsgcat.c` needed `<assert.h>`. The plural parser and expression
source reached status 12. The diagnostic definition was confined to the
probe. Upstream sources and default preprocessing remain unchanged.

## Choosing and using the native provider

Anka already supplies the [TC153 interface](NLS_RUNTIME.md), a protected
locale service and read-only literals. A GNU runtime port would also need
file access, cache lifetimes, conversion and plural evaluation. TC184
instead validates the selected catalogs at build time and searches the
original MO bytes in [guest C](../userspace/lib/gettext.c). Both compilers
support the required byte operations. No ISA, Fabric, scoped pointer or
compiler changes were needed.

Generate one resource module for the application's domains and languages.

```sh
python3 scripts/anka_gettext_catalog.py -o catalogs.c nano=tr.mo nano=fr.mo
```

Link the generated module with `userspace/lib/gettext.c` and
`userspace/lib/errno.c`. Include `userspace/lib/locale.c` for locale calls.
The [generator](../scripts/anka_gettext_catalog.py) prints a receipt with
catalog and source digests. The build must trust the generated module.
The runtime does not authenticate a substituted module.

The default domain is `messages`. For the example above select
`textdomain("nano")` and enable `setlocale(LC_MESSAGES, "C.UTF-8")`.
Check both calls for failure. The first linked language is the default.
Use [anka_message_language](../userspace/include/anka/messages.h) to
select another linked language, for example `anka_message_language("fr")`.
A null argument queries the language and an empty string resets it.
The effective locale honors `uselocale`. C and POSIX preserve originals.
Changing only LC_CTYPE leaves message selection unchanged.

The provider stores selection indices without retaining caller pointers.
It compares keys as bytes, including GNU context keys with a byte 4
separator. Hits borrow read-only storage from the linked catalog and
remain valid across selection changes within the execution. A miss returns
the caller's original pointer, choosing the plural original when the
count differs from one. Invalid caller storage remains subject to normal
bounds, permissions and lifetime checks.

Both byte orders of revision-zero UTF-8 MO files are supported with
explicit language and plural metadata. The generator accepts five plural
families covering a single form, Germanic, French, East Slavic and Polish
rules. Other expressions fail admission. TC184 originally returned `ENOTSUP` for every directory.
[TC196](TC196-nano-catalog.md) supports the exact linked root `anka:/locale`. Codeset selection supports UTF-8 only. Dynamic loading through
authorized directory snapshots, arbitrary locale names and conversion
remain open. A linked catalog conveys no filesystem authority.

## Evidence and limits

Before implementation, Z3 verified 44 [Kleis assertions](../theories/anka110_gettext.kleis)
and disproved all 44 negations. The model covers admission, selection,
search progress, budgets, plural arithmetic and protected returns.

[Catalog policy](../config/gettext-catalogs.json) is selected through
`ANKA_GETTEXT_CONFIG`. The deterministic fixture accepted exactly three
catalogs, 687 input bytes, 11 records, 427 decoded bytes and 3,456 generated
source bytes. Reducing each allowance separately by one caused rejection.
Malformed input also left a previous output file intact. Locale work
uses [work_steps](../config/locale.conf). Compiler limits apply separately.
The provider needed 9,204 preprocessing output bytes, expression depth 7
and control work 665 on both paths. Each one-short control failed.

The [laptop suite](../src/anka64/userspace_rebuild/gettext_tests.rs) used
small deterministic catalogs. Translation and locale selection exited
with 42. Writing a translation, reading an unterminated plural original
and using an expired key each caused a protection fault. Omitting either
the catalog module or the provider caused link rejection. Both paths
completed in 2,510.890992709 seconds. The focused Rust test finished in
2,510.91 seconds with one passed, zero failed, zero ignored and 2,753
filtered out.

A separate host comparison with Python GNUTranslations passed 5,339
checks against nano 9.3 catalogs for Turkish, French, German, Polish,
Russian and Japanese. It used controlled locale operations. For example,
the Turkish translation of “Invalid regular expression” was “Geçersiz
düzenli ifade”.

The [native audit](../scripts/test_anka110_regex_providers.py) combined
the TC179 protected-index unit, TC183 folding and TC184 native gettext
with nano's complete 60,018-byte Turkish catalog. The regex object kept
its previous digest. Both module orders linked with a minimal entry.

| C32 selection | Provider modules | Direct imports resolved | Compatible references | Linked bytes |
| --- | ---: | ---: | ---: | ---: |
| Target | 34 | 37/37 | 118 | 6,073,952 |
| GNU C32 | 33 | 37/37 | 118 | 6,075,048 |

The provider adds six catalog accessors and an errno dependency to the
three newly resolved references. Stock regex still stops at
`lib/regcomp.c:2614` with status 9. Executing the linked GNU regex unit
and running nano in the guest remain separate milestones.

## Reproducing the checks

The focused laptop suite uses Kleis and its stdlib. The GNU archive audit
runs separately with the pinned dependencies.

```sh
bash scripts/check-anka110-gettext-runtime.sh --all

ANKA_NANO_ARCHIVE=/path/to/nano-9.3.tar.xz \
ANKA_GETTEXT_ARCHIVE=/path/to/gettext-1.0.tar.xz \
ANKA_LIBICONV_ARCHIVE=/path/to/libiconv-1.19.1.tar.gz \
bash scripts/check-anka110-gettext-runtime.sh --gnu
```
