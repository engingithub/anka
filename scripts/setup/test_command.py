#!/usr/bin/env python3
"""Laptop-only compiled setup CLI acceptance; deliberately not run in delivery."""
import argparse
import json
import os
from pathlib import Path
import sys
import unittest
import test_setup as fixtures
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'enrollment_provider'))
from acceptance_support import collect

parser=argparse.ArgumentParser();parser.add_argument('--binary',required=True);args=parser.parse_args()
BINARY=Path(args.binary).resolve(strict=True)
class Checks(unittest.TestCase):
    setUpClass=classmethod(fixtures.Checks.setUpClass.__func__)
    tearDownClass=classmethod(fixtures.Checks.tearDownClass.__func__)
    setUp=fixtures.Checks.setUp
    snapshot=fixtures.Checks.snapshot
    def invoke(self,status=False):
        cmd=[str(BINARY),'setup']+(['status'] if status else [])+['--directory',str(self.directory),'--json','--python',str(Path(sys.executable).resolve()),'--openssl',str(self.tool)]
        code,out=collect(cmd,seconds=85);return code,json.loads(out)
    def test_compiled_prepare_status_and_repeat(self):
        code,value=self.invoke();self.assertEqual(code,3);self.assertEqual(value['status'],'prepared_not_enrolled')
        self.assertTrue(all(value[k] is False for k in fixtures.w.FLAGS));self.assertIs(value['login_verified'],False)
        before=self.snapshot()
        for status in (True,False):
            code,value=self.invoke(status);self.assertEqual(code,3);self.assertEqual(value['status'],'prepared_not_enrolled');self.assertEqual(self.snapshot(),before)
    def test_compiled_tampered_state_never_authorizes_boot(self):
        self.assertEqual(self.invoke()[0],3);p=self.directory/'installation.json';value=json.loads(p.read_bytes());value['enrolled']=True;p.write_bytes(fixtures.w.canonical(value))
        before=self.snapshot();self.assertEqual(self.invoke(True)[0],1)
        code,_=collect([str(BINARY),'boot']);self.assertEqual(code,1);self.assertEqual(self.snapshot(),before)
    def test_compiled_login_cannot_override_trusted_deployment(self):
        code,out=collect([str(BINARY),'setup','login','--deployment','/untrusted/private-do-not-echo'])
        self.assertEqual(code,1);self.assertNotIn(b'private-do-not-echo',out)
        self.assertFalse(self.directory.exists())
        code,out=collect([str(BINARY),'setup','--help']);self.assertEqual(code,0);self.assertIn(b'login',out)

    def test_compiled_issuance_modes_cannot_override_trust(self):
        for mode in ('enroll','reconcile','handoff'):
            code,out=collect([str(BINARY),'setup',mode,'--issuer','private-do-not-echo'])
            self.assertEqual(code,1);self.assertNotIn(b'private-do-not-echo',out)
        code,out=collect([str(BINARY),'setup','--help']);self.assertEqual(code,0)
        self.assertIn(b'enroll',out);self.assertIn(b'reconcile',out)
    def test_compiled_reconciliation_of_missing_draft_never_authorizes(self):
        code,out=collect([str(BINARY),'setup','reconcile','--directory',str(self.directory),'--json',
                          '--python',str(Path(sys.executable).resolve()),'--openssl',str(self.tool)],seconds=85)
        self.assertEqual(code,1);value=json.loads(out)
        self.assertTrue(all(value[k] is False for k in fixtures.w.FLAGS))

    def test_compiled_handoff_refuses_token_and_profile_overrides(self):
        for option in ('--token','--handoff','--provider','--profile','--private-setup-pipe-v1'):
            code,out=collect([str(BINARY),'setup','handoff',option,'private-do-not-echo'])
            self.assertEqual(code,1);self.assertNotIn(b'private-do-not-echo',out)
        code,out=collect([str(BINARY),'setup','--help'])
        self.assertEqual(code,0);self.assertIn(b'handoff',out)
        self.assertFalse(self.directory.exists())
        # Exercise the compiled duplex entry's early-denial final frame and EOF.
        code,out=collect([str(BINARY),'setup','handoff','--directory',str(self.directory),'--json',
                          '--python',str(Path(sys.executable).resolve()),'--openssl',str(self.tool)],seconds=85)
        self.assertEqual(code,1);value=json.loads(out)
        self.assertTrue(all(value[k] is False for k in fixtures.w.FLAGS))
        self.assertFalse(self.directory.exists())

    def test_compiled_missing_status_and_argument_redaction(self):
        self.assertEqual(self.invoke(True)[0],1);self.assertFalse(self.directory.exists())
        code,out=collect([str(BINARY),'setup','--private-do-not-echo']);self.assertEqual(code,1);self.assertNotIn(b'private-do-not-echo',out)
        code,out=collect([str(BINARY),'setup','--help']);self.assertEqual(code,0);self.assertIn(b'prepared_not_enrolled',out)
        self.assertFalse(self.directory.exists())

if __name__=='__main__':
    os.umask(0o077);unittest.main(argv=[sys.argv[0]],verbosity=2)
