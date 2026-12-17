#!/usr/bin/env python3
"""Exercise shell selections with inert commands, including macOS Bash semantics."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
ROOT=Path(__file__).resolve().parents[1]
class Runner(unittest.TestCase):
    def test_selectors_compile_before_guests_and_never_run_unselected_suite(self):
        for selector in ('--native','--rust','--guest-only','--abi2-only','--focused-only','--full-regression'):
            with self.subTest(selector=selector),tempfile.TemporaryDirectory() as d:
                root=Path(d);(root/'scripts').mkdir();(root/'bin').mkdir()
                (root/'scripts/check.sh').write_bytes((ROOT/'scripts/check-anka110-target-headers-runtime.sh').read_bytes())
                shim=root/'bin/python3';shim.write_text('#!/bin/sh\nprintf "%s\\n" "$*" >> "$TH141_CALLS"\nexit 0\n');shim.chmod(0o755)
                env=dict(os.environ,PATH=str(root/'bin')+os.pathsep+os.environ['PATH'],TH141_CALLS=str(root/'calls'))
                result=subprocess.run(['bash',str(root/'scripts/check.sh'),selector],env=env,capture_output=True,text=True)
                self.assertEqual(result.returncode,0,result.stderr)
                calls=(root/'calls').read_text().splitlines()
                build=[i for i,c in enumerate(calls) if '--no-run' in c]
                guest=[i for i,c in enumerate(calls) if '--ignored' in c]
                self.assertEqual(bool(build),selector!='--native')
                self.assertEqual(bool(guest),selector in ('--rust','--guest-only','--abi2-only'))
                if guest:self.assertLess(build[0],guest[0]);self.assertIn('--exact',calls[guest[0]])
                if selector=='--abi2-only':
                    self.assertIn('th141_target_headers_abi2_continuation',calls[guest[0]])
                    self.assertNotIn('th141_target_headers_guest_integration',calls[guest[0]])
                self.assertEqual(any('regressions.log' in c for c in calls),selector=='--full-regression')
                self.assertEqual(any('focused.log' in c for c in calls),selector in ('--rust','--focused-only','--abi2-only'))
                if selector=='--abi2-only':
                    for log in ('focused.log','ingress.log','service.log','storage.log'):
                        self.assertLess(next(i for i,c in enumerate(calls) if log in c),guest[0])
    def test_selected_storage_file_reaches_every_cargo_call_without_clamping(self):
        for value in (None,'/operator/explicit-storage.conf',''):
            with self.subTest(value=value),tempfile.TemporaryDirectory() as d:
                root=Path(d);(root/'scripts').mkdir();(root/'bin').mkdir()
                (root/'scripts/check.sh').write_bytes((ROOT/'scripts/check-anka110-target-headers-runtime.sh').read_bytes())
                shim=root/'bin/python3'
                shim.write_text('#!/bin/sh\nprintf "%s\\n" "$ANKA_COMPILER_STORAGE_CONFIG" >> "$TH141_CALLS"\nexit 0\n');shim.chmod(0o755)
                env=dict(os.environ,PATH=str(root/'bin')+os.pathsep+os.environ['PATH'],TH141_CALLS=str(root/'calls'))
                env.pop('ANKA_COMPILER_STORAGE_CONFIG',None)
                if value is not None:env['ANKA_COMPILER_STORAGE_CONFIG']=value
                r=subprocess.run(['bash',str(root/'scripts/check.sh'),'--abi2-only'],env=env,capture_output=True,text=True)
                self.assertEqual(r.returncode,0,r.stderr)
                values=(root/'calls').read_text().splitlines()
                self.assertEqual(values,[value if value is not None else str(root/'config/compiler-storage-large.conf')]*6)
    def test_failed_storage_preflight_stops_before_guest(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);(root/'scripts').mkdir();(root/'bin').mkdir()
            (root/'scripts/check.sh').write_bytes((ROOT/'scripts/check-anka110-target-headers-runtime.sh').read_bytes())
            shim=root/'bin/python3'
            shim.write_text('#!/bin/sh\nprintf "%s\\n" "$*" >> "$TH141_CALLS"\ncase "$*" in *focused.log*) exit 101;; esac\nexit 0\n');shim.chmod(0o755)
            env=dict(os.environ,PATH=str(root/'bin')+os.pathsep+os.environ['PATH'],TH141_CALLS=str(root/'calls'))
            r=subprocess.run(['bash',str(root/'scripts/check.sh'),'--abi2-only'],env=env,capture_output=True,text=True)
            self.assertEqual(r.returncode,101,r.stderr)
            calls=(root/'calls').read_text()
            self.assertIn('--no-run',calls);self.assertIn('focused.log',calls)
            self.assertNotIn('--ignored',calls)
    def test_invalid_selector_refuses_without_work(self):
        r=subprocess.run(['bash',str(ROOT/'scripts/check-anka110-target-headers-runtime.sh'),'--all-accidentally'],capture_output=True)
        self.assertEqual(r.returncode,2)
if __name__=='__main__':unittest.main(verbosity=2)
