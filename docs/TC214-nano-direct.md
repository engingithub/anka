# TC214 · GNU nano 9.3 direct native build

The build uses the pinned release and the cumulative Anka source port.
Direct means each translation unit goes through PP136 once, and its exact
output goes to both AnkaCC compilers. No failure triggers a second source
variant. The inventory rejects a failed compile, an unconsumed input tail,
different objects, unresolved imports or an unexpected startup entry.

## Source decisions

[The editor port](../scripts/anka_nano_editor.py) prepares a single source
tree after the signal, command and main ports. Changes require exactly one
matching source fragment. The archive remains unchanged. Source and PP136
hashes are in inventory.json.

| Unit | Port |
| --- | --- |
| chars.c | Include the target strings.h. Break at the head of an unsuccessful reverse search and return NULL after the loop. |
| files.c | Guard the optional wait header, use a private object as the skip identity, and allocate a temporary copy buffer using the current stdio policy. |
| rcfile.c | Use the guest system configuration directory for nanorc. |
| text.c | Guard the optional wait header and return the accumulated width on leaving the whitespace loop. |
| winio.c | Size the conversion buffer with MB_LEN_MAX and return the actual soft-wrap chunk after the loop. |

The three loops now express their real exit paths to the compiler.
No dummy return values or padding calls are needed. The selected profile
has no active wait calls, as recorded in TC190. No wait implementation or
external process authority is introduced.

[The path header](../userspace/include/anka/nano_paths.h) selects /etc and
/tmp inside the delegated guest namespace. The issuer still controls which
directories exist and are writable. The host configuration is never read
for these paths.

The copy routine samples BUFSIZ once. With config/stdio.conf this is 65,536
guest heap bytes. The previous diagnostic array held 4,096 bytes. The read
request and allocation now use the same size. Stdio applies its own transfer
window. Zero or refused allocation produces a read-side failure. The input
close and output close or flush still run, with the existing error precedence.
The fixed multibyte buffer uses the target's four-byte encoding bound.
This removes the temporary winio.c import of __anka_mb_cur_max. All other
TC213 owner, symbol and provider triples remain present.

## Reproduction

Use the same pinned nano archive as TC213. Set ANKA_NANO_ARCHIVE if the
archive is outside third_party/distfiles and ~/Downloads.

Run `bash scripts/check-anka110-nano-direct-runtime.sh` with one option.

* `--probe` tests the ported function bodies on the host and compiles
  the five previously blocked units with both compilers.
* `--native` runs the host checks and complete native build.
* `--formal` runs 16 Kleis decision examples and checks their negations.
* `--all` runs the complete native build and formal checks.

The native runner prints the result directory under target/nano-direct.
The inventory subdirectory contains 81 numbered AOMs in order.txt order,
reference.bin, inventory.json, summary.json, imports.csv, regex-abi.json
and results.sha256. The positive link uses protected profile 3. A second,
negative request with an absent entry restores the linker scratch used
to check every import before emission. Only the successful link is saved.

The measured reference has entry 4,265,936 at TC213 startup, 4,268,184 code
bytes, and 14,153,184 total bytes. Its SHA-256 is
`60d51433a49cac8d7c4222ecd7baec1a85dfb6bcfc2d6fe6fcee6c9c30c24d99`.
All 1,727 imports resolve. The existing compiler and linker budgets suffice.

This is a native reference build of the Anka port. Guest linker equality,
admission, launch and interactive acceptance on MCPUR2 and standalone QEMU
remain separate work. The runner never executes reference.bin.
