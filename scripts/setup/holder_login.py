"""SU113 concrete ordinary-client PKCE supplier and phase-zero consumer.
Code authorization precedes issuance; redemption uses the exact new certificate.
No admin API, refresh-token use, token file or saved-candidate continuation.
"""
import hashlib
from pathlib import Path
import secrets
import socket
import ssl
import tempfile
from urllib.parse import urlencode
import hosted as w
import login
import preflight as kc
import issuance as s
import handoff as h

PROFILE = 'su113-holder-code-v1'

class Supplier:
    def __init__(self):
        self.prepared = False; self.used = False
        self.code = self.verifier = None
    def configure(self, route):
        self.route = route
        path = route.root/'holder-login.json'; login.trusted_path(path)
        saved = w.read_file(path, False, s.LIMIT); p = s.decode(saved[0])
        s.exact(p, {'schema', 'profile', 'client_id', 'redirect_port'})
        w.need(type(p['schema']) is int and p['schema'] == 1 and p['profile'] == PROFILE, 17)
        self.profile = dict(route.deployment.profile, client_id=p['client_id'], redirect_port=p['redirect_port'])
        login.validate_profile(w.canonical(self.profile), route.deployment.saved[route.deployment.directory/'ca.pem'][0])
        w.need(p['client_id'] == route.profile['issuing_client'] and
               p['client_id'] != route.deployment.profile['client_id'], 17)
        route.saved[path] = saved; route.recheck()
    def prepare(self, source):
        w.need(not self.prepared and not self.used, 18); self.prepared = True
        self.source = source; self.plan_base = s.encode(source.base); self.binding = s.encode(source.owner)
        self.budget = h._Budget(source.clock)
        self.budget.login_started_wall = source.budget.login_started_wall
        self.check()
        state, salt, self.verifier = (secrets.token_urlsafe(32) for _ in range(3))
        self.nonce = w.digest(s.encode(dict(domain='SU113-holder-login-v1', base=source.base,
                                           binding=source.owner, salt=salt)))
        p = self.profile; self.redirect = 'http://127.0.0.1:'+str(p['redirect_port'])+login.CALLBACK
        # Existing SSO only. No interactive fallback, refresh or deadline reset.
        q = dict(client_id=p['client_id'], response_type='code', scope='openid',
                 redirect_uri=self.redirect, state=state, nonce=self.nonce, prompt='none', max_age=str(login.SECONDS),
                 code_challenge=kc.b64(hashlib.sha256(self.verifier.encode('ascii')).digest()),
                 code_challenge_method='S256')
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as listener:
            listener.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            listener.bind(('127.0.0.1', p['redirect_port'])); listener.listen(1)
            self.budget.spend(); self.check()
            login.browser(p['issuer']+'/protocol/openid-connect/auth?'+urlencode(q), self.budget)
            self.code = login.receive(listener, p, state, self.budget)
        self.check()
    def check(self):
        self.budget.check(); self.route.recheck(); self.source.recheck()
        w.need(s.encode(self.source.base) == self.plan_base and s.encode(self.source.owner) == self.binding, 18)
    def __call__(self, certificate, plan, binding, budget):
        w.need(self.prepared and not self.used, 18); self.used = True
        code, verifier = self.code, self.verifier
        self.code = self.verifier = None  # Terminal even on transport failure.
        self.check()
        w.need(code is not None and verifier is not None and budget._source is self.source.clock and
               s.encode(binding) == self.binding and plan == self.source.plan, 18)
        with tempfile.TemporaryDirectory(prefix='anka-holder-code-') as tmp:
            path = Path(tmp).resolve()/'holder.pem'; w.write_new(path, certificate)
            ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT); ctx.minimum_version = ssl.TLSVersion.TLSv1_2
            ctx.load_verify_locations(cadata=self.route.ca.decode('ascii'))
            ctx.load_cert_chain(str(path), str(self.source.directory/'machine.key'), password='')
            self.check(); budget.spend()
            body = urlencode(dict(grant_type='authorization_code', client_id=self.profile['client_id'],
                                  code=code, code_verifier=verifier, redirect_uri=self.redirect)).encode('ascii')
            response = kc.https_json(self.profile['issuer']+'/protocol/openid-connect/token', ctx, budget,
                                    body, {'Content-Type':'application/x-www-form-urlencoded'})
            self.check()
            final = login.verify_id(response, self.profile, self.nonce, self.budget, self.source.tool, ctx)
            final(); self.check()
            claims = kc.parse_token(response['id_token'].encode('ascii'))[2]
            w.need(s.person(claims['iss'], claims['sub']) == plan['person'], 17)
            token = response['access_token'].encode('ascii')
            holder = kc.b64(hashlib.sha256(ssl.PEM_cert_to_DER_cert(certificate.decode('ascii'))).digest())
            kc.validate_claims(kc.parse_token(token)[2], self.route.profile, budget.check()[0], holder)
            return token
    def close(self):
        self.used = True; self.code = self.verifier = None

class Consumer:
    """Fixed non-authorizing phase-zero inspection, not a grant or publisher."""
    def __init__(self): self.used = False; self.checked = False
    def __call__(self, proposal):
        w.need(not self.used and type(proposal) is h.Proposal, 18); self.used = True
        view = proposal.inspect()
        w.need(view['phase'] == 'open' and view['intent']['operation'] == 'enroll' and
               view['intent']['baseline'] is None and view['intent']['candidate']['revision'] == 1 and
               view['intent']['candidate']['bundle'] == w.digest(s.encode(view['bundle'])) and
               view['config']['snapshot'] == view['intent']['candidate']['bundle'], 17)
        self.checked = True
        # No retained proposal, permission, journal or provider effect.

class Adapter(h.Adapter):
    def __init__(self, runtime, consumer=None): super().__init__(Supplier(), Consumer() if consumer is None else consumer, runtime=runtime)
    def preflight(self, *args):
        super().preflight(*args); self.supplier.configure(self.route)
    def authorization_ready(self, source): self.supplier.prepare(source)
    def close(self): self.supplier.close()

def run(directory, runtime_hash, tool, runtime, consumer=None):
    import enrollment
    adapter = Adapter(runtime, consumer); continuation = enrollment.Continuation(handoff=adapter)
    try:
        value, check = login.login(directory, runtime_hash, tool, continuation)
        w.need(adapter.used and adapter.consumer.checked, 18)
        return value, continuation.recheck, 12 if getattr(adapter.consumer,'published',False) else 11 if getattr(adapter.consumer,'checkpoint_checked',False) else 10 if getattr(adapter.consumer,'permit_checked',False) else 9
    finally: adapter.close()
