#!/usr/bin/env python3
"""BR110 private worker, embedded in the Rust executable, never JSON authority.

The trusted launcher selects Python and an externally authenticated manifest hash.
The host OS, loader and Python startup are bootstrap trust assumptions. Manifest
pins do not prove their own authenticity or discover transitive dependencies.
No arbitrary commands, admin access, storage writes or attempt consumption.
"""
import hashlib
import json
import os
from pathlib import Path
import re
import ssl
import stat
import struct
import subprocess
import sys
import time
import types

ROLES = ('runtime', 'helpers', 'crypto', 'clocks', 'entropy', 'credentials',
         'local_policy', 'network_tls', 'external_identity', 'artifact_service',
         'attempt_service', 'persistent_recovery')
SUPPLIERS = ('pinned-host-runtime-v1', 'pinned-python-worker-v1', 'pinned-openssl-v1',
             'host-clock-pair-v1', 'host-entropy-v1', 'private-file-credentials-v1',
             'deny-only-local-policy-v1', 'keycloak-https-v1', 'keycloak-client-v1',
             'unsupported-v1', 'unsupported-v1', 'unsupported-v1')
REQUEST_LIMIT = 10000
PAYLOAD_SIZE = 536
MANIFEST_LIMIT = 16384
FILE_LIMIT = 64 * 1024 * 1024
TOTAL_LIMIT = 128 * 1024 * 1024
ZERO = bytes(32)


class Refused(Exception):
    def __init__(self, reason):
        self.reason = reason


def need(ok, reason=1):
    if not ok:
        raise Refused(reason)


def digest(text):
    need(type(text) is str and re.fullmatch('[0-9a-f]{64}', text) is not None)
    raw = bytes.fromhex(text)
    need(raw != ZERO)
    return raw


def integer(value, lo, hi):
    need(type(value) is int and lo <= value <= hi)
    return value


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=True).encode()


def read_file(path, limit, private=False, expected_uid=None):
    """No symlinks/FIFOs, finite reads, exact selected owner, no writable peers."""
    need(type(path) is str and 0 < len(os.fsencode(path)) <= 4096, 2)
    p = Path(path)
    need(p.is_absolute() and str(p) == str(p.resolve()), 2)
    fd = os.open(p, os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW)
    with os.fdopen(fd, 'rb') as f:
        s = os.fstat(f.fileno())
        need(stat.S_ISREG(s.st_mode) and
             (s.st_uid == expected_uid if expected_uid is not None else s.st_uid in (0, os.getuid()))
             and (not private or s.st_uid in (0, os.getuid()))
             and not (s.st_mode & (0o077 if private else 0o022))
             and 0 < s.st_size <= limit, 2)
        h = hashlib.sha256()
        kept = bytearray() if limit <= MANIFEST_LIMIT else None
        total = 0
        while True:
            chunk = f.read(min(1024 * 1024, limit + 1 - total))
            if not chunk:
                break
            total += len(chunk)
            need(total <= limit, 2)
            h.update(chunk)
            if kept is not None:
                kept.extend(chunk)
        end = os.fstat(f.fileno())
        stamp = lambda x: (x.st_dev, x.st_ino, x.st_uid, x.st_mode,
                           x.st_size, x.st_mtime_ns, x.st_ctime_ns)
        need(stamp(s) == stamp(end) and total == s.st_size, 2)
        # Detect rename/replacement of the path during the read as well.
        need(stamp(os.stat(p, follow_symlinks=False)) == stamp(s), 2)
        return h.digest(), stamp(s), bytes(kept) if kept is not None else None


def parse_request(raw):
    need(128 <= len(raw) <= REQUEST_LIMIT and raw[:8] == b'BR110Q1\0')
    kind, owner, incarnation, sequence, started, slot = struct.unpack('<6Q', raw[8:56])
    pin, binding = raw[56:88], raw[88:120]
    need(pin != ZERO and kind in (0, 1, 2, 3))
    if kind == 0:
        need((owner, incarnation, sequence, started, slot) == (0, 0, 0, 0, 0) and binding == ZERO)
    else:
        need(owner > 0 and incarnation > 0 and binding != ZERO and
             ((kind == 3 and slot == 0) or (kind in (1, 2) and 1 <= slot <= 12)))
        if kind == 2:
            need(sequence > 0)
    at = 120
    paths = []
    for _ in range(2):
        need(at + 4 <= len(raw))
        n = int.from_bytes(raw[at:at+4], 'little'); at += 4
        need(0 < n <= 4096 and at + n <= len(raw))
        paths.append(os.fsdecode(raw[at:at+n])); at += n
    need(at == len(raw))
    return {'raw': raw, 'kind': kind, 'slot': slot, 'pin': pin, 'binding': binding,
            'manifest': paths[0], 'runtime': paths[1]}


