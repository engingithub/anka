# TC145: Kleis operation-domain sort mismatch

This is a separate **Kleis translation defect observed in the supplied binary**,
not a stdio semantic failure or an SMT timeout. Whether current Kleis source
already fixes it has not been checked. No Kleis source was modified.

Executable reports `kleis 1.0.0`. Its SHA-256 is
`6f497a7d08aa0567e0dfa17a70c5b60bd40b09e9df2d31e1a1688bf370b089a3`.
The prelude SHA-256 is
`1b3db850ec5ff1ebb131353a1fb2bb21c69bbf8e51cc20babf97b209872e2235`.
The version label alone is not sufficient to identify this build.

## Minimal reproducer

`docs/kleis-repros/tc145-operation-bitvec256.kleis` declares:

```kleis
operation io145_direct_byte : BitVec(256) × BitVec64 → BitVec64
example "IO145-direct-operation-domain" {
    assert(∀ key : BitVec(256) . io145_direct_byte(key,bvconst(0,64))=io145_direct_byte(key,bvconst(0,64)))
}
```

Expected: the identity is proven. Observed: exit 1, assertion unknown, and
the declaration diagnostic:

```text
io145_direct_byte : Int × (_ BitVec 64) → (_ BitVec 64)
```

The first domain sort should be `(_ BitVec 256)`. It became `Int` despite the
explicit parameterized bit-vector declaration and quantified bit-vector input.
The actual output is retained in
`docs/kleis-repros/tc145-operation-bitvec256.log`.

## Control preserving the full identity

`tc145-operation-bitvec256-control.kleis` wraps the same identity:

```kleis
data IO145Identity = IO145Identity(bits : BitVec(256))
operation io145_wrapped_byte : IO145Identity × BitVec64 → BitVec64
```

The otherwise equivalent identity assertion passes, exit 0. Its diagnostic
declares `IO145Identity × (_ BitVec 64) → (_ BitVec 64)`, as intended. The
control output is retained beside the reproducer.

TC145 uses `SFView(identity : BitVec(256))` at uninterpreted-operation boundaries.
There is no cast to integer, no 64-bit truncation, and no axiom identifying
different keys. The `publication-full-identity-preserved` witness also checks
constructor injectivity over arbitrary 256-bit identities.

This observation localizes the symptom to operation-domain handling of a
parameterized bit-vector type. The backend implementation path has not been
audited here. It does **not** establish a false successful proof: the observed
outcome was unknown, and the Anka gate correctly refused it. Increasing an SMT
timeout would not repair an incorrect sort declaration.

## Reproduce

From Anka, save the absolute path, then run each file from the Kleis root so
`stdlib/prelude.kleis` resolves in this build:

```sh
anka_root="$PWD"
cd "$HOME/git/cee/kleis"
"$HOME/.cargo/bin/kleis" test "$anka_root/docs/kleis-repros/tc145-operation-bitvec256.kleis"
"$HOME/.cargo/bin/kleis" test "$anka_root/docs/kleis-repros/tc145-operation-bitvec256-control.kleis"
```

The failing diagnostic is intentionally outside the normal Anka acceptance
selector. After a Kleis fix, both should pass. Keep the control and the
full-width semantics when reducing or promoting this case to a Kleis regression.
