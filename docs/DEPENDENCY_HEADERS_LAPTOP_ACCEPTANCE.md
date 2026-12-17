# TH141 dependency-header continuation: laptop acceptance

Recorded 2026-12-17 from the supplied
`test-output-aanka110-target-header-continuation.txt.zip` and
`Archive(20261217-205034).zip`. All **49** files named in the preceding delivery's
hash manifest match the supplied archive. This is the accepted source baseline
before the subsequent checked-addressing correction.

| Check | Supplied result |
|---|---|
| Release library test build | `cargo test --release --lib --no-run` passed; watchdog 17.126 seconds. |
| Exact fixed point | CC2_0 code/backing 525248 bytes; CC2_1 = CC2_2 code/backing 764936 bytes, entry 445832. |
| Extended header guest integration | Stage-3 and ABI-2 return 42; source maps, fresh errno, denied-header refusal and cleanup pass. |
| Test result | 1 passed, 0 failed, 2509 filtered out; **498.57 seconds**. |
| Host watchdog | Exit 0; 498.814 seconds. |
| Final ABI-2 storage | Transient 0; retained 153333760 bytes, still charged. |

The exact selected ignored test was
`anka64::userspace_rebuild::target_headers_tests::th141_target_headers_guest_integration`.
The run used `--guest-only`; it did not rerun the full ordinary suite. Earlier
116 native checks and 235/235 formal witnesses remain separately recorded.

[Transcript](DEPENDENCY_HEADERS_LAPTOP_ACCEPTANCE.log), with trailing whitespace
normalized for Git, and
[identities](DEPENDENCY_HEADERS_LAPTOP_ACCEPTANCE.json) retain the evidence,
including original and normalized transcript hashes.
The header continuation is accepted at this scope. No complete regex/gettext/
libiconv build or interactive nano acceptance is implied.
