# TC203 — protected access for GNU nano 9.3

## Dependency inventory

The [pinned PP136 scan](../scripts/fixtures/access/nano.json) checks the 16
editor units and two shared headers. All seven source calls are active under
the selected profile. No calls to faccessat, eaccess or euidaccess appear.
Active means selected by preprocessing. Runtime conditions still apply.

| Location | Expression | Purpose |
| --- | --- | --- |
| files.c:368 | access(parentdir, X_OK) | Search the parent directory |
| files.c:371 | access(parentdir, W_OK) | Check the lock directory when locking outside view mode |
| files.c:775 | access(filename, W_OK) | Determine whether the opened file is writable |
| files.c:1408 | access(full_path, W_OK) | Check the candidate directory with a trailing slash |
| rcfile.c:886 | access(file, R_OK) | Check readability before inspecting a configuration file |
| rcfile.c:910 | access(file, R_OK) | Guard the file-kind check |
| rcfile.c:1722 | access(nanorc, F_OK) | Check the explicitly requested configuration path |

## Authority contract

The [unistd declaration](../userspace/include/unistd.h) uses the existing
mode values. [fd.c](../userspace/lib/fd.c) checks each path byte within the
configured bound and copies the terminated path into plain guest memory.
File I/O operation 32 plus the three mode bits selects a query on the calling
process's supplied root. The protected trap checks pointer ownership and
span, rejects uncertain state and uses the existing metadata path resolver.
Absolute paths and parent traversal stay inside the delegation. A trailing
slash requires a directory. Resolution requires LOOKUP and current scope
evidence. The metadata resolver also requires STAT on the final named
lookup and to report a missing component. No metadata record is exported.

| Mode | Directory | Ordinary file |
| --- | --- | --- |
| F_OK (0) | Resolved live scope | Resolved live scope |
| X_OK (1) | LOOKUP and search evidence | Always denied |
| W_OK (2) | CREATE and current create evidence | Delegated WRITE, open and write evidence |
| R_OK (4) | ENUM and current enumeration evidence | Delegated READ, open and read evidence |

Combined modes require every selected permission. Directory write models
creation for nano. It grants no rename or removal rights. FS129 checks
the current version using zero-length authorization queries. The service
charges existing work budgets and rechecks the path chain and revision.
It allocates no file handle, changes no cursor or namespace revision, and
returns no capability. A later open, read, write or create must authorize
independently. Host user IDs and host filesystem permissions play no role
in deciding the guest's permissions.

Success returns zero. Failure returns -1. Empty or authorized missing paths
give ENOENT, denied authority gives EACCES, and a null path, unsupported
mode or unterminated input at the path limit gives EINVAL. Conflicts map
to EAGAIN, capacity failures to ENOMEM and other backend failures to EIO.

## Reproduction

Run `bash scripts/check-anka110-access-runtime.sh --all` for the inventory,
Kleis mode and evidence examples, host receipt tests, paired native AnkaCC
compilation, directory and snapshot tests, guest link and two isolated
protected executions. Use `--probe` for the native and protected smoke test.
The host receipts check the guest C request sequence. The Rust tests
exercise attenuated grants, wrong actors, unknown write evidence and a
full handle table. The guest verifies paths, file creation, read position,
denials and removal. The Kleis examples cover scalar decisions only.

Run `bash scripts/check-anka110-nano-inventory.sh --all` for TC199. The
only changed imports are files.c and rcfile.c resolving access to fd.c.
Nine editor units compile directly. The 73-module projection resolves
1,692 of 1,706 edges with zero ABI conflicts. Both consumers still need
diagnostic overlays. files.c needs basename, chdir, dirname, qsort and
realpath. rcfile.c needs glob, globfree, mbstowcs and sscanf. Across
the full projection 14 references to 12 symbols remain unresolved.

## Verification record

On Linux x86-64 at base f02d40d, TC203 --all passed. Kleis accepted 88
examples and disproved 88 negations. Both AnkaCC paths produced identical
objects for all seven modules. The protected guest link matched the
724,544-byte reference. Both application launches exited 42. The two
authority tests passed. TC199 --all passed its native inventory with digest
`199d866d7d432fde9e3141fdcd0f57aa0ea882a9fc002b28cc34fcd8aa620bc1`.
These checks cover the probe and dependency graph. Interactive nano
acceptance on MCPUR2 and standalone QEMU remains open.
