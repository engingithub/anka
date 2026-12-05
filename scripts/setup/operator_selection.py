#!/usr/bin/env python3
"""Operator-only public selection activation with explicit, retained replacement."""
import fcntl
import os
from pathlib import Path
import secrets
import stat
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'keycloak'))
import hosted as w
import login


class Stopped(Exception):
    pass


def require(value, message):
    if not value:
        raise Stopped(message)


def tree(directory, trusted=False):
    """Bounded regular public files only; never follow links or copy private keys."""
    require(directory == directory.resolve(strict=True), 'Selection path is aliased.')
    files = {}
    def walk(parent):
        if trusted:
            login.trusted_path(parent)
        for path in sorted(parent.iterdir()):
            require(len(files) < 128, 'Selection has too many files.')
            mode = path.lstat().st_mode
            require(not stat.S_ISLNK(mode), 'Selection contains a symlink.')
            if trusted:
                login.trusted_path(path)
            if stat.S_ISDIR(mode):
                require(len(path.relative_to(directory).parts) <= 4, 'Selection is too deep.')
                walk(path)
            else:
                require(stat.S_ISREG(mode) and path.lstat().st_nlink == 1,
                        'Selection contains an unsupported file.')
                # Public installed boot images may be larger than JSON profiles.
                if path.stat().st_size == 0:
                    require(path.name == 'artifact.lock', 'Unexpected empty selection file.')
                    files[path.relative_to(directory).as_posix()] = b''
                else:
                    # operator_read accepts the invoking user's staging files under sudo.
                    import deployment
                    if path.stat().st_size <= 65536:
                        raw = deployment.operator_read(path)
                    else:
                        require(trusted, 'Oversized staging selection.')
                        raw = w.read_file(path, False, 2*1024*1024)[0]
                    files[path.relative_to(directory).as_posix()] = raw
    walk(directory)
    return files


def fingerprint(files):
    return w.digest(w.canonical({name: w.digest(raw) for name, raw in files.items()}))


def installed(directory):
    if not directory.exists() and not directory.is_symlink():
        return None
    return fingerprint(tree(directory, True))


def review(destination, files, keep_extra=()):
    """Describe activation without exposing file contents or changing selections.

    This is an observation, never an approval token. Activation still rechecks the
    exact installed fingerprint under its existing lock.
    """
    def snapshot():
        if not destination.exists() and not destination.is_symlink():
            return None
        return tree(destination, True)
    old = snapshot()
    previous = {} if old is None else old
    extra = set(previous) - set(files)
    matching = old is not None and all(previous.get(k) == v for k, v in files.items()) and extra <= set(keep_extra)
    intended = previous if matching else files
    changes = []
    unchanged = 0
    def describe(raw):
        return None if raw is None else dict(sha256=w.digest(raw), bytes=len(raw))
    for name in sorted(set(previous) | set(intended)):
        before, after = previous.get(name), intended.get(name)
        if before == after:
            unchanged += 1
            continue
        changes.append(dict(path=name, change='added' if before is None else 'removed' if after is None else 'modified',
                            installed=describe(before), proposed=describe(after)))
    require(snapshot() == old, 'Installed selection changed during review. No replacement performed.')
    return dict(schema=1, profile='anka-selection-review-v1',
                disposition='preserve' if matching else 'install' if old is None else 'replace',
                staged_sha256=fingerprint(files), installed_sha256=None if old is None else fingerprint(old),
                resulting_sha256=fingerprint(intended), changes=changes, unchanged_files=unchanged,
                preserved_extra_files=sorted(extra) if matching else [],
                retained_previous_tree=old is not None and not matching,
                expected_installed_sha256_required=old is not None and not matching)


def activate(destination, files, expected=None, keep_extra=(), file_mode=0o644):
    """Install only public reviewed bytes. Replacement requires exact old tree hash.

    Renaming two directories is not atomic as a pair. A crash between renames
    leaves the fixed path absent (fail closed) and both trees retained for review.
    """
    require(os.geteuid() == 0, 'Host root is required to install a selection.')
    for name in files:
        p = Path(name)
        require(not p.is_absolute() and '..' not in p.parts and p.as_posix() == name,
                'Unsafe selection member.')
    parent = destination.parent
    # Deployment already installed by the operator creates this parent.
    login.trusted_path(parent)
    lock = os.open(parent, os.O_RDONLY | os.O_NOFOLLOW)
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        old = None
        if destination.exists() or destination.is_symlink():
            old = tree(destination, True)
            extra = set(old) - set(files)
            if all(old.get(k) == v for k, v in files.items()) and extra <= set(keep_extra):
                require(expected is None or expected == fingerprint(old), 'Installed fingerprint changed.')
                print('Matching installed selection preserved: '+str(destination))
                return
            actual = fingerprint(old)
            require(expected == actual,
                    'Installed selection differs. Review it, then explicitly select replacement with '
                    '--expected-installed-sha256 '+actual+'. No files changed.')
        else:
            require(expected is None, 'Expected installed selection is absent; nothing changed.')
        # A retained pending tree also makes crash recovery visible. Never delete it.
        staged = parent/(destination.name+'.pending-'+secrets.token_hex(8))
        staged.mkdir(mode=0o755); staged.chmod(0o755); w.sync_dir(parent)
        for name, raw in files.items():
            path = staged/name
            missing = []; d = path.parent
            while d != staged and not d.exists():
                missing.append(d); d = d.parent
            for d in reversed(missing):
                d.mkdir(mode=0o755); d.chmod(0o755)
            w.write_new(path, raw); path.chmod(file_mode)
        for d in sorted([p for p in staged.rglob('*') if p.is_dir()], reverse=True):
            w.sync_dir(d)
        w.sync_dir(staged)
        require(tree(staged, True) == files, 'Staged installation changed.')
        if old is not None:
            require(tree(destination, True) == old, 'Installed selection changed during review.')
            retired = parent/(destination.name+'.retired-'+fingerprint(old)[:16]+'-'+secrets.token_hex(8))
            destination.rename(retired); w.sync_dir(parent)
            print('Previous selection retained: '+str(retired), flush=True)
        require(not destination.exists() and not destination.is_symlink(), 'Destination appeared.')
        staged.rename(destination); w.sync_dir(parent)
        require(tree(destination, True) == files, 'Installed selection verification failed.')
        print('Reviewed selection installed: '+str(destination))
    finally:
        os.close(lock)
