"""SU112 shared bounded wire and exact action validation. No public report is authority."""
import hashlib
import socket
import ssl
import struct
import time
from pathlib import Path
import hosted as w
import preflight as kc

LIMIT = 65536
MAX = 2**63-1
PROFILE = 'anka-setup-issuer-v1'
PLAN = {'schema','selection','operation','transaction','installation','person','key','csr','draft','platform','baseline','certificate_until','bytes'}
BINDING = {'owner','incarnation','query','nonce'}


def exact(v, keys): w.need(type(v) is dict and set(v) == set(keys), 17)
def uint(v): w.need(type(v) is int and 0 < v <= MAX, 17); return v
def hashed(v): w.need(w.valid_digest(v), 17); return v
def encode(v):
    raw = w.canonical(v); w.need(len(raw) <= LIMIT, 17); return raw

def decode(raw):
    w.need(0 < len(raw) <= LIMIT, 17)
    v = kc.strict_json(raw); w.need(encode(v) == raw, 17); return v

def binding(v):
    exact(v, BINDING)
    for x in v.values(): hashed(x)
    return v

def plan(v):
    exact(v, PLAN)
    w.need(type(v['schema']) is int and v['schema'] == 1 and
           type(v['operation']) is int and v['operation'] == 1 and v['platform'] == 'hosted' and v['baseline'] == 'empty', 17)
    uint(v['certificate_until']);uint(v['bytes']);w.need(v['bytes'] <= LIMIT,17)
    for k in PLAN-{'schema','operation','platform','baseline','certificate_until','bytes'}: hashed(v[k])
    return v

def person(issuer, subject): return w.digest(encode({'issuer':issuer,'subject':subject}))
def nonce(base, owner): return w.digest(encode({'domain':'SU112-login-v1','base':base,'binding':binding(owner)}))
def proof_message(q): return encode({'domain':'SU112-custody-v1','request':q})


class Clock:
    def __init__(self, seconds=300, wall=time.time, mono=time.monotonic):
        self.budget = kc.Budget(seconds, wall, mono)
        self.work = 64
    def check(self): return self.budget.check()
    def spend(self):
        w.need(self.work > 0, 18); self.work -= 1
        return self.check()
    def timeout(self): return self.budget.timeout()


def receive(sock, clock):
    def take(n):
        data = bytearray()
        while len(data) < n:
            clock.spend(); sock.settimeout(clock.timeout())
            chunk = sock.recv(n-len(data)); w.need(chunk, 17); data.extend(chunk)
        return bytes(data)
    size = struct.unpack('!I', take(4))[0]; w.need(0 < size <= LIMIT, 17)
    return decode(take(size))


def send(sock, value, clock):
    raw = encode(value); data = memoryview(struct.pack('!I',len(raw))+raw)
    while data:
        clock.spend(); sock.settimeout(clock.timeout())
        n = sock.send(data); w.need(n > 0, 17); data = data[n:]


def profile(v, ca):
    exact(v, {'schema','profile','host','port','tls_ca_sha256','server_sha256',
              'credential_ca_sha256','identity_profile','epoch','policy','provider'})
    w.need(type(v['schema']) is int and v['schema'] == 1 and v['profile'] == PROFILE, 17)
    # The first hosted reference transport is literal localhost; remote deployment
    # selection remains an explicit later profile, never an arbitrary URL override.
    w.need(v['host'] == '127.0.0.1' and type(v['port']) is int and 1024 <= v['port'] <= 65535, 17)
    for k in ('tls_ca_sha256','server_sha256','credential_ca_sha256','identity_profile','policy','provider'): hashed(v[k])
    uint(v['epoch']); w.need(w.digest(ca) == v['tls_ca_sha256'], 17)
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    context.minimum_version = ssl.TLSVersion.TLSv1_2
    context.load_verify_locations(cadata=ca.decode('ascii'))
    return context


def exchange(selected, q, clock):
    selected.recheck(); clock.spend()
    with socket.create_connection((selected.value['host'],selected.value['port']), timeout=clock.timeout()) as raw:
        with selected.context.wrap_socket(raw,server_hostname='localhost') as conn:
            w.need(w.digest(conn.getpeercert(binary_form=True)) == selected.value['server_sha256'], 17)
            send(conn,q,clock)
            r = receive(conn,clock)
            # One length-delimited response and a clean TLS application EOF. No
            # connection reuse or appended second reply can masquerade as success.
            conn.settimeout(clock.timeout()); w.need(conn.recv(1) == b'', 17)
    selected.recheck(); clock.check()
    exact(r, {'schema','request','status','outcome','certificate'})
    w.need(type(r['schema']) is int and r['schema'] == 1 and r['request'] == w.digest(encode(q)), 17)
    w.need(r['status'] == 'ok', 18)
    return r
