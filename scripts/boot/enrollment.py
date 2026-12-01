#!/usr/bin/env python3
"""IE110 private candidate observer. Embedded with BR110/KC110 in Rust.

Produces file/custody/identity observations, NEVER enrollment authority. There
are no public approval, journal, CAS, restore or fake-provider fields. The selected
Python/OS and external pin authentication are trusted-launcher prerequisites.
"""
import hashlib
import os
from pathlib import Path
import struct
import sys
import types

LIMIT = 10000
PAYLOAD = 840
ZERO = bytes(32)
FIELDS = ('installation', 'revision', 'root', 'issuer', 'trust', 'credential',
          'policy', 'bundle', 'person', 'platform')
DIGESTS = ('installation', 'root', 'issuer', 'trust', 'credential', 'policy', 'bundle', 'person')
OPS = {'enroll': 1, 'rotate-credential': 2, 'rotate-trust': 3, 'recover-credential': 4}


def require(ok):
    if not ok:
        raise ValueError('candidate_rejected')


def identity_handle(issuer, subject=None):
    parts = [issuer] if subject is None else [issuer, subject]
    # Length-prefix complete strings; no separator ambiguity or truncated hash.
    raw = b'ANKA-IE110-ISSUER-v1\0' if subject is None else b'ANKA-IE110-PERSON-v1\0'
    for x in parts:
        b = x.encode('utf-8'); raw += len(b).to_bytes(4, 'little') + b
    return hashlib.sha256(raw).hexdigest()


def request(raw):
    require(144 < len(raw) <= LIMIT and raw[:8] == b'IE110Q1\0')
    kind, owner, incarnation, query = struct.unpack('<4Q', raw[8:40])
    session, pin, binding = raw[40:72], raw[72:104], raw[104:136]
    require(pin != ZERO and kind in (0, 1))
    require((kind == 0 and owner == incarnation == query == 0 and session == binding == ZERO) or
            (kind == 1 and min(owner, incarnation, query) > 0 and session != ZERO and binding != ZERO))
    at, paths = 136, []
    for _ in range(2):
        require(at+4 <= len(raw))
        n = int.from_bytes(raw[at:at+4], 'little'); at += 4
        require(0 < n <= 4096 and at+n <= len(raw))
        paths.append(os.fsdecode(raw[at:at+n])); at += n
    require(at == len(raw))
    return dict(raw=raw, kind=kind, pin=pin, binding=binding, candidate=paths[0], runtime=paths[1])


def record(r, br):
    require(type(r) is dict and set(r) == set(FIELDS))
    for name in DIGESTS:
        br.digest(r[name])
    br.integer(r['revision'], 1, 2**64-1)
    require(type(r['platform']) is int and r['platform'] == 1)


def shape(m, br):
    n, b = m['candidate'], m['baseline']
    record(n, br)
    op = m['operation']
    require(type(op) is str and op in OPS)
    if op == 'enroll':
        require(b is None and n['revision'] == 1 and n['root'] == m['bootstrap'])
        return
    record(b, br)
    require(b['revision'] < 2**64-1 and n['revision'] == b['revision']+1 and n['bundle'] != b['bundle'])
    require(all(b[k] == n[k] for k in ('installation', 'person', 'platform')))
    if op == 'rotate-trust':
        require(b['trust'] != n['trust'] and b['credential'] == n['credential'])
    else:
        require(b['credential'] != n['credential'] and
                all(b[k] == n[k] for k in ('root', 'issuer', 'trust', 'policy')))