def load_manifest(q, p):
    sha, stamp, raw = read_file(q['manifest'], MANIFEST_LIMIT, private=True)
    need(sha == q['pin'])
    m = p.strict_json(raw)
    need(set(m) == {'schema', 'installation', 'scope', 'revision', 'platform', 'profile',
                   'clock', 'closure_policy', 'timeout_seconds', 'age_seconds', 'work',
                   'max_reply_bytes', 'files', 'roles', 'identity'})
    need(type(m['schema']) is int and m['schema'] == 1 and m['platform'] == 'hosted'
         and m['profile'] == 'online' and m['clock'] == 'host-monotonic-seconds+unix-seconds'
         and m['closure_policy'] == 'operator-reviewed-host-closure-v1')
    digest(m['installation']); digest(m['scope'])
    integer(m['revision'], 1, 2**64-1)
    integer(m['timeout_seconds'], 1, 300); integer(m['age_seconds'], 1, 300)
    integer(m['work'], 25, 4096); integer(m['max_reply_bytes'], 16384, 65536)
    need(type(m['files']) is list and 1 <= len(m['files']) <= 64)
    files, paths, size, records = {}, set(), 0, []
    for f in m['files']:
        need(type(f) is dict and set(f) == {'id', 'path', 'sha256', 'private', 'uid'})
        need(type(f['id']) is str and re.fullmatch('[a-z][a-z0-9_]{0,63}', f['id']) is not None
             and f['id'] not in files and type(f['private']) is bool and type(f['path']) is str
             and f['path'] not in paths)
        integer(f['uid'], 0, 2**32-1)
        expected = digest(f['sha256'])
        actual, mark, _ = read_file(f['path'], FILE_LIMIT, f['private'], f['uid'])
        need(actual == expected, 2)
        size += mark[4]; need(size <= TOTAL_LIMIT, 2)
        files[f['id']] = f; paths.add(f['path'])
        records.append([f['id'], f['path'], actual.hex(), list(mark)])
    need(type(m['roles']) is list and len(m['roles']) == 12)
    used = set()
    for i, r in enumerate(m['roles']):
        need(type(r) is dict and set(r) == {'role', 'supplier', 'files'} and r['role'] == ROLES[i]
             and r['supplier'] in (SUPPLIERS[i], 'unavailable-v1')
             and type(r['files']) is list and len(r['files']) <= 64
             and all(type(x) is str and x in files for x in r['files'])
             and len(r['files']) == len(set(r['files'])))
        used.update(r['files'])
    need(used == set(files))
    # These actual executables must be members of the selected closure, not just
    # arbitrary files with matching version strings. Resolve platform aliases.
    need('runtime' in files and files['runtime']['path'] == q['runtime'] and
         'runtime' in m['roles'][0]['files'], 2)
    need('python' in files and files['python']['path'] == str(Path(sys.executable).resolve())
         and 'python' in m['roles'][1]['files'], 2)
    if m['roles'][2]['supplier'] == SUPPLIERS[2]:
        need('openssl' in files and Path(files['openssl']['path']).name == 'openssl'
             and 'openssl' in m['roles'][2]['files'], 2)
    identity = m['identity']
    need(identity is None or (type(identity) is dict and
         set(identity) == {'config', 'subject', 'holder_sha256'}))
    if identity is not None:
        need(identity['config'] in files and files[identity['config']]['private'])
        p.text(identity['subject'], 256); digest(identity['holder_sha256'])
        inputs = p.Inputs()
        c = p.load_config(files[identity['config']]['path'], inputs)
        need(m['age_seconds'] <= c['max_observation_age_seconds'])
        for k in c:
            if k.endswith('_file'):
                path = str(c[k])
                need(path in paths, 2)
                f = next(f for f in files.values() if f['path'] == path)
                if k in ('token_file', 'holder_key_file', 'introspection_secret_file'):
                    need(f['private'], 2)
        inputs.recheck()
    # Bind exact canonical manifest AND inode/metadata observations, not a
    # truncated hash. Identical bytes at a replacement inode are a new snapshot.
    binding = hashlib.sha256(b'ANKA-BR110-SNAPSHOT-v1\0' + raw + canonical([list(stamp), records])).digest()
    need(q['binding'] in (ZERO, binding), 2)
    entries = [hashlib.sha256(b'ANKA-BR110-ENTRY-v1\0' + q['pin'] + canonical(r)).digest()
               for r in m['roles']]
    return m, files, binding, entries


def identity_config(m, files, p):
    need(m['identity'] is not None, 3)
    inputs = p.Inputs()
    config = p.load_config(files[m['identity']['config']]['path'], inputs)
    return inputs, config


def tls_context(config):
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    ctx.minimum_version = ssl.TLSVersion.TLSv1_2
    ctx.load_verify_locations(cafile=str(config['ca_file']))
    ctx.load_cert_chain(str(config['holder_cert_file']), str(config['holder_key_file']), password='')
    return ctx


