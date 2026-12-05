"""SU111 hosted ordinary-client login. No local grant, publication or boot API.

Modules `hosted` and `preflight` are embedded with this module by the Rust launcher.
The only trusted deployment source is the root-installed platform directory.
"""
import fcntl
import hashlib
import hmac
import os
from pathlib import Path
import re
import secrets
import socket
import ssl
import stat
import subprocess
import sys
import tempfile
from urllib.parse import parse_qsl, urlencode, urlsplit

import hosted as w
import preflight as kc

PROFILE = 'anka-setup-oidc-pkce-v1'
BINDING = 'deployment.binding'
CALLBACK = '/anka/setup/callback'
SECONDS = 300


def deployment_directory():
    return Path('/Library/Application Support/Anka64/Deployment' if sys.platform == 'darwin'
                else '/etc/anka64/setup')


def trusted_path(path):
    # This is the authentication of the deployment profile, not its content hash.
    # No runtime CLI/environment option can replace this root or relax ownership.
    w.need(path.is_absolute() and path == path.resolve(strict=True), 11)
    for p in (path, *path.parents):
        s = p.lstat()
        w.need(s.st_uid == 0 and not s.st_mode & 0o022 and not stat.S_ISLNK(s.st_mode), 11)
        if p != path: w.need(stat.S_ISDIR(s.st_mode), 11)


def validate_profile(raw, ca):
    v = kc.strict_json(raw)
    w.need(set(v) == {'schema','profile','issuer','client_id','redirect_port','tls_ca_sha256'}, 11)
    w.need(type(v['schema']) is int and v['schema'] == 1 and v['profile'] == PROFILE, 11)
    issuer = v['issuer']
    w.need(type(issuer) is str and 0 < len(issuer) <= 2048 and issuer.isascii()
           and all(33 <= ord(c) <= 126 for c in issuer), 11)
    u = urlsplit(issuer)
    w.need(u.scheme == 'https' and u.hostname and not u.username and not u.password
           and not u.query and not u.fragment and '%' not in issuer and '\\' not in issuer
           and re.fullmatch(r'[A-Za-z0-9.:-]+', u.netloc) is not None
           and re.fullmatch(r'/realms/[A-Za-z0-9_-]+', u.path) is not None
           and (u.port is None or 1 <= u.port <= 65535), 11)
    w.need(type(v['client_id']) is str and re.fullmatch(r'[A-Za-z0-9_.-]{1,128}', v['client_id']), 11)
    w.need(type(v['redirect_port']) is int and 1024 <= v['redirect_port'] <= 65535, 11)
    w.need(w.valid_digest(v['tls_ca_sha256']) and w.digest(ca) == v['tls_ca_sha256'], 11)
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    context.minimum_version = ssl.TLSVersion.TLSv1_2
    context.load_verify_locations(cadata=ca.decode('ascii'))
    return v, context


class Deployment:
    def __init__(self):
        self.directory = deployment_directory()
        self.saved = {}
        trusted_path(self.directory)
        for name in ('deployment.json', 'ca.pem'):
            p = self.directory/name
            trusted_path(p)
            self.saved[p] = w.read_file(p, False, kc.FILE_LIMIT)
        self.profile, self.context = validate_profile(self.saved[self.directory/'deployment.json'][0],
                                                     self.saved[self.directory/'ca.pem'][0])
        self.digest = w.digest(w.canonical(self.profile))
        self.directory_mark = w.stamp(self.directory.stat())
        self.recheck()

    def recheck(self):
        trusted_path(self.directory)
        w.need(w.stamp(self.directory.stat()) == self.directory_mark, 6)
        for p, saved in self.saved.items():
            trusted_path(p)
            w.need(w.read_file(p, False, kc.FILE_LIMIT) == saved, 6)


def binding_value(value, profile_digest):
    return dict(schema=1, profile_sha256=profile_digest,
                installation_id=value['installation_id'], public_key_sha256=value['public_key_sha256'])


def check_binding(directory, value):
    p = directory/BINDING
    if not p.exists() and not p.is_symlink(): return
    raw, _ = w.read_file(p)
    v = w.strict(raw)
    w.need(type(v.get('schema')) is int and w.valid_digest(v.get('profile_sha256'))
           and v == binding_value(value, v['profile_sha256']), 11)


def bind_deployment(directory, value, deployment):
    raw = w.canonical(binding_value(value, deployment.digest))
    try: w.write_new(directory/BINDING, raw); w.sync_dir(directory)
    except FileExistsError: w.need(w.read_file(directory/BINDING)[0] == raw, 11)


