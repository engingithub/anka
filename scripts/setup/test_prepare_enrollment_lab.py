#!/usr/bin/env python3
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
import prepare_enrollment_lab as target


class Checks(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name).resolve();self.calls=[];self.failure=None
        self.value=dict(schema=1,status='prepared_not_enrolled',login_verified=False,enrolled=False,
                        boot_authorized=False,attempt_consumed=False,live_admission=False)
        self.code=3;self.raw=None
        for name in ('Cargo.toml','target/release/anka','target/setup-enroll-02/installation.json',
                     'target/setup-operator-01/person-subject.txt','target/keycloak-login-01/lab.json',
                     'target/keycloak-login-01/deployment/deployment.json','target/keycloak-login-01/deployment/ca.pem',
                     'scripts/setup/provider_lab.py','scripts/setup/issuer.py','scripts/setup/podman_lab.py',
                     'scripts/setup/keycloak_enrollment.py'):
            p=self.root/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b'fixture');p.chmod(0o700)

    def invoke(self, argv, **kw):
        self.calls.append(argv)
        if argv[0].endswith('/anka'):
            self.assertEqual(argv[1:3],['setup','status'])
            return subprocess.CompletedProcess(argv,self.code,stdout=self.raw if self.raw is not None else json.dumps(self.value).encode())
        return subprocess.CompletedProcess(argv,1 if len(self.calls)-2==self.failure else 0)

    def test_expected_exit_three_validates_and_continues(self):
        target.execute(self.root,self.invoke);self.assertEqual(len(self.calls),7)
        self.assertEqual(self.calls[1][2],'prepare');self.assertEqual(self.calls[2][2],'provision')
        self.assertNotIn('install',[arg for argv in self.calls for arg in argv])

    def test_check_is_read_only_status_only(self):
        target.check(self.root,self.invoke);self.assertEqual(len(self.calls),1)

    def test_zero_exit_or_refusal_is_not_prepared(self):
        for self.code in (0,1,-11):
            with self.assertRaises(target.Stopped):target.check(self.root,self.invoke)

    def test_exit_three_cannot_assert_enrollment_or_login(self):
        for key in ('enrolled','login_verified','boot_authorized','attempt_consumed','live_admission'):
            self.value[key]=True
            with self.assertRaises(target.Stopped):target.check(self.root,self.invoke)
            self.value[key]=False

    def test_boolean_schema_duplicate_or_malformed_json_rejected(self):
        self.value['schema']=True
        with self.assertRaises(target.Stopped):target.check(self.root,self.invoke)
        for self.raw in (b'not json',b'{"schema":1,"schema":1}',b'[]'):
            with self.assertRaises(target.Stopped):target.check(self.root,self.invoke)

    def test_existing_provider_issuer_or_upgrade_stops_before_commands(self):
        for name in ('target/setup-provider-02','target/setup-issuer-02','target/keycloak-login-01/enrollment-upgrade'):
            p=self.root/name;p.mkdir()
            with self.assertRaises(target.Stopped):target.execute(self.root,self.invoke)
            p.rmdir()
        self.assertEqual(self.calls,[])

    def test_symlink_or_missing_subject_stops_before_commands(self):
        p=self.root/'target/setup-operator-01/person-subject.txt';p.unlink()
        with self.assertRaises(target.Stopped):target.check(self.root,self.invoke)
        p.symlink_to(self.root/'Cargo.toml')
        with self.assertRaises(target.Stopped):target.check(self.root,self.invoke)
        self.assertEqual(self.calls,[])

    def test_each_failed_step_stops_suffix(self):
        for self.failure in range(6):
            self.calls=[]
            with self.assertRaises(target.Stopped):target.execute(self.root,self.invoke)
            self.assertEqual(len(self.calls),self.failure+2)

    def test_setup_identity_is_never_recreated(self):
        before=(self.root/'target/setup-enroll-02/installation.json').read_bytes()
        target.execute(self.root,self.invoke)
        self.assertEqual((self.root/'target/setup-enroll-02/installation.json').read_bytes(),before)
        self.assertEqual(sum(argv[0].endswith('/anka') for argv in self.calls),1)


if __name__=='__main__':unittest.main(verbosity=2)
