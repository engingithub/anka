#!/usr/bin/env python3
"""Existing-PKI migration workflow: real TLS/SQLite, modeled Rust boot peer."""
import copy
import io
import json
import os
import ssl
from pathlib import Path
import struct
import tempfile
import time
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch
import test_boot_operator as fixture
import runtime_migration as target
import runtime_policy
import boot_worker
import boot_operator
import operator_selection as selections
import hosted as w
import common as ep
from store import Store

class Checks(fixture.Checks):
    def configure_provider(self,p):
        p=super().configure_provider(p)
        # This fixture uses one signing key as provider endpoint/admin. Give its
        # test certificate both EKUs before enrollment, so real admin mTLS is
        # exercised rather than weakening TLS client-purpose verification.
        cert=self.f.root/'migration-server-admin.pem'
        if not cert.exists():
            csr=self.f.root/'migration-server-admin.csr';ext=self.f.root/'migration-server-admin.ext'
            w.write_new(ext,b'basicConstraints=critical,CA:FALSE\nkeyUsage=critical,digitalSignature,keyEncipherment\nextendedKeyUsage=serverAuth,clientAuth\nsubjectAltName=DNS:localhost,IP:127.0.0.1\n')
            w.openssl(self.tool,['req','-new','-batch','-sha256','-config','/dev/stdin','-key',str(self.key),
                                '-subj','/CN=localhost','-out',str(csr)],w.CSR_CONFIG)
            w.openssl(self.tool,['x509','-req','-in',str(csr),'-CA',str(self.f.root/'ca.pem'),
                      '-CAkey',str(self.f.root/'ca.key'),'-set_serial','902','-days','7','-sha256',
                      '-extfile',str(ext),'-out',str(cert)])
            cert.chmod(0o600)
        self.cert=cert.resolve(strict=True)
        pin=w.digest(ssl.PEM_cert_to_DER_cert(self.cert.read_text()))
        p['roots'][p['selection']['bootstrap']]=pin;p['selection']['endpoint']=pin
        return p

    def setUp(self):
        super().setUp()
        self.stop_provider();old=self.db;self.db=self.provider/'authority.db';old.rename(self.db);self.start_provider()
        for name,source in [('admin.pem',self.cert),('admin.key',self.key)]:w.write_new(self.provider/name,source.read_bytes())
        self.stage_boot_selection()
        with patch.object(os,'geteuid',return_value=0):boot_operator.install(self.output)
        self.p=ep.parse((self.destination/'boot.json').read_bytes())
        boot_operator.authorize(self.provider,self.provider_state()['version'],600)
        self.start();self.session.initial();self.session.close()
        store=Store(self.db,self.cfg)
        try:store.startup()
        finally:store.close()
        self.connection=self.root/'connection';self.connection.mkdir(mode=0o700)
        w.write_new(self.connection/'connection.json',b'fixture connection pinned by operator')
        manifest=dict(paths=dict(installation=str(self.directory),provider=str(self.provider)))
        def original_connection(path,*args):
            self.assertEqual(path,self.connection);return manifest,{},{}
        for obj,name,side in [(target.connection,'load',original_connection),(target.connection,'selected',lambda files:None)]:
            q=patch.object(obj,name,side_effect=side);q.start();self.addCleanup(q.stop)
        self.candidate=self.root/'new executable';w.write_new(self.candidate,b'repaired runtime fixture');self.candidate.chmod(0o700)
        self.migration_dir=self.root/'migration';self.identity_before=target.identity_pins(self.directory)
        self.before=self.provider_state();self.old_boot=selections.tree(self.destination,True)

    def stage_migration(self):
        target.stage(self.migration_dir,self.connection,self.candidate,600)
        self.plan,self.proposed=target.load(self.migration_dir)

    def install_migration(self):
        with patch.object(os,'geteuid',return_value=0):
            boot_operator.install(self.migration_dir/'selection',self.plan['migration']['selection'])

    def authorize_migration(self):
        target.authorize(self.migration_dir,ep.hash_value(self.plan))

    def test_migrate_real_tls_new_runtime_and_retained_identity(self):
        self.stage_migration();self.install_migration();self.authorize_migration()
        state=self.provider_state();m=self.plan['migration']
        self.assertEqual(state['record'],self.before['record']);self.assertEqual(state['attempts'],0)
        self.assertEqual(state['boot_lane']['serial'],1)
        self.assertEqual(state['runtime_history'][-1]['lane'],self.before['boot_lane'])
        self.assertTrue(target.committed(self.plan,state))
        with self.assertRaises(Exception):boot_worker.Session(self.directory,self.runtime,b'Z'*32)
        self.session=boot_worker.Session(self.directory,self.candidate,b'Y'*32)
        self.assertTrue(self.session.initial().startswith(b'HB117B1\0'))
        self.session.step(bytes([2])+struct.pack('<Q',1)+b'Y'*32)
        after=self.provider_state();self.assertEqual(after['boot'],2);self.assertEqual(after['attempts'],1)
        target.verify_pins(self.directory,self.identity_before)
        self.assertEqual(after['record'],self.before['record'])
        retired=list(self.destination.parent.glob(self.destination.name+'.retired-*'))
        self.assertEqual(len(retired),1);self.assertEqual(selections.tree(retired[0],True),self.old_boot)
        self.assertEqual(m['origin'],ep.parse((self.directory/'installation.json').read_bytes())['runtime_sha256'])
        self.session.close()
        self.session=boot_worker.Session(self.directory,self.candidate,b'X'*32)
        self.session.step(bytes([2])+struct.pack('<Q',1)+b'X'*32)
        after=self.provider_state();self.assertEqual(after['boot'],3);self.assertEqual(after['attempts'],2)
        self.assertEqual(after['runtime_history'],state['runtime_history'])
        self.db_apply('revoke',dict(expected_version=after['version']),self.cfg['roots'][self.cfg['selection']['bootstrap']])
        self.session.close()
        with self.assertRaises(ep.Refused):boot_worker.Session(self.directory,self.candidate,b'W'*32)
        self.assertEqual(self.provider_state()['attempts'],2)
        target.verify_pins(self.directory,self.identity_before)

    def test_migrate_stage_and_status_are_readonly(self):
        self.stage_migration();stream=io.StringIO()
        with redirect_stdout(stream):target.status(self.migration_dir)
        report=json.loads(stream.getvalue());self.assertFalse(report['migration_committed'])
        self.assertEqual(self.provider_state(),self.before)
        self.assertEqual(selections.tree(self.destination,True),self.old_boot)
        self.assertEqual(target.identity_pins(self.directory),self.identity_before)
        for raw in (b'PRIVATE KEY',b'certificate'):
            self.assertNotIn(raw,stream.getvalue().encode())

    def test_migrate_second_successor_retains_consumed_predecessor(self):
        self.stage_migration();self.install_migration();self.authorize_migration()
        original_candidate=self.candidate;original_bytes=original_candidate.read_bytes()
        first_directory=self.migration_dir;first_plan=(first_directory/'plan.json').read_bytes()
        self.session=boot_worker.Session(self.directory,self.candidate,b'V'*32)
        self.session.step(bytes([2])+struct.pack('<Q',1)+b'V'*32);self.session.close()
        before=self.provider_state();self.assertEqual(before['attempts'],1)
        self.candidate=self.root/'second executable'
        w.write_new(self.candidate,b'next observation repair fixture');self.candidate.chmod(0o700)
        self.migration_dir=self.root/'second migration'
        self.stage_migration();self.install_migration();self.authorize_migration()
        after=self.provider_state()
        self.assertEqual(after['record'],before['record'])
        self.assertEqual(after['attempts'],1);self.assertEqual(after['boot_lane']['serial'],2)
        self.assertEqual(after['version'],before['version']+1)
        self.assertEqual(after['runtime_history'][:-1],before['runtime_history'])
        self.assertEqual(after['runtime_history'][-1]['lane'],before['boot_lane'])
        self.assertEqual(after['runtime_history'][-1]['lane']['slot']['phase'],'consumed')
        self.assertEqual(original_candidate.read_bytes(),original_bytes)
        self.assertEqual((first_directory/'plan.json').read_bytes(),first_plan)
        target.verify_pins(self.directory,self.identity_before)
        self.session=boot_worker.Session(self.directory,self.candidate,b'U'*32)
        self.session.step(bytes([2])+struct.pack('<Q',1)+b'U'*32)
        self.assertEqual(self.provider_state()['attempts'],2)
        self.assertEqual(self.provider_state()['boot_lane']['serial'],3)

    def test_migrate_no_install_or_wrong_plan_refuses_before_grant(self):
        self.stage_migration()
        with patch.object(target,'Client') as client:
            with self.assertRaises(target.Stopped):self.authorize_migration()
            self.install_migration()
            with self.assertRaises(target.Stopped):target.authorize(self.migration_dir,'f'*64)
            client.assert_not_called()
        self.assertFalse((self.migration_dir/'authorize.started').exists())

    def test_migrate_candidate_and_identity_replacements_fail_closed(self):
        self.stage_migration()
        for p in (self.candidate,self.directory/'machine.pub'):
            old=p.read_bytes();p.write_bytes(b'changed')
            with self.assertRaises(Exception):target.load(self.migration_dir)
            p.write_bytes(old)
        self.assertEqual(self.provider_state(),self.before)

    def test_migrate_expired_plan_never_sends_or_creates_attempt_marker(self):
        self.stage_migration();self.install_migration()
        with patch.object(target.time,'time',return_value=self.plan['grant']['until']),patch.object(target,'Client') as client:
            with self.assertRaises(target.Stopped):self.authorize_migration()
            client.assert_not_called()
        self.assertFalse((self.migration_dir/'authorize.started').exists())

    def test_migrate_lost_reply_never_replays_and_status_finds_commit(self):
        self.stage_migration();self.install_migration();original=target.Client.request
        def lost(client,*args,**kwargs):
            original(client,*args,**kwargs);raise TimeoutError('lost migration reply')
        with patch.object(target.Client,'request',new=lost):
            with self.assertRaises(TimeoutError):self.authorize_migration()
        self.assertTrue(target.committed(self.plan,self.provider_state()))
        self.assertTrue((self.migration_dir/'authorize.started').exists())
        self.assertFalse((self.migration_dir/'authorize.completed').exists())
        with patch.object(target,'Client') as client:
            with self.assertRaises(target.Stopped):self.authorize_migration()
            with self.assertRaises(target.Stopped):target.accept(self.migration_dir,True)
            client.assert_not_called()
        stream=io.StringIO()
        with redirect_stdout(stream):target.status(self.migration_dir)
        self.assertTrue(json.loads(stream.getvalue())['migration_committed'])
        self.assertEqual(len(self.provider_state()['runtime_history']),1)

    def test_migrate_failed_boot_acceptance_cannot_be_replayed(self):
        self.stage_migration();self.install_migration();self.authorize_migration()
        with patch.object(target.time,'time',return_value=self.plan['grant']['until']),patch.object(target.boot_acceptance,'run') as boot:
            with self.assertRaises(target.Stopped):target.accept(self.migration_dir,True)
            boot.assert_not_called()
        self.assertFalse((self.migration_dir/'accept.started').exists())
        completed=self.migration_dir/'authorize.completed';saved=completed.read_bytes()
        completed.write_bytes(ep.canonical(dict(status='forged')))
        with patch.object(target.boot_acceptance,'run') as boot:
            with self.assertRaises(target.Stopped):target.accept(self.migration_dir,True)
            boot.assert_not_called()
        completed.write_bytes(saved)
        with patch.object(target.boot_acceptance,'run',side_effect=RuntimeError('boot stopped')) as boot:
            with self.assertRaises(RuntimeError):target.accept(self.migration_dir,True)
            with self.assertRaises(FileExistsError):target.accept(self.migration_dir,True)
            self.assertEqual(boot.call_count,1)
        self.assertTrue((self.migration_dir/'accept.started').exists())

    def test_migrate_existing_and_partial_stage_preserved(self):
        self.stage_migration();before=(self.migration_dir/'plan.json').read_bytes()
        with self.assertRaises(target.Stopped):self.stage_migration()
        self.assertEqual((self.migration_dir/'plan.json').read_bytes(),before)
        w.write_new(self.migration_dir/'stage.pending',b'partial')
        with self.assertRaises(target.Stopped):target.load(self.migration_dir)

    def test_migrate_origin_substitution_denied_before_network(self):
        self.stage_migration();self.install_migration();self.authorize_migration()
        p=ep.parse((self.destination/'boot.json').read_bytes());p['runtime_migration']['origin']='f'*64
        dest=self.destination/'boot.json';dest.chmod(0o600);dest.write_bytes(ep.canonical(p))
        before=self.provider_state()
        with patch.object(boot_worker.Session,'request',side_effect=AssertionError('network attempted')) as request:
            with self.assertRaises(ep.Refused):boot_worker.Session(self.directory,self.candidate,b'Q'*32)
            request.assert_not_called()
        self.assertEqual(self.provider_state(),before)

