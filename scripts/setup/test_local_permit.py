#!/usr/bin/env python3
"""Real signed local permit, operator workflow and private live setup tests."""
import copy
import os
from pathlib import Path
import ssl
import struct
import subprocess
import sys
import time
import unittest
from unittest.mock import patch
import test_enrollment_pipe as fixture
import local_permit as target
import permit_operator as operator
import hosted as w
import issuance as s
from issue_store import Store

def signer_fixture_paths(root):
    # macOS temporary paths may use /var aliases; fixtures supply canonical inputs.
    return tuple((root/name).resolve(strict=True) for name in ('server.pem','server.key'))

class Checks(fixture.Checks):
    def setUp(self):
        super().setUp();self.expected_packet=744
        self.cert,self.key=signer_fixture_paths(self.f.root)
        self.stop_server();self.server=None
        provider=s.decode((self.route_dir/'provider.json').read_bytes())
        provider['roots'][provider['selection']['bootstrap']]=w.digest(ssl.PEM_cert_to_DER_cert(self.cert.read_text()))
        if hasattr(self,'configure_provider'):provider=self.configure_provider(provider)
        raw=s.encode(provider);(self.route_dir/'provider.json').write_bytes(raw)
        self.selected['provider']=w.digest(raw)
        for directory in (self.issuer_dir,self.selection_dir):(directory/'issuer.json').write_bytes(s.encode(self.selected))
        self.selection=w.digest(s.encode(self.selected));(self.issuer_dir/'issuer.sqlite').unlink()
        store=Store(self.issuer_dir/'issuer.sqlite',self.selection,True);store.close();self.start_server()
        p=s.decode((self.route_dir/'handoff.json').read_bytes());p['issuer_selection']=self.selection
        (self.route_dir/'handoff.json').write_bytes(s.encode(p))
        self.subject=self.root/'person.txt';w.write_new(self.subject,b'existing-person')
        self.stage=self.root/'permit-stage';self.permit=self.route_dir/'enrollment-permit'
        operator.stage(self.stage,self.directory,self.subject,self.cert,self.key,self.tool,900,0)
        with patch.object(operator.os,'geteuid',return_value=0):operator.install(self.stage,self.directory,self.tool)
    def resign(self,**changes):
        p=w.strict((self.permit/'permit.json').read_bytes());p.update(changes)
        raw=s.encode(p);(self.permit/'permit.json').write_bytes(raw)
        (self.permit/'signature.bin').write_bytes(w.openssl(self.tool,['dgst','-sha256','-sign',str(self.key)],target.DOMAIN+raw))
    def denied_before_browser(self):
        self.assertEqual(self.run_pipe()[0],0);self.assertEqual(self.events,[]);self.assertEqual(self.requests,[])
    def test_permit_real_sign_install_live_handoff_without_enrollment(self):
        self.assertEqual(self.run_pipe()[:2],(10,0),self.errors)
        self.assertTrue(self.consumer.permit_checked);self.assertEqual(len(self.packets),2)
        for packet in self.packets:
            self.assertEqual(packet[640:648],b'SH114L1\0')
            first,until,observed,version=struct.unpack('<4Q',packet[712:])
            self.assertEqual(version,0);self.assertLessEqual(first,observed);self.assertLess(observed,until)
        self.assertFalse(w.strict((self.directory/'installation.json').read_bytes())['enrolled'])
        self.assertEqual([q['action'] for q in self.requests],['reserve','issue','take'])
    def test_permit_each_signed_scope_substitution_denies(self):
        original={n:(self.permit/n).read_bytes() for n in target.NAMES}
        for key in ('installation','root','issuer','provider','provider_selection','person','trust','policy','machine_key','runtime'):
            with self.subTest(key=key):
                for n,raw in original.items():(self.permit/n).write_bytes(raw)
                self.resign(**{key:'e'*64});self.denied_before_browser()
    def test_permit_signature_corruption_denies(self):
        p=self.permit/'signature.bin';b=bytearray(p.read_bytes());b[0]^=1;p.write_bytes(b);self.denied_before_browser()
    def test_permit_signature_wrong_domain_denies(self):
        (self.permit/'signature.bin').write_bytes(w.openssl(self.tool,['dgst','-sha256','-sign',str(self.key)],(self.permit/'permit.json').read_bytes()))
        self.denied_before_browser()
    def test_permit_wrong_signer_cannot_select_itself(self):
        (self.permit/'root.pem').write_bytes((self.f.root/'ca.pem').read_bytes());self.denied_before_browser()
    def test_permit_duplicate_json_and_unknown_fields_fail(self):
        original=(self.permit/'permit.json').read_bytes()
        (self.permit/'permit.json').write_bytes(original[:-1]+b',"schema":1}');self.denied_before_browser()
        (self.permit/'permit.json').write_bytes(original);self.resign(approved=True);self.denied_before_browser()
    def test_permit_booleans_reserved_action_and_platform_fail(self):
        original={n:(self.permit/n).read_bytes() for n in target.NAMES}
        for key,value in [('schema',True),('platform',True),('platform',2),('action','boot'),('first',True),('until',True),('expected_version',True),('expected_version',s.MAX)]:
            with self.subTest(key=key,value=value):
                for n,raw in original.items():(self.permit/n).write_bytes(raw)
                self.resign(**{key:value});self.denied_before_browser()
    def test_permit_exclusive_expiry_future_and_oversized_window(self):
        original={n:(self.permit/n).read_bytes() for n in target.NAMES};now=int(time.time())
        for first,until in [(now-10,now),(now+1,now+30),(now,now+3601)]:
            for n,raw in original.items():(self.permit/n).write_bytes(raw)
            self.resign(first=first,until=until);self.denied_before_browser()
    def test_permit_revoked_before_login_is_refused(self):
        with patch.object(operator.os,'geteuid',return_value=0):operator.revoke()
        self.assertTrue((self.permit/'permit.json').exists());self.denied_before_browser()
    def test_permit_revoked_after_rust_import_fences_issued_owner(self):
        self.after_ack=lambda:w.write_new(self.permit/'revoked',b'revoked')
        self.assertEqual(self.run_pipe()[0],0);self.assertEqual(len(self.packets),1)
        self.assertTrue(self.state()['slot']['closed']);self.assertEqual(self.state()['phase'],'issued')
    def test_permit_same_bytes_replacement_after_import_denies(self):
        def replace():
            p=self.permit/'permit.json';raw=p.read_bytes();p.unlink();w.write_new(p,raw)
        self.after_ack=replace;self.assertEqual(self.run_pipe()[0],0);self.assertFalse(self.consumer.checked)
    def test_permit_replacement_during_token_redemption_denies(self):
        self.holder_mutate=lambda:(self.permit/'signature.bin').write_bytes(b'bad')
        self.assertEqual(self.run_pipe()[0],0);self.assertEqual(self.packets,[])
    def test_permit_symlink_hardlink_and_public_write_refused(self):
        p=self.permit/'permit.json';raw=p.read_bytes();other=self.root/'other-permit';w.write_new(other,raw)
        p.unlink();p.symlink_to(other);self.denied_before_browser();p.unlink()
        os.link(other,p);self.denied_before_browser();p.unlink();w.write_new(p,raw)
        p.chmod(0o666);self.denied_before_browser()
    def test_permit_certificate_tail_refused(self):
        p=self.permit/'root.pem';p.write_bytes(p.read_bytes()+b'tail');self.denied_before_browser()
    def test_permit_unsigned_policy_still_not_permission(self):
        import shutil
        shutil.rmtree(self.permit);self.expected_packet=640
        self.assertEqual(self.run_pipe()[0],9);self.assertFalse(self.consumer.permit_checked)
    def test_permit_stage_and_install_refuse_overwrite(self):
        before={p:p.read_bytes() for p in self.stage.iterdir()}
        with self.assertRaises(FileExistsError):operator.stage(self.stage,self.directory,self.subject,self.cert,self.key,self.tool,900,0)
        with patch.object(operator.os,'geteuid',return_value=0),self.assertRaises(FileExistsError):operator.install(self.stage,self.directory,self.tool)
        self.assertEqual(before,{p:p.read_bytes() for p in self.stage.iterdir()})
    def test_permit_partial_stage_cannot_install(self):
        w.write_new(self.stage/'stage.pending',b'incomplete')
        with patch.object(operator.os,'geteuid',return_value=0),self.assertRaises(w.Refused):operator.install(self.stage,self.directory,self.tool)
    def test_permit_install_and_revoke_require_operator(self):
        with patch.object(operator.os,'geteuid',return_value=501):
            with self.assertRaises(w.Refused):operator.install(self.stage,self.directory,self.tool)
            with self.assertRaises(w.Refused):operator.revoke()
        self.assertFalse((self.permit/'revoked').exists())
    def test_permit_cli_redacts_unknown_secret_argument(self):
        script=Path(__file__).resolve().with_name('permit_operator.py')
        p=subprocess.run([sys.executable,str(script),'stage','--private-do-not-echo'],capture_output=True)
        self.assertEqual(p.returncode,1);self.assertNotIn(b'private-do-not-echo',p.stdout+p.stderr);self.assertNotIn(b'Traceback',p.stderr)
    def test_permit_clock_rollback_refused(self):
        route,_,_,_=operator.context(self.directory,self.tool)
        permit=target.LocalPermit(route,self.directory)
        with patch.object(target.time,'time',return_value=permit.last-1):
            with self.assertRaises(w.Refused):permit.recheck()
    def test_permit_new_permission_cannot_appear_after_import(self):
        import shutil
        saved={n:(self.permit/n).read_bytes() for n in target.NAMES}
        shutil.rmtree(self.permit);self.expected_packet=640
        def create():
            self.permit.mkdir(mode=0o700)
            for n,raw in saved.items():w.write_new(self.permit/n,raw)
        self.after_ack=create;self.assertEqual(self.run_pipe()[0],0);self.assertEqual(len(self.packets),1)
    def test_permit_wrong_key_cannot_sign_selected_root(self):
        with self.assertRaises(w.Refused):operator.stage(self.root/'bad-signature',self.directory,self.subject,self.cert,self.f.issuer.resolve(strict=True),self.tool,900,0)
        self.assertFalse((self.root/'bad-signature').exists())
    def test_permit_aliased_fixture_directory_uses_canonical_signer_paths(self):
        alias=self.root/'signer-fixture-alias';alias.symlink_to(self.f.root.resolve(strict=True),target_is_directory=True)
        cert,key=signer_fixture_paths(alias)
        self.assertEqual((cert,key),(self.cert,self.key))
        self.assertNotEqual(alias/'server.pem',cert)
        # Keep the production rejection: only fixture construction resolves aliases.
        with self.assertRaises(w.Refused):w.read_file(alias/'server.pem')
        with self.assertRaises(w.Refused):w.read_file(alias/'server.key')
        output=self.root/'canonical-signer-stage'
        operator.stage(output,self.directory,self.subject,cert,key,self.tool,900,0)
        self.assertEqual(set(p.name for p in output.iterdir()),set(target.NAMES))
    def test_permit_signature_zero_exit_needs_affirmative_result(self):
        real=w.openssl
        def command(tool,args,data=None):
            if args[0]=='dgst' and '-verify' in args:return b'Verification failure'
            return real(tool,args,data)
        with patch.object(w,'openssl',side_effect=command):self.denied_before_browser()

if __name__=='__main__':
    os.umask(0o077)
    suite=unittest.TestSuite(Checks(n) for n in unittest.defaultTestLoader.getTestCaseNames(Checks) if n.startswith('test_permit_'))
    raise SystemExit(not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful())
