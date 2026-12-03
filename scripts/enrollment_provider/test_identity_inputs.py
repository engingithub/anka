#!/usr/bin/env python3
"""Nonadministrative input workflow, real local TLS/crypto; no deployed Keycloak."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import unittest
from unittest.mock import patch

import identity_inputs as target
import test_acceptance as fixtures
from common import canonical
import acceptance_support as a


class Checks(unittest.TestCase):
    setUpClass = classmethod(fixtures.Checks.setUpClass.__func__)
    tearDownClass = classmethod(fixtures.Checks.tearDownClass.__func__)
    setUp = fixtures.Checks.setUp

    def query(self, mode='local', **changes):
        return dict(mode=mode, identity=str(self.identity), identity_sha256=self.pin,
                    minimum=0, nonce='12'*32, **changes)

    def run_check(self, mode='local'):
        return target.supervise(self.query(mode))

    def change_config(self, role, update):
        entry=self.bundle['identities'][role];p=Path(entry['config'])
        cfg=json.loads(p.read_bytes());cfg.update(update);p.write_bytes(canonical(cfg))
        entry['sha256']=hashlib.sha256(p.read_bytes()).hexdigest()
        self.identity.write_bytes(canonical(self.bundle));self.pin=hashlib.sha256(self.identity.read_bytes()).hexdigest()

    def prepare_query(self):
        subject=self.root/'subject.txt';a.put(subject,(self.bundle['subject']+'\n').encode())
        return dict(mode='prepare',nonce='34'*32,minimum=0,subject_file=str(subject),
                    holder_ca=self.bundle['holder_ca_file'],output=str(self.root/'prepared.json'),
                    **{role:self.bundle['identities'][role]['config'] for role in target.ROLES})

    def test_prepare_is_exclusive_private_and_preserves_originals(self):
        q=self.prepare_query();before={p:p.read_bytes() for p in self.root.rglob('*') if p.is_file()}
        r=target.supervise(q);self.assertEqual(r['status'],'prepared',r)
        path=Path(q['output']);self.assertEqual(path.stat().st_mode&0o777,0o600)
        self.assertEqual(r['bundle_sha256'],hashlib.sha256(path.read_bytes()).hexdigest())
        self.assertEqual(json.loads(path.read_bytes()),self.bundle)
        self.assertTrue(all(p.read_bytes()==raw for p,raw in before.items()))
        self.assertEqual(target.supervise(q)['status'],'rejected');self.assertEqual(self.f.server.requests,[])

    def test_local_pass_is_not_signature_or_authority_verification(self):
        r=self.run_check();self.assertEqual(r['status'],'local_checked',r)
        self.assertIs(r['identity_verified'],False);self.assertEqual(len(r['checks']),3)
        self.assertTrue(all(r[k] is False for k in target.FALSE_FLAGS));self.assertEqual(self.f.server.requests,[])

    def test_online_checks_three_existing_tokens_without_administration(self):
        before={p:p.read_bytes() for p in self.root.rglob('*') if p.is_file()}
        r=self.run_check('online');self.assertEqual(r['status'],'online_checked',r)
        self.assertIs(r['identity_verified'],True);self.assertEqual(len(self.f.server.requests),3)
        self.assertTrue(all('/token/introspect' in req[0] for req in self.f.server.requests))
        self.assertTrue(all(r[k] is False for k in target.FALSE_FLAGS))
        self.assertTrue(all(p.read_bytes()==data for p,data in before.items()))

    def test_bad_pin_never_contacts_identity_server(self):
        q=self.query();q['identity_sha256']='22'*32
        self.assertEqual(target.supervise(q)['status'],'rejected');self.assertEqual(self.f.server.requests,[])

    def test_subject_and_scope_mismatch_fail_before_network(self):
        self.bundle['subject']='different-subject';self.identity.write_bytes(canonical(self.bundle))
        self.pin=hashlib.sha256(self.identity.read_bytes()).hexdigest()
        r=self.run_check('online');self.assertEqual(r['status'],'rejected');self.assertEqual(self.f.server.requests,[])
        self.bundle['subject']='ep110-existing-person';self.change_config('recovery',{'issuing_client':'foreign-client'})
        r=self.run_check('online');self.assertEqual(r['status'],'rejected');self.assertEqual(self.f.server.requests,[])

    def test_mismatched_holder_key_fails_before_network(self):
        self.change_config('replacement',{'holder_key_file':str(self.f.root/'holder.key')})
        r=self.run_check('online');self.assertEqual((r['status'],r['role'],r['stage']),('rejected','replacement','holder_key_and_chain'))
        self.assertEqual(self.f.server.requests,[])

    def test_duplicate_der_with_different_pem_bytes_is_rejected(self):
        c=self.root/'duplicate.pem';a.put(c,(self.f.root/'holder.pem').read_bytes()+b'\n')
        self.change_config('replacement',{'holder_cert_file':str(c),'holder_key_file':str(self.f.root/'holder.key')})
        self.assertEqual(self.run_check()['status'],'rejected')

    def test_wrong_holder_ca_is_rejected(self):
        path=self.root/'wrong-ca.pem';a.put(path,(self.root/'pki/ca.pem').read_bytes())
        self.bundle.update(holder_ca_file=str(path),holder_ca_sha256=hashlib.sha256(path.read_bytes()).hexdigest())
        self.identity.write_bytes(canonical(self.bundle));self.pin=hashlib.sha256(self.identity.read_bytes()).hexdigest()
        self.assertEqual(self.run_check()['status'],'rejected');self.assertEqual(self.f.server.requests,[])

    def test_private_permissions_and_symlink_rejected(self):
        self.identity.chmod(0o644);self.assertEqual(self.run_check()['status'],'rejected');self.identity.chmod(0o600)
        alias=self.root/'alias.json';alias.symlink_to(self.identity)
        q=self.query();q['identity']=str(alias);self.assertEqual(target.supervise(q)['status'],'rejected')

    def test_token_lifetime_margin_is_not_extended(self):
        q=self.query();q['minimum']=3600
        r=target.supervise(q);self.assertEqual((r['status'],r['stage']),('rejected','token_shape_scope_and_lifetime'))
        self.assertEqual(self.f.server.requests,[])

    def test_signature_substitution_passes_only_local_shape_check(self):
        p=self.root/'initial/access.token'
        parts=p.read_text().split('.');sig=bytearray(target.kc.unb64(parts[2]));sig[0]^=1;parts[2]=target.kc.b64(sig);p.write_text('.'.join(parts))
        self.assertEqual(self.run_check()['status'],'local_checked')
        self.assertEqual(self.run_check('online')['status'],'rejected')

    def test_inactive_identity_does_not_pass_online(self):
        for token in self.tokens:self.tokens[token]={'active':False}
        r=self.run_check('online');self.assertEqual(r['status'],'rejected');self.assertIs(r['identity_verified'],False)
        self.assertEqual(len(self.f.server.requests),1)

    def test_input_replacement_during_introspection_fails_closed(self):
        original=self.f.server.callback
        def change():
            original();p=Path(self.bundle['identities']['recovery']['config']);replacement=p.with_suffix('.new')
            a.put(replacement,p.read_bytes());os.replace(replacement,p)
        self.f.server.callback=change
        r=self.run_check('online');self.assertEqual(r['status'],'rejected');self.assertIs(r['identity_verified'],False)
        self.assertEqual(len(self.f.server.requests),1)

    def test_report_and_arguments_never_echo_credentials_or_subject(self):
        r=self.run_check('online');encoded=json.dumps(r)
        self.assertNotIn(self.bundle['subject'],encoded);self.assertNotIn('fixture-secret',encoded)
        code,out=a.collect([sys.executable,str(Path(target.__file__)), 'local','--secret-do-not-echo'])
        self.assertNotEqual(code,0);self.assertNotIn(b'secret-do-not-echo',out)

    def test_supervisor_rejects_excess_output_and_timeout(self):
        original=subprocess.Popen
        for program,seconds in [("print('x'*9000)",5),("import time;time.sleep(10)",0.1)]:
            children=[]
            def spawn(argv,**kw):
                child=original([sys.executable,'-c',program],**kw);children.append(child);return child
            with patch.object(target.subprocess,'Popen',side_effect=spawn):
                r=target.supervise(self.query(),seconds=seconds)
            self.assertEqual(r['status'],'rejected');self.assertEqual(r['stage'],'supervisor')
            self.assertIsNotNone(children[0].poll())
        # The worker's descendant must die with the group, not write after timeout.
        marker=self.root/'escaped-child';ready=self.root/'child-started'
        descendant="import time;from pathlib import Path;time.sleep(1.5);Path("+repr(str(marker))+").write_text('escaped')"
        program="import subprocess,sys,time;from pathlib import Path;subprocess.Popen([sys.executable,'-c',"+repr(descendant)+"]);Path("+repr(str(ready))+").write_text('ready');time.sleep(20)"
        def spawn(argv,**kw):return original([sys.executable,'-c',program],**kw)
        with patch.object(target.subprocess,'Popen',side_effect=spawn):
            r=target.supervise(self.query(),seconds=0.7)
        self.assertEqual(r['status'],'rejected');self.assertTrue(ready.exists())
        time.sleep(1.2);self.assertFalse(marker.exists())

    def test_unknown_fields_service_kind_and_boolean_schema_rejected(self):
        for change in ({'kind':'service'}, {'schema':True}, {'admin_secret':'must-not-be-read'}):
            value=dict(self.bundle,**change);self.identity.write_bytes(canonical(value))
            self.pin=hashlib.sha256(self.identity.read_bytes()).hexdigest()
            r=self.run_check('online');self.assertEqual(r['status'],'rejected')
        self.assertEqual(self.f.server.requests,[])

    def test_clock_rollback_rejects_local_check(self):
        original=target.kc.Budget
        def budget(seconds):
            walls=iter([100,99])
            return original(seconds,wall=lambda:next(walls),mono=lambda:1)
        with patch.object(target.kc,'Budget',side_effect=budget):
            r=target.execute(self.query())
        self.assertEqual(r['status'],'rejected');self.assertEqual(self.f.server.requests,[])

    def test_worker_nonce_substitution_and_unexpected_text_are_redacted(self):
        original=subprocess.Popen
        for wrong_nonce,stage in [('00'*32,'complete'),('12'*32,'credential-do-not-echo')]:
            r=target.report('local');r['stage']=stage
            raw=canonical(dict(nonce=wrong_nonce,result=r))
            program='import sys;sys.stdin.buffer.read();sys.stdout.buffer.write('+repr(raw)+')'
            def spawn(argv,**kw):return original([sys.executable,'-c',program],**kw)
            with patch.object(target.subprocess,'Popen',side_effect=spawn):
                result=target.supervise(self.query())
            self.assertEqual(result['stage'],'supervisor');self.assertNotIn('credential-do-not-echo',json.dumps(result))

    def test_fixture_with_aliased_temporary_directory(self):
        real=self.root/'canonical-temporary-root';real.mkdir(mode=0o700)
        alias=self.root/'temporary-alias';alias.symlink_to(real,target_is_directory=True)
        env=dict(os.environ,TMPDIR=str(alias),PYTHONDONTWRITEBYTECODE='1')
        # Fresh interpreters avoid tempfile's process-local cached directory.
        # Select only these three tests: never recursively run this regression.
        child=subprocess.run([sys.executable,str(Path(__file__).resolve()),
            'Checks.test_local_pass_is_not_signature_or_authority_verification',
            'Checks.test_online_checks_three_existing_tokens_without_administration',
            'Checks.test_prepare_is_exclusive_private_and_preserves_originals'],
            env=env,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,
            timeout=45,check=False)
        self.assertEqual(child.returncode,0,child.stdout.decode(errors='replace')[-4000:])
        self.assertIn(b'Ran 3 tests',child.stdout)

    def test_public_cli_prepare_and_local_check(self):
        q=self.prepare_query();argv=[sys.executable,str(Path(target.__file__)),'prepare','--minimum-validity','0']
        for key in (*target.ROLES,'holder_ca','subject_file','output'):argv.extend(['--'+key.replace('_','-'),q[key]])
        code,out=a.collect(argv);self.assertEqual(code,0,out);r=json.loads(out)
        code,out=a.collect([sys.executable,str(Path(target.__file__)),'local','--minimum-validity','0',
                            '--identity',q['output'],'--identity-sha256',r['bundle_sha256']])
        self.assertEqual(code,0,out);self.assertEqual(json.loads(out)['status'],'local_checked')


if __name__=='__main__':
    os.umask(0o077)
    unittest.main(verbosity=2)
