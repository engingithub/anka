#!/usr/bin/env python3
"""Hosted setup tests with actual OpenSSL and private files; no Rust or Keycloak."""
import base64
import hashlib
import importlib.util
import os
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import hosted as w


class Checks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        source_tool=Path(shutil.which('openssl')).resolve(strict=True)
        # Generate once; individual tests still run actual public-key/CSR checks.
        cls.temp=tempfile.TemporaryDirectory(prefix='anka setup key ')
        # The delivery image mounts system binaries with a foreign UID. Exercise
        # the same ownership rule using an owned copy, never weaken production checks.
        cls.tool=source_tool
        if source_tool.stat().st_uid not in (0,os.getuid()):
            cls.tool=Path(cls.temp.name).resolve()/'openssl'
            shutil.copyfile(source_tool,cls.tool);cls.tool.chmod(0o755)
        cls.key=Path(cls.temp.name).resolve()/'machine.key'
        w.openssl(cls.tool,['genpkey','-algorithm','RSA','-pkeyopt','rsa_keygen_bits:3072','-out',str(cls.key)])
        cls.key.chmod(0o600)
    @classmethod
    def tearDownClass(cls):cls.temp.cleanup()
    def setUp(self):
        self.tempdir=tempfile.TemporaryDirectory(prefix='anka setup tests ');self.addCleanup(self.tempdir.cleanup)
        self.root=Path(self.tempdir.name).resolve();self.directory=self.root/'installation'
        self.runtime=self.root/'runtime';w.write_new(self.runtime,b'fixture runtime')
        self.original=w.openssl
        def command(tool,args,data=None):
            if args[0]=='genpkey':
                w.write_new(Path(args[-1]),self.key.read_bytes());return b''
            return self.original(tool,args,data)
        self.patch=patch.object(w,'openssl',side_effect=command);self.patch.start();self.addCleanup(self.patch.stop)
    def wire(self,mode=0,directory=None,runtime=None):
        raw=w.QMAGIC+b'x'*32+bytes([mode])
        for p in (directory or self.directory,runtime or self.runtime,self.tool):
            b=os.fsencode(p);raw+=struct.pack('<I',len(b))+b
        return raw
    def prepare(self):
        result=w.execute(self.wire());self.assertEqual(result[:2],(1,0));return result
    def snapshot(self):return {p.name:(p.read_bytes(),w.stamp(p.stat())) for p in self.directory.iterdir()}
    def test_prepare_then_repeat_preserves_exact_identity(self):
        first=self.prepare();before=self.snapshot();again=w.execute(self.wire())
        self.assertEqual(again[:2],(2,0));self.assertEqual(first[2],again[2]);self.assertEqual(self.snapshot(),before)
        self.assertEqual(self.directory.stat().st_mode&0o777,0o700)
        self.assertTrue(all(p.stat().st_mode&0o777==0o600 for p in self.directory.iterdir()))
    def test_status_is_readonly_and_missing_status_creates_nothing(self):
        self.assertEqual(w.execute(self.wire(1))[0],0);self.assertFalse(self.directory.exists())
        self.prepare();before=self.snapshot();self.assertEqual(w.execute(self.wire(1))[:2],(3,0));self.assertEqual(self.snapshot(),before)
    def test_no_authority_can_be_asserted_in_local_state(self):
        self.prepare();p=self.directory/'installation.json';original=p.read_bytes()
        for flag in w.FLAGS:
            value=w.strict(original);value[flag]=True;p.write_bytes(w.canonical(value))
            self.assertEqual(w.execute(self.wire(1))[0],0)
        p.write_bytes(original)
    def test_tampered_key_csr_and_public_bytes_reject_without_repair(self):
        self.prepare()
        for name in w.FILES:
            p=self.directory/name;raw=p.read_bytes();p.write_bytes(raw+b'!');before=self.snapshot()
            self.assertEqual(w.execute(self.wire())[0],0);self.assertEqual(self.snapshot(),before);p.write_bytes(raw)
    def test_pending_marker_never_resumes_or_regenerates(self):
        self.directory.mkdir(mode=0o700);w.write_new(self.directory/'setup.pending',b'pending')
        before=self.snapshot();self.assertEqual(w.execute(self.wire())[:2],(0,3));self.assertEqual(self.snapshot(),before)
    def test_failure_after_key_creation_retains_uncertain_draft(self):
        count=0
        def fail(tool,args,data=None):
            nonlocal count
            if args[0]=='genpkey':
                count+=1;w.write_new(Path(args[-1]),self.key.read_bytes());raise w.Refused(5)
            return self.original(tool,args,data)
        with patch.object(w,'openssl',side_effect=fail):
            self.assertEqual(w.execute(self.wire())[:2],(0,5));saved=(self.directory/'machine.key').read_bytes()
            self.assertEqual(w.execute(self.wire())[:2],(0,3));self.assertEqual(count,1)
        self.assertEqual((self.directory/'machine.key').read_bytes(),saved)
    def test_runtime_change_preserves_existing_key_and_state(self):
        self.prepare();before=self.snapshot();self.runtime.write_bytes(b'changed runtime')
        self.assertEqual(w.execute(self.wire())[:2],(0,8));self.assertEqual(self.snapshot(),before)
    def test_private_symlinks_permissions_and_hardlinks_rejected(self):
        self.prepare();p=self.directory/'machine.key';raw=p.read_bytes();p.chmod(0o644)
        self.assertEqual(w.execute(self.wire(1))[0],0);p.chmod(0o600)
        link=self.root/'extra-key-link';os.link(p,link);self.assertEqual(w.execute(self.wire(1))[0],0);link.unlink()
        p.unlink();other=self.root/'key';w.write_new(other,raw);p.symlink_to(other)
        self.assertEqual(w.execute(self.wire(1))[0],0)
    def test_directory_alias_refused_and_no_foreign_files_overwritten(self):
        self.directory.mkdir(mode=0o700);w.write_new(self.directory/'foreign',b'keep')
        before=self.snapshot();self.assertEqual(w.execute(self.wire())[0],0);self.assertEqual(self.snapshot(),before)
        alias=self.root/'alias';alias.symlink_to(self.directory,target_is_directory=True)
        self.assertEqual(w.execute(self.wire(directory=alias))[0],0)
    def test_readonly_runtime_hardlink_is_allowed(self):
        os.link(self.runtime,self.root/'runtime-link');self.prepare()
    def test_every_request_truncation_tail_and_reserved_mode(self):
        raw=self.wire()
        for n in range(len(raw)):
            with self.assertRaises(w.Refused):w.request(raw[:n])
        for bad in (raw+b'!',raw[:40]+b'\x06'+raw[41:],raw[:8]+bytes(32)+raw[40:]):
            with self.assertRaises(w.Refused):w.request(bad)
        self.assertFalse(self.directory.exists())
    def test_worker_exact_echo_and_real_key_generation(self):
        raw=self.wire();env={'PATH':'/usr/bin:/bin:/usr/sbin:/sbin','OPENSSL_CONF':'/dev/null'}
        child=subprocess.run([sys.executable,'-I','-B','-c',Path(w.__file__).read_text()],input=raw,
                             stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=env,timeout=60)
        self.assertEqual(child.returncode,0,child.stderr);self.assertEqual(child.stdout[:8+len(raw)],w.RMAGIC+raw)
        self.assertEqual(len(child.stdout),8+len(raw)+112);self.assertEqual(struct.unpack('<2Q',child.stdout[8+len(raw):8+len(raw)+16]),(1,0))
        self.assertNotIn(b'PRIVATE KEY',child.stdout)
    def test_missing_dependency_creates_no_installation(self):
        raw=self.wire();self.runtime.unlink();self.assertEqual(w.execute(raw)[0],0);self.assertFalse(self.directory.exists())
    def test_strict_manifest_types_and_fields(self):
        self.prepare();p=self.directory/'installation.json';original=p.read_bytes()
        for changes in ({'schema':True},{'surprise':1},{'state':'enrolled'},{'files':{}},{'installation_id':'0'*64}):
            v=w.strict(original);v.update(changes);p.write_bytes(w.canonical(v));self.assertEqual(w.execute(self.wire(1))[0],0)
        p.write_bytes(original)
    def test_changed_input_during_inspection_rejected(self):
        self.prepare()
        def mutate(tool,args,data=None):
            value=self.original(tool,args,data)
            if args[0]=='req':
                p=self.directory/'machine.key';copy=self.directory/'replacement';w.write_new(copy,p.read_bytes());os.replace(copy,p)
            return value
        with patch.object(w,'openssl',side_effect=mutate):self.assertEqual(w.execute(self.wire(1))[:2],(0,6))
    def test_process_exit_after_manifest_keeps_pending_fence(self):
        entry="""import importlib.util,sys,os
spec=importlib.util.spec_from_file_location('setup_worker',sys.argv[1]);w=importlib.util.module_from_spec(spec);spec.loader.exec_module(w)
original=w.sync_dir
def crash(path):
 original(path)
 if (path/'installation.json').exists() and (path/'setup.pending').exists():os._exit(73)
w.sync_dir=crash
raise SystemExit(w.main())
"""
        child=subprocess.run([sys.executable,'-I','-B','-c',entry,str(Path(w.__file__).resolve())],
            input=self.wire(),stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=60)
        self.assertEqual(child.returncode,73);self.assertTrue((self.directory/'installation.json').exists())
        before=self.snapshot();self.assertEqual(w.execute(self.wire())[:2],(0,3));self.assertEqual(self.snapshot(),before)
    def test_competing_processes_create_only_one_identity(self):
        argv=[sys.executable,'-I','-B','-c',Path(w.__file__).read_text()]
        children=[subprocess.Popen(argv,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE) for _ in range(2)]
        try:
            for child in children:child.stdin.write(self.wire());child.stdin.close();child.stdin=None
            statuses=[]
            for child in children:
                raw,err=child.communicate(timeout=60);self.assertEqual(child.returncode,0,err)
                statuses.append(struct.unpack('<Q',raw[8+len(self.wire()):8+len(self.wire())+8])[0])
            self.assertEqual(statuses.count(1),1);self.assertTrue(all(x in (0,1,2) for x in statuses))
            self.assertEqual(w.execute(self.wire(1))[:2],(3,0))
        finally:
            for child in children:
                if child.poll() is None:child.kill()
                child.wait()

    def test_corrupt_csr_signature_with_matching_manifest_hash_rejected(self):
        self.prepare();p=self.directory/'machine.csr'
        encoded=b''.join(line for line in p.read_bytes().splitlines() if not line.startswith(b'-----'))
        der=bytearray(base64.b64decode(encoded,validate=True));der[-1]^=1
        encoded=base64.b64encode(der)
        pem=b'-----BEGIN CERTIFICATE REQUEST-----\n'+b'\n'.join(encoded[n:n+64] for n in range(0,len(encoded),64))+b'\n-----END CERTIFICATE REQUEST-----\n'
        p.write_bytes(pem)
        manifest=self.directory/'installation.json';value=w.strict(manifest.read_bytes());value['files']['machine.csr']=w.digest(pem)
        manifest.write_bytes(w.canonical(value));before=self.snapshot()
        self.assertEqual(w.execute(self.wire(1))[:2],(0,5));self.assertEqual(self.snapshot(),before)
    def test_verify_zero_exit_requires_affirmative_signature_result(self):
        for stderr in (b'',b'verify failure\n',b'verify OK\nverify failure\n',b'unexpected diagnostic'):
            completed=subprocess.CompletedProcess([],0,stdout=b'',stderr=stderr)
            with patch.object(w.subprocess,'run',return_value=completed):
                with self.assertRaises(w.Refused):self.original(self.tool,['req','-verify','-noout'])
        for marker in (b'verify OK\n',b'Certificate request self-signature verify OK\n'):
            for stdout,stderr in ((marker,b''),(b'',marker)):
                completed=subprocess.CompletedProcess([],0,stdout=stdout,stderr=stderr)
                with patch.object(w.subprocess,'run',return_value=completed):
                    self.assertEqual(self.original(self.tool,['req','-verify','-noout']),stdout)
        completed=subprocess.CompletedProcess([],0,stdout=b'verify OK',stderr=b'verify failure')
        with patch.object(w.subprocess,'run',return_value=completed):
            with self.assertRaises(w.Refused):self.original(self.tool,['req','-verify','-noout'])

    def test_unknown_state_is_not_deleted(self):
        self.directory.mkdir(mode=0o700);before=self.snapshot()
        self.assertEqual(w.execute(self.wire())[0],0);self.assertEqual(self.snapshot(),before)


if __name__=='__main__':
    os.umask(0o077);unittest.main(verbosity=2)
