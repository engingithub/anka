# TC153 — target gettext interface and protected NLS contracts

2026-12-23. See the subsequent [interface implementation](NLS_RUNTIME.md) and [pinned audit](NLS_DEPENDENCY_AUDIT.md). This document records the original formal checkpoint only; the target header
and GNU runtime implementation evidence are separate. The immediate goal is to remove the next *actual* GNU
regex preprocessing blocker without losing NLS or weakening Anka authority.

## Pinned source evidence and scope

The [TC152 dependency checkpoint](INTEGER_HEADER_DEPENDENCY_AUDIT.md)
reports GNU regex stopping at `lib/regex_internal.h:101` (`libintl.h`).
The selected nano profile still enables both NLS and UTF-8. The
[pinned lexical inventory](NLS_SOURCE_INVENTORY.json) checks the archive
length and SHA-256 before scanning, using the existing configurable
dependency-audit policy. It covers six nano members and fifteen gettext
1.0 members, including `libgnuintl.in.h`, the public wrapper sources,
`bindtextdom.c`, `textdomain.c`, `gmo.h`, `loadmsgcat.c`, the plural
sources and `dcigettext.c`. It records source locations and member hashes;
it is not a preprocessing or compilation result. The libiconv pin is unchanged;
no libiconv source selection or implementation is claimed here.

The initial interface is deliberately smaller than the complete generated
GNU header. It consists of these nine declarations (public names map to
their actual protected target `libintl_*` implementation symbols):

| Declaration | Return | Arguments |
| --- | --- | --- |
| gettext | char * | const char *msgid |
| dgettext | char * | const char *domain, const char *msgid |
| dcgettext | char * | const char *domain, const char *msgid, int category |
| ngettext | char * | const char *singular, const char *plural, unsigned long n |
| dngettext | char * | const char *domain, const char *singular, const char *plural, unsigned long n |
| dcngettext | char * | const char *domain, const char *singular, const char *plural, unsigned long n, int category |
| textdomain | char * | const char *domain |
| bindtextdomain | char * | const char *domain, const char *directory |
| bind_textdomain_codeset | char * | const char *domain, const char *codeset |

Use the existing target `int` and `unsigned long` canonical ranks
(TC137/TC152), not arbitrary same-width substitutions. The returned C
type does not confer writable storage or ownership. Macro redirection
must retain these signatures and must not duplicate evaluation. No
fabricated GNU version, host-specific redirect syntax or host library
is required; a protected standalone implementation must actually resolve
the defined target routes. `LC_MESSAGES` is the initial supported
category for category-taking calls (5 in the current target locale header);
other categories must be reported as unsupported. The contract does not
claim complete GNU gettext compatibility, format/printf redirections,
other categories, codeset conversion, or all localized environment rules.

## Formal families

- **Surface:** the nine exact argument shapes, result pointer, canonical
  counts/categories and protected symbol route. Reject wrong arity,
  wrong rank, alternate symbol, variadic, mutable-input or unprotected
  declarations.
- **Configuration:** distinguish NLS/UTF-8 *intent*, verified target
  header, and independently admitted linked runtime. `HAVE_LIBINTL_H`
  is a header fact, never proof of a real translation provider. Unknown
  remains unresolved; absence is not defined as a presence macro.
  Diagnostic preprocessing may be accepted before provider completion,
  but production readiness additionally requires actual protected
  translation and cleanup evidence and complete selected dependencies.
  No host configure result or blanket `--disable-nls`.
- **Binding:** context is the exact authorized owner, execution, locale
  identity and locale generation. Binding is the owned domain, exact
  FM150 directory identity/version and binding generation. Update
  requires authority for the actual directory plus copy, resource
  reservation, expected selected identity and atomic commit; failed or
  stale updates preserve old state. No generation wrap. Public query does
  not grant filesystem access. `textdomain(NULL)` queries, empty domain
  resets the accepted default; `bindtextdomain(domain,NULL)` queries
  the selected binding; the corresponding mutating call must validate
  the directory and cannot widen rights. Codeset query is nonmutating,
  UTF-8 selection requires owned copy and resources, unsupported encoding
  selection cannot masquerade as success. The concrete return/error
  representation and string-to-domain validation are runtime obligations.
  A catalog is an exact pinned readable ordinary-file FM150 view admitted
  below the selected directory; a same-size replacement, foreign owner
  or stale locale/binding generation cannot reuse it. AOM publications
  never stand in for ordinary catalog data.
