# SA148 local adapter — developer laptop acceptance (2026-12-22)

The developer supplied [the full local runner output](SIGNAL_ADAPTER_GUEST_ACCEPTANCE.log)
for `bash scripts/check-anka110-signal-adapter-runtime.sh --guest`. The recorded
phases completed successfully:

| Phase | Result |
|---|---|
| Native C emitter/linker diagnostics | 4 passed; byte-identical AOMs |
| Native complete-source bootstrap diagnostics | 6 passed |
| Rust build, laptop | exit 0 |
| Selected compiler storage preflight | 1 passed |
| Exact compiler fixed point and local adapter guest test | 1 passed in 647.83 s |
| AOM generation equality | 770,520 bytes |
| Linked image generation equality | 500,208 bytes |
| Guest-built ordinary local adapter | Stage-3 = 42; ABI-2 = 42; fresh repeat launches |

The exact fixed-point equality is the assertion in the supplied guest test,
not inferred merely from equal sizes. The local runner reported selected
checks passed. The full Rust regression was not part of this selection.
The upload is a text log, not a new independently verified result JSON or a
verified hash of the developer's entire build tree. It is evidence for the
run it records. No Rust build or test was rerun remotely for SM149.

This completes the local ordinary adapter acceptance slice only. The
nonblocking native bridge still needs real trusted session/attachment
provisioning, native admission, actual service waiting and cancellation.
No terminal protocol or pinned nano translation unit is claimed accepted.

Proceed with the [SM149 common session authority model](SESSION_AUTHORITY.md)
before completing the trusted terminal integration. Preserve the accepted
adapter and compiler paths, and use their exact gates again when source
changes warrant it.