def browser(url, budget):
    # No shell, BROWSER environment command, arbitrary opener, or token on argv.
    opener = Path('/usr/bin/open' if sys.platform == 'darwin' else '/usr/bin/xdg-open')
    trusted_path(opener)
    w.need(os.access(opener, os.X_OK), 12)
    try:
        r = subprocess.run([str(opener), url], stdin=subprocess.DEVNULL,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                           timeout=budget.timeout(), check=False)
    except (OSError, subprocess.TimeoutExpired): raise w.Refused(12) from None
    w.need(r.returncode == 0, 12)
    budget.check()


def authorization_url(p, state, nonce, verifier):
    redirect = 'http://127.0.0.1:' + str(p['redirect_port']) + CALLBACK
    query = dict(client_id=p['client_id'], response_type='code', scope='openid',
                 redirect_uri=redirect, state=state, nonce=nonce, prompt='login', max_age='0',
                 code_challenge=kc.b64(hashlib.sha256(verifier.encode('ascii')).digest()),
                 code_challenge_method='S256')
    return p['issuer']+'/protocol/openid-connect/auth?'+urlencode(query), redirect


def callback(raw, p, state):
    # One bounded HTTP GET, no body, duplicate parameters or request smuggling.
    w.need(len(raw) <= 8192 and raw.endswith(b'\r\n\r\n'), 13)
    lines = raw[:-4].decode('ascii').split('\r\n')
    first = lines.pop(0).split(' ')
    w.need(len(first) == 3 and first[0] == 'GET' and first[2] == 'HTTP/1.1', 13)
    target = urlsplit(first[1])
    w.need(not target.scheme and not target.netloc and not target.fragment and target.path == CALLBACK, 13)
    headers = {}
    for line in lines:
        k, sep, v = line.partition(':')
        w.need(sep and re.fullmatch(r'[A-Za-z0-9-]+', k) and k.lower() not in headers, 13)
        headers[k.lower()] = v.strip()
    w.need(headers.get('host') == '127.0.0.1:'+str(p['redirect_port'])
           and 'transfer-encoding' not in headers and headers.get('content-length','0') == '0', 13)
    pairs = parse_qsl(target.query, keep_blank_values=True, strict_parsing=True, max_num_fields=8)
    q = dict(pairs)
    w.need(len(q) == len(pairs) and set(q) <= {'code','state','iss','session_state','error','error_description'}
           and type(q.get('state')) is str and hmac.compare_digest(q['state'], state), 13)
    # Keycloak authorization-response issuer parameter must remain enabled.
    w.need(q.get('iss') == p['issuer'], 13)
    w.need('error' not in q and 'error_description' not in q, 14)
    code = q.get('code')
    w.need(type(code) is str and re.fullmatch(r'[A-Za-z0-9._~-]{1,2048}', code), 13)
    return code


def receive(listener, p, state, budget):
    while True:
        budget.check()
        listener.settimeout(min(0.25, budget.timeout()))
        try: conn, addr = listener.accept(); break
        except socket.timeout: continue
    with conn:
        w.need(addr[0] == '127.0.0.1', 13)
        raw = bytearray()
        while b'\r\n\r\n' not in raw:
            conn.settimeout(budget.timeout())
            chunk = conn.recv(min(1024, 8193-len(raw)))
            w.need(chunk, 13); raw.extend(chunk)
            w.need(len(raw) <= 8192, 13); budget.check()
        code = callback(bytes(raw), p, state)
        # Never echo parameters, error text, subject or tokens into the browser.
        body = b'Anka64 received the sign-in response. Return to the terminal. Enrollment is not complete.'
        conn.sendall(b'HTTP/1.1 200 OK\r\nContent-Type: text/plain\r\nCache-Control: no-store\r\n'
                     b'Referrer-Policy: no-referrer\r\nConnection: close\r\nContent-Length: '+
                     str(len(body)).encode()+b'\r\n\r\n'+body)
        return code


