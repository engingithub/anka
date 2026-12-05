#!/usr/bin/env python3
"""Actual identity/issuer/mTLS/provider/SQLite/file composition; Python Rust-peer model."""
import copy
import os
from pathlib import Path
import socket
import ssl
import struct
import threading
import unittest
from unittest.mock import patch
import test_checkpoint as fixture
import publication as target
import publication_operator as operator
import hosted as w
import issuance as s
import enrollment_pipe as pipe

def verifier_identity(tool,root,name='setup-verifier'):
    """Private test identity; CSR creation is independent of host OpenSSL config."""
    cert=root/(name+'.pem');key=root/(name+'.key');csr=root/(name+'.csr')
    if not cert.exists():
        # hosted.openssl intentionally sets OPENSSL_CONF=/dev/null. LibreSSL
        # still needs a nonempty distinguished-name section with -subj.
        w.openssl(tool,['req','-new','-batch','-sha256','-config','/dev/stdin',
            '-newkey','rsa:2048','-nodes','-subj','/CN=setup-verifier',
            '-keyout',str(key),'-out',str(csr)],w.CSR_CONFIG)
        key.chmod(0o600);csr.chmod(0o600)
        w.openssl(tool,['x509','-req','-in',str(csr),'-CA',str(root/'ca.pem'),
            '-CAkey',str(root/'ca.key'),'-set_serial','901','-days','7','-sha256',
            '-extfile',str(root/'holder.ext'),'-out',str(cert)])
        cert.chmod(0o600)
    return cert.resolve(strict=True),key.resolve(strict=True)

class Checks(fixture.Checks):
    def configure_provider(self,p):
        p=super().configure_provider(p)
        self.verifier_cert,self.verifier_key=verifier_identity(self.tool,self.f.root)
        p['verifier']=w.digest(ssl.PEM_cert_to_DER_cert(self.verifier_cert.read_text()));return p
    def setUp(self):
        super().setUp();self.pub_stage=self.root/'publication-stage'
        operator.stage(self.pub_stage,self.directory,self.tool,self.verifier_cert,self.verifier_key,self.provider_ca,self.service.address[1])
        with patch.object(os,'geteuid',return_value=0):operator.install(self.pub_stage,self.directory,self.tool)
        self.before_commit=None;self.after_staged=None;self.final_change=None
    def provider_state(self):
        db=fixture.provider_store.Store(self.db,self.cfg)
        try:return db.load()
        finally:db.close()
    def run_publication(self):
        worker,parent=socket.socketpair();worker.settimeout(8);parent.settimeout(8)
        nonce=bytes([42])*32;errors=[]
        def read(n):
            raw=b''
            while len(raw)<n:
                part=parent.recv(n-len(raw))
                if not part:raise EOFError()
                raw+=part
            return raw
        def packet():return read(struct.unpack('<I',read(4))[0])
        def answer(tag,data,charge):
            work=struct.unpack_from('<Q',data,64)[0]
            raw=tag+data+struct.pack('<Q',work-charge)
            parent.sendall(struct.pack('<I',len(raw))+raw)
        def peer():
            try:
                first=packet();self.packets.append(first);self.assertEqual(len(first),888);answer(b'SH113A1\0',first,1)
                second=packet();self.packets.append(second);self.assertEqual(len(second),936)
                if self.after_staged:self.after_staged()
                answer(b'SH116S1\0',second,2)
                third=packet();self.packets.append(third);self.assertEqual(len(third),936)
                if self.final_change:third=self.final_change(third)
                answer(b'SH116C1\0',third,1);parent.shutdown(socket.SHUT_WR)
            except (EOFError,OSError):pass
            except BaseException as e:errors.append(e)
            finally:parent.close()
        t=threading.Thread(target=peer,daemon=True);t.start()
        self.consumer=pipe.Consumer(nonce,worker.fileno(),worker.fileno())
        try:
            with patch.object(w,'HANDOFF_CONSUMER',self.consumer):result=self.registered()
        finally:worker.close();t.join(9)
        self.assertFalse(t.is_alive());self.assertEqual(errors,[]);return result
    def test_publication_verifier_csr_uses_explicit_config(self):
        original=w.openssl;requests=[]
        def require_config(tool,args,data=None):
            if args[0]=='req' and '-new' in args:
                self.assertIn('-batch',args);self.assertIn('-sha256',args)
                self.assertEqual(args[args.index('-config')+1],'/dev/stdin')
                self.assertEqual(data,w.CSR_CONFIG);requests.append(tuple(args))
            return original(tool,args,data)
        with patch.object(w,'openssl',side_effect=require_config):
            cert,key=verifier_identity(self.tool,self.f.root,'explicit-config-verifier')
        self.assertEqual(len(requests),1)
        w.openssl(self.tool,['req','-verify','-noout','-in',str(self.f.root/'explicit-config-verifier.csr')])
        context=ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
        context.load_cert_chain(str(cert),str(key),password='')
        self.assertEqual(key.stat().st_mode&0o777,0o600)

    def test_publication_real_composed_commit_and_inventory(self):
        result=self.run_publication();self.assertEqual(result[:2],(12,0),result)
        state=self.provider_state();self.assertEqual(state['slot']['status'],'committed')
        receipt=s.decode((self.directory/target.RECEIPT).read_bytes());self.assertEqual(receipt['record'],state['record'])
        self.assertEqual(state['boot'],0);self.assertEqual(state['attempts'],0)
        self.assertTrue(self.consumer.published);self.assertEqual(len(self.packets),3)
        inv=s.decode((self.directory/target.INVENTORY).read_bytes());self.assertEqual(inv['record'],state['record'])
        self.assertEqual(self.events.count('login_browser'),1)
        for raw,_ in self.snapshot().values():self.assertNotIn(self.held_access.encode(),raw)
        before=self.provider_state();self.assertEqual(self.registered()[0],0);self.assertEqual(self.provider_state(),before)

    def test_publication_bad_final_private_echo_never_claims_success(self):
        self.final_change=lambda raw:raw[:-1]+bytes([raw[-1]^1])
        self.assertEqual(self.run_publication()[0],0)
        self.assertEqual(self.provider_state()['slot']['status'],'committed')
        self.assertFalse(self.consumer.published)
    def test_publication_revocation_before_reservation_has_no_effect(self):
        def revoke():
            db=fixture.provider_store.Store(self.db,self.cfg)
            try:
                state=db.load();result=db.apply(dict(action='revoke',body=dict(expected_version=state['version'])),self.cfg['roots'][self.cfg['selection']['bootstrap']],now=__import__('time').time_ns()//1000000000)
                self.assertEqual(result['status'],'revoked')
            finally:db.close()
        self.after_staged=revoke
        self.assertEqual(self.run_publication()[0],0)
        self.assertIsNone(self.provider_state()['record'])
    def test_publication_replaced_input_after_staging_never_commits(self):
        self.after_staged=lambda:(self.directory/'machine.pub').write_bytes(b'changed')
        self.assertEqual(self.run_publication()[0],0)
        self.assertIsNone(self.provider_state()['record'])

if __name__=='__main__':
    os.umask(0o077)
    suite=unittest.TestSuite(Checks(n) for n in unittest.defaultTestLoader.getTestCaseNames(Checks) if n.startswith('test_publication_'))
    raise SystemExit(not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful())