class PolicyChecks(unittest.TestCase):
    def test_legacy_runtime_requires_exact_origin(self):
        runtime_policy.selected(dict(runtime='a'*64),'a'*64)
        with self.assertRaises(ep.Refused):runtime_policy.selected(dict(runtime='b'*64),'a'*64)

    def test_migration_binding_is_full_width_and_exact(self):
        record=dict(value='test');m=dict(schema=1,profile=runtime_policy.PROFILE,origin='a'*64,previous='a'*64,next='b'*64,
             record=ep.hash_value(record),policy='c'*64,version=2,serial=1,attempts=0,lane='d'*64,selection='e'*64)
        p=dict(record=record,runtime='b'*64,runtime_migration=m);runtime_policy.selected(p,'a'*64)
        for key in m:
            bad=copy.deepcopy(p)
            if key in ('previous','policy','lane','selection'):continue # provider/installer-checked predecessor bindings
            value=m[key];bad['runtime_migration'][key]=True if type(value) is int else 'f'*64
            with self.assertRaises(ep.Refused,msg=key):runtime_policy.selected(bad,'a'*64)

if __name__=='__main__':
    os.umask(0o077)
    suite=unittest.TestSuite(Checks(n) for n in Checks.__dict__ if n.startswith('test_migrate_'))
    suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(PolicyChecks))
    raise SystemExit(not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful())
