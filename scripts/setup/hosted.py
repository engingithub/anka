"""SU110 hosted installation preparation; embedded in anka, never enrollment authority.

Creates one machine key/CSR and a private deny-only draft. Explicit mode 2 invokes
SU111 browser login; preparation/status remain offline. No provider mutation,
certificate issuance, boot attempt or guest execution.
"""
import hashlib
import json
import os
from pathlib import Path
import secrets
import stat
import struct
import subprocess
import sys

HANDOFF_CONSUMER = None  # Filled only by the embedded private duplex entry.
QMAGIC = b'SU110Q1\0'
RMAGIC = b'SU110R1\0'
LIMIT = 16384
MAX_FILE = 64 * 1024 * 1024
FILES = ('machine.key', 'machine.pub', 'machine.csr')
FLAGS = ('enrolled', 'boot_authorized', 'attempt_consumed', 'live_admission')
# LibreSSL requires a nonempty distinguished-name section even with -subj.
# Feed this trusted constant through stdin, never a machine-wide config file.
CSR_CONFIG = b'[req]\ndistinguished_name=setup_dn\n[setup_dn]\nCN=Anka64\n'


class Refused(Exception):
    def __init__(self, reason): self.reason = reason


def need(ok, reason=2):
    if not ok: raise Refused(reason)


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=True).encode('ascii')


def strict(raw):
    def pairs(items):
        value = {}
        for k, v in items:
            need(k not in value); value[k] = v
        return value
    try:
        value = json.loads(raw, object_pairs_hook=pairs)
        need(type(value) is dict and canonical(value) == raw)
        return value
    except (ValueError, UnicodeError, RecursionError): raise Refused(2) from None


def stamp(s):
    return (s.st_dev, s.st_ino, s.st_mode, s.st_uid, s.st_nlink, s.st_size, s.st_mtime_ns, s.st_ctime_ns)


def read_file(path, private=True, limit=LIMIT):
    need(path.is_absolute() and path == path.resolve(strict=True), 1)
    fd = os.open(path, os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW)
    try:
        s = os.fstat(fd)
        need(stat.S_ISREG(s.st_mode) and s.st_uid in (os.getuid(), 0)
             and not s.st_mode & (0o077 if private else 0o022)
             and (not private or (s.st_uid == os.getuid() and s.st_nlink == 1))
             and 0 < s.st_size <= limit, 9)
        data = bytearray()
        while len(data) <= limit:
            chunk = os.read(fd, min(65536, limit + 1 - len(data)))
            if not chunk: break
            data.extend(chunk)
        need(len(data) == s.st_size and stamp(s) == stamp(os.fstat(fd)), 6)
        need(stamp(s) == stamp(os.stat(path, follow_symlinks=False)), 6)
        return bytes(data), stamp(s)
    finally: os.close(fd)


def digest(data): return hashlib.sha256(data).hexdigest()


def valid_digest(value):
    return type(value) is str and len(value) == 64 and value != '0'*64 and all(c in '0123456789abcdef' for c in value)


def sync_dir(path):
    fd = os.open(path, os.O_RDONLY)
    try: os.fsync(fd)
    finally: os.close(fd)


def write_new(path, data):
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, 'wb') as f:
        f.write(data); f.flush(); os.fsync(f.fileno())


def private_dir(path):
    need(path.is_absolute() and path == path.resolve(strict=True), 1)
    s = os.stat(path, follow_symlinks=False)
    need(stat.S_ISDIR(s.st_mode) and s.st_uid == os.getuid() and not s.st_mode & 0o077, 1)
    return s.st_dev, s.st_ino


def directory_parents(path):
    # Only the invoking user's trusted home/tree is eligible. Never chmod existing
    # directories or silently follow symlinks. Newly needed directories are private.
    parent = path.parent
    if not parent.exists(): directory_parents(parent); parent.mkdir(mode=0o700); sync_dir(parent.parent)
    need(parent == parent.resolve(strict=True), 1)
    s = parent.stat()
    need(stat.S_ISDIR(s.st_mode) and s.st_uid in (0, os.getuid()) and not s.st_mode & 0o022, 1)


