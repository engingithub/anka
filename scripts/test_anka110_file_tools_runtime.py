#!/usr/bin/env python3
"""Run real guest C tools using a laptop-built binary and a temporary lab store."""
import argparse
from pathlib import Path
import subprocess
import tempfile
import unittest
ROOT=Path(__file__).resolve().parents[1]
BINARY=None
class FileToolsRuntime(unittest.TestCase):
    def command(self,*args):
        return subprocess.run([str(BINARY),'guest-files-demo',*map(str,args)],capture_output=True,timeout=900)
    def test_fresh_process_cat_wc_and_legacy_readback(self):
        with tempfile.TemporaryDirectory(prefix='anka ft131 ') as tmp:
            store=Path(tmp)/'store'
            args=('--directory',store,'--profile',ROOT/'config/ordinary-file-snapshots.conf','--lab-authority')
            cp=self.command('exercise',*args)
            self.assertEqual(cp.returncode,0,cp.stderr)
            for tool,output in [('cat',b'Anka64\n'),('wc',b'1 7\n'),('cat',b'Anka64\n')]:
                cp=self.command(tool,*args)
                self.assertEqual(cp.returncode,0,cp.stderr)
                self.assertEqual(cp.stdout,output)
            cp=self.command('read',*args)
            self.assertEqual(cp.returncode,0,cp.stderr)
    def test_tools_do_not_create_a_missing_store_or_accept_implicit_authority(self):
        with tempfile.TemporaryDirectory(prefix='anka ft131 missing ') as tmp:
            store=Path(tmp)/'missing'
            args=('--directory',store,'--profile',ROOT/'config/ordinary-file-snapshots.conf')
            for tool in ('cat','wc'):
                cp=self.command(tool,*args)
                self.assertEqual(cp.returncode,2)
                self.assertEqual(cp.stdout,b'')
                cp=self.command(tool,*args,'--lab-authority')
                self.assertEqual(cp.returncode,1)
                self.assertEqual(cp.stdout,b'')
                self.assertFalse(store.exists())
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--binary',type=Path,required=True)
    args,rest=p.parse_known_args();BINARY=args.binary.resolve()
    if not BINARY.is_file():p.error('build the anka binary on your laptop first')
    unittest.main(argv=[__file__,*rest],verbosity=2)
