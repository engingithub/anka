#!/usr/bin/env python3
"""Native parser/emitter checks; real Fabric and Rust checks run on the laptop."""
import unittest
from pathlib import Path
import test_anka110_subscript as sub
import test_anka110_compiler_comments as comments
import re
ROOT=Path(__file__).resolve().parents[1]
class GuestFilesCompiler(sub.SubscriptChecks):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        comments.NativeChecks.setUpClass()
        cls.addClassCleanup(comments.NativeChecks.doClassCleanups)
        cls.pre=comments.NativeChecks()
        # Use the runner's actual bundle names and bytes. Host text substitution
        # previously hid unsupported angle includes from these compiler checks.
        runner=ROOT/'src/anka64/guest_files_demo.rs'
        members=re.findall(r'SourceBundleMember::new\("([^"]+)",include_bytes!\("([^"]+)"\)',runner.read_text())
        if len(members)!=3:raise AssertionError('expected all three guest header bundle members')
        cls.members=[(name,(runner.parent/path).read_bytes()) for name,path in members]

    def preprocess(self,source):
        status,expanded=self.pre.preprocess(source.encode(),self.members)
        self.assertEqual(status,0,source)
        return expanded.decode()

    # Avoid inheriting the entire unrelated subscript test suite.
    def test_guest_file_programs_compile_in_both_protected_profiles(self):
        for name in ['file_lifecycle.c','file_readback.c','cat.c','wc.c']:
            src=self.preprocess((ROOT/'userspace/bin'/name).read_text())
            self.check_ok(src,('protected','abi2'))

    def test_guest_bundle_refuses_unsupported_or_missing_includes(self):
        for directive in ['#include <anka/file.h>', '#include "anka/file.h"',
                          '#include "/include/not-supplied.h"']:
            status,_=self.pre.preprocess((directive+'\nint main(){return 0;}').encode(),self.members)
            self.assertNotEqual(status,0,directive)
    def test_guest_file_bad_types_and_arity_rejected(self):
        for src in ['int main(){anka_file_ref(0,1);return 0;}',
            'int main(){anka_file_ref(0);return 0;}',
            'int main(){anka_file_io(4,0,7,1);return 0;}',
            'int main(){anka_file_io(4,0,0);return 0;}',
            'int main(){int *p=0;anka_file_io(4,0,p,1);return 0;}',
            'int main(){anka_file_io(4,0,0,0,0);return 0;}']:
            for profile in ('protected','abi2'):
                self.assertNotEqual(self.compile(src,profile)[0],0,(profile,src))
    def test_guest_negative_witnesses_are_well_typed(self):
        source=(ROOT/'src/anka64/guest_files_demo/tests.rs').read_text()
        bodies=re.findall(r'\("(void \*s=.*?)",ProcessResult',source)
        self.assertEqual(len(bodies),5)
        for body in bodies:
            src=self.preprocess('#include "/include/anka/file.h"\nint main(){'+body+'}')
            self.check_ok(src,('protected','abi2'))
    def test_stage3_seed_source_has_no_forward_declarations(self):
        # CC_B accepts deferred calls, but not prototype-only declarations.
        # The Stage-3 native adapter accepts prototypes, so ordinary self-source
        # compilation alone missed the laptop bootstrap failure at q47's header.
        import re
        source=(ROOT/'userspace/system/compiler/ankacc2_stage3.c').read_text()
        source=re.sub(r'/\*.*?\*/|//[^\n]*','',source,flags=re.S)
        declarations=re.findall(r'^\s*int\s+\w+\s*\([^;{}]*\)\s*;',source,re.M)
        self.assertEqual(declarations,[],'Stage-3 must stay within CC_B seed syntax')

    def test_guest_file_intrinsics_refuse_raw_profile(self):
        self.assertNotEqual(self.compile('int main(){anka_file_ref(0,0);return 0;}','raw')[0],0)
# Reuse setup/helpers without rerunning inherited cases.
for name in list(unittest.defaultTestLoader.getTestCaseNames(sub.SubscriptChecks)):
    setattr(GuestFilesCompiler,name,None)
if __name__=='__main__':unittest.main(verbosity=2)
