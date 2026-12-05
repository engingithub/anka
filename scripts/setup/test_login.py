#!/usr/bin/env python3
"""Actual local TLS/RSA/code exchange/callback tests; no deployed Keycloak or Rust."""
import copy
import hashlib
import json
import os
from pathlib import Path
import socket
import ssl
import struct
import subprocess
import sys
import threading
import time
import unittest
from unittest.mock import patch
from urllib.parse import parse_qs, urlencode, urlsplit
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'keycloak'))
import preflight as kc
import test_preflight as identity_fixture
import test_setup as setup_fixture
import hosted as w
import login as target
import deployment


class Checks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        setup_fixture.Checks.setUpClass.__func__(cls)
        config=Path(cls.temp.name).resolve()/'requests.cnf'
        config.write_bytes(w.CSR_CONFIG);config.chmod(0o600)
        original_run=identity_fixture.lab.run
        def fixture_command(argv, **kwargs):
            if len(argv)>1 and argv[1]=='req' and '-config' not in argv:
                argv=[*argv,'-config',str(config)]
            return original_run(argv, **kwargs)
        with patch.object(identity_fixture.lab,'run',side_effect=fixture_command):
            identity_fixture.Checks.setUpClass()
        cls.f = identity_fixture.Checks()
        cls.f.server.socket.context.verify_mode = ssl.CERT_NONE
    @classmethod
    def tearDownClass(cls):
        identity_fixture.Checks.tearDownClass()
        setup_fixture.Checks.tearDownClass.__func__(cls)
    setUp = setup_fixture.Checks.setUp
    wire = setup_fixture.Checks.wire
    prepare = setup_fixture.Checks.prepare
    snapshot = setup_fixture.Checks.snapshot

    def init_login(self):
        self.f.setUp()
        self.deployment = self.root/'deployment'; self.deployment.mkdir(mode=0o700)
        ca=(self.f.root/'ca.pem').read_bytes()
        self.profile=dict(schema=1,profile=target.PROFILE,issuer=self.f.config['issuer'],client_id='anka-setup',
                          redirect_port=self.port(),tls_ca_sha256=w.digest(ca))
        w.write_new(self.deployment/'deployment.json',w.canonical(self.profile)); w.write_new(self.deployment/'ca.pem',ca)
        self.callbacks=[];self.threads=[];self.change_claims={};self.callback_change={};self.response_change={};self.mutate=None
        self.request_count=0
        def ordinary_files(path):
            self.assertEqual(path,path.resolve(strict=True))
            self.assertFalse(path.stat().st_mode&0o022)
        for obj,name,replacement in ((target,'deployment_directory',lambda:self.deployment),
                                     (target,'trusted_path',ordinary_files), (target,'browser',self.fake_browser)):
            p=patch.object(obj,name,side_effect=replacement);p.start();self.addCleanup(p.stop)
        self.f.server.callback=self.exchange
        self.addCleanup(lambda:[t.join(4) for t in self.threads])

    @staticmethod
    def port():
        with socket.socket() as s:s.bind(('127.0.0.1',0));return s.getsockname()[1]

    def fake_browser(self,url,budget):
        self.auth=parse_qs(urlsplit(url).query)
        self.assertEqual(self.auth['scope'],['openid']);self.assertEqual(self.auth['code_challenge_method'],['S256'])
        self.assertNotIn('client_secret',self.auth)
        now=int(time.time())
        claims=dict(iss=self.profile['issuer'],sub='existing-person',aud=self.profile['client_id'],
                    azp=self.profile['client_id'],nonce=self.auth['nonce'][0],iat=now,exp=now+120,auth_time=now,
                    at_hash=kc.b64(hashlib.sha256(b'ephemeral-access').digest()[:16]))
        claims.update(self.change_claims)
        self.token=self.f.token(claims=claims)
        self.f.server.info=dict(id_token=self.token,access_token='ephemeral-access',token_type='Bearer',
                                refresh_token='ephemeral-refresh')
        self.f.server.info.update(self.response_change)
        q=dict(code='single-use-code',state=self.auth['state'][0],iss=self.profile['issuer']);q.update(self.callback_change)
        raw=('GET '+target.CALLBACK+'?'+urlencode(q)+' HTTP/1.1\r\nHost: 127.0.0.1:'+str(self.profile['redirect_port'])+'\r\n\r\n').encode()
        def send():
            try:
                with socket.create_connection(('127.0.0.1',self.profile['redirect_port']),timeout=3) as c:
                    c.sendall(raw);self.callbacks.append(c.recv(4096))
            except (ConnectionResetError, OSError):pass
        t=threading.Thread(target=send,daemon=True);self.threads.append(t);t.start()

    def exchange(self):
        self.request_count+=1
        path,auth,body,peer=self.f.server.requests[-1]
        self.assertEqual(path,urlsplit(self.profile['issuer']).path+'/protocol/openid-connect/token')
        self.assertIsNone(auth); self.assertIsNone(peer)
        q=parse_qs(body.decode())
        self.assertEqual(set(q),{'grant_type','client_id','code','redirect_uri','code_verifier'})
        self.assertEqual(q['code'],['single-use-code']);self.assertEqual(q['redirect_uri'],self.auth['redirect_uri'])
        self.assertEqual(kc.b64(hashlib.sha256(q['code_verifier'][0].encode()).digest()),self.auth['code_challenge'][0])
        if self.mutate:self.mutate()

    def run_login(self): return w.execute(self.wire(2))

    def test_real_tls_pkce_signature_and_tokens_never_persist_or_return(self):
        self.init_login();r=self.run_login();self.assertEqual(r[:2],(4,0));self.assertEqual(self.request_count,1)
        self.assertEqual(set(self.snapshot()),{*w.FILES,'installation.json','deployment.binding'})
        for data,_ in self.snapshot().values():
            for secret in (self.token.encode(),b'ephemeral-access',b'ephemeral-refresh',b'existing-person'):self.assertNotIn(secret,data)
        self.assertNotIn(b'existing-person',r[2]);self.assertTrue(all(w.strict((self.directory/'installation.json').read_bytes())[k] is False for k in w.FLAGS))
        before=self.snapshot();self.assertEqual(w.execute(self.wire(1))[:2],(3,0));self.assertEqual(self.snapshot(),before)

    def test_missing_deployment_no_state_browser_or_network(self):
        with patch.object(target,'deployment_directory',return_value=self.root/'absent'),patch.object(target,'browser') as browser:
            self.assertEqual(self.run_login()[0],0);browser.assert_not_called();self.assertFalse(self.directory.exists())

    def test_production_trust_requires_root_ownership_and_safe_ancestors(self):
        with patch.object(Path,'resolve',lambda p,strict=False:p),patch.object(Path,'lstat') as s:
            for uid,mode in ((os.getuid() or 501,0o100644),(0,0o100664),(0,0o120777)):
                s.return_value=type('S',(),{'st_uid':uid,'st_mode':mode})()
                with self.assertRaises(w.Refused):target.trusted_path(Path('/a/profile'))

    def test_profile_rejects_unknown_fields_bad_urls_bool_ports_and_ca_substitution(self):
        self.init_login();p=self.deployment/'deployment.json';original=p.read_bytes()
        for changes in ({'schema':True},{'extra':1},{'issuer':'http://localhost/realms/a'}, {'issuer':'https://user@host/realms/a'},
                        {'issuer':'https://host/realms/a?next=evil'},{'issuer':'https://host/realms/a\n'},
                        {'redirect_port':True},{'tls_ca_sha256':'1'*64},{'client_id':'bad\nclient'}):
            p.write_bytes(w.canonical(dict(self.profile,**changes)));self.assertEqual(self.run_login()[0],0);self.assertFalse(self.directory.exists())
        p.write_bytes(original[:-1]+b',"schema":1}');self.assertEqual(self.run_login()[0],0)

    def test_profile_pin_prevents_silent_switch(self):
        self.init_login();self.assertEqual(self.run_login()[0],4);before=self.snapshot()
        self.profile['client_id']='other-client';(self.deployment/'deployment.json').write_bytes(w.canonical(self.profile))
        self.assertEqual(self.run_login()[:2],(0,11));self.assertEqual(self.snapshot(),before)

    def test_wrong_state_issuer_and_error_never_exchange_code(self):
        self.init_login()
        for change in ({'state':'wrong'},{'iss':'https://foreign.invalid/realms/x'},{'error':'access_denied'}):
            self.callback_change=change;self.assertEqual(self.run_login()[0],0)
        self.assertEqual(self.request_count,0)

    def test_claims_nonce_audience_issuer_times_and_signature_fail_closed(self):
        self.init_login()
        for change in ({'nonce':'wrong'},{'aud':'other'},{'iss':'https://other/realms/x'},{'azp':'other'},
                       {'iat':True},{'exp':int(time.time())},{'nbf':int(time.time())+999},{'auth_time':0},{'at_hash':'wrong'}):
            with self.subTest(change=change):
                self.change_claims=change;self.assertEqual(self.run_login()[0],0)
        self.change_claims={}
        def corrupt():
            parts=self.f.server.info['id_token'].split('.');sig=bytearray(kc.unb64(parts[-1]));sig[0]^=1;parts[-1]=kc.b64(sig)
            self.f.server.info['id_token']='.'.join(parts)
        self.mutate=corrupt;self.assertEqual(self.run_login()[:2],(0,15))

    def test_profile_same_bytes_replacement_during_token_exchange_rejects(self):
        self.init_login()
        def mutate():
            p=self.deployment/'deployment.json';other=self.deployment/'new';w.write_new(other,p.read_bytes());os.replace(other,p)
        self.mutate=mutate;self.assertEqual(self.run_login()[:2],(0,6))

    def test_machine_replacement_during_token_exchange_rejects(self):
        self.init_login()
        def mutate():
            p=self.directory/'machine.csr';other=self.directory/'new';w.write_new(other,p.read_bytes());os.replace(other,p)
        self.mutate=mutate;self.assertEqual(self.run_login()[:2],(0,6))

    def test_http_redirect_outage_oversize_and_malformed_rejected(self):
        self.init_login()
        for mode in ('redirect','outage','oversized','malformed','duplicate','compressed'):
            self.f.server.mode=mode;self.assertEqual(self.run_login()[0],0)

    def test_wrong_tls_root_fails_without_code_disclosure(self):
        self.init_login();ca=(self.f.root/'holder.pem').read_bytes()
        (self.deployment/'ca.pem').write_bytes(ca);self.profile['tls_ca_sha256']=w.digest(ca)
        (self.deployment/'deployment.json').write_bytes(w.canonical(self.profile))
        self.assertEqual(self.run_login()[0],0);self.assertEqual(self.request_count,0)

    def test_browser_failure_preserves_identity_and_can_retry_fresh_login(self):
        self.init_login();self.prepare();key=(self.directory/'machine.key').read_bytes()
        with patch.object(target,'browser',side_effect=w.Refused(12)):self.assertEqual(self.run_login()[:2],(0,12))
        self.assertEqual(self.run_login()[0],4);self.assertEqual((self.directory/'machine.key').read_bytes(),key)

    def test_busy_loopback_port_fails_without_browser_or_exchange(self):
        self.init_login()
        with socket.socket() as s,patch.object(target,'browser') as browser:
            s.bind(('127.0.0.1',self.profile['redirect_port']));s.listen(1)
            self.assertEqual(self.run_login()[0],0);browser.assert_not_called()
        self.assertEqual(self.request_count,0)

    def test_callback_parser_rejects_duplicate_state_body_and_foreign_host(self):
        self.init_login();q=urlencode(dict(code='code',state='good',iss=self.profile['issuer']))
        good=('GET '+target.CALLBACK+'?'+q+' HTTP/1.1\r\nHost: 127.0.0.1:'+str(self.profile['redirect_port'])+'\r\n\r\n').encode()
        self.assertEqual(target.callback(good,self.profile,'good'),'code')
        for bad in (good+b'tail',good.replace(b' HTTP',b'&state=good HTTP'),good.replace(b'127.0.0.1',b'evil.test'),
                    good.replace(b'GET ',b'POST '),good.replace(b'\r\n\r\n',b'\r\nContent-Length: 1\r\n\r\n'),good[:-1]):
            with self.assertRaises((w.Refused,ValueError)):target.callback(bad,self.profile,'good')

    def test_deadline_and_clock_rollback_stop_login(self):
        self.init_login()
        with patch.object(target,'SECONDS',0):self.assertEqual(self.run_login()[0],0)
        b=kc.Budget(5,wall=lambda:10,mono=lambda:10);b.wall_fn=lambda:9
        with self.assertRaises(kc.Denied):b.check()
        b=kc.Budget(5,wall=lambda:10,mono=lambda:10);b.mono_fn=lambda:15
        with self.assertRaises(kc.Denied):b.check()

    def test_embedded_worker_loads_sources_and_rejects_arbitrary_profile_argument(self):
        base=Path(__file__).resolve().parent
        argv=[sys.executable,'-I','-B','-c',(base/'bootstrap.py').read_text(),'--source-text-v1']
        for p in (base.parent/'keycloak/preflight.py',base/'hosted.py',base/'login.py',base/'issuance.py',base/'credential.py',base/'enrollment.py',base.parent/'enrollment_provider/common.py',base/'local_permit.py',base/'checkpoint.py',base/'publication.py',base/'handoff.py',base/'holder_login.py',base/'enrollment_pipe.py'):argv.append(p.read_text())
        r=subprocess.run(argv,input=self.wire(),capture_output=True,timeout=60)
        self.assertEqual(r.returncode,0,r.stderr);self.assertEqual(struct.unpack('<Q',r.stdout[8+len(self.wire()):][:8]),(1,))
        self.assertEqual(r.stderr,b'')
        r=subprocess.run(argv+['untrusted-profile'],input=self.wire(2),capture_output=True,timeout=5)
        self.assertNotEqual(r.returncode,0);self.assertEqual(r.stdout,b'')

    def test_callback_wait_uses_original_deadline(self):
        with socket.socket() as listener:
            listener.bind(('127.0.0.1',0));listener.listen(1)
            b=kc.Budget(0.05)
            with self.assertRaises(kc.Denied):target.receive(listener,{},'state',b)

    def test_parallel_login_cannot_use_same_installation(self):
        import select
        self.init_login();self.prepare()
        program="import fcntl,os,sys; fd=os.open(sys.argv[1],os.O_RDONLY); fcntl.flock(fd,fcntl.LOCK_EX); print('ready',flush=True); sys.stdin.buffer.read(1)"
        child=subprocess.Popen([sys.executable,'-I','-c',program,str(self.directory)],
                               stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL)
        try:
            self.assertTrue(select.select([child.stdout],[],[],5)[0])
            self.assertEqual(child.stdout.readline(),b'ready\n')
            with patch.object(target,'browser') as browser:
                self.assertEqual(self.run_login()[:2],(0,16));browser.assert_not_called()
        finally:
            child.kill();child.wait();child.stdin.close();child.stdout.close()

    def test_operator_install_copies_reviewed_bytes_and_refuses_overwrite(self):
        self.init_login();out=self.root/'installed'
        # Test installation mechanics without changing the host's root deployment.
        with patch.object(os,'geteuid',return_value=0),patch.object(target,'deployment_directory',return_value=out):
            deployment.install(self.deployment)
            saved={p.name:p.read_bytes() for p in out.iterdir()}
            self.assertEqual(set(saved),{'deployment.json','ca.pem'})
            self.assertTrue(all(p.stat().st_mode&0o777==0o644 for p in out.iterdir()))
            with self.assertRaises(FileExistsError):deployment.install(self.deployment)
            self.assertEqual(saved,{p.name:p.read_bytes() for p in out.iterdir()})

    def test_operator_stage_is_exclusive_and_does_not_contact_keycloak(self):
        self.init_login();out=self.root/'bundle';ca=self.deployment/'ca.pem'
        deployment.stage(out,self.profile['issuer'],'anka-setup',ca,self.profile['redirect_port'])
        self.assertEqual(target.validate_profile((out/'deployment.json').read_bytes(),(out/'ca.pem').read_bytes())[0],self.profile)
        before={p.name:p.read_bytes() for p in out.iterdir()}
        with self.assertRaises(FileExistsError):deployment.stage(out,self.profile['issuer'],'anka-setup',ca,43821)
        self.assertEqual(before,{p.name:p.read_bytes() for p in out.iterdir()});self.assertEqual(self.request_count,0)


if __name__=='__main__':
    os.umask(0o077);unittest.main(verbosity=2)
