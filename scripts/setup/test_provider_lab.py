#!/usr/bin/env python3
"""Actual reference provider PKI/config/store preparation; no deployed Keycloak or Rust."""
import argparse
import os
from pathlib import Path
import ssl
import subprocess
import sys
import unittest
from unittest.mock import patch
import test_login as fixture
import hosted as w
import issuer
import provider_lab as target

class Checks(unittest.TestCase):
    setUpClass=classmethod(fixture.Checks.setUpClass.__func__)
    tearDownClass=classmethod(fixture.Checks.tearDownClass.__func__)
    init_login=fixture.Checks.init_login
    prepare=fixture.Checks.prepare
    wire=fixture.Checks.wire
    port=staticmethod(fixture.Checks.port)
    fake_browser=fixture.Checks.fake_browser
    exchange=fixture.Checks.exchange
    def setUp(self):
        fixture.Checks.setUp(self);self.init_login();self.prepare();self.patch.stop()
        old=os.umask(0o077);self.addCleanup(os.umask,old)
        self.subject=self.root/'subject';w.write_new(self.subject,b'existing-person')
        self.dest=self.root/'reference provider'
        self.before={p.name:p.read_bytes() for p in self.directory.iterdir()}
    def run_prepare(self):return target.prepare(self.dest,self.directory,self.subject,self.tool)
    def test_real_profile_certificates_distinct_roles_empty_store_and_issuer_pin(self):
        profile=self.run_prepare();cfg=target.ep.configuration(target.ep.parse(w.read_file(profile)[0]))
        self.assertEqual(cfg['selection']['installation'],w.strict(self.before['installation.json'])['installation_id'])
        issuer_handle=target.ie.identity_handle(self.profile['issuer']);person=target.ie.identity_handle(self.profile['issuer'],'existing-person')
        self.assertEqual(cfg['people'],{person:{'issuer':issuer_handle,'kind':'person'}})
        for name,key in [('server','endpoint'),('verifier','verifier'),('reader','reader')]:
            pin=w.digest(ssl.PEM_cert_to_DER_cert((self.dest/(name+'.pem')).read_text()))
            self.assertEqual(pin,cfg['selection'][key] if key=='endpoint' else cfg[key])
        db=target.ProviderStore(self.dest/'authority.db',cfg)
        try:self.assertIsNone(db.load()['record']);self.assertIsNone(db.load()['grant'])
        finally:db.close()
        lab=w.strict(w.read_file(self.dest/'lab.json')[0]);self.assertFalse(lab['independent_retention']);self.assertFalse(lab['enrolled'])
        self.assertFalse((self.dest/'provision.pending').exists())
        self.assertEqual(self.before,{p.name:p.read_bytes() for p in self.directory.iterdir()})
        self.assertEqual(self.request_count,0)
        for p in self.dest.iterdir():self.assertEqual(p.stat().st_mode&0o077,0)
        args=argparse.Namespace(openssl=str(self.tool),deployment=str(self.deployment),installation=str(self.directory),
            subject_file=str(self.subject),provider_profile=str(profile),directory=str(self.root/'issuer'),port=self.port())
        issuer.provision(args)
        self.assertEqual(issuer.Authority(Path(args.directory),self.tool).selected['provider'],w.digest(profile.read_bytes()))
    def test_missing_subject_fails_before_creation(self):
        self.subject.unlink()
        with self.assertRaises(Exception):self.run_prepare()
        self.assertFalse(self.dest.exists())
    def test_subject_permissions_symlink_and_line_endings_rejected(self):
        self.subject.chmod(0o644)
        with self.assertRaises(Exception):self.run_prepare()
        self.subject.chmod(0o600);original=self.root/'original';self.subject.rename(original);self.subject.symlink_to(original)
        with self.assertRaises(Exception):self.run_prepare()
        self.subject.unlink();w.write_new(self.subject,b'existing-person\n')
        with self.assertRaises(Exception):self.run_prepare()
        self.assertFalse(self.dest.exists())
    def test_tampered_public_draft_rejected_before_creation(self):
        p=self.directory/'machine.pub';p.write_bytes(p.read_bytes()+b'bad')
        with self.assertRaises(Exception):self.run_prepare()
        self.assertFalse(self.dest.exists())
    def test_boolean_schema_and_positive_authority_rejected(self):
        p=self.directory/'installation.json';original=w.strict(p.read_bytes())
        for key,value in [('schema',True),('enrolled',True)]:
            changed=dict(original);changed[key]=value;p.write_bytes(w.canonical(changed))
            with self.assertRaises(Exception):self.run_prepare()
        self.assertFalse(self.dest.exists())
    def test_operator_never_reads_installation_private_key(self):
        original=w.read_file
        def read(path,*args,**kwargs):
            if path==self.directory/'machine.key':raise AssertionError('operator read private key')
            return original(path,*args,**kwargs)
        with patch.object(w,'read_file',side_effect=read):self.run_prepare()
    def test_existing_and_partial_destination_never_overwritten(self):
        self.dest.mkdir(mode=0o700);w.write_new(self.dest/'provision.pending',b'old partial state')
        with self.assertRaises(FileExistsError):self.run_prepare()
        self.assertEqual((self.dest/'provision.pending').read_bytes(),b'old partial state')
    def test_source_change_during_crypto_leaves_incomplete_fence(self):
        original=w.openssl
        def crypto(tool,args,data=None):
            if '-x509' in args:self.subject.write_bytes(b'another-person');return b''
            return original(tool,args,data)
        with patch.object(w,'openssl',side_effect=crypto):
            with self.assertRaises(Exception):self.run_prepare()
        self.assertTrue((self.dest/'provision.pending').exists());self.assertFalse((self.dest/'provider.json').exists())
    def test_crypto_failure_keeps_pending_and_no_ready_report(self):
        original=w.openssl
        def crypto(tool,args,data=None):
            if '-x509' in args:raise RuntimeError('private fixture error')
            return original(tool,args,data)
        with patch.object(w,'openssl',side_effect=crypto):
            with self.assertRaises(Exception):self.run_prepare()
        self.assertTrue((self.dest/'provision.pending').exists());self.assertFalse((self.dest/'lab.json').exists())
    def test_missing_provider_profile_creates_no_partial_issuer(self):
        dest=self.root/'missing provider issuer'
        args=argparse.Namespace(openssl=str(self.tool),deployment=str(self.deployment),installation=str(self.directory),
            subject_file=str(self.subject),provider_profile=str(self.root/'missing.json'),directory=str(dest),port=self.port())
        with self.assertRaises(FileNotFoundError):issuer.provision(args)
        self.assertFalse(dest.exists())
    def test_pending_provider_cannot_provision_issuer(self):
        d=self.root/'pending provider';d.mkdir(mode=0o700)
        w.write_new(d/'provider.json',b'pending');w.write_new(d/'provision.pending',b'incomplete')
        dest=self.root/'issuer'
        args=argparse.Namespace(openssl=str(self.tool),deployment=str(self.deployment),installation=str(self.directory),
            subject_file=str(self.subject),provider_profile=str(d/'provider.json'),directory=str(dest),port=self.port())
        with self.assertRaises(w.Refused):issuer.provision(args)
        self.assertFalse(dest.exists())
    def test_changed_provider_during_issuer_crypto_never_publishes_selection(self):
        provider=self.root/'provider.json';w.write_new(provider,b'reviewed provider bytes')
        dest=self.root/'issuer'
        args=argparse.Namespace(openssl=str(self.tool),deployment=str(self.deployment),installation=str(self.directory),
            subject_file=str(self.subject),provider_profile=str(provider),directory=str(dest),port=self.port())
        original=w.openssl
        def crypto(tool,args,data=None):
            out=original(tool,args,data)
            if args[0]=='genpkey':provider.write_bytes(b'changed provider bytes')
            return out
        with patch.object(w,'openssl',side_effect=crypto):
            with self.assertRaises(w.Refused):issuer.provision(args)
        self.assertTrue(dest.exists());self.assertFalse((dest/'selection').exists())
    def standalone(self,*args):
        return subprocess.run([sys.executable,'-B',str(Path(target.__file__).resolve()),*args],
            cwd=str(self.root),env={'PATH':'/usr/bin:/bin:/usr/sbin:/sbin','PYTHONDONTWRITEBYTECODE':'1'},
            capture_output=True,timeout=10)
    def test_standalone_help_imports_without_test_paths_or_checkout_cwd(self):
        value=self.standalone('--help')
        self.assertEqual(value.returncode,0,value.stderr)
        self.assertIn(b'--subject-file',value.stdout);self.assertEqual(value.stderr,b'')
    def test_standalone_missing_inputs_is_controlled_refusal(self):
        value=self.standalone('prepare','--directory',str(self.dest),
            '--installation',str(self.root/'missing-installation'),'--subject-file',str(self.root/'missing-subject'))
        self.assertEqual(value.returncode,1);self.assertEqual(value.stdout,b'')
        self.assertEqual(value.stderr,b'Provider preparation refused: input, dependency or preparation check failed. Preserve any partial destination; no automatic retry.\n')
        self.assertFalse(self.dest.exists())
    def test_unknown_cli_arguments_do_not_echo_secrets(self):
        value=self.standalone('prepare','--private-secret=do-not-echo')
        self.assertEqual(value.returncode,1);self.assertNotIn(b'do-not-echo',value.stdout+value.stderr)
        self.assertNotIn(b'Traceback',value.stderr);self.assertIn(b'Provider preparation refused:',value.stderr)

if __name__=='__main__':unittest.main()
