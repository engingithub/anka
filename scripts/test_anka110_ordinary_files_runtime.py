#!/usr/bin/env python3
"""Exercise the real host-side Rust witness in separate OS processes.
No Rust build here, no mock storage and no production authority or boot state.
"""
import argparse
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

BINARY = None
CONTENT = b"Hello from an ordinary Anka64 file.\n"

class RuntimeChecks(unittest.TestCase):
    def invoke(self, *args, expected=0):
        cp = subprocess.run([str(BINARY), "ordinary-files-demo", *map(str, args)],
                            capture_output=True, text=True, timeout=60)
        self.assertEqual(cp.returncode, expected, cp.stdout + cp.stderr)
        return cp

    def report(self, cp, mode):
        rows = [json.loads(line) for line in cp.stdout.splitlines() if line.startswith("{")]
        self.assertEqual(len(rows), 1, cp.stdout)
        report = rows[0]
        self.assertEqual(report["profile"], "of128-r1-host-lab")
        self.assertEqual(report["status"], "passed")
        self.assertEqual(report["mode"], mode)
        self.assertIs(report["guest_c"], False)
        self.assertIs(report["lab_authority"], True)
        self.assertEqual(report["revision"], 2)
        self.assertEqual(report["bytes"], len(CONTENT))
        return report

    def test_create_write_close_reopen_read_then_fresh_process(self):
        with tempfile.TemporaryDirectory(prefix="anka ordinary files ") as root:
            path = Path(root) / "namespace"
            first = self.report(self.invoke("exercise", "--directory", path, "--lab-authority"), "exercise")
            self.assertEqual((path / "version-0000000000000001.bytes").read_bytes(), b"")
            self.assertEqual((path / "version-0000000000000002.bytes").read_bytes(), CONTENT)
            self.assertEqual((path / "ordinary.record").stat().st_size, 1024)
            second = self.report(self.invoke("read", "--directory", path, "--lab-authority"), "read")
            for key in ("anchor", "installation", "object", "generation", "revision", "bytes", "owner_charged"):
                self.assertEqual(first[key], second[key], key)
            snapshot = {p.name: p.read_bytes() for p in path.iterdir()}
            self.invoke("exercise", "--directory", path, "--lab-authority", expected=1)
            self.assertEqual(snapshot, {p.name: p.read_bytes() for p in path.iterdir()})

    def test_explicit_lab_authority_and_existing_directory_required(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / "absent"
            self.invoke("exercise", "--directory", path, expected=2)
            self.assertFalse(path.exists())
            self.invoke("read", "--directory", path, "--lab-authority", expected=1)
            self.assertFalse(path.exists())
            self.invoke("exercise", "--directory", root, "--lab-authority", expected=1)
            self.assertEqual(list(Path(root).iterdir()), [])

    def test_corrupted_content_never_reports_success(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / "namespace"
            self.invoke("exercise", "--directory", path, "--lab-authority")
            payload = path / "version-0000000000000002.bytes"
            payload.write_bytes(b"X" + CONTENT[1:])
            cp = self.invoke("read", "--directory", path, "--lab-authority", expected=1)
            self.assertNotIn('"status":"passed"', cp.stdout)
            self.assertEqual(payload.read_bytes(), b"X" + CONTENT[1:])

    def test_help_is_readonly(self):
        cp = self.invoke("--help")
        self.assertIn("Host-side lab witness", cp.stdout)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", required=True, type=Path)
    args = parser.parse_args()
    BINARY = args.binary.resolve(strict=True)
    unittest.main(argv=[__file__], verbosity=2)