def probe(slot, m, files, p):
    r = m['roles'][slot - 1]
    if r['supplier'] in ('unavailable-v1', 'unsupported-v1'):
        return 2, 3
    if slot in (1, 2):
        # File provenance is relative to the launcher's authenticated complete
        # manifest and trusted OS. No automatic installation/enrollment claim.
        return 1, 0
    if slot == 3:
        exe = files['openssl']['path']
        result = subprocess.run([exe, 'version'], stdin=subprocess.DEVNULL,
                                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                timeout=2, check=False)
        need(result.returncode == 0 and bool(ssl.OPENSSL_VERSION), 2)
    elif slot == 4:
        wall, mono = time.time_ns(), time.monotonic_ns()
        need(wall > 0 and time.get_clock_info('monotonic').monotonic and
             not time.get_clock_info('monotonic').adjustable and
             time.time_ns() >= wall and time.monotonic_ns() >= mono, 5)
    elif slot == 5:
        need(len(os.urandom(32)) == 32, 2)
    elif slot == 6:
        inputs, config = identity_config(m, files, p)
        for k in config:
            if k.endswith('_file'):
                inputs.read(config[k], private=k in ('token_file', 'holder_key_file', 'introspection_secret_file'))
        tls_context(config)  # Actual cert/key pair and CA parsing; no enrollment.
        inputs.recheck()
    elif slot == 7:
        need('local_policy' in files and 'local_policy' in r['files'], 3)
        _, _, raw = read_file(files['local_policy']['path'], MANIFEST_LIMIT, private=True)
        policy = p.strict_json(raw)
        need(set(policy) == {'schema', 'installation', 'scope', 'revision', 'live_admission', 'boot_authorized'}
             and type(policy['schema']) is int and policy['schema'] == 1
             and policy['installation'] == m['installation'] and policy['scope'] == m['scope']
             and type(policy['revision']) is int and policy['revision'] == m['revision']
             and policy['live_admission'] is False and policy['boot_authorized'] is False)
    elif slot == 8:
        inputs, config = identity_config(m, files, p)
        budget = p.Budget(config['timeout_seconds'])
        info = p.https_json(config['issuer'] + '/.well-known/openid-configuration',
                            tls_context(config), budget)
        need(info.get('issuer') == config['issuer'] and
             info.get('jwks_uri') == config['issuer'] + '/protocol/openid-connect/certs' and
             info.get('introspection_endpoint') == config['issuer'] + '/protocol/openid-connect/token/introspect', 4)
        inputs.recheck()
    elif slot == 9:
        inputs, config = identity_config(m, files, p)
        need('openssl' in files, 3)
        # preflight uses the literal openssl command. Bind its lookup to the
        # measured selected executable; inherited PATH/OPENSSL/PYTHON variables
        # are not imported by the Rust supervisor.
        os.environ['PATH'] = str(Path(files['openssl']['path']).parent)
        os.environ['OPENSSL_CONF'] = os.devnull
        token = inputs.read(config['token_file'], private=True, limit=p.JSON_LIMIT)
        v = p.verify_identity(files[m['identity']['config']]['path'], expected={
            'token': token, 'issuer': config['issuer'], 'audience': config['audience'],
            'client': config['issuing_client'], 'subject': m['identity']['subject'],
            'holder': digest(m['identity']['holder_sha256'])})
        need(v['active'] is True, 4)
        inputs.recheck()
    else:
        return 2, 3
    return 1, 0


def response(q, outcome, reason, loaded=None):
    if loaded is None:
        payload = struct.pack('<7Q', outcome, reason, 0, 0, 0, 0, 0) + bytes(480)
    else:
        m, _, binding, entries = loaded
        payload = struct.pack('<7Q', outcome, reason, m['work'], m['timeout_seconds'],
                              m['age_seconds'], m['max_reply_bytes'], m['revision'])
        payload += digest(m['installation']) + digest(m['scope']) + binding + b''.join(entries)
    need(len(payload) == PAYLOAD_SIZE)
    return b'BR110R1\0' + q['raw'] + payload


def execute(raw, p):
    q = parse_request(raw)
    loaded = None
    try:
        loaded = load_manifest(q, p)
        outcome, reason = (1, 0)
        if q['kind'] == 2:
            outcome, reason = probe(q['slot'], loaded[0], loaded[1], p)
        # Recheck even on a negative probe. No fresh timestamp rescues changed
        # inputs. Network/crypto observation has the Rust parent's start time.
        again = load_manifest(dict(q, binding=loaded[2]), p)
        need(again[2:] == loaded[2:], 2)
        return response(q, outcome, reason, loaded)
    except Refused as e:
        return response(q, 0, e.reason)
    except Exception:
        # Includes TLS, crypto, JSON, filesystem and timeout messages. Never echo.
        return response(q, 0, 6)


def main(preflight_source):
    os.umask(0o077)
    p = types.ModuleType('br110_embedded_preflight')
    exec(compile(preflight_source, '<embedded-kc110>', 'exec'), p.__dict__)
    try:
        raw = sys.stdin.buffer.read(REQUEST_LIMIT + 1)
        reply = execute(raw, p)
        sys.stdout.buffer.write(reply)
        sys.stdout.buffer.flush()
        return 0
    except Exception:
        return 1