def openssl(tool, args, data=None):
    try:
        result = subprocess.run([str(tool), *args], input=data, stdout=subprocess.PIPE,
                                stderr=subprocess.PIPE, timeout=20, check=False,
                                env={'PATH':'/usr/bin:/bin:/usr/sbin:/sbin', 'OPENSSL_CONF':'/dev/null'},
                                close_fds=True)
        need(result.returncode == 0 and len(result.stdout) <= LIMIT and len(result.stderr) <= LIMIT, 5)
        if args[0] == 'req' and '-verify' in args:
            # LibreSSL can return zero after printing 'verify failure'. Require
            # affirmative signature verification, not merely successful parsing.
            # OpenSSL 3 uses stdout; LibreSSL uses stderr. This invocation is
            # verification-only, so the other channel must be empty.
            channels = result.stdout.strip(), result.stderr.strip()
            markers = (b'verify OK', b'Certificate request self-signature verify OK')
            need(any(channels in ((marker,b''),(b'',marker)) for marker in markers), 5)
        return result.stdout
    except subprocess.TimeoutExpired: raise Refused(5) from None


def dependencies(runtime, tool):
    need(sys.version_info >= (3, 9), 4)
    runtime_bytes, runtime_stamp = read_file(runtime, False, MAX_FILE)
    tool_bytes, tool_stamp = read_file(tool, False, MAX_FILE)
    need(os.access(tool, os.X_OK), 4)
    openssl(tool, ['version'])
    return digest(runtime_bytes), runtime_stamp, digest(tool_bytes), tool_stamp


def inspect(directory, runtime_hash, tool):
    held = private_dir(directory)
    # A pending marker is never proof of a complete or uncommitted operation.
    need(not (directory/'setup.pending').exists(), 3)
    names = set(p.name for p in directory.iterdir())
    # Retained boot attempts are diagnostic journals, never setup authority.
    attempts={name for name in names if name.startswith('boot-') and valid_digest(name[5:])}
    need(len(attempts)<=4096,2)
    for name in attempts:
        d=directory/name;private_dir(d)
        need({p.name for p in d.iterdir()} in ({'intent.json'},{'intent.json','consumed.json'}),2)
        for p in d.iterdir():strict(read_file(p)[0])
    names-=attempts
    need({'installation.json', *FILES} <= names and names <= {'installation.json', *FILES, 'deployment.binding', 'issuance.intent', 'holder.candidate', 'enrollment.intent','enrollment.receipt','enrollment.inventory'}, 2)
    raw, mark = read_file(directory/'installation.json')
    value = strict(raw)
    need(set(value) == {'schema','profile','installation_id','state','runtime_sha256','public_key_sha256','files',*FLAGS})
    need(type(value['schema']) is int and value['schema'] == 1 and value['profile'] == 'anka-hosted-setup-v1')
    need(value['state'] == 'prepared_not_enrolled' and all(value[k] is False for k in FLAGS))
    need(all(valid_digest(value[k]) for k in ('installation_id','runtime_sha256','public_key_sha256')))
    need(value['runtime_sha256'] == runtime_hash, 8)
    need(type(value['files']) is dict and set(value['files']) == set(FILES))
    captured = {}
    for name in FILES:
        data, signature = read_file(directory/name)
        need(valid_digest(value['files'][name]) and digest(data) == value['files'][name])
        captured[name] = (data, signature)
    pub = openssl(tool, ['pkey','-in',str(directory/'machine.key'),'-pubout','-outform','DER'])
    need(pub == captured['machine.pub'][0] and digest(pub) == value['public_key_sha256'], 5)
    openssl(tool, ['req','-in',str(directory/'machine.csr'),'-verify','-noout'])
    csr_pub = openssl(tool, ['req','-in',str(directory/'machine.csr'),'-noout','-pubkey'])
    csr_der = openssl(tool, ['pkey','-pubin','-outform','DER'], csr_pub)
    need(csr_der == pub, 5)
    for name, saved in captured.items(): need(read_file(directory/name) == saved, 6)
    need(read_file(directory/'installation.json') == (raw, mark) and private_dir(directory) == held, 6)
    if 'deployment.binding' in names:
        from login import check_binding
        check_binding(directory, value)
    if names & {'issuance.intent','holder.candidate','enrollment.intent','enrollment.receipt','enrollment.inventory'}:
        from enrollment import inspect_extra
        inspect_extra(directory,value)
    return value


