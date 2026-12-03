#!/usr/bin/env python3
"""Exact embedded Python integration with real files, mTLS and identity fixtures."""
import copy
import os
from pathlib import Path
import struct
import sys
import unittest
from unittest.mock import patch
from common import *
import acceptance_support as support
import test_provider as fixtures
import integration

class Checks(fixtures.IdentityAdapterChecks):
    def setUp(self):
        super().setUp()
        self.cfg_path=self.path.parent/'provider.json';support.put(self.cfg_path,self.c)
        self.parameters=dict(candidate=str(self.e.path),candidate_sha256=self.e.pin.hex(),caller=support.connection(self.e.f.fixture.root,'holder'),
            verifier=support.connection(self.root,'verifier'),binding=self.b,serial=1,version=1,until=int(time.time())+60,journal=str(self.journal()))
        # The holder's own issuer CA differs from the provider fixture CA.
        self.parameters['caller']['ca']=str(self.root/'ca.pem')
        self.m=support.manifest(self.cfg_path,self.c,self.service.address,self.e.f.runtime,self.parameters)
        self.number=0
    def invoke(self,m=None):
        self.number+=1;path=self.path.parent/('request-'+str(self.number)+'.json')
        pin=support.put(path,self.m if m is None else m)
        return support.python_call(path,pin,self.e.f.runtime)
    def test_embedded_full_identity_commit_and_readonly_query(self):
        self.grant();self.parameters['until']=self.until
        result=self.invoke();self.assertEqual(result,dict(status='committed',serial=1,version=1,revision=1))
        q=support.manifest(self.cfg_path,self.c,self.service.address,self.e.f.runtime,
            dict(journal=self.parameters['journal'],reader=support.connection(self.root,'reader'),reader_binding=fixtures.owner(7),version=1),'query')
        before=self.path.read_bytes();self.assertEqual(self.invoke(q)['status'],'committed');self.assertEqual(before,self.path.read_bytes())
    def test_embedded_identity_alone_is_never_a_local_grant(self):
        self.assertEqual(self.invoke()['status'],'rejected_or_unknown')
        self.assertTrue(Path(self.parameters['journal']).exists())
        self.assertEqual(len(self.e.f.fixture.server.requests),1)
    def test_wrong_pin_and_remote_address_are_rejected(self):
        self.grant();self.parameters['until']=self.until
        bad=copy.deepcopy(self.m);bad['address']='192.0.2.1';self.assertEqual(self.invoke(bad)['status'],'rejected_or_unknown')
        bad=copy.deepcopy(self.m);bad['provider_sha256']='11'*32;self.assertEqual(self.invoke(bad)['status'],'rejected_or_unknown')
        self.assertFalse(Path(self.parameters['journal']).exists())
    def test_changed_file_before_commit_closes_worker_without_record(self):
        self.grant();self.parameters['until']=self.until;count=[0]
        def change():
            count[0]+=1
            if count[0]==2:self.e.f.runtime.write_bytes(b'changed at second observation')
        self.e.f.fixture.server.callback=change
        self.assertEqual(self.invoke()['status'],'rejected_or_unknown');self.assertEqual(count[0],2)
        self.stop();s=fixtures.Store(self.path,self.c)
        try:self.assertIsNone(s.load()['record']);self.assertEqual(s.load()['slot']['status'],'reserved')
        finally:s.close()
    def test_reusing_a_saved_manifest_never_reopens_owner(self):
        self.grant();self.parameters['until']=self.until
        self.assertEqual(self.invoke()['status'],'committed');self.assertEqual(self.invoke()['status'],'rejected_or_unknown')
    def test_request_every_truncation_tail_and_empty_nonce(self):
        raw=support.wire('/private/manifest','11'*32,'/private/runtime')
        for n in range(len(raw)):
            with self.assertRaises(Exception):integration.request(raw[:n])
        for broken in (raw+b'x',raw[:8]+bytes(32)+raw[40:]):
            with self.assertRaises(Exception):integration.request(broken)
    def test_unknown_manifest_fields_and_bool_versions_deny(self):
        self.grant();self.parameters['until']=self.until
        bad=copy.deepcopy(self.m);bad['approved']=True;self.assertEqual(self.invoke(bad)['status'],'rejected_or_unknown')
        bad=copy.deepcopy(self.m);bad['parameters']['version']=True;self.assertEqual(self.invoke(bad)['status'],'rejected_or_unknown')
    def test_source_closure_fits_mac_command_limits(self):
        sizes=[(support.ROOT/p).stat().st_size*2 for p in support.SOURCE_PATHS]
        self.assertLess(max(sizes),120000);self.assertLess(sum(sizes)+(support.ROOT/'scripts/enrollment_provider/bootstrap.py').stat().st_size,240000)

if __name__=='__main__':
    os.umask(0o077)
    suite=unittest.TestSuite(Checks(n) for n in Checks.__dict__ if n.startswith('test_'))
    raise SystemExit(not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful())
