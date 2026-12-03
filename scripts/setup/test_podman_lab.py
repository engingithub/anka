#!/usr/bin/env python3
"""Local provisioning tests: real crypto, mocked Podman; no Rust or live containers."""
import json
import os
from pathlib import Path
import ssl
import subprocess
import tempfile
import unittest
from unittest.mock import patch
import podman_lab as lab

class Checks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp=tempfile.TemporaryDirectory(prefix='anka browser lab certs ')
        cls.certs=Path(cls.temp.name).resolve();lab.certificates(cls.certs)
    @classmethod
    def tearDownClass(cls):cls.temp.cleanup()
    def setUp(self):
        self.tempdir=tempfile.TemporaryDirectory(prefix='anka browser lab ');self.addCleanup(self.tempdir.cleanup)
        self.root=Path(self.tempdir.name).resolve()/'lab';self.calls=[]
    def fake_run(self,args,**kwargs):
        self.calls.append(args)
        if args[:3]==['podman','image','inspect']:return json.dumps([{'Id':'sha256:'+'1'*64}]).encode()
        return b'{}'
    def certs_copy(self,root):
        for p in self.certs.iterdir():lab.w.write_new(root/p.name,p.read_bytes())
    def prepared(self):
        with patch.object(lab,'run',side_effect=self.fake_run),patch.object(lab,'certificates',side_effect=self.certs_copy):
            lab.prepare(self.root,9444)
        return lab.load(self.root)
    def test_prepare_real_certificates_client_person_and_deployment(self):
        v=self.prepared();self.assertEqual(v['port'],9444)
        r=json.loads((self.root/'import/anka-setup-lab-realm.json').read_bytes());c=r['clients'][0]
        self.assertTrue(c['publicClient'] and c['standardFlowEnabled']);self.assertFalse(c['serviceAccountsEnabled'])
        self.assertEqual(c['attributes']['pkce.code.challenge.method'],'S256')
        self.assertEqual(c['defaultClientScopes'],['basic'])
        self.assertEqual(c['redirectUris'],['http://127.0.0.1:43821/anka/setup/callback'])
        self.assertEqual(r['users'][0]['credentials'][0]['value'],(self.root/'person.secret').read_text())
        self.assertIn('KC_HTTPS_CLIENT_AUTH=none',(self.root/'keycloak.env').read_text())
        self.assertFalse((self.root/'server-certs/ca.key').exists())
        ctx=ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT);ctx.load_verify_locations(cafile=str(self.root/'ca.pem'))
        lab.run(['openssl','verify','-CAfile',str(self.root/'ca.pem'),str(self.root/'server.pem')])
        self.assertTrue(all(p.stat().st_mode&0o077==0 for p in self.root.rglob('*') if p.is_file()))
    def test_existing_state_never_overwritten(self):
        self.prepared();before={p:p.read_bytes() for p in self.root.rglob('*') if p.is_file()}
        with patch.object(lab,'run',side_effect=self.fake_run),self.assertRaises(FileExistsError):lab.prepare(self.root,9444)
        self.assertTrue(all(p.read_bytes()==v for p,v in before.items()))
    def test_changed_import_or_environment_prevents_resume(self):
        self.prepared();p=self.root/'keycloak.env';p.write_bytes(p.read_bytes()+b'KC_HTTP_ENABLED=true\n')
        with self.assertRaises(ValueError):lab.load(self.root)
    def test_foreign_manifest_and_symlinks_rejected(self):
        self.prepared();p=self.root/'lab.json';v=lab.w.strict(p.read_bytes());v['name']='foreign-container';p.write_bytes(lab.w.canonical(v))
        with self.assertRaises(ValueError):lab.load(self.root)
        v['name']='anka-su111-12345678';p.write_bytes(lab.w.canonical(v))
        ca=self.root/'ca.pem';other=self.root/'other-ca';ca.rename(other);ca.symlink_to(other)
        with self.assertRaises(lab.w.Refused):lab.load(self.root)
    def test_foreign_container_refused_without_start_or_delete(self):
        info={'Image':'sha256:'+'1'*64,'Config':{'Labels':{}},'State':{'Status':'exited'}}
        with patch.object(lab.subprocess,'run',return_value=subprocess.CompletedProcess([],0)),patch.object(lab,'run',return_value=json.dumps([info]).encode()) as run:
            with self.assertRaises(ValueError):lab.ensure_container('anka-su111-12345678-server','1'*64,'anka-su111-12345678',[])
            self.assertEqual(run.call_count,1)
    def test_container_creation_keeps_https_loopback_and_persistent_database(self):
        v=self.prepared();calls=[]
        with patch.object(lab,'ensure_resource') as resources,patch.object(lab,'ensure_container',side_effect=lambda *a:calls.append(a)),patch.object(lab,'run',return_value=b''),patch.object(lab,'probe'):
            lab.start(self.root,v)
        self.assertEqual(len(calls),2);self.assertEqual(resources.call_count,2)
        self.assertIn('127.0.0.1:9444:8443',calls[1][3]);self.assertNotIn('-p',calls[0][3])
        self.assertIn(v['name']+'-db:/var/lib/postgresql/data',calls[0][3])
    def test_running_owned_container_is_reused_without_mutation(self):
        name='anka-su111-12345678';info={'Image':'sha256:'+'1'*64,'Config':{'Labels':{lab.LABEL:name}},'State':{'Status':'running'}}
        with patch.object(lab.subprocess,'run',return_value=subprocess.CompletedProcess([],0)),patch.object(lab,'run',return_value=json.dumps([info]).encode()) as run:
            lab.ensure_container(name+'-server','1'*64,name,[]);self.assertEqual(run.call_count,1)
    def test_podman_failure_is_not_resource_absence(self):
        with patch.object(lab.subprocess,'run',return_value=subprocess.CompletedProcess([],125)),patch.object(lab,'run') as run:
            with self.assertRaises(ValueError):lab.ensure_resource('network','name','name')
            run.assert_not_called()

if __name__=='__main__':
    os.umask(0o077);unittest.main(verbosity=2)