- **Catalog:** initial revision-0 GNU MO geometry, both byte orders,
  authentic span and TC152 four-octet wire decoding; no invented
  `uint32_t`, pointer-integer casts or raw mapped pointer reinterpretation.
  Seven 32-bit header words, two 8-byte descriptor tables, optional
  4-byte hash entries. Bound multiplication and offsets before a read,
  permit absent hash table, reject overflow/out-of-file spans, require
  terminating NUL inside the exact readable snapshot, and validate
  one-based hash index (zero means empty). Interior NULs in metadata or
  plural records are not treated as whole-record terminators. Unsupported
  revisions are refused, not parsed as revision 0. Actual indexing,
  duplicate/sort rules, decoding, metadata and plural expression handling
  remain parser obligations; geometry alone is not catalog acceptance.
- **Lookup:** validate both required caller strings and the selected
  request. Translation requires admitted catalog, verified record,
  bounded form index, checked plural evaluation and a live read-only
  protected pointer to the *admitted* catalog buffer generation.
  Missing or refused catalog/message, invalid record, unsupported
  encoding or resource refusal selects only the validated original
  caller's singular string, or for a plural call the first string when
  n=1 and second otherwise. This preserves pointer identity/rights, not
  synthetic translation or a new memory grant. Invalid request pointers
  or an inadmissible request refuse before fallback. The abstract outcome
  tags are not runtime pointers. A real catalog translation (not just
  fallback) and bounded plural selection are mandatory for production.
- **Resources:** select policy for work, transient bytes, retained bytes
  and retained entries; charge admitted work even when later staging
  fails, never wrap, fail closed, preserve old retained accounting on
  refusal, release temporary storage on either outcome and commit only
  under matching consumer policy and authorized validation. Prior
  failure is sticky within the transaction. Actual allocator/protected
  pointer ownership must enforce these obligations.

All evidence flags are observations to be supplied by trusted validators,
not assertions that an untrusted C caller may use as grants. Existing
integer, pointer, ordinary-file/AOM, locale and configuration contracts
are imported unchanged (see [exact predecessor pins](NLS_PREDECESSORS.json)).
Do not introduce POSIX kernel semantics or a parallel file authority.

The four-octet fields, header length and table strides are format facts,
not resource ceilings. There is no new hardcoded catalog size, domain
count, cache size, plural work limit, allocation budget or gate timeout
restriction; real runtime policies must select limits for these costs.
The scanner uses the existing overrideable audit policy; the runner accepts
`KLEIS_BIN`, `KLEIS_ROOT` and `KLEIS_TIMEOUT_SECS` (default 900 seconds
per theory). No mandatory new Rust test selection is added.

## Acceptance and next step

The paired formal gates verify the initial scope: 227 positive and 227 contradictory hostile assertions passed their
expected verdicts with the corrected Kleis CLI; ten supporting Python
tests passed. Twenty transitive project-local predecessor imports are
exactly pinned. See [solver log](NLS_KLEIS.log) and
[verification](NLS_VERIFICATION.json). Run locally:

```sh
bash scripts/check-anka110-nls.sh
```

The [change-impact policy](DEVELOPMENT_METHODOLOGY.md#change-impact-based-testing-effective-2026-12-23)
applies to this checkpoint. Formal checks and pinned lexical inventory
are executed; TC152 protected compiler and full regression are prior
acceptance, unchanged, not re-executed. No Rust compile/tests, native C
compilation, guest execution or new fixed-point run is part of TC153
formal work.

Next implement the selected target `libintl.h` and truthful generated
header facts. Exercise both AnkaCC paths using actual declarations and
linkage; do not publish a runtime-ready fact before a real protected
provider exists. Then rerun the pinned dependency audit to expose the
next source-derived blocker. The actual gettext catalog loader, plural
evaluator, locale/domain binding lifetime, translation and cleanup
witnesses, complete gettext/libiconv/regex and interactive nano remain
separate implementation/acceptance tasks. Exact compiler convergence is
still required whenever its effective lineage changes. Keep full NLS/
UTF-8 intent throughout.
