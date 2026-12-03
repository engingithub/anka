#!/usr/bin/env python3
"""Laptop-only compiled Rust acceptance boundary against local TLS identity fixtures."""
import argparse
import hashlib
import os
from pathlib import Path
import unittest
import acceptance_support as a
from test_integration import Checks

BINARY=None
class CommandChecks(Checks):
    def setUp(self):
        super().setUp()
        self.e.f.runtime=BINARY
        entries=[e for e in self.e.f.m['files'] if e['id']=='runtime']
        self.assertEqual(len(entries),1)
        entries[0].update(path=str(BINARY),sha256=hashlib.sha256(BINARY.read_bytes()).hexdigest(),uid=BINARY.stat().st_uid)
        self.e.f.save();self.e.m['readiness_sha256']=self.e.f.pin.hex();self.e.m['candidate']['bundle']=self.e.f.pin.hex();self.e.save()
        self.t={k:self.e.m[k] for k in ('operation','transaction','provider','baseline','candidate')}
        self.parameters['candidate_sha256']=self.e.pin.hex();self.m['runtime']=str(BINARY)
    def invoke(self,m=None):
        self.number+=1;path=self.path.parent/('command-'+str(self.number)+'.json');pin=a.put(path,self.m if m is None else m)
        return a.rust_call(BINARY,path,pin)
    def test_compiled_commit_and_readonly_recovery(self):
        self.grant();self.parameters['until']=self.until
        result=self.invoke();self.assertEqual(result['status'],'committed');self.assertEqual(result['revision'],1)
        q=a.manifest(self.cfg_path,self.c,self.service.address,BINARY,dict(journal=self.parameters['journal'],reader=a.connection(self.root,'reader'),
            reader_binding=dict(session='11'*32,owner=99,incarnation=99,query=99),version=1),'query')
        before=self.path.read_bytes();self.assertEqual(self.invoke(q)['status'],'committed');self.assertEqual(before,self.path.read_bytes())
    def test_compiled_journal_replay_and_input_denial(self):
        self.grant();self.parameters['until']=self.until
        self.assertEqual(self.invoke()['status'],'committed');self.assertEqual(self.invoke()['status'],'rejected_or_unknown')
    def test_compiled_argument_redaction_and_help(self):
        code,out=a.collect([str(BINARY),'enrollment-provider-lab','--secret-do-not-echo'])
        self.assertEqual(code,1);self.assertNotIn(b'secret-do-not-echo',out);self.assertIn(b'rejected_or_unknown',out)
        code,out=a.collect([str(BINARY),'enrollment-provider-lab','--help']);self.assertEqual(code,0);self.assertIn(b'Acceptance-only',out)
    def test_production_enrollment_remains_unavailable(self):
        code,out=a.collect([str(BINARY),'installation-enrollment'])
        self.assertNotEqual(code,0);self.assertIn(b'"status":"not_enrolled"',out);self.assertIn(b'"published":false',out)

if __name__=='__main__':
    os.umask(0o077);p=argparse.ArgumentParser();p.add_argument('--binary',required=True);args=p.parse_args()
    BINARY=Path(args.binary).resolve(strict=True)
    suite=unittest.TestSuite(CommandChecks(n) for n in CommandChecks.__dict__ if n.startswith('test_'))
    raise SystemExit(not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful())
