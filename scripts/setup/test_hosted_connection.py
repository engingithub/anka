#!/usr/bin/env python3
"""Real existing-PKI connection, trust and selection checks; no Rust or deployed Keycloak."""
import argparse
import copy
import json
import io
import os
from pathlib import Path
import socket
import ssl
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from contextlib import ExitStack, redirect_stdout
from unittest.mock import patch
import test_provider_lab as fixture
import hosted_connection as target
import hosted_live as live
import operator_selection as selection
import issuer
import enrollment
import credential

w,s = target.w,target.s


class Checks(fixture.Checks):
    def setUp(self):
        super().setUp()
        self.run_prepare()
        self.issuer=self.root/'existing-issuer'
        issuer.provision(argparse.Namespace(openssl=str(self.tool),deployment=str(self.deployment),
            installation=str(self.directory),subject_file=str(self.subject),provider_profile=str(self.dest/'provider.json'),
            directory=str(self.issuer),port=self.port()))
        self.kc=self.root/'existing-keycloak';self.kc.mkdir(mode=0o700)
        w.write_new(self.kc/'lab.json',s.encode(dict(schema=1,existing=True)))
        upgrade=self.kc/'enrollment-upgrade';(upgrade/'trust').mkdir(mode=0o700,parents=True)
        secret=b'existing-resource-secret'
        ca=(self.issuer/'credential-ca.pem').read_bytes()
        w.write_new(upgrade/'resource.secret',secret)
        w.write_new(upgrade/'trust/credential-ca.pem',ca)
        w.write_new(upgrade/'plan.json',s.encode(dict(schema=1,lab_sha256=w.digest((self.kc/'lab.json').read_bytes()),
                     files={'credential-ca.pem':w.digest(ca),'resource.secret':w.digest(secret)})))
        self.paths=dict(installation=str(self.directory),provider=str(self.dest),issuer=str(self.issuer),
                        keycloak=str(self.kc),subject=str(self.subject),binary=str(self.runtime))
        self.runtime.chmod(0o700)
        self.output=self.root/'connection';self.selected=self.root/'installed'
        p=patch.object(enrollment,'issuer_directory',return_value=self.selected);p.start();self.addCleanup(p.stop)
        self.saved={p:p.read_bytes() for d in (self.directory,self.dest,self.issuer,self.kc) for p in d.rglob('*') if p.is_file()}

    def stage(self):
        target.stage(self.output,self.paths)

    def assert_sources_unchanged(self):
        self.assertEqual(self.saved,{p:p.read_bytes() for d in (self.directory,self.dest,self.issuer,self.kc)
                                    for p in d.rglob('*') if p.is_file()})

    def install(self,expected=None):
        with patch.object(os,'geteuid',return_value=0):
            _,_,files=target.load(self.output,True)
            selection.activate(self.selected,files,expected,target.EXTRA_PERMIT)

    def test_connection_complete_bundle_and_installed_noop_preserve_all_identities(self):
        self.stage();manifest,data,files=target.load(self.output)
        self.assertEqual(manifest['selection'],selection.fingerprint(files))
        self.assertEqual(len(files),10)
        self.assertNotIn(b'existing-resource-secret',b''.join(files.values()))
        self.assertNotIn(b'PRIVATE KEY',b''.join(files.values()))
        self.install();before={p:w.stamp(p.stat()) for p in self.selected.rglob('*')}
        self.install();self.assertEqual(before,{p:w.stamp(p.stat()) for p in self.selected.rglob('*')})
        permit=self.selected/'handoff/enrollment-permit';permit.mkdir(mode=0o700)
        w.write_new(permit/'revoked',b'revocation must survive reselection')
        self.install();self.assertEqual((permit/'revoked').read_bytes(),b'revocation must survive reselection')
        target.selected(files);self.assert_sources_unchanged()

    def test_connection_conflict_requires_exact_review_and_retains_old_tree(self):
        self.selected.mkdir(mode=0o700);w.write_new(self.selected/'issuer.json',b'old selection')
        self.stage();old=selection.installed(self.selected)
        for expected in (None,'f'*64):
            with self.assertRaises(target.Stopped):self.install(expected)
            self.assertEqual(selection.installed(self.selected),old)
        self.install(old)
        retained=list(self.root.glob('installed.retired-*'));self.assertEqual(len(retained),1)
        self.assertEqual((retained[0]/'issuer.json').read_bytes(),b'old selection')
        self.assert_sources_unchanged()

    def test_connection_runtime_or_secret_substitution_rejected(self):
        self.stage()
        for path in (self.runtime,self.kc/'enrollment-upgrade/resource.secret'):
            original=path.read_bytes();path.write_bytes(b'replaced')
            with self.assertRaises(target.Stopped):target.load(self.output)
            path.write_bytes(original)
        self.assertFalse(self.selected.exists())

    def test_connection_cannot_restage_or_ignore_incomplete_bundle(self):
        self.stage();before=(self.output/'connection.json').read_bytes()
        with self.assertRaises(FileExistsError):self.stage()
        self.assertEqual((self.output/'connection.json').read_bytes(),before)
        w.write_new(self.output/'stage.pending',b'uncertain')
        with self.assertRaises(target.Stopped):target.load(self.output)
        self.assert_sources_unchanged()

    def test_connection_provider_and_keycloak_ca_mismatch_before_output(self):
        data,read,_=target.capture(self.paths)
        for key in ('upgrade/trust/credential-ca.pem','provider/provider.json'):
            changed=dict(data)
            if key.endswith('provider.json'):
                cfg=s.decode(data[key]);cfg['selection']['installation']='f'*64;changed[key]=s.encode(cfg)
            else:changed[key]=data['provider/ca.pem']
            with self.assertRaises(Exception):target.build(self.paths,9466,changed,read)
        self.assertFalse(self.output.exists());self.assert_sources_unchanged()

    def test_connection_used_or_expired_installation_cannot_start_new_owner(self):
        data,_,_=target.capture(self.paths)
        for name in ('issuance.intent','enrollment.receipt'):
            path=self.directory/name;w.write_new(path,b'uncertain')
            with self.assertRaises(target.Stopped):target.unused(self.paths,data)
            path.unlink()
        expired=dict(data);p=s.decode(data['issuer/permission.json']);p['until']=1
        expired['issuer/permission.json']=s.encode(p)
        with self.assertRaises(target.Stopped):target.unused(self.paths,expired)

    def test_connection_trust_accepts_both_existing_role_and_issuer_machine(self):
        self.stage()
        cert=credential.issue(self.tool,(self.directory/'machine.csr').read_text(),
              (self.issuer/'credential-ca.pem').read_bytes(),(self.issuer/'credential-ca.key').read_bytes(),
              77,int(time.time())-5,int(time.time())+300)
        machine=self.root/'machine.pem';w.write_new(machine,cert)
        context=ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        context.minimum_version=ssl.TLSVersion.TLSv1_2;context.verify_mode=ssl.CERT_REQUIRED
        context.load_cert_chain(str(self.dest/'server.pem'),str(self.dest/'server.key'))
        context.load_verify_locations(str(self.output/'provider-clients.pem'))
        listener=socket.socket();listener.bind(('127.0.0.1',0));listener.listen(3);listener.settimeout(5)
        errors=[];peers=[];denied=[]
        def server():
            try:
                for _ in range(3):
                    raw,_=listener.accept();raw.settimeout(5)
                    try:
                        with context.wrap_socket(raw,server_side=True) as sock:
                            peers.append(w.digest(sock.getpeercert(binary_form=True)));sock.sendall(b'ok')
                    except ssl.SSLError:denied.append(True)
            except BaseException as e:errors.append(e)
            finally:listener.close()
        thread=threading.Thread(target=server,daemon=True);thread.start()
        for certpath,keypath in ((self.dest/'reader.pem',self.dest/'reader.key'),(machine,self.directory/'machine.key')):
            client=ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT);client.load_verify_locations(str(self.dest/'ca.pem'))
            client.load_cert_chain(str(certpath),str(keypath))
            with socket.create_connection(listener.getsockname(),timeout=5) as raw:
                with client.wrap_socket(raw,server_hostname='localhost') as sock:self.assertEqual(sock.recv(2),b'ok')
        client.load_cert_chain(str(self.f.root/'holder.pem'),str(self.f.root/'holder.key'))
        with self.assertRaises(ssl.SSLError):
            with socket.create_connection(listener.getsockname(),timeout=5) as raw:
                with client.wrap_socket(raw,server_hostname='localhost') as sock:sock.recv(2)
        thread.join(6);self.assertFalse(thread.is_alive());self.assertEqual(errors,[]);self.assertEqual(len(set(peers)),2)
        self.assertEqual(denied,[True])
        self.assert_sources_unchanged()

    def test_connection_review_cli_uses_real_bundle_without_network_or_mutation(self):
        self.stage()
        self.selected.mkdir(mode=0o700)
        w.write_new(self.selected/'issuer.json',b'previous issuer selection')
        before=selection.tree(self.selected,True)
        with patch.object(sys,'argv',['hosted_connection.py','review','--directory',str(self.output)]), \
             patch.object(socket,'create_connection',side_effect=AssertionError('network called')), \
             patch.object(selection,'activate',side_effect=AssertionError('activation called')):
            stream=io.StringIO()
            with redirect_stdout(stream):self.assertEqual(target.main(),0)
        result=json.loads(stream.getvalue())
        self.assertEqual(result['disposition'],'replace')
        self.assertEqual(result['installed_sha256'],selection.fingerprint(before))
        self.assertEqual(result['staged_sha256'],target.load(self.output)[0]['selection'])
        self.assertEqual(result['permit_handling'],'no_existing_permit_files')
        self.assertFalse(any(result[k] for k in ('service_contacted','identity_created','selection_changed','permission_granted','boot_attempted')))
        self.assertNotIn('previous issuer selection',stream.getvalue())
        self.assertNotIn('existing-resource-secret',stream.getvalue())
        self.assertEqual(selection.tree(self.selected,True),before)
        self.assertEqual(self.request_count,0);self.assert_sources_unchanged()

    def test_connection_source_symlink_and_world_readable_secret_rejected(self):
        secret=self.kc/'enrollment-upgrade/resource.secret';secret.chmod(0o644)
        with self.assertRaises(Exception):self.stage()
        secret.chmod(0o600);original=secret.with_name('original');secret.rename(original);secret.symlink_to(original)
        with self.assertRaises(Exception):self.stage()
        self.assertFalse(self.output.exists())


