#!/usr/bin/env python3
"""Offline operator selection tests. Never touches system roots or Keycloak."""
import copy
import os
from pathlib import Path
import unittest
from unittest.mock import patch
import test_boot as fixture
import boot_operator as target
import boot_worker
import hosted as w
import common as ep

class Checks(fixture.Checks):
    def setUp(self):
        super().setUp()
        self.provider=self.root/'operator-provider';self.provider.mkdir(mode=0o700)
        w.write_new(self.provider/'provider.json',ep.canonical(self.cfg))
        w.write_new(self.provider/'ca.pem',(self.f.root/'ca.pem').read_bytes())
        self.images=self.boot_root
        self.descriptor=dict(schema=1,profile='anka-cc2-boot-images-v1',expected_exit=42)
        for name in ('bootstrap','target'):
            self.descriptor[name]=dict(manifest=self.p[name]['manifest'],sha256=self.p[name]['sha256'],module_sha256=w.digest((self.images/name/'module.aom').read_bytes()))
        w.write_new(self.images/'images.json',ep.canonical(self.descriptor))
        self.destination=self.root/'operator-installed';self.output=self.root/'operator-staged'
        q=patch.object(boot_worker,'root',return_value=self.destination);q.start();self.addCleanup(q.stop)
    def stage_boot_selection(self):target.stage(self.output,self.directory,self.images,self.provider,self.service.address[1])
    def test_operator_stage_install_preserves_authority_and_sources(self):
        before=self.provider_state();source=(self.images/'images.json').read_bytes();self.stage_boot_selection()
        with patch.object(os,'geteuid',return_value=0):target.install(self.output)
        p=boot_worker.validate(ep.parse((self.destination/'boot.json').read_bytes()))
        self.assertEqual(p['record'],self.p['record']);self.assertEqual(p['runtime'],self.p['runtime'])
        for name in ('bootstrap','target'):
            for file in ('artifact.bytes','artifact.record','module.aom'):
                dest=self.destination/name/file
                self.assertEqual(dest.read_bytes(),(self.images/name/file).read_bytes());self.assertEqual(dest.stat().st_mode&0o777,0o444)
        self.assertEqual((self.images/'images.json').read_bytes(),source);self.assertEqual(self.provider_state(),before)
    def test_operator_stage_and_install_are_exclusive(self):
        self.stage_boot_selection();before=(self.output/'boot.json').read_bytes()
        with self.assertRaises(FileExistsError):self.stage_boot_selection()
        self.assertEqual((self.output/'boot.json').read_bytes(),before)
        with patch.object(os,'geteuid',return_value=0):
            target.install(self.output)
            with self.assertRaises(FileExistsError):target.install(self.output)
    def test_operator_changed_module_refused_before_staging(self):
        (self.images/'target/module.aom').write_bytes(b'changed')
        with self.assertRaises(Exception):self.stage_boot_selection()
        self.assertFalse(self.output.exists())
    def test_operator_bad_descriptor_and_boolean_types_rejected(self):
        for change in ({'schema':True},{'expected_exit':True},{'extra':1}):
            with self.subTest(change=change),self.assertRaises(Exception):target.descriptor(ep.canonical(dict(self.descriptor,**change)))
        with self.assertRaises(Exception):target.descriptor(b'{"schema":1,"schema":1}')
    def test_operator_unprivileged_install_creates_no_destination(self):
        self.stage_boot_selection()
        with patch.object(os,'geteuid',return_value=501),self.assertRaises(Exception):target.install(self.output)
        self.assertFalse(self.destination.exists())

    def test_operator_explicit_boot_replacement_preserves_previous_images(self):
        import operator_selection as selections
        self.stage_boot_selection()
        with patch.object(os,'geteuid',return_value=0):target.install(self.output)
        original=selections.tree(self.destination,True)
        # Simulate a different prior selected runtime, retaining valid stored images.
        p=ep.parse((self.destination/'boot.json').read_bytes());p['runtime']='f'*64
        (self.destination/'boot.json').chmod(0o600);(self.destination/'boot.json').write_bytes(ep.canonical(p))
        previous=selections.tree(self.destination,True);expected=selections.fingerprint(previous)
        with patch.object(os,'geteuid',return_value=0):
            with self.assertRaises(selections.Stopped):target.install(self.output,'e'*64)
            self.assertEqual(selections.tree(self.destination,True),previous)
            target.install(self.output,expected)
        self.assertEqual(selections.tree(self.destination,True),original)
        retired=list(self.destination.parent.glob(self.destination.name+'.retired-*'))
        self.assertEqual(len(retired),1);self.assertEqual(selections.tree(retired[0],True),previous)
        self.assertEqual((self.destination/'target/artifact.bytes').stat().st_mode&0o777,0o444)

if __name__=='__main__':
    os.umask(0o077)
    names=[n for n in Checks.__dict__ if n.startswith('test_operator_')]
    raise SystemExit(not unittest.TextTestRunner(verbosity=2).run(unittest.TestSuite(Checks(n) for n in names)).wasSuccessful())
