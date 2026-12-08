#!/usr/bin/env python3
"""Subprocess tests of a laptop-built anka. No Rust compilation in this script."""
import argparse
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
ROOT=Path(__file__).resolve().parents[1]
BINARY=None
class GuestFilesRuntime(unittest.TestCase):
    def command(self,*args,expected=0):
        cp=subprocess.run([str(BINARY),'guest-files-demo',*map(str,args)],capture_output=True,text=True,timeout=900)
        self.assertEqual(cp.returncode,expected,cp.stdout+cp.stderr)
        return cp
    def run_store(self,mode,path,profile,expected=0):
        return self.command(mode,'--directory',path,'--profile',profile,'--lab-authority',expected=expected)
    def test_real_guest_lifecycle_fresh_process_and_exclusive_provision(self):
        with tempfile.TemporaryDirectory(prefix='anka gf130 guest ') as tmp:
            path=Path(tmp)/'store';profile=ROOT/'config/ordinary-file-snapshots.conf'
            for mode in ('exercise','read'):
                result=json.loads(self.run_store(mode,path,profile).stdout.splitlines()[-1])
                self.assertEqual(result['status'],'passed');self.assertTrue(result['guest_c'])
                self.assertTrue(result['lab_authority']);self.assertEqual(result['bytes'],7)
            before={p.name:p.read_bytes() for p in path.iterdir() if p.is_file()}
            self.run_store('exercise',path,profile,expected=1)
            self.assertEqual(before,{p.name:p.read_bytes() for p in path.iterdir() if p.is_file()})
    def test_explicit_lab_flag_and_profile_precede_provision(self):
        with tempfile.TemporaryDirectory(prefix='anka gf130 denied ') as tmp:
            path=Path(tmp)/'store';profile=Path(tmp)/'bad.conf';profile.write_text('bad profile\n')
            self.command('exercise','--directory',path,'--profile',profile,expected=2)
            self.run_store('exercise',path,profile,expected=1);self.assertFalse(path.exists())
    def test_help(self):
        self.assertIn('NEW FS129',self.command('--help').stdout)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--binary',type=Path,required=True)
    args,rest=p.parse_known_args();BINARY=args.binary.resolve()
    if not BINARY.is_file():p.error('build the anka binary on your laptop first')
    unittest.main(argv=[__file__,*rest],verbosity=2)
