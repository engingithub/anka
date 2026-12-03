#!/usr/bin/env python3
"""Acceptance runner mechanics with a local identity fixture, not deployed Keycloak/Rust."""
import copy
import hashlib
import os
from pathlib import Path
import ssl
import sys
import tempfile
import unittest
from unittest.mock import patch
from urllib.parse import parse_qs
from common import *
import acceptance as target
import acceptance_support as a
import test_provider as fixtures

class Checks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with patch.object(sys,'path',[str(a.ROOT/'scripts/keycloak'),*sys.path]):
            cls.kc=fixtures.module(a.ROOT/'scripts/keycloak/test_preflight.py','ep_accept_kc')
        cls.kc.Checks.setUpClass()
        # EP110 selected inputs require canonical paths. macOS temporary paths
        # can use /var while the same directory resolves under /private/var.
        # Normalize only our generated fixture root, never caller-supplied inputs.
        cls.kc.Checks.root=cls.kc.Checks.root.resolve(strict=True)
    @classmethod
    def tearDownClass(cls):cls.kc.Checks.tearDownClass()
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(prefix='ep110 acceptance ');self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name).resolve();self.f=self.kc.Checks();self.f.setUp()
        # Reuse two fixture certificates and mint a third local holder. No realm API.
        extra=self.root/'pki';extra.mkdir(mode=0o700);target.provider_certificates(extra)
        # The third certificate can use its own trusted CA in this local provider fixture.
        holder_ca=self.root/'holder-ca.pem';a.put(holder_ca,(self.f.root/'ca.pem').read_bytes()+(extra/'ca.pem').read_bytes())
        self.bundle=dict(schema=1,profile='ep110-preprovisioned-identity-v1',kind='person',subject='ep110-existing-person',
            holder_ca_file=str(holder_ca),holder_ca_sha256=hashlib.sha256(holder_ca.read_bytes()).hexdigest(),identities={})
        self.tokens={}
        for role,cert,key in [('initial',self.f.root/'holder.pem',self.f.root/'holder.key'),('replacement',self.f.root/'other.pem',self.f.root/'other.key'),('recovery',extra/'reader.pem',extra/'reader.key')]:
            d=self.root/role;d.mkdir(mode=0o700)
            claims=dict(self.f.claims,sub=self.bundle['subject'],cnf={'x5t#S256':self.kc.p.b64(hashlib.sha256(ssl.PEM_cert_to_DER_cert(cert.read_text())).digest())})
            token=self.f.token(claims=claims);self.tokens[token]=dict(claims,active=True,client_id='anka-workload',token_type='Bearer')
            a.put(d/'access.token',token.encode());a.put(d/'introspection.secret',b'fixture-secret')
            c=copy.deepcopy(self.f.config);c.update(ca_file=str(self.f.root/'ca.pem'),holder_cert_file=str(cert),holder_key_file=str(key),token_file=str(d/'access.token'),introspection_secret_file=str(d/'introspection.secret'))
            cfg=d/'config.json';pin=a.put(cfg,c);self.bundle['identities'][role]=dict(config=str(cfg),sha256=pin)
        # Fixture HTTPS server trusts both holder chains; external server config is not touched.
        self.f.server.socket.context.load_verify_locations(str(extra/'ca.pem'))
        def correlate():
            token=parse_qs(self.f.server.requests[-1][2].decode())['token'][0]
            self.f.server.info=self.tokens.get(token,{'active':False})
        self.f.server.callback=correlate
        self.identity=self.root/'identity.json';self.pin=a.put(self.identity,self.bundle)
        self.runtime=self.root/'runtime';a.put(self.runtime,b'fixture runtime, not Rust acceptance');self.runtime.chmod(0o700)
    def test_all_operations_restart_lost_reply_and_revocation_without_admin(self):
        run=self.root/'run';run.mkdir(mode=0o700)
        fixture=target.Fixture(self.identity,self.pin,run,self.runtime)
        fixture.report.update(real_keycloak=False,compiled_rust=False)
        original={p:p.read_bytes() for p in self.root.rglob('*') if p.is_file()}
        def python_boundary(binary,manifest,pin):return a.python_call(manifest,pin,binary)
        try:
            fixture.setup()
            with patch.object(a,'rust_call',side_effect=python_boundary):fixture.cases_run()
            self.assertEqual(len(fixture.report['cases']),14)
            self.assertTrue(all(x['status']=='passed' for x in fixture.report['cases']))
            self.assertTrue(all(p.read_bytes()==data for p,data in original.items()))
            self.assertTrue(all('/admin/' not in r[0] and '/token/introspect' in r[0] for r in self.f.server.requests))
        finally:fixture.stop()
    def test_service_identity_and_mismatched_scope_are_rejected(self):
        self.bundle['kind']='service';path=self.root/'service.json';pin=a.put(path,self.bundle)
        with self.assertRaises(Refused):target.identities(path,pin)
        self.bundle['kind']='person';self.bundle['identities']['recovery']=self.bundle['identities']['initial']
        path=self.root/'duplicate.json';pin=a.put(path,self.bundle)
        with self.assertRaises(Refused):target.identities(path,pin)
    def test_wrong_bundle_pin_fails_before_provider_setup(self):
        with self.assertRaises(Refused):target.identities(self.identity,'11'*32)
        code,out=a.collect([sys.executable,str(Path(target.__file__)), '--credential-do-not-echo'])
        self.assertEqual(code,2);self.assertNotIn(b'credential-do-not-echo',out)
    def test_no_administration_code_or_credentials_in_acceptance_path(self):
        source=Path(target.__file__).read_text()
        for forbidden in ('/admin/realms','admin.secret','lab.request','grant_type=','password='):
            self.assertNotIn(forbidden,source)

if __name__=='__main__':
    os.umask(0o077)
    print('LOCAL IDENTITY FIXTURE: Python boundary only; no deployed Keycloak or Rust run.',flush=True)
    unittest.main(verbosity=2)
