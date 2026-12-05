#!/usr/bin/env python3
"""Live setup/SQLite/provider mTLS checkpoint tests; private peer simulates Rust."""
import copy
import importlib.util
import os
from pathlib import Path
import socket
import ssl
import sys
import threading
import time
import unittest
from unittest.mock import patch
import test_local_permit as fixture
import checkpoint as target
import checkpoint_operator as operator
import handoff
import hosted as w
import issuance as s
root=Path(__file__).resolve().parents[2]
def module(name,path):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m
sys.modules['common']=handoff.ep
provider_store=module('store',root/'scripts/enrollment_provider/store.py')
server=module('checkpoint_server',root/'scripts/enrollment_provider/server.py')

class Checks(fixture.Checks):
    def configure_provider(self,p):
        self.reader_cert=(self.f.root/'holder.pem').resolve(strict=True)
        self.reader_key=(self.f.root/'holder.key').resolve(strict=True)
        self.provider_ca=(self.f.root/'ca.pem').resolve(strict=True)
        pin=lambda path:w.digest(ssl.PEM_cert_to_DER_cert(path.read_text()))
        p['reader']=pin(self.reader_cert);p['selection']['endpoint']=pin(self.cert)
        return p
    def setUp(self):
        super().setUp();self.expected_packet=888
        self.cfg=s.decode((self.route_dir/'provider.json').read_bytes())
        self.db=self.root/'provider.db';provider_store.Store(self.db,self.cfg,True).close()
        self.provider_errors=[];self.provider_requests=[];self.checkpoint_response_change=None;self.after_read=None
        self.service=None;self.provider_thread=None;self.start_provider();self.addCleanup(self.stop_provider)
        self.cp_stage=self.root/'checkpoint-stage';self.cp_dir=self.route_dir/'checkpoint'
        operator.stage(self.cp_stage,self.directory,self.tool,self.reader_cert,self.reader_key,self.provider_ca,self.service.address[1])
        with patch.object(operator.os,'geteuid',return_value=0):operator.install(self.cp_stage,self.directory,self.tool)
        self.before=self.db.read_bytes()
    def start_provider(self):
        ready=threading.Event();test=self
        class Store(provider_store.Store):
            def checkpoint(inner,state,q,peer,now):
                test.provider_requests.append(copy.deepcopy(q))
                result=super().checkpoint(state,q,peer,now)
                if test.checkpoint_response_change:result=test.checkpoint_response_change(result)
                if test.after_read:test.after_read()
                return result
        def run():
            store=None
            try:
                store=Store(self.db,self.cfg)
                ctx,_=server.tls_context(str(self.cert),str(self.key),str(self.provider_ca))
                self.service=server.Server(store,ctx);ready.set();self.service.serve()
            except BaseException as e:self.provider_errors.append(e);ready.set()
            finally:
                if store:store.close()
        self.provider_thread=threading.Thread(target=run,daemon=True);self.provider_thread.start()
        self.assertTrue(ready.wait(5));self.assertEqual(self.provider_errors,[])
    def stop_provider(self):
        if self.service:self.service.close()
        if self.provider_thread:self.provider_thread.join(7);self.assertFalse(self.provider_thread.is_alive())
    def change_state(self,change):
        store=provider_store.Store(self.db,self.cfg)
        try:
            state=store.load();change(state);store.validate(state)
            store.db.execute('UPDATE state SET body=? WHERE id=1',(s.encode(state),))
        finally:store.close()
    def test_checkpoint_real_tls_live_owner_three_fresh_reads_no_mutation(self):
        self.assertEqual(self.run_pipe()[:2],(11,0),self.errors)
        self.assertTrue(self.consumer.checkpoint_checked);self.assertEqual(len(self.provider_requests),3)
        self.assertEqual(len({q['nonce'] for q in self.provider_requests}),3)
        self.assertEqual(self.before,self.db.read_bytes());self.assertEqual(self.provider_errors,[])
        self.assertEqual(len(self.packets),2);self.assertEqual(self.packets[0][744:752],b'SH115K1\0')
        self.assertFalse(w.strict((self.directory/'installation.json').read_bytes())['enrolled'])
        j=s.decode((self.directory/'enrollment.intent').read_bytes())
        self.assertEqual(j['body']['intent'],self.provider_requests[0]['body']['intent'])
        self.assertEqual(j['body']['binding'],self.provider_requests[0]['body']['binding'])
        self.assertEqual((j['body']['serial'],j['body']['version']),(1,1))
        self.assertEqual(self.packets[0][-32:],bytes.fromhex(w.digest(s.encode(j))))
    def test_checkpoint_stale_version_denies_without_provider_mutation(self):
        self.change_state(lambda state:state.update(version=1));before=self.db.read_bytes()
        self.assertEqual(self.run_pipe()[0],0);self.assertEqual(self.packets,[]);self.assertEqual(before,self.db.read_bytes())
    def test_checkpoint_version_change_after_import_stops_second_packet(self):
        self.after_ack=lambda:self.change_state(lambda state:state.update(version=1))
        self.assertEqual(self.run_pipe()[0],0);self.assertEqual(len(self.packets),1)
        self.assertFalse(self.consumer.checkpoint_checked)
    def test_checkpoint_same_bytes_reader_replacement_denies(self):
        path=self.cp_dir/'checkpoint.json';raw=path.read_bytes()
        def replace():path.unlink();w.write_new(path,raw)
        self.after_ack=replace
        self.assertEqual(self.run_pipe()[0],0);self.assertEqual(len(self.packets),1)
    def test_checkpoint_reader_key_replacement_during_io_denies(self):
        # Use private copied material so the class fixture remains intact.
        key=self.root/'reader-copy.key';w.write_new(key,self.reader_key.read_bytes())
        p=s.decode((self.cp_dir/'checkpoint.json').read_bytes());p['key']['path']=str(key)
        (self.cp_dir/'checkpoint.json').write_bytes(s.encode(p))
        self.after_read=lambda:key.write_bytes(b'replaced')
        self.assertEqual(self.run_pipe()[0],0);self.assertEqual(self.packets,[])
    def test_checkpoint_bad_pin_and_wrong_reader_fail_before_provider_read(self):
        p=s.decode((self.cp_dir/'checkpoint.json').read_bytes());p['cert']['sha256']='f'*64
        (self.cp_dir/'checkpoint.json').write_bytes(s.encode(p))
        self.assertEqual(self.run_pipe()[0],0);self.assertEqual(self.provider_requests,[]);self.assertEqual(self.events,[])
    def test_checkpoint_unknown_boolean_remote_and_mismatched_profile_rejected(self):
        original=s.decode((self.cp_dir/'checkpoint.json').read_bytes())
        for key,value in [('schema',True),('port',True),('address','192.0.2.1'),('hostname','other'),('provider','f'*64),('extra',True)]:
            p=dict(original);p[key]=value
            with self.subTest(key=key),self.assertRaises(Exception):target.configuration(s.encode(p),self.cfg)
    def test_checkpoint_missing_permit_denies_before_login(self):
        import shutil
        shutil.rmtree(self.permit)
        self.assertEqual(self.run_pipe()[0],0);self.assertEqual(self.events,[]);self.assertEqual(self.provider_requests,[])
    def test_checkpoint_refused_connection_does_not_retry(self):
        self.stop_provider()
        self.assertEqual(self.run_pipe()[0],0);self.assertEqual(self.provider_requests,[]);self.assertEqual(self.packets,[])
    def test_checkpoint_revoked_reader_selection_preserves_state(self):
        self.stop_provider();self.cfg['reader']='f'*64
        self.db.unlink();provider_store.Store(self.db,self.cfg,True).close();self.start_provider()
        p=s.decode((self.cp_dir/'checkpoint.json').read_bytes());p['port']=self.service.address[1]
        (self.cp_dir/'checkpoint.json').write_bytes(s.encode(p));before=self.db.read_bytes()
        self.assertEqual(self.run_pipe()[0],0);self.assertEqual(before,self.db.read_bytes())
    def test_checkpoint_returned_record_is_not_empty_baseline(self):
        self.checkpoint_response_change=lambda r:dict(r,record={'untrusted':'nonempty'})
        self.assertEqual(self.run_pipe()[0],0);self.assertEqual(self.packets,[])
    def test_checkpoint_reply_boolean_version_denies(self):
        # Strict reply validation is exercised through the actual TLS server.
        self.checkpoint_response_change=lambda r:dict(r,version=True)
        self.assertEqual(self.run_pipe()[0],0);self.assertEqual(self.packets,[])
    def test_checkpoint_expired_observation_is_not_refreshed_on_arrival(self):
        self.checkpoint_response_change=lambda r:dict(r,observed=r['observed']-6,until=r['until']-6)
        self.assertEqual(self.run_pipe()[0],0);self.assertEqual(self.packets,[])
    def test_checkpoint_changed_epoch_denies(self):
        self.checkpoint_response_change=lambda r:dict(r,epoch=r['epoch']+1)
        self.assertEqual(self.run_pipe()[0],0);self.assertEqual(self.packets,[])
    def test_checkpoint_changed_root_denies(self):
        self.checkpoint_response_change=lambda r:dict(r,root='f'*64)
        self.assertEqual(self.run_pipe()[0],0);self.assertEqual(self.packets,[])
    def test_checkpoint_pending_reservation_never_means_safe_empty_baseline(self):
        self.checkpoint_response_change=lambda r:dict(r,pending=True)
        self.assertEqual(self.run_pipe()[0],0);self.assertEqual(self.packets,[])
    def test_checkpoint_wrong_reply_nonce_refuses(self):
        real=server.write_frame
        def bad(sock,deadline,reply):real(sock,deadline,dict(reply,nonce='f'*64))
        with patch.object(server,'write_frame',side_effect=bad):
            self.assertEqual(self.run_pipe()[0],0);self.assertEqual(self.packets,[])
    def test_checkpoint_reply_tail_refuses(self):
        real=server.write_frame
        def bad(sock,deadline,reply):real(sock,deadline,reply);sock.sendall(b'x')
        with patch.object(server,'write_frame',side_effect=bad):
            self.assertEqual(self.run_pipe()[0],0);self.assertEqual(self.packets,[])
    def test_checkpoint_journal_replacement_after_import_stops_attempt(self):
        def replace():
            p=self.directory/'enrollment.intent';raw=p.read_bytes();p.unlink();w.write_new(p,raw)
        self.after_ack=replace;self.assertEqual(self.run_pipe()[0],0);self.assertEqual(len(self.packets),1)
    def test_checkpoint_journal_failure_preserves_uncertain_issuance(self):
        original=w.sync_dir
        def fail(path):
            if (self.directory/'enrollment.intent').exists():raise OSError('fixture fsync failure')
            return original(path)
        with patch.object(w,'sync_dir',side_effect=fail):self.assertEqual(self.run_pipe()[0],0)
        self.assertTrue((self.directory/'enrollment.intent').exists());self.assertEqual(self.packets,[])
        self.assertEqual(self.before,self.db.read_bytes())
    def test_checkpoint_retained_journal_never_resumes_or_authorizes(self):
        self.assertEqual(self.run_pipe()[0],11);before=self.snapshot()
        # Public inspection accepts a diagnostic intent, never an enrolled state.
        state=w.inspect(self.directory,w.digest(self.runtime.read_bytes()),self.tool)
        self.assertFalse(state['enrolled'])
        self.assertEqual(self.run_pipe()[0],0);self.assertEqual(self.snapshot(),before)
    def test_checkpoint_cli_unknown_argument_is_redacted(self):
        import subprocess
        p=subprocess.run([sys.executable,str(Path(operator.__file__).resolve()),'install','--do-not-echo-secret'],capture_output=True)
        self.assertEqual(p.returncode,1);self.assertNotIn(b'do-not-echo-secret',p.stdout+p.stderr)
    def test_checkpoint_partial_selection_and_unauthorized_install_refused(self):
        with patch.object(operator.os,'geteuid',return_value=501),self.assertRaises(w.Refused):operator.install(self.cp_stage,self.directory,self.tool)
        w.write_new(self.cp_stage/'stage.pending',b'partial')
        with patch.object(operator.os,'geteuid',return_value=0),self.assertRaises(w.Refused):operator.install(self.cp_stage,self.directory,self.tool)
    def test_checkpoint_staging_and_install_are_exclusive(self):
        with self.assertRaises(FileExistsError):operator.stage(self.cp_stage,self.directory,self.tool,self.reader_cert,self.reader_key,self.provider_ca,self.service.address[1])
        with patch.object(operator.os,'geteuid',return_value=0),self.assertRaises(FileExistsError):operator.install(self.cp_stage,self.directory,self.tool)
    def test_checkpoint_operator_reads_selected_owner_under_sudo(self):
        # Simulate the real uid of sudo as well as its effective uid. Trusted
        # system files are fixture-owned here; only their ownership is emulated.
        actual=w.read_file;uid=self.directory.stat().st_uid
        def system_read(path,private=True,limit=w.LIMIT):
            if not private:
                with patch.object(os,'getuid',return_value=uid):return actual(path,private,limit)
            return actual(path,private,limit)
        import shutil
        shutil.rmtree(self.cp_dir)
        with patch.object(os,'geteuid',return_value=0),patch.object(os,'getuid',return_value=0),patch.object(w,'read_file',side_effect=system_read):
            operator.install(self.cp_stage,self.directory,self.tool)
        self.assertEqual((self.cp_dir/'checkpoint.json').read_bytes(),(self.cp_stage/'checkpoint.json').read_bytes())
        self.assertEqual(self.provider_requests,[])
    def test_checkpoint_operator_wrong_owner_and_unsafe_files_refused(self):
        uid=self.reader_key.stat().st_uid
        with patch.object(os,'geteuid',return_value=0):
            with self.assertRaises(w.Refused):operator.op.operator_material(self.reader_key,True,s.LIMIT,uid+1)
            self.reader_key.chmod(0o640)
            with self.assertRaises(w.Refused):operator.op.operator_material(self.reader_key,True,s.LIMIT,uid)
            self.reader_key.chmod(0o600)
            alias=self.root/'reader-key-link';alias.symlink_to(self.reader_key)
            with self.assertRaises(w.Refused):operator.op.operator_material(alias,True,s.LIMIT,uid)
            hard=self.root/'reader-key-hard';os.link(self.reader_key,hard)
            with self.assertRaises(w.Refused):operator.op.operator_material(self.reader_key,True,s.LIMIT,uid)
            hard.unlink()
    def test_checkpoint_absence_remains_optional_and_no_read_is_attempted(self):
        import shutil
        shutil.rmtree(self.cp_dir);self.expected_packet=744
        self.assertEqual(self.run_pipe()[0],10);self.assertEqual(self.provider_requests,[])

if __name__=='__main__':
    os.umask(0o077)
    suite=unittest.TestSuite(Checks(n) for n in unittest.defaultTestLoader.getTestCaseNames(Checks) if n.startswith('test_checkpoint_'))
    raise SystemExit(not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful())
