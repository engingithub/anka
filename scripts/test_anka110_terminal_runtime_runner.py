#!/usr/bin/env python3
"""Host-only checks of live output mirroring; never invokes Rust or a guest."""
import io
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from anka_terminal_runtime import run_mirrored

class RunnerOutput(unittest.TestCase):
    def test_live_exact_log_and_nonzero_exit(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            ack=root/'visible'
            class Mirror(io.StringIO):
                def write(self,value):
                    count=super().write(value)
                    if 'ready\n' in self.getvalue():ack.touch()
                    return count
            mirror=Mirror()
            # The child cannot complete until its first output is visible.
            # Include stderr and a UTF-8 character split across writes.
            script="""import os,sys,time
from pathlib import Path
print('ready',flush=True)
while not Path(sys.argv[1]).exists():time.sleep(0.01)
os.write(2,b'stderr: '+bytes([0xe2]))
time.sleep(0.15)
os.write(2,bytes([0x9c,0x93])+b'\\n')
sys.exit(7)
"""
            log=root/'example.log'
            result=run_mirrored([sys.executable,'-c',script,str(ack)],log=log,
                                cwd=tmp,env=os.environ,mirror=mirror,timeout=10)
            self.assertEqual(result.returncode,7)
            expected='ready\nstderr: ✓\n'
            self.assertEqual(log.read_bytes(),expected.encode('utf-8'))
            self.assertEqual(mirror.getvalue(),expected)
    def test_timeout_keeps_partial_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            log=Path(tmp)/'timeout.log';mirror=io.StringIO()
            with self.assertRaises(subprocess.TimeoutExpired):
                run_mirrored([sys.executable,'-c',"import time;print('started',flush=True);time.sleep(60)"],
                             log=log,cwd=tmp,env=os.environ,mirror=mirror,timeout=2)
            self.assertEqual(log.read_text(),'started\n')
            self.assertEqual(mirror.getvalue(),'started\n')

if __name__=='__main__':unittest.main(verbosity=2)
