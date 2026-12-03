#!/usr/bin/env python3
"""Operator-only profile packaging/installation. Never administers Keycloak."""
import argparse
import os
from pathlib import Path
import sys
import stat
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'keycloak'))
import hosted as w
import login


def stage(output, issuer, client, ca_path, port):
    ca, _ = w.read_file(ca_path, False, 65536)
    profile = dict(schema=1, profile=login.PROFILE, issuer=issuer, client_id=client,
                   redirect_port=port, tls_ca_sha256=w.digest(ca))
    raw = w.canonical(profile)
    login.validate_profile(raw, ca)
    output.mkdir(mode=0o700)  # Exclusive; never overwrites an operator bundle.
    w.write_new(output/'deployment.json', raw); w.write_new(output/'ca.pem', ca)
    w.sync_dir(output); w.sync_dir(output.parent)


def operator_read(path):
    fd = os.open(path, os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW)
    try:
        s = os.fstat(fd)
        w.need(stat.S_ISREG(s.st_mode) and not s.st_mode & 0o022 and 0 < s.st_size <= 65536, 11)
        with os.fdopen(os.dup(fd), 'rb') as f: raw = f.read(65537)
        w.need(len(raw) == s.st_size and w.stamp(s) == w.stamp(os.fstat(fd))
               and w.stamp(s) == w.stamp(path.lstat()), 6)
        return raw
    finally: os.close(fd)


def install(source):
    w.need(os.geteuid() == 0, 11)
    source = source.resolve(strict=True)
    # Operator invoking install selects the staging directory as trusted input.
    # Read once with O_NOFOLLOW; reject writable, nonregular or changing sources.
    raw = operator_read(source/'deployment.json')
    ca = operator_read(source/'ca.pem')
    login.validate_profile(raw, ca)
    destination = login.deployment_directory()
    missing = []
    parent = destination.parent
    while not parent.exists(): missing.append(parent); parent = parent.parent
    login.trusted_path(parent)
    for parent in reversed(missing):
        parent.mkdir(mode=0o755); parent.chmod(0o755); w.sync_dir(parent.parent)
    destination.mkdir(mode=0o755)  # Existing deployments need explicit future rotation.
    destination.chmod(0o755)
    for name, data in (('deployment.json', raw), ('ca.pem', ca)):
        w.write_new(destination/name, data)
        (destination/name).chmod(0o644)
    w.sync_dir(destination); w.sync_dir(destination.parent)
    login.Deployment()


class Parser(argparse.ArgumentParser):
    def error(self, message): raise w.Refused(10)


def main():
    parser = Parser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True, parser_class=Parser)
    p = sub.add_parser('stage')
    p.add_argument('--issuer', required=True); p.add_argument('--client-id', default='anka-setup')
    p.add_argument('--ca-file', required=True, type=Path)
    p.add_argument('--redirect-port', type=int, default=43821)
    p.add_argument('--output', required=True, type=Path)
    p = sub.add_parser('install'); p.add_argument('--source', required=True, type=Path)
    try:
        a = parser.parse_args()
        if a.command == 'stage':
            stage(a.output.absolute(), a.issuer, a.client_id, a.ca_file.resolve(strict=True), a.redirect_port)
        else: install(a.source)
        print('Deployment profile '+('staged' if a.command=='stage' else 'installed')+'. No Keycloak administration or enrollment performed.')
        return 0
    except Exception:
        print('Deployment operation refused. Check prerequisites, ownership and an unused destination; existing files were not overwritten.', file=sys.stderr)
        return 1


if __name__ == '__main__': raise SystemExit(main())
