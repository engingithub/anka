#!/usr/bin/env python3
"""Real protected guest tree creation and fresh-process file-tool acceptance."""
import argparse
import fcntl
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
ROOT=Path(__file__).resolve().parents[1]
BINARY=None
class DirectoriesRuntime(unittest.TestCase):
    def command(self,mode,store,*extra,authority=True):
        args=[str(BINARY),'directories-demo',mode,'--directory',str(store),
              '--profile',str(ROOT/'config/directories.conf'),
              '--file-profile',str(ROOT/'config/ordinary-file-snapshots.conf')]
        if authority:args.append('--lab-authority')
        return subprocess.run(args+list(extra),capture_output=True,timeout=1200)
    def test_actual_guest_tree_restart_cat_wc_corruption_and_second_owner(self):
        with tempfile.TemporaryDirectory(prefix='anka dr132 ') as tmp:
            store=Path(tmp)/'tree'
            cp=self.command('exercise',store)
            self.assertEqual(cp.returncode,0,cp.stderr.decode(errors='replace'))
            self.assertEqual(cp.stdout,b'Anka64\n')
            for mode,expected in [('cat',b'Anka64\n'),('wc',b'1 7\n')]:
                cp=self.command(mode,store)
                self.assertEqual(cp.returncode,0,cp.stderr.decode(errors='replace'))
                self.assertEqual(cp.stdout,expected)
            cp=self.command('inspect',store)
            self.assertEqual(cp.returncode,0,cp.stderr)
            state=json.loads(cp.stdout);self.assertEqual(state['nodes'],4)
            self.assertGreater(state['reserved_bytes'],0)
            with (store/'directories.lock').open('rb') as lock:
                fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
                before=(store/'directories.record').read_bytes()
                cp=self.command('inspect',store)
                self.assertNotEqual(cp.returncode,0)
                self.assertEqual((store/'directories.record').read_bytes(),before)
            record=store/'directories.record'
            data=bytearray(record.read_bytes());data[20]^=1;record.write_bytes(data)
            cp=self.command('inspect',store)
            self.assertNotEqual(cp.returncode,0)
            self.assertEqual(cp.stdout,b'')
    def test_missing_store_implicit_authority_and_help(self):
        with tempfile.TemporaryDirectory(prefix='anka dr132 missing ') as tmp:
            store=Path(tmp)/'missing'
            cp=self.command('exercise',store,authority=False)
            self.assertEqual(cp.returncode,2);self.assertFalse(store.exists())
            cp=self.command('inspect',store)
            self.assertEqual(cp.returncode,1);self.assertFalse(store.exists())
        cp=subprocess.run([str(BINARY),'directories-demo','--help'],capture_output=True,timeout=10)
        self.assertEqual(cp.returncode,0)
        self.assertIn(b'--lab-authority',cp.stdout)
    def test_existing_single_file_layout_is_not_migrated(self):
        with tempfile.TemporaryDirectory(prefix='anka dr132 legacy ') as tmp:
            store=Path(tmp)/'legacy';store.mkdir(mode=0o700)
            record=store/'snapshots.record';record.write_bytes(b'preserve-existing-layout')
            cp=self.command('inspect',store)
            self.assertNotEqual(cp.returncode,0)
            self.assertEqual(record.read_bytes(),b'preserve-existing-layout')
            self.assertEqual(sorted(p.name for p in store.iterdir()),['snapshots.record'])
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--binary',type=Path,required=True)
    args,rest=parser.parse_known_args();BINARY=args.binary.resolve()
    if not BINARY.is_file():parser.error('build the anka binary on your laptop first')
    unittest.main(argv=[__file__,*rest],verbosity=2)
