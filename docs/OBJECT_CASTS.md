# TC160 · Protected explicit object-pointer conversions

**Revision 2.** Both C producers now preserve the protected pair on an
explicit object-pointer cast. The static parser consumes one operand before
applying a cast. Parentheses re-enable arithmetic in the inner type. The
linked offsets for `(char *)(a+1)` and `(char *)a+1` are 8 and 1 when a is
an int array. The allocation, logical field window and TC144 ABI are unchanged.

The original acceptance run failed four full-width store examples and
left seven publication decisions unresolved. Check the exact converted
constructor and the store on that constructor in the same assertion.
Expose the full publication guard in oc_commit so the solver sees both
producer equalities and budget checks. All 462 positive examples and
their 462 mechanical negations passed with the new resource core pin.

Run `bash scripts/check-anka110-object-casts-runtime.sh` for native checks.
Add `--guest` for the exact fixed point and protected execution on both
compiler paths. A separate Anka64Core replay of twelve native linked
images checked the offsets, both neighboring bytes, field bounds and
independent argument permissions. The long guest gate remains pending.
Use the in-tree scripts for this revision. The original download installs revision 1.

## Why this milestone

The [post-TC159 evidence](OBJECT_CASTS_EVIDENCE.json) records a native diagnostic
on Anka [206376d](https://github.com/engingithub/anka/commit/206376dc0b36da6b90f9ccb8be2ac79f546c3c39).
For nano 9.3's GNU regex translation unit both AnkaCC paths stopped with status 9
at effective byte 83621, mapped to lib/gettext.h line 477. The laptop isolation
transcript reports that dropping just the cast shifted both failures to the same
construct at line 522, byte 84583. Implicit conversion, allocation and a
conditional without the cast produced matching objects. Their explicit
counterparts failed. Raw integers and implicit loss of const also failed and
must remain rejected. These observations concern native diagnostics only.
The independent curses header dependency remains open.

```c
char buf[1024];
char *msg_ctxt_id = (msgctxt_len + msgid_len <= sizeof (buf)
                    ? buf
                    : (char *) malloc (msgctxt_len + msgid_len));
```

The relevant branches in [Stage-3](https://github.com/engingithub/anka/blob/206376dc0b36da6b90f9ccb8be2ac79f546c3c39/userspace/system/compiler/ankacc2_stage3.c#L1746-L1754)
and [ABI-2](https://github.com/engingithub/anka/blob/206376dc0b36da6b90f9ccb8be2ac79f546c3c39/userspace/system/compiler/ankacc2_abi2.c#L2413-L2421)
recognize narrow special cases. Both should eventually lower the resolved
conversion identically, without altering the source, provider prototype or call record.

## Decision

A successful explicit conversion changes the static target type. It keeps the
entire authenticated data pair and its associated view. A failed conversion and
a successful conversion of null are distinct outcomes. No cast reads or writes
the referent, changes a tag, acquires a new slot, changes a limit or binds a new
backing. Operand evaluation can itself have effects, including a protected call.

The input domain is a resolved C type after the applicable value conversions.
The front end supplies valid nested types, typedef expansion, decay where
permitted and the grammar judgment for a complete type name. The gate exercises
recognition obligations, without implementing a parser. Explicit conversions
among supported object pointers and qualified or unqualified void pointers may
change the immediate pointee and its cv qualifiers. The existing implicit rules
continue to apply outside the cast. This includes the nested char ** restriction.
An explicit qualifier removal can expose an already mutable object through a
different static view. It cannot authorize mutation of immutable storage.

The integer null path is deliberately narrow. Preserve the existing proven
`(void *)0` route. A computed zero such as `1 > 2` lacks its proof. A data null
can subsequently be converted to another supported data pointer. No new
object/code crossing, integer reconstruction, address extraction, function
cast, arithmetic or type-punning permission is introduced. TC158's separate
pointer truth conversion continues unchanged.

A stale retained pair stays stale. The model makes no portable C claim for
misaligned conversions or invalid lifetimes. It separates preservation of the
representation from authorization to use it. Trusted layout evidence includes
base alignment, completeness, exact width, alignment and the effective type
of the chosen operation. Byte views follow the original subobject bounds.
A one-past position can survive a cast but cannot be dereferenced. Any volatile
access obligations survive a change of spelling.

## Gate inventory

| Family | Pairs | Obligations |
| --- | ---: | --- |
| types | 128 | Data/code separation, normalized cv, explicit and implicit routes, complete cast syntax, once-only evaluation and unevaluated operands |
| values | 65 | Null proof, data kind, encodable slot, generation, guard, cursor, narrowed interval, backing scope, round trips and absence of referent effects |
| access | 62 | Current slot and backing, liveness, union guard, rights, full-span preflight, alignment, plain cells, BA155 direct byte evidence and atomic failure |
| gnu | 28 | Chosen arm and allocation count, equal capacity, heap fallback, null result, unsigned wrap and signed malloc parameter range |
| calls | 85 | Exact declared signature, typed actuals, direct and indirect targets, control, authenticated return, even register pair, spills, variadic placement and packet lifetime |
| reuse | 38 | Erased pointers, independent elements, logical bounds, Rust borrow restrictions and destination forwarding |
| resources | 56 | Configurable budgets, overflow, refusal, publication and byte-exact replay |

Each family has an imported definition file, positive examples and mechanically
negated examples. The 462 pairs combine concrete cases with quantified
assertions, including the unchanged bytes of a failed 16-byte store with eight
bytes remaining. They exercise the selected model. A successful run cannot
establish conformance of a compiler implementation by itself.

The current target declares `void *malloc(int)`. Its signed int is 64 bits.
The GNU fixture considers positive lengths with an unwrapped sum and a
representable allocation argument. Leaving that domain declines this fixture's
safety judgment. It does not redefine ordinary C unsigned addition. Both arms
must type-check, while only the selected arm produces a value. The local buffer
and allocation lengths are supplied by the fixture. A later memory operation
must independently prove the requested span.

## Cross-project review

Reviewed [anka-cranelift ae021e0](https://github.com/engingithub/anka-cranelift/commit/ae021e01f1e58b4465fc8d7d225d65b55bf48204)
including [changes since the TC159 runtime review](https://github.com/engingithub/anka-cranelift/compare/346b76ba9f2d8394bf07b08deda569bb01a2fe3b...ae021e01f1e58b4465fc8d7d225d65b55bf48204).
The [source manifest](OBJECT_CASTS_PREDECESSORS.json) pins eight reviewed
blobs. This is a source review. No backend execution or ABI compatibility
claim follows from it.

* [addrprobe.rs](https://github.com/engingithub/anka-cranelift/blob/ae021e01f1e58b4465fc8d7d225d65b55bf48204/compiler/rs031/addrprobe.rs)
  restores a typed pointer from `*const ()`. Carry over the preserved pair
  at offsets 0, 1, 7, 15 and 16 of a 16-byte view. Rust's separate `.addr()`
  observation produces a scalar. It cannot be used to restore authority.
* [rawagg.rs](https://github.com/engingithub/anka-cranelift/blob/ae021e01f1e58b4465fc8d7d225d65b55bf48204/compiler/rs031/rawagg.rs)
  and [ptriter.rs](https://github.com/engingithub/anka-cranelift/blob/ae021e01f1e58b4465fc8d7d225d65b55bf48204/compiler/rs031/ptriter.rs)
  motivate shared-root refusal, independent tags, and checking the element
  index before scaling. Include the TC135 index of 2^60 and partial store.
  Logical lengths and leases apply to the Rust-side analogy only.
* [Protected copy wrappers](https://github.com/engingithub/anka-cranelift/blob/ae021e01f1e58b4465fc8d7d225d65b55bf48204/docs/RS03.1.md#L333-L350)
  and [call lowering](https://github.com/engingithub/anka-cranelift/blob/ae021e01f1e58b4465fc8d7d225d65b55bf48204/compiler/rs02/calls.rs)
  motivate a separate alias proof. A validated call can return a distinct
  protected slot for the same writable destination. Require the same tracked
  root, offset, scope and count identity in that forwarding rule. A shifted
  result or different SSA count loses that proof. The cast rule always
  preserves the original slot. TC160 introduces no mixed-language adapter.

## Trusted inputs and future runtime acceptance

The resolver, authenticated pair-to-backing association, current Fabric
observation, effective type, call metadata, packet and frame authentication,
stable alias evidence and resource owner are trusted inputs scoped to the
same operation. OCView constructors describe observations. Guest bytes cannot
supply them. The ordinary scalar path excludes protected pointer cells.
Protected field access still requires typed transport. The direct byte path
requires BA155's complete evidence. The separate store model describes a
single preflighted plain span under stable validation and commit.

Both compiler paths must eventually agree on accepted and rejected sources
and complete emitted objects. Preserve ankapp's token stream, mapped source
sites and macros. Apply ankald's existing type, symbol, call-site, relocation
and entry checks unchanged in strength. The consumer cast follows the actual
void-pointer return in the protected result pair. Keep the provider signature,
packet seal, frame lifetime, saved control and admission checks intact.

Source bytes, tokens, live storage, work, stack and output consume independently
selected budgets. Work is positive. Refusal cannot partially reserve capacity
or publish an artifact. Prior consumed work stays charged. The 32-bit slot
encoding, 64-bit transport, eight argument lanes and 16-byte pairs are existing
representation constraints. The 1024-byte buffer and witness budgets are
fixture inputs. They impose no compiler quotas.

Require identical source and environment, policy, lineage, ABI, completed
stages, object bytes, linked image bytes, code and literal geometry, entry,
admission and receipt for exact replay. A differing final byte fails even at
equal length. Actual bootstrap convergence, protected execution, both GNU
sites and the next pinned dependency audit remain runtime milestones.

## Laptop checks

From the checkout after installation, run `bash scripts/check-anka110-object-casts.sh`.
Add `--with-predecessors` to replay comparisons, types, calls, byte access,
inline functions and const strings. The runner uses an installed Kleis with
Z3, Python 3 and Bash. Set KLEIS_BIN, KLEIS_ROOT or KLEIS_TIMEOUT_SECS as
needed. The default is 900 seconds per theory file. Optionally set
TC160_CRANELIFT_REPO to a local checkout containing the pinned Git commit
for a read-only source comparison. No fetch or build is performed.

A pass requires generated files to match, the pinned import closure, paired
witness names, gate failure controls, all positive examples passing and an
explicit Z3 disproof for every hostile example. A timeout, unknown result,
parse failure or missing disproof fails the gate. After intentional edits,
regenerate witnesses with `python3 scripts/generate-anka110-object-casts.py`
and review any corresponding changes to the proof inventory and pins.