class SelectionReviewChecks(unittest.TestCase):
    def setUp(self):
        td=tempfile.TemporaryDirectory();self.addCleanup(td.cleanup)
        self.root=Path(td.name).resolve();self.destination=self.root/'installed'
        def trusted(path):
            self.assertEqual(path,path.resolve(strict=True))
            self.assertFalse(path.stat().st_mode & 0o022)
        patcher=patch.object(selection.login,'trusted_path',side_effect=trusted)
        patcher.start();self.addCleanup(patcher.stop)

    def put(self,name,raw):
        path=self.destination/name;path.parent.mkdir(parents=True,exist_ok=True,mode=0o700)
        w.write_new(path,raw)

    def test_review_absent_does_not_create_selection(self):
        r=selection.review(self.destination,{'issuer.json':b'new'})
        self.assertEqual(r['disposition'],'install');self.assertIsNone(r['installed_sha256'])
        self.assertFalse(r['expected_installed_sha256_required'])
        self.assertEqual(r['changes'][0]['change'],'added')
        self.assertFalse(self.destination.exists())

    def test_review_differences_have_hashes_and_sizes_but_no_contents(self):
        self.put('issuer.json',b'old-secret');self.put('removed.json',b'removed-secret')
        self.put('same.pem',b'unchanged')
        before={p:(p.read_bytes(),w.stamp(p.stat())) for p in self.destination.iterdir()}
        r=selection.review(self.destination,{'issuer.json':b'new-secret','added.json':b'added-secret','same.pem':b'unchanged'})
        self.assertEqual([(x['path'],x['change']) for x in r['changes']],
                         [('added.json','added'),('issuer.json','modified'),('removed.json','removed')])
        self.assertEqual(r['unchanged_files'],1);self.assertTrue(r['retained_previous_tree'])
        self.assertTrue(r['expected_installed_sha256_required'])
        self.assertEqual(r['changes'][1]['installed'],dict(sha256=w.digest(b'old-secret'),bytes=10))
        self.assertNotIn('secret',json.dumps(r))
        self.assertEqual(before,{p:(p.read_bytes(),w.stamp(p.stat())) for p in self.destination.iterdir()})

    def test_review_matching_selection_preserves_permit_and_revocation(self):
        files={'issuer.json':b'same'};self.put('issuer.json',b'same')
        for name in target.EXTRA_PERMIT:self.put(name,b'permission or revocation')
        r=selection.review(self.destination,files,target.EXTRA_PERMIT)
        self.assertEqual(r['disposition'],'preserve');self.assertEqual(r['changes'],[])
        self.assertEqual(r['preserved_extra_files'],sorted(target.EXTRA_PERMIT))
        self.assertEqual(r['resulting_sha256'],r['installed_sha256'])
        self.assertNotEqual(r['resulting_sha256'],r['staged_sha256'])
        self.assertFalse(r['expected_installed_sha256_required'])

    def test_review_replacement_discloses_permit_removal_without_reactivating(self):
        self.put('issuer.json',b'old');self.put('handoff/enrollment-permit/revoked',b'revoked')
        r=selection.review(self.destination,{'issuer.json':b'new'},target.EXTRA_PERMIT)
        self.assertEqual(r['disposition'],'replace');self.assertTrue(r['retained_previous_tree'])
        self.assertEqual(r['changes'][0]['path'],'handoff/enrollment-permit/revoked')
        self.assertEqual(r['changes'][0]['change'],'removed')
        self.assertEqual((self.destination/'handoff/enrollment-permit/revoked').read_bytes(),b'revoked')

    def test_review_refuses_symlinks_and_unsupported_empty_files(self):
        self.put('issuer.json',b'old');(self.destination/'alias').symlink_to(self.destination/'issuer.json')
        with self.assertRaises(selection.Stopped):selection.review(self.destination,{'issuer.json':b'new'})
        (self.destination/'alias').unlink();self.put('empty',b'')
        with self.assertRaises(selection.Stopped):selection.review(self.destination,{'issuer.json':b'new'})

    def test_review_refuses_changed_installed_snapshot(self):
        self.put('issuer.json',b'old')
        with patch.object(selection,'tree',side_effect=[{'issuer.json':b'old'},{'issuer.json':b'changed'}]):
            with self.assertRaisesRegex(selection.Stopped,'changed during review'):
                selection.review(self.destination,{'issuer.json':b'new'})