def verify_id(response, p, nonce, budget, tool, context):
    # A login ID token is not a KC110 access-token/holder observation.
    w.need(type(response.get('id_token')) is str and type(response.get('access_token')) is str
           and response.get('token_type') == 'Bearer', 15)
    access = response['access_token']
    w.need(0 < len(access) <= kc.JSON_LIMIT and access.isascii(), 15)
    _, header, claims, signing, signature = kc.parse_token(response['id_token'].encode('ascii'))
    def claims_check():
        now, _ = budget.check()
        w.need(claims.get('iss') == p['issuer'] and kc.audiences(claims.get('aud')) == {p['client_id']}
               and claims.get('azp', p['client_id']) == p['client_id']
               and claims.get('nonce') == nonce, 15)
        kc.text(claims.get('sub'), 256)
        issued, expiry, auth = [kc.uint(claims.get(k)) for k in ('iat','exp','auth_time')]
        w.need(issued <= now < expiry and issued < expiry and auth <= issued
               and auth >= budget.login_started_wall and issued >= budget.login_started_wall
               and kc.uint(claims.get('nbf', issued)) <= now, 15)
        if 'at_hash' in claims:
            w.need(claims['at_hash'] == kc.b64(hashlib.sha256(access.encode('ascii')).digest()[:16]), 15)
    claims_check()
    jwks = kc.https_json(p['issuer']+'/protocol/openid-connect/certs', context, budget)
    pem, size = kc.rsa_key(jwks, header['kid'])
    w.need(len(signature) == size, 15)
    budget.spend()
    # Only public verification material reaches temporary files; token claims go
    # over stdin to OpenSSL, not through argv or a file. No credential is persisted.
    with tempfile.TemporaryDirectory(prefix='anka-login-') as name:
        root = Path(name).resolve()
        w.write_new(root/'issuer.pem', pem); w.write_new(root/'signature', signature)
        r = subprocess.run([str(tool), 'dgst','-sha256','-verify',str(root/'issuer.pem'),
                            '-signature',str(root/'signature')], input=signing,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                           env={'PATH':'/usr/bin:/bin','OPENSSL_CONF':'/dev/null'},
                           timeout=budget.timeout(), check=False)
        w.need(r.returncode == 0, 15)
    claims_check()
    return claims_check


def login(directory, runtime_hash, tool, continuation=None):
    budget = kc.Budget(SECONDS)
    budget.login_started_wall, budget.login_started_tick = budget.check()
    # No local mutation/browser/network on missing, malformed or untrusted profile.
    try: deployment = Deployment()
    except (OSError, ValueError, UnicodeError, kc.Denied): raise w.Refused(11) from None
    p = deployment.profile
    if continuation is not None:continuation.preflight(deployment,directory,runtime_hash,tool)
    _, value = w.prepare(directory, runtime_hash, tool)
    fd = os.open(directory, os.O_RDONLY | os.O_NOFOLLOW)
    try:
        try: fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError: raise w.Refused(16) from None
        held = w.private_dir(directory)
        w.need(held == (os.fstat(fd).st_dev, os.fstat(fd).st_ino), 6)
        bind_deployment(directory, value, deployment)
        value = w.inspect(directory, runtime_hash, tool)
        saved = {f.name: w.read_file(f) for f in directory.iterdir()}
        def remember(name):
            w.need(name not in saved, 6)
            saved[name] = w.read_file(directory/name)
        def recheck():
            deployment.recheck(); budget.check()
            w.need(w.private_dir(directory) == held and
                   set(x.name for x in directory.iterdir()) == set(saved), 6)
            for f, old in saved.items(): w.need(w.read_file(directory/f) == old, 6)
        state, nonce, verifier = (secrets.token_urlsafe(32) for _ in range(3))
        if continuation is not None:
            nonce = continuation.begin(directory,value,deployment,budget,tool,recheck,remember)
        url, redirect = authorization_url(p, state, nonce, verifier)
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as listener:
            # Reuse a completed connection's TIME_WAIT, never an active listener.
            listener.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            listener.bind(('127.0.0.1', p['redirect_port'])); listener.listen(1)
            recheck(); browser(url, budget)
            code = receive(listener, p, state, budget)
        recheck()
        if continuation is not None:
            continuation.authorization_ready()
            recheck()
        body = urlencode(dict(grant_type='authorization_code', client_id=p['client_id'],
                              code=code, redirect_uri=redirect, code_verifier=verifier)).encode('ascii')
        observed = budget.check()[1]
        response = kc.https_json(p['issuer']+'/protocol/openid-connect/token', deployment.context,
                                budget, body, {'Content-Type':'application/x-www-form-urlencoded'})
        final_claims = verify_id(response, p, nonce, budget, tool, deployment.context)
        def final_check():
            recheck(); final_claims()
            if continuation is not None: w.need(budget.check()[1] < observed+5, 18)
        final_check()
        if continuation is not None:
            claims = kc.parse_token(response['id_token'].encode('ascii'))[2]
            continuation.finish(response,claims,final_check)
            final_check()
        return value, final_check
    finally:
        os.close(fd)
        # Interpreter exits after one request. No token/subject/nonce is returned,
        # stored in the installation draft, or supplied to enrollment authority.
