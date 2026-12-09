#!/usr/bin/env python3
"""Compile actual preprocessed directory guest source in both protected profiles."""
import re
import unittest
from pathlib import Path
import test_anka110_subscript as sub
import test_anka110_compiler_comments as comments
ROOT=Path(__file__).resolve().parents[1]
class DirectoryCompiler(sub.SubscriptChecks):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        comments.NativeChecks.setUpClass()
        cls.addClassCleanup(comments.NativeChecks.doClassCleanups)
        cls.pre=comments.NativeChecks()
        runner=ROOT/'src/anka64/directories_demo.rs'
        members=re.findall(r'SourceBundleMember::new\("([^"]+)",include_bytes!\("([^"]+)"\)',runner.read_text())
        if len(members)!=4:raise AssertionError('expected all four directory bundle headers')
        cls.members=[(name,(runner.parent/path).read_bytes()) for name,path in members]
    def preprocess(self,s):
        status,expanded=self.pre.preprocess(s.encode(),self.members)
        self.assertEqual(status,0,s)
        return expanded.decode()
    def test_directory_guest_and_existing_tools_compile(self):
        for name in ('directory_lifecycle.c','cat.c','wc.c'):
            with self.subTest(name=name):self.check_ok(self.preprocess((ROOT/'userspace/bin'/name).read_text()),('protected','abi2'))
    def test_directory_header_stat_and_remove_compile(self):
        self.check_ok(self.preprocess('#include "/include/anka/file.h"\n#include "/include/anka/directory.h"\nint main(){char b[168];void *d=anka_file_scope();b[0]=97;b[1]=0;anka_directory_stat(d,b);anka_directory_refresh(d);return anka_directory_rmdir(d,b);}'),('protected','abi2'))
for name in unittest.defaultTestLoader.getTestCaseNames(sub.SubscriptChecks):setattr(DirectoryCompiler,name,None)
if __name__=='__main__':unittest.main(verbosity=2)
