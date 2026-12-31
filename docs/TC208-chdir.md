# TC208 — protected working directories

Base commit `66c8b7b`. The [pinned scan](../scripts/fixtures/chdir/nano.json)
finds one active call in GNU nano 9.3. At files.c line 1468,
init_operating_dir passes a path from get_full_path to chdir and retains
the returned spelling separately. A successful change must survive
subsequent reallocation of that string.

## Binding and resolution

Each DR132 guest directory service starts at its supplied root. The working
directory belongs to that process incarnation. No host working directory
changes. An absolute path starts at the supplied root, including when the
current path is stale. Parent traversal stops at that root. The operating
directory selected by nano does not narrow the delegation.

The typed file interface keeps reference 0 for the supplied root.
Reference 40 returns a borrowed current scope. File I/O 40 selects a new
directory from the root or current scope. It validates the complete
terminated path through the TC207 metadata resolver before committing.
An authorized missing path sets the missing flag. Search and delegation
evidence, directory kind, parent identity, revision, path length and slot
capacity are checked before retiring the old token. The metadata resolver
requires STAT for a final named component. Link traversal is outside DR132.

A non-root working directory occupies one ordinary resolved path slot and
retains its capability chain. Replacement reuses the slot with a fresh
opaque token. The old token cannot be redirected. Root and current tokens
are borrowed and cannot be closed by the caller. Ordinary file handles
and directory streams keep their own lifetimes. A successful change drops
unclaimed path, lookup, mutation and rename staging. Service teardown
retirements cover the current slot as well as the root.

Before relative operations the service checks the retained identities and
current evidence again. Unrelated namespace changes can advance the
revision. A rename under the same parent changes the reported name.
Removal or a move to a different parent invalidates the saved chain.
A replacement at the previous spelling never inherits its identity.
An explicit absolute chdir can recover. Unsettled mutations block cwd
validation. Failed changes preserve the selection.

I/O 41 reports the current non-root prefix length including NUL or copies
it to an exactly sized plain writable span. The prefix is derived from
the live chain below the supplied root. realpath validates the original
argument separately, then joins and normalizes the authorized spelling.
Allocation accounts for the prefix, argument, separator and terminator.
The absolute result must fit the selected path policy.

Relative open, create, unlink, temporary files, access, stat, lstat,
mkdir, opendir, fopen and realpath select the current scope. Explicit
scope APIs keep their supplied origin. TC208 adds no public getcwd,
fchdir, fork inheritance or host filesystem bridge.

## Resource and error behavior

The adapter charges a candidate chain in addition to the staged path
and retained path slots. It spends existing work for each checked edge.
Path depth, capabilities, byte limits and storage remain configuration
driven. The heap transfer code checks the full logical span and pointer
shadow before copying in existing windows. No limit is raised.

chdir returns zero on success and -1 on failure. Null or unterminated
input gives EINVAL, empty or authorized missing paths give ENOENT,
and denied authority or a regular file gives EACCES. Conflicts use
EAGAIN, capacity uses ENOMEM and other backend failures use EIO.
A later operation must still authorize independently.

## Verification

Run from the repository root with the same nano archive and Kleis
configuration used for TC207.

```sh
bash scripts/check-anka110-chdir-runtime.sh --probe
bash scripts/check-anka110-chdir-runtime.sh --all
```

The native stage checks 30 synthetic change receipts and 1,875 relative
and absolute path cases alongside the TC207, TC203 and TC187 host checks.
It compares Stage3 and ABI2 objects for eight modules, checks imports,
links the group and verifies missing-provider rejection.

The laptop probe adds four kernel tests for revocation and cleanup,
rename and reparenting, exhausted resources and tagged buffers, and
nested delegation. It reruns the TC207 heap window test. The guest
harness compares the protected link against the native reference before
publication and requires exit 42 twice in fresh FM150 test namespaces.
The clock evidence used for stat is synthetic. The guest keeps an open
file and directory stream across a change and checks relative creation,
lookup, stat, parent traversal, explicit root use and unlink.

The full gate also checks 18 Kleis examples and their negations, TC203
authority tests, metadata and adapter regressions, the pinned GNU scan
and the native inventory. The examples model local decisions only.

The 76-module projection resolves 1,703 of 1,708 imports without ABI
conflicts. Its sole changed edge is files.c to fd.c for chdir. The digest
is `128a3b50ae727dbe7060918a822d8e8ebb675d37fd0d76aec58fb1b926d51115`.
Ten editor units build directly. Files.c still uses a diagnostic overlay.
Complete editor linking and interactive acceptance remain open.