def prepare(directory, runtime_hash, tool):
    directory_parents(directory)
    try: directory.mkdir(mode=0o700)
    except FileExistsError: return 2, inspect(directory, runtime_hash, tool)
    held = private_dir(directory); sync_dir(directory.parent)
    installation = secrets.token_hex(32)
    write_new(directory/'setup.pending', canonical(dict(schema=1, installation_id=installation)))
    sync_dir(directory)
    # A failed or killed process retains the private draft. Repeated setup never
    # regenerates, overwrites, deletes or resumes an uncertain key operation.
    openssl(tool, ['genpkey','-algorithm','RSA','-pkeyopt','rsa_keygen_bits:3072',
                   '-out',str(directory/'machine.key')])
    key, _ = read_file(directory/'machine.key')
    pub = openssl(tool, ['pkey','-in',str(directory/'machine.key'),'-pubout','-outform','DER'])
    csr = openssl(tool, ['req','-new','-batch','-sha256','-config','/dev/stdin',
                         '-key',str(directory/'machine.key'),'-subj','/CN='+installation], CSR_CONFIG)
    write_new(directory/'machine.pub', pub); write_new(directory/'machine.csr', csr)
    # OpenSSL's output file also needs an explicit durability flush.
    fd = os.open(directory/'machine.key', os.O_RDONLY | os.O_NOFOLLOW)
    try: os.fsync(fd)
    finally: os.close(fd)
    value = dict(schema=1, profile='anka-hosted-setup-v1', installation_id=installation,
                 state='prepared_not_enrolled', runtime_sha256=runtime_hash,
                 public_key_sha256=digest(pub), files={name:digest(data) for name,data in zip(FILES,(key,pub,csr))},
                 **{flag:False for flag in FLAGS})
    need(private_dir(directory) == held, 6)
    write_new(directory/'installation.json', canonical(value)); sync_dir(directory)
    (directory/'setup.pending').unlink(); sync_dir(directory)
    return 1, inspect(directory, runtime_hash, tool)


def request(raw):
    need(45 <= len(raw) <= 10000 and raw[:8] == QMAGIC and any(raw[8:40]), 10)
    mode = raw[40]; need(mode in (0,1,2,3,4,5), 10)
    offset = 41; paths = []
    for _ in range(3):
        need(offset+4 <= len(raw), 10); n = int.from_bytes(raw[offset:offset+4], 'little'); offset += 4
        need(0 < n <= 4096 and offset+n <= len(raw), 10)
        text = os.fsdecode(raw[offset:offset+n]); offset += n
        need('\0' not in text and Path(text).is_absolute(), 10); paths.append(Path(text))
    need(offset == len(raw), 10)
    return mode, *paths


def execute(raw):
    try:
        mode, directory, runtime, tool = request(raw)
        runtime_hash, rs, tool_hash, ts = dependencies(runtime, tool)
        final_check = None
        if mode == 5:
            from holder_login import run
            value, final_check, status = run(directory,runtime_hash,tool,runtime,HANDOFF_CONSUMER)
        elif mode in (3,4):
            from enrollment import run
            value, final_check, status = run(directory,runtime_hash,tool,mode==4)
        elif mode == 2:
            from login import login
            value, final_check = login(directory, runtime_hash, tool); status = 4
        elif mode == 1: status, value = 3, inspect(directory, runtime_hash, tool)
        else: status, value = prepare(directory, runtime_hash, tool)
        rb, rmark = read_file(runtime, False, MAX_FILE); tb, tmark = read_file(tool, False, MAX_FILE)
        need((digest(rb), rmark, digest(tb), tmark) == (runtime_hash, rs, tool_hash, ts), 6)
        if final_check is not None: final_check()
        return status, 0, bytes.fromhex(value['installation_id']) + bytes.fromhex(value['public_key_sha256']) + bytes.fromhex(runtime_hash)
    except Refused as error: return 0, error.reason, bytes(96)
    except Exception: return 0, 7, bytes(96)


def main():
    os.umask(0o077)
    raw = sys.stdin.buffer.read(LIMIT+1)
    try: request(raw)
    except Exception: return 1
    status, reason, fields = execute(raw)
    sys.stdout.buffer.write(RMAGIC + raw + struct.pack('<2Q', status, reason) + fields)
    return 0


if __name__ == '__main__': raise SystemExit(main())
