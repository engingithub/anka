#!/usr/bin/env python3
"""Prepare/check existing EP110 identity inputs. Never provisions Keycloak or grants authority."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import secrets
import selectors
import signal
import ssl
import subprocess
import sys
import tempfile
import time

import acceptance as acceptance
from common import Refused, canonical, digest, exact, need, private

kc = acceptance.kc
ROLES = ('initial', 'replacement', 'recovery')
MAX_OUTPUT = 8192
FALSE_FLAGS = ('keycloak_administration', 'provider_started', 'enrollment_authorized',
               'production_registered', 'boot_authorized', 'live_admission')


def report(mode):
    return dict(schema=1, mode=mode, status='rejected', stage='arguments', role=None,
                reason='check_failed', identity_verified=False, checks=[],
                **{key: False for key in FALSE_FLAGS})


class Snapshot:
    def __init__(self):
        self.inputs = kc.Inputs()
        self.marks = {}

    def read(self, path, secret=False, strict=False):
        p = Path(path)
        need(p.is_absolute() and str(p) == str(p.resolve(strict=True)), 'input_path')
        if strict:
            private(str(p))
        data = self.inputs.read(p, private=secret)
        s = os.stat(p, follow_symlinks=False)
        mark = (s.st_dev, s.st_ino, s.st_mode, s.st_uid, s.st_nlink,
                s.st_size, s.st_mtime_ns, s.st_ctime_ns)
        old = self.marks.get(str(p))
        need(old is None or old == (mark, secret, strict), 'input_changed')
        self.marks[str(p)] = (mark, secret, strict)
        return data

    def check(self):
        for path, (_, secret, strict) in list(self.marks.items()):
            self.read(path, secret, strict)
        self.inputs.recheck()


def prepare(q, snapshot):
    subject = snapshot.read(q['subject_file'], True, True).decode('utf-8')
    # A text editor's single final newline is allowed only for this subject file.
    if subject.endswith('\n'):
        subject = subject[:-1]
    kc.text(subject, 256)
    need(not any(ord(c) < 32 for c in subject))
    ca = snapshot.read(q['holder_ca'], True, True)
    entries = {}
    for role in ROLES:
        path = q[role]
        data = snapshot.read(path, True, True)
        entries[role] = dict(config=path, sha256=hashlib.sha256(data).hexdigest())
    return dict(schema=1, profile='ep110-preprovisioned-identity-v1', kind='person',
                subject=subject, holder_ca_file=q['holder_ca'],
                holder_ca_sha256=hashlib.sha256(ca).hexdigest(), identities=entries)


def bundle_check(bundle, snapshot, result, online, minimum):
    clock = kc.Budget(70)
    result.update(stage='bundle', role=None)
    exact(bundle, {'schema', 'profile', 'kind', 'subject', 'identities', 'holder_ca_file', 'holder_ca_sha256'})
    need(type(bundle['schema']) is int and bundle['schema'] == 1
         and bundle['profile'] == 'ep110-preprovisioned-identity-v1' and bundle['kind'] == 'person')
    subject = kc.text(bundle['subject'], 256)
    exact(bundle['identities'], ROLES)
    ca = snapshot.read(bundle['holder_ca_file'], True, True)
    need(hashlib.sha256(ca).hexdigest() == digest(bundle['holder_ca_sha256']))
    selected = {}; scope = None; holders = set()
    # Complete local validation for all roles before making any network request.
    for role in ROLES:
        clock.check()
        result.update(role=role, stage='configuration')
        entry = bundle['identities'][role]; exact(entry, {'config', 'sha256'})
        raw = snapshot.read(entry['config'], True, True)
        need(hashlib.sha256(raw).hexdigest() == digest(entry['sha256']))
        cfg = kc.load_config(entry['config'], kc.Inputs())
        snapshot.check()
        files = {k: snapshot.read(str(v), k in ('token_file', 'holder_key_file', 'introspection_secret_file'))
                 for k, v in cfg.items() if k.endswith('_file')}
        current_scope = tuple(cfg[k] for k in ('issuer', 'audience', 'issuing_client', 'introspection_client')) + (files['ca_file'],)
        need(scope is None or scope == current_scope); scope = current_scope
        result['stage'] = 'holder_key_and_chain'
        cert = files['holder_cert_file'].decode('ascii')
        need(cert.count('-----BEGIN CERTIFICATE-----') == cert.count('-----END CERTIFICATE-----') == 1)
        holder = hashlib.sha256(ssl.PEM_cert_to_DER_cert(cert)).digest()
        need(holder not in holders); holders.add(holder)
        # OpenSSL operates on bounded private copies, never the changing source paths.
        with tempfile.TemporaryDirectory(prefix='ep110-identity-check-') as directory:
            d = Path(directory)
            for name, data in (('holder.pem', files['holder_cert_file']), ('holder.key', files['holder_key_file']),
                               ('holder-ca.pem', ca), ('server-ca.pem', files['ca_file'])):
                (d/name).write_bytes(data); (d/name).chmod(0o600)
            ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
            ctx.load_verify_locations(cafile=str(d/'server-ca.pem'))
            ctx.load_cert_chain(str(d/'holder.pem'), str(d/'holder.key'), password='')
            checked = subprocess.run(['openssl', 'verify', '-purpose', 'sslclient', '-CAfile', str(d/'holder-ca.pem'),
                                      str(d/'holder.pem')], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                     stderr=subprocess.DEVNULL, timeout=5)
            need(checked.returncode == 0)
        result['stage'] = 'token_shape_scope_and_lifetime'
        _, _, claims, _, _ = kc.parse_token(files['token_file'])
        wall, _ = clock.check()
        kc.validate_claims(claims, cfg, wall, kc.b64(holder))
        need(claims['sub'] == subject and claims['exp'] - wall >= minimum)
        # Validate secret encoding locally; never display it or acquire a token.
        kc.text(files['introspection_secret_file'].decode('utf-8'), 4096)
        selected[role] = (entry, cfg, files, holder, claims)
        result['checks'].append(dict(role=role, local='passed', online='not_run'))
    snapshot.check()
    if online:
        for index, role in enumerate(ROLES):
            clock.check()
            result.update(role=role, stage='signature_and_introspection')
            entry, cfg, files, holder, _ = selected[role]
            expected = dict(token=files['token_file'], issuer=cfg['issuer'], audience=cfg['audience'],
                            client=cfg['issuing_client'], subject=subject, holder=holder)
            verified = kc.verify_identity(entry['config'], expected=expected)
            need(verified['active'] is True)
            snapshot.check()
            result['checks'][index]['online'] = 'passed'
    result.update(role=None, stage='final_input_and_lifetime_check')
    snapshot.check()
    for _, cfg, _, holder, claims in selected.values():
        wall, _ = clock.check()
        kc.validate_claims(claims, cfg, wall, kc.b64(holder))
        need(claims['exp'] - wall >= minimum)
    result.update(status='online_checked' if online else 'local_checked', reason=None,
                  identity_verified=online, stage='complete')


def execute(q):
    result = report(q['mode']); snapshot = Snapshot()
    try:
        result['stage'] = 'input_selection'
        if q['mode'] == 'prepare':
            bundle = prepare(q, snapshot)
        else:
            raw = snapshot.read(q['identity'], True, True)
            need(hashlib.sha256(raw).hexdigest() == digest(q['identity_sha256']))
            bundle = kc.strict_json(raw)
        bundle_check(bundle, snapshot, result, q['mode'] == 'online', q['minimum'])
        if q['mode'] == 'prepare':
            result['stage'] = 'exclusive_bundle_write'
            path = Path(q['output'])
            need(path.is_absolute() and path.parent == path.parent.resolve(strict=True))
            parent = path.parent.stat()
            need(parent.st_uid == os.getuid() and not parent.st_mode & 0o077)
            snapshot.check()
            pin = acceptance.a.put(path, bundle)  # O_EXCL: never overwrites input or an earlier bundle.
            fd = os.open(path.parent, os.O_RDONLY)
            try: os.fsync(fd)
            finally: os.close(fd)
            result.update(status='prepared', stage='complete', bundle_sha256=pin)
    except Exception:
        result.update(status='rejected', reason='check_failed', identity_verified=False)
    return result


def worker():
    os.umask(0o077)
    q = kc.strict_json(sys.stdin.buffer.read(16385))
    value = execute(q)
    sys.stdout.buffer.write(canonical(dict(nonce=q['nonce'], result=value)))
    return 0


def supervise(q, seconds=75):
    entry = "import runpy,sys;sys.path.insert(0,sys.argv[1]);sys.exit(runpy.run_path(sys.argv[2])['worker']())"
    command = [sys.executable, '-I', '-B', '-c', entry, str(Path(__file__).resolve().parent), str(Path(__file__).resolve())]
    child = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                             start_new_session=True, close_fds=True,
                             env={'PATH': '/usr/bin:/bin:/usr/sbin:/sbin', 'OPENSSL_CONF': '/dev/null'})
    try:
        end = time.monotonic() + seconds; data = bytearray(); request = canonical(q)
        offset = 0; eof = False
        os.set_blocking(child.stdin.fileno(), False); os.set_blocking(child.stdout.fileno(), False)
        with selectors.DefaultSelector() as selector:
            selector.register(child.stdin, selectors.EVENT_WRITE)
            selector.register(child.stdout, selectors.EVENT_READ)
            while not eof:
                left = end-time.monotonic(); need(left > 0)
                events = selector.select(left); need(events)
                for key, _ in events:
                    try:
                        if key.fileobj is child.stdin:
                            sent = os.write(child.stdin.fileno(), request[offset:]); need(sent > 0)
                            offset += sent
                            if offset == len(request):
                                selector.unregister(child.stdin); child.stdin.close()
                        else:
                            chunk = os.read(child.stdout.fileno(), 4096)
                            if not chunk: eof = True; break
                            data.extend(chunk); need(len(data) <= MAX_OUTPUT)
                    except BlockingIOError:
                        continue
        need(offset == len(request))
        need(child.wait(timeout=max(0.001, end-time.monotonic())) == 0)
        value = kc.strict_json(bytes(data)); exact(value, {'nonce', 'result'})
        need(value['nonce'] == q['nonce']); result = value['result']
        required = set(report(q['mode']))
        if q['mode'] == 'prepare' and result.get('status') == 'prepared': required.add('bundle_sha256')
        exact(result, required)
        need(type(result['schema']) is int and result['schema'] == 1 and result['mode'] == q['mode'])
        need(all(result[k] is False for k in FALSE_FLAGS))
        allowed = {'prepare': 'prepared', 'local': 'local_checked', 'online': 'online_checked'}
        need(result['status'] in ('rejected', allowed[q['mode']]))
        need(result['identity_verified'] is (result['status'] == 'online_checked'))
        need(result['stage'] in ('arguments', 'input_selection', 'bundle', 'configuration',
             'holder_key_and_chain', 'token_shape_scope_and_lifetime', 'signature_and_introspection',
             'final_input_and_lifetime_check', 'exclusive_bundle_write', 'complete'))
        need(result['role'] is None or result['role'] in ROLES)
        need(result['reason'] == ('check_failed' if result['status'] == 'rejected' else None))
        need(type(result['checks']) is list and len(result['checks']) <= 3)
        for index, item in enumerate(result['checks']):
            exact(item, {'role', 'local', 'online'})
            need(item['role'] == ROLES[index] and item['local'] == 'passed'
                 and item['online'] in ('not_run', 'passed'))
            need(q['mode'] == 'online' or item['online'] == 'not_run')
        if result['status'] != 'rejected':
            need(result['stage'] == 'complete' and result['role'] is None and len(result['checks']) == 3)
            need(q['mode'] != 'online' or all(c['online'] == 'passed' for c in result['checks']))
        if 'bundle_sha256' in result: digest(result['bundle_sha256'])
        return result
    except Exception:
        value = report(q['mode']); value.update(stage='supervisor', reason='worker_failed_or_timed_out'); return value
    finally:
        try: os.killpg(child.pid, signal.SIGKILL)
        except ProcessLookupError: pass
        child.wait(); child.stdout.close()
        if not child.stdin.closed: child.stdin.close()


class Parser(argparse.ArgumentParser):
    def error(self, _): raise Refused('arguments')


def main(argv=None):
    os.umask(0o077)
    p = Parser(description=__doc__)
    sub = p.add_subparsers(dest='mode', required=True)
    prepare_parser = sub.add_parser('prepare')
    for name in (*ROLES, 'holder-ca', 'subject-file', 'output'):
        prepare_parser.add_argument('--'+name, required=True)
    for mode in ('local', 'online'):
        s = sub.add_parser(mode); s.add_argument('--identity', required=True); s.add_argument('--identity-sha256', required=True)
    for s in (prepare_parser, *[sub.choices[k] for k in ('local', 'online')]):
        s.add_argument('--minimum-validity', type=int, default=120)
    try:
        args = p.parse_args(argv); q = vars(args); q['minimum'] = q.pop('minimum_validity')
        need(0 <= q['minimum'] <= 3600); q['nonce'] = secrets.token_hex(32)
        for key in (*ROLES, 'holder_ca', 'subject_file', 'output', 'identity'):
            if key in q:
                # Expand shell-relative paths without silently resolving a supplied symlink.
                q[key] = os.path.abspath(q[key]); need(len(q[key]) <= 4096)
        if 'identity_sha256' in q: digest(q['identity_sha256'])
        need(len(canonical(q)) <= 16384)
        result = supervise(q)
    except Exception:
        result = report('unknown'); result['reason'] = 'arguments_rejected'
    print(json.dumps(result, sort_keys=True))
    return 1 if result['status'] == 'rejected' else 0


if __name__ == '__main__':
    raise SystemExit(main())
