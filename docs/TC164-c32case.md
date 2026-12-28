# TC164 R1 · Protected C32 case conversion

**Status** — Proposed Kleis contracts for Anka64. Laptop verification is pending. The package adds specifications and a checker only.

## Why this is next

The pinned GNU audit on [Anka 9de30a7](https://github.com/engingithub/anka/commit/9de30a7f9c95989521ea1a04fda2e83526899db3) reached the macro expansion `c32toupper(ch)` in `lib/regex_internal.c` at the reported origin line 300, effective byte 350400. Stage-3 and ABI-2 both returned status 7. The audit's two declaration probes passed that call and reached `goto offsets_needed;` at reported line 328 with status 9. The independent object review accounted for the three historical metadata renames. The summary flag on the original run should not obscure this progress.

The evidence is in laptop archives `20261227-181624-lss1ZF.zip` and `20261227-182110-jAOQ4X.zip`. Uppercase is the isolated immediate dependency. Lowercase is included for symmetry and to exercise both directions of the existing mapping engine. The later goto, terminal headers and full GNU provider selection remain separate.

## Proposed interface and implementation boundary

Expose two addressable declarations in authorized target `<uchar.h>` before any effective use.

```c
wint_t c32toupper(wint_t wc);
wint_t c32tolower(wint_t wc);
```

Use the TC163 wrapper pattern and delegate to the current [Anka wide-character functions](https://github.com/engingithub/anka/blob/9de30a7/userspace/lib/wctype.c#L66-L72). Select exactly one provider for each symbol. The GNU sources both require an authorized `unicase.h` through `lib/c32to-impl.h`. Selecting the Anka implementations requires explicit configuration and exclusion of duplicate GNU definitions. A declaration probe supplies no link or availability evidence. Do not infer configuration facts from this spec. Validate gnulib replacement semantics and surrogate byte tokens independently.

## Formal coverage

The eight theory files form four definitions and example pairs. The checker generates the negation of every whole assertion in a temporary local file and requires an explicit Z3 disproof for each.

| Suite | Assertions | Main obligations |
|---|---:|---|
| values | 81 | Live LC_CTYPE, pinned locale, ASCII, Unicode witnesses, WEOF, invalid values, errno, single result and Rust comparison conditions |
| tables | 78 | Authenticated data, bounded indexing, table geometry, negative deltas, invalid components, profile identity and Cranelift boundary witnesses |
| calls | 55 | Declaration visibility, provider identity, typed linkage, protected entry, private return and publication |
| limits | 56 | Separate static and frame accounting, retained capacity, release, work and exact compiler replay |
| Total | 270 | Plus 270 generated negations |

### Values

Reuse TC142 `wx_map`, `wx_scalar`, `lx_get` and `lx_snapshot`. The locale resolver must bind a live immutable descriptor to the effective selection at each invocation, including a call through a pointer saved before a locale switch. TC142's logical profile values 1 and 2 denote C/POSIX and C.UTF-8. They are distinct from the runtime service's flag bits. Category changes outside LC_CTYPE do not select case mappings. No host locale lookup is permitted.

Anka `wint_t` is signed 64-bit int. `char32_t` is unsigned 64-bit int. The interface returns exactly one word and preserves errno on success. Zero and WEOF are legitimate results. A denied call cannot publish either as an error substitute. For out-of-domain bit patterns the model follows Anka's defensive identity behavior. This is a target extension. In the C profile bytes outside ASCII remain unchanged. The Unicode profile uses the pinned simple mapping. The ASCII fast path requires agreement with the pinned table. A missing mapping yields identity. A malformed receipt or unreadable required component denies observation.

The trusted input `CVRow` binds a direction, key, table identity and simple output. A verified observation presumes that these came from the protected table walk. The two quantified TC142 refinement examples are conditional on an abstract mapping observation. The checker separately reads pinned C initializers as data, checks the Unicode 17 recipe and table hashes, checks component bounds and scalar closure over the two represented planes, compares both ASCII directions, and correlates 18 exact vectors with the Kleis assertions. This does not prove the generated C code or the original upstream data correct.

### Protected tables and cross-project comparison

[Cranelift ee4ac6b](https://github.com/engingithub/anka-cranelift/blob/ee4ac6b/docs/RS03.1.md#L384-L413) contributes the separate static-storage and frame-pressure cases, immutable initialized table checks and the [linked boundary fixture](https://github.com/engingithub/anka-cranelift/blob/ee4ac6b/compiler/rs031/scalar_test.rs#L12532-L12591). The 1,554 eight-byte rows have indices 0, 512 at byte 4096, and 1553 at the end. Reject index 1554 and the scaling wrap candidate 2^61. The second array has 102 twelve-byte rows. Those are Rust fixtures. Only the geometry and protection obligations carry over.

Anka uses its existing component-relative tables. Level one has two int entries. Level two has 1,024 short entries. Level three contains 5,632 upper or 4,736 lower signed int deltas. Check a complete page before adding the character slot. `CVSkip` means no read is necessary. `CVFault` denotes denial. The access model consumes established permissions, ownership, alignment, initialization and row limits. It does not mint capabilities. The end-to-end Latin example composes the route, checked component offset, signed displacement and live result. Synthetic component addresses elsewhere exercise geometry independently of the pinned data.

| Input | Anka simple C.UTF-8 | Rust full conversion |
|---|---|---|
| U+00DF upper | U+00DF | SS |
| U+0130 lower | U+0069 | U+0069 U+0307 |
| U+FB03 upper | U+FB03 | FFI |

Only compare a matching Unicode revision and rule on scalar inputs with a single Rust output. Never truncate expansions or assume case conversion is invertible. A Rust aggregate return cannot replace the protected C scalar ABI. The Cranelift signed immediate bound and 4 KiB frame fixture do not impose a new Anka policy.

### Calls, resources and acceptance

The classifier and converter have the same Anka signature. Authorized binding establishes the semantic identity of the named provider. An arbitrary compatible callback does not acquire conversion semantics from its type. Reuse the TC144 and TC163 call models, one scalar argument in r0, code in r8/r9 and the empty packet convention in r10/r11 on the indirect route. Preserve the complete signed result in r0. Bind metadata, generation, entry, key, context, domain, execute rights, frame and protected return. A refused transition preserves the input state. Publication composes an admitted transfer, authenticated return and semantic observation. The model consumes privileged receipts, including successful release, as trusted evidence.

Charge static bytes once per authenticated resident identity. Charge a full protected cell for the Rust reference fixture. Direct C storage requirements are selected separately. The coordinator supplies actual policy, wire limits, retained charges and cumulative work. The 1 MiB and 8 MiB transport examples refer to the earlier output request for 1,048,624 bytes. No default limit changes. Preserve the independent TC163 storage and service profiles. The checker uses the installed Kleis and a selectable per-invocation deadline.

Later runtime acceptance must exercise ankapp visibility, both AnkaCC paths, ankald missing/duplicate providers, typed indirect calls, stale or forged authority, live locale changes and denial without mutation. Compare exact effective inputs, both generations, full AOMs, linked bytes, code size, literal boundary, entry and fresh publication evidence. No normalization of anonymous names in the fixed point. Require a stock pinned replay through the conversion call. Document the next stop separately. Native, hosted guest, MCPUR2 and standalone QEMU evidence remain separate.

## Laptop checks

After installation run `bash scripts/check-anka110-c32case.sh`. Set `TC164_SUITE` to `values`, `tables`, `calls` or `limits` for a focused rerun. The default is `all`. The pinned table check runs for every selection. Use `KLEIS_BIN`, `KLEIS_ROOT` and `KLEIS_TIMEOUT_SECS` as needed. The default deadline is 900 seconds per invocation. The companion installer records logs and a ZIP under `target/c32case-kleis-acceptance/`. A focused pass is evidence only for its selection.