class WorkflowChecks(unittest.TestCase):
    def test_live_failure_after_retained_grant_never_reissues_or_boots(self):
        with tempfile.TemporaryDirectory() as td, ExitStack() as stack:
            report=Path(td).resolve()/'report'
            manifest=dict(paths=dict(binary='/binary',installation='/installation',provider='/provider',subject='/subject'),
                          port=9466,selection='a'*64)
            stack.enter_context(patch.object(target,'load',return_value=(manifest,{'binary':b'runtime'},{})))
            stack.enter_context(patch.object(live,'ready'))
            stack.enter_context(patch.object(target,'selected'))
            stack.enter_context(patch.object(live,'command',return_value=b'{}'))
            stack.enter_context(patch.object(live,'enrolled',return_value={'version':1}))
            stack.enter_context(patch.object(live.permit_operator,'stage'))
            stack.enter_context(patch.object(live.boot_operator,'stage'))
            grant=stack.enter_context(patch.object(live.boot_operator,'authorize',side_effect=TimeoutError('reply lost')))
            boots=stack.enter_context(patch.object(live.boot_acceptance,'run'))
            with self.assertRaises(TimeoutError):live.run(Path('/connection'),report)
            self.assertTrue((report/'boot-grant.started').exists())
            self.assertFalse((report/'boot-grant.completed').exists())
            result=s.decode((report/'result.json').read_bytes())
            self.assertEqual(result['status'],'failed');self.assertTrue(result['enrolled']);self.assertFalse(result['hosted_boot'])
            self.assertEqual(grant.call_count,1);boots.assert_not_called()
            with self.assertRaises(target.Stopped):live.run(Path('/connection'),report)
            self.assertEqual(grant.call_count,1)

    def test_live_incomplete_enrollment_never_selects_images_or_grants_boot(self):
        with tempfile.TemporaryDirectory() as td, ExitStack() as stack:
            report=Path(td).resolve()/'report'
            manifest=dict(paths=dict(binary='/binary',installation='/installation',provider='/provider',subject='/subject'),
                          port=9466,selection='a'*64)
            stack.enter_context(patch.object(target,'load',return_value=(manifest,{'binary':b'runtime'},{})))
            stack.enter_context(patch.object(live,'ready'))
            stack.enter_context(patch.object(live.permit_operator,'stage'))
            command=stack.enter_context(patch.object(live,'command',side_effect=[b'',b'',target.Stopped('incomplete')]))
            boot_stage=stack.enter_context(patch.object(live.boot_operator,'stage'))
            grant=stack.enter_context(patch.object(live.boot_operator,'authorize'))
            with self.assertRaises(target.Stopped):live.run(Path('/connection'),report)
            self.assertEqual(command.call_count,3);boot_stage.assert_not_called();grant.assert_not_called()
            self.assertFalse(s.decode((report/'result.json').read_bytes())['enrolled'])

    def test_public_enrollment_requires_exact_success_and_retained_commit(self):
        good=dict(schema=1,status='enrolled',reason='enrollment_committed',login_verified=True,enrolled=True,
                  boot_authorized=False,attempt_consumed=False,live_admission=False)
        for change in ({'schema':True},{'status':'prepared_not_enrolled'},{'enrolled':False},
                       {'boot_authorized':True},{'reason':'other'}):
            with self.assertRaises(target.Stopped):live.enrolled(s.encode(dict(good,**change)),Path('/unused'),Path('/unused'))
        with patch.object(w,'read_file',return_value=(s.encode({'record':'record'}),None)), \
             patch.object(target,'database',return_value=dict(record='record',slot={'status':'committed'},version=1,attempts=0)):
            # Match compiled CLI output: insertion order, whitespace and trailing newline.
            self.assertEqual(live.enrolled((json.dumps(good)+'\n').encode(),Path('/unused'),Path('/unused'))['version'],1)
        with self.assertRaises(target.Stopped):live.enrolled(b'{"schema":1,"schema":1}',Path('/unused'),Path('/unused'))

    def test_command_failure_and_timeout_never_retry_and_leave_started_marker(self):
        for result in (subprocess.CompletedProcess([],3,b'incomplete'),subprocess.TimeoutExpired([],1)):
            with tempfile.TemporaryDirectory() as td:
                path=Path(td).resolve()
                with patch.object(subprocess,'run') as invoke:
                    if isinstance(result,Exception):invoke.side_effect=result
                    else:invoke.return_value=result
                    with self.assertRaises(target.Stopped):live.command(['fake'],path,'enrollment')
                    self.assertEqual(invoke.call_count,1);self.assertTrue((path/'enrollment.started').exists())

    def test_command_started_fence_blocks_repeat_before_subprocess(self):
        with tempfile.TemporaryDirectory() as td:
            path=Path(td).resolve();w.write_new(path/'enrollment.started',b'old')
            with patch.object(subprocess,'run') as invoke:
                with self.assertRaises(FileExistsError):live.command(['fake'],path,'enrollment')
                invoke.assert_not_called()

    def test_service_argv_uses_serve_existing_database_and_combined_trust(self):
        manifest=dict(paths=dict(provider='/provider',issuer='/issuer'),port=9466)
        with patch.object(target,'load',return_value=(manifest,{'provider/provider.json':b'cfg'},{})), \
             patch.object(os,'geteuid',return_value=501),patch.object(os,'execv') as execute:
            live.serve(Path('/connection'),'provider')
            argv=execute.call_args.args[1]
            self.assertIn('serve',argv);self.assertNotIn('init',argv)
            self.assertEqual(argv[argv.index('--ca')+1],'/connection/provider-clients.pem')
            self.assertEqual(argv[argv.index('--database')+1],'/provider/authority.db')

    def test_cli_help_and_missing_inputs_work_outside_checkout(self):
        # A different cwd does not change these tools' repository-based defaults.
        # Always select an absent fixture, even on a prepared operator laptop.
        with tempfile.TemporaryDirectory(prefix='anka missing connection ') as td:
            outside=Path(td).resolve();missing=outside/'absent-connection'
            cases=(('hosted_connection.py', ['status','--repo',str(outside),'--directory',str(missing)]),
                   ('hosted_connection.py', ['review','--repo',str(outside),'--directory',str(missing)]),
                   ('hosted_live.py', ['preflight','--connection',str(missing)]))
            for name,args in cases:
                script=Path(__file__).resolve().parent/name
                for argv,expected in ((['--help'],0),(args,1)):
                    with self.subTest(script=name,args=argv):
                        cp=subprocess.run([sys.executable,'-B',str(script),*argv],cwd=str(outside),
                                          capture_output=True,timeout=15)
                        self.assertEqual(cp.returncode,expected,cp.stderr)
                        self.assertNotIn(b'Traceback',cp.stderr)
            self.assertEqual(list(outside.iterdir()),[])


if __name__=='__main__':
    os.umask(0o077)
    suite=unittest.TestSuite(Checks(n) for n in Checks.__dict__ if n.startswith('test_connection_'))
    suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(WorkflowChecks))
    suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(SelectionReviewChecks))
    raise SystemExit(not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful())