def load(q, br, p):
    sha, stamp, raw = br.read_file(q['candidate'], br.MANIFEST_LIMIT, True)
    require(sha == q['pin'])
    m = p.strict_json(raw)
    require(type(m) is dict and set(m) == {'schema', 'operation', 'bootstrap', 'provider',
            'transaction', 'baseline', 'candidate', 'readiness_manifest', 'readiness_sha256'})
    require(type(m['schema']) is int and m['schema'] == 1)
    for name in ('bootstrap', 'provider', 'transaction', 'readiness_sha256'):
        br.digest(m[name])
    shape(m, br)
    bq = dict(manifest=m['readiness_manifest'], pin=br.digest(m['readiness_sha256']),
              runtime=q['runtime'], binding=ZERO)
    loaded = br.load_manifest(bq, p)
    inventory, files, binding, entries = loaded
    require(inventory['age_seconds'] <= 5 and inventory['installation'] == m['candidate']['installation'] and
            m['candidate']['bundle'] == m['readiness_sha256'])
    require(len(q['raw']) + 8 + PAYLOAD <= inventory['max_reply_bytes'])
    complete = hashlib.sha256(b'ANKA-IE110-INPUT-v1\0' + raw + br.canonical(list(stamp)) + binding).digest()
    require(q['binding'] in (ZERO, complete))
    return m, loaded, complete, len(raw)


def observe(value, br, p):
    m, loaded, _, _ = value
    inv, files, _, _ = loaded
    if inv['identity'] is None:
        return 2, 7  # Missing identity observation, not an enrollment outcome.
    inputs, config = br.identity_config(inv, files, p)
    n = m['candidate']
    require(n['issuer'] == identity_handle(config['issuer']) and
            n['person'] == identity_handle(config['issuer'], inv['identity']['subject']) and
            n['credential'] == inv['identity']['holder_sha256'])
    ca = next(f for f in files.values() if f['path'] == str(config['ca_file']))
    require(n['trust'] == ca['sha256'] and 'local_policy' in files and files['local_policy']['private'] and
            n['policy'] == files['local_policy']['sha256'])
    # Real keypair/CA, deny-only local policy and ordinary-client identity checks.
    # This confirms possession/custody observations, not local enrollment rights.
    for slot in (6, 7, 9):
        outcome, reason = br.probe(slot, inv, files, p)
        if outcome != 1:
            return 0, 4
    inputs.recheck()
    return 2, 3  # Authentication/entitlement and independent current-record providers absent.


def response(q, outcome, reason, value=None):
    if value is None:
        body = struct.pack('<2Q', outcome, reason) + bytes(PAYLOAD-16)
    else:
        m, loaded, binding, size = value
        inv = loaded[0]
        body = struct.pack('<9Q', outcome, reason, inv['work'], inv['timeout_seconds'],
                           inv['age_seconds'], inv['max_reply_bytes'], OPS[m['operation']],
                           int(m['baseline'] is not None), size)
        body += b''.join(br_digest for br_digest in (
            bytes.fromhex(m['candidate']['installation']), bytes.fromhex(m['bootstrap']),
            bytes.fromhex(m['candidate']['issuer']), bytes.fromhex(m['provider']),
            bytes.fromhex(m['transaction']), q['pin'], binding))
        # Encoding uses already checked fixed-width digests; no input strings echo
        # outside the private request echo required by the parent.
        for r in (m['baseline'], m['candidate']):
            body += bytes(272) if r is None else struct.pack('<2Q',r['revision'],r['platform']) + b''.join(bytes.fromhex(r[n]) for n in DIGESTS)
    require(len(body) == PAYLOAD)
    return b'IE110R1\0' + q['raw'] + body


def execute(raw, br, p):
    q = request(raw)
    try:
        value = load(q, br, p)
        outcome, reason = (1, 0) if q['kind'] == 0 else observe(value, br, p)
        again = load(dict(q, binding=value[2]), br, p)
        require(again == value)
        return response(q, outcome, reason, value)
    except Exception:
        return response(q, 0, 1)  # Never echo paths, token bytes or child errors.


def main(readiness_source, preflight_source):
    os.umask(0o077)
    try:
        br = types.ModuleType('ie110_embedded_readiness')
        p = types.ModuleType('ie110_embedded_preflight')
        exec(compile(readiness_source, '<embedded-br110>', 'exec'), br.__dict__)
        exec(compile(preflight_source, '<embedded-kc110>', 'exec'), p.__dict__)
        raw = sys.stdin.buffer.read(LIMIT+1)
        sys.stdout.buffer.write(execute(raw, br, p)); sys.stdout.buffer.flush()
        return 0
    except Exception:
        return 1
