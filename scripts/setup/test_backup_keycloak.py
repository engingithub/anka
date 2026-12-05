#!/usr/bin/env python3
import copy
import io
import json
import os
from pathlib import Path
import tarfile
import tempfile
import sys
import unittest
from unittest.mock import patch
import backup_keycloak as b


class Checks(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(prefix='anka backup check ');self.addCleanup(self.temp.cleanup)
        self.base=Path(self.temp.name).resolve();self.root=self.base/'lab';self.root.mkdir(mode=0o700)
        self.destination=self.base/'backups/one';self.calls=[];self.fail=None;self.change=False
        b.k.w.write_new(self.root/'lab.json',b'{"fixture":true}')
        b.k.w.write_new(self.root/'admin.secret',b'private-test-value')
        self.selection=({'name':'anka-su111-12345678','images':{'database':'1'*64,'keycloak':'2'*64}},
                        {'fixture':True},{'Id':'database-id'},{'Id':'server-id'})
        p=patch.object(b,'selected',side_effect=lambda root:copy.deepcopy(self.selection));p.start();self.addCleanup(p.stop)
        p=patch.object(b,'capture',side_effect=self.capture);p.start();self.addCleanup(p.stop)

    def capture(self,argv,output,errors,source=None,timeout=600):
        self.calls.append(argv)
        if self.fail and self.fail in argv:raise b.k.Refused('backup_command_failed')
        if not errors.exists():b.k.w.write_new(errors,b'')
        if 'pg_dumpall' in argv:data=b'CREATE ROLE keycloak;\n'
        elif 'pg_dump' in argv:data=b'PGDMPsynthetic-test-only'
        elif 'pg_restore' in argv:
            self.assertEqual(source,self.destination/'keycloak.dump');data=b'; synthetic table of contents\n'
        else:data=b'{}\n'
        b.k.w.write_new(output,data)
        if 'save' in argv:
            path=Path(argv[argv.index('--output')+1])
            with tarfile.open(path,'w') as archive:
                raw=b'[]';info=tarfile.TarInfo('manifest.json');info.size=len(raw);archive.addfile(info,io.BytesIO(raw))
            if self.change:(self.root/'admin.secret').write_bytes(b'changed-secret')

    def test_backup_complete_includes_dump_globals_state_images_and_hashes(self):
        original={p.name:p.read_bytes() for p in self.root.iterdir()}
        result=b.backup(self.root,self.destination);self.assertEqual(result,self.destination)
        self.assertFalse((result/'INCOMPLETE').exists())
        value=json.loads((result/'COMPLETE.json').read_bytes())
        self.assertFalse(value['restore_drill_passed']);self.assertFalse(value['encrypted_by_this_tool'])
        for name,digest in value['files'].items():self.assertEqual(b.sha(result/name),digest)
        for p in result.iterdir():self.assertEqual(p.stat().st_mode&0o777,0o600)
        self.assertEqual(result.stat().st_mode&0o777,0o700)
        with tarfile.open(result/'keycloak-lab-state.tar.gz') as archive:
            self.assertEqual(archive.extractfile('lab/admin.secret').read(),b'private-test-value')
        self.assertEqual(original,{p.name:p.read_bytes() for p in self.root.iterdir()})
        self.assertTrue(all(argv[1] in ('exec','save','version','network','volume') for argv in self.calls))
        self.assertNotIn('-t',[arg for argv in self.calls for arg in argv])

    def test_dump_failure_never_marks_complete_or_changes_services(self):
        self.fail='pg_dump'
        with self.assertRaises(b.k.Refused):b.backup(self.root,self.destination)
        self.assertTrue((self.destination/'INCOMPLETE').exists());self.assertFalse((self.destination/'COMPLETE.json').exists())
        self.assertEqual(len(self.calls),2)

    def test_image_failure_preserves_private_partial_backup(self):
        self.fail='save'
        with self.assertRaises(b.k.Refused):b.backup(self.root,self.destination)
        self.assertTrue((self.destination/'keycloak.dump').exists());self.assertFalse((self.destination/'COMPLETE.json').exists())

    def test_lab_change_during_backup_refuses_completion(self):
        self.change=True
        with self.assertRaisesRegex(b.k.Refused,'lab_files_changed'):b.backup(self.root,self.destination)
        self.assertFalse((self.destination/'COMPLETE.json').exists())

    def test_existing_output_refused_before_dump(self):
        self.destination.mkdir(parents=True)
        with self.assertRaisesRegex(b.k.Refused,'destination_exists'):b.backup(self.root,self.destination)
        self.assertEqual(self.calls,[])

    def test_symlink_in_state_refused_before_dump(self):
        (self.root/'alias').symlink_to(self.root/'admin.secret')
        with self.assertRaises(b.k.Refused):b.backup(self.root,self.destination)
        self.assertEqual(self.calls,[]);self.assertFalse(self.destination.exists())

    def test_output_inside_lab_or_repository_refused(self):
        for dest in (self.root/'backup',Path(b.__file__).resolve().parents[2]/'target/backup'):
            with self.assertRaises(b.k.Refused):b.backup(self.root,dest)
        self.assertEqual(self.calls,[])

    def test_roles_and_database_use_no_password_or_tty_arguments(self):
        b.backup(self.root,self.destination)
        for argv in self.calls[:2]:
            self.assertIn('--no-password',argv);self.assertIn('--username=keycloak',argv)
            self.assertFalse(any('private-test-value' in arg for arg in argv))

    def test_verify_accepts_complete_backup_and_rejects_corruption(self):
        b.backup(self.root,self.destination);b.verify(self.destination)
        (self.destination/'keycloak.dump').write_bytes(b'corrupted')
        with self.assertRaisesRegex(b.k.Refused,'checksum'):b.verify(self.destination)

    def test_verify_rejects_incomplete_marker_even_with_manifest(self):
        b.backup(self.root,self.destination)
        b.k.w.write_new(self.destination/'INCOMPLETE',b'pending')
        with self.assertRaisesRegex(b.k.Refused,'incomplete_backup'):b.verify(self.destination)

    def test_empty_and_public_readonly_metadata_are_backed_up_privately(self):
        p=self.root/'empty';p.write_bytes(b'');p.chmod(0o644)
        b.backup(self.root,self.destination)
        with tarfile.open(self.destination/'keycloak-lab-state.tar.gz') as archive:
            self.assertEqual(archive.extractfile('lab/empty').read(),b'')
            self.assertEqual(archive.getmember('lab/empty').mode,0o600)


class CaptureChecks(unittest.TestCase):
    def test_real_process_streams_binary_to_private_file_without_terminal_output(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp);source=root/'input';source.write_bytes(b'\x00private-test-value\xff')
            out=root/'output';err=root/'errors'
            b.capture([sys.executable,'-c','import sys; sys.stdout.buffer.write(sys.stdin.buffer.read())'],out,err,source=source)
            self.assertEqual(out.read_bytes(),source.read_bytes());self.assertEqual(out.stat().st_mode&0o777,0o600)

    def test_failed_real_process_is_rejected_and_stderr_kept_private(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp);out=root/'output';err=root/'errors'
            with self.assertRaisesRegex(b.k.Refused,'backup_command_failed'):
                b.capture([sys.executable,'-c','import sys; sys.stderr.write("private-error"); sys.exit(1)'],out,err)
            self.assertEqual(err.read_text(),'private-error');self.assertEqual(err.stat().st_mode&0o777,0o600)


if __name__=='__main__':unittest.main(verbosity=2)
