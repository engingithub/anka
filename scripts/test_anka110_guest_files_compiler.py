#!/usr/bin/env python3
"""Native parser/emitter checks; real Fabric and Rust checks run on the laptop."""
import unittest
from pathlib import Path
import test_anka110_subscript as sub
import test_anka110_compiler_comments as comments
import re
import struct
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

    def test_unbound_service_probes_emit_file_traps_in_both_profiles(self):
        source=(ROOT/'src/anka64/os/compiler_retry/service/tests.rs').read_text()
        block=re.search(r'const GF130_UNBOUND_CASES:[^=]*=&\[(.*?)\n\];',source,re.S)
        self.assertIsNotNone(block)
        cases=re.findall(r'b"([^"\n]+)"',block.group(1))
        self.assertEqual(len(cases),3)
        for src,number in zip(cases,(26,27,28)):
            for profile in ('protected','abi2'):
                status,code=self.compile(src,profile)
                self.assertEqual(status,0,(profile,src))
                words=[w[0] for w in struct.iter_unpack('<I',code)]
                traps=[i for i,w in enumerate(words) if w>>26==57]
                self.assertEqual(len(traps),1,(profile,src))
                prefix=[w for w in words[:traps[0]] if w>>26!=63]
                if number in (26,27):
                    # Intrinsics set R0 immediately before the trap.
                    self.assertEqual(prefix[-1],(22<<26)|number)
                else:
                    # Generic syscall evaluates its number into R4, stores it
                    # in a scalar local, then reloads R0 before the trap.
                    self.assertIn((22<<26)|(4<<22)|number,prefix)
                    self.assertTrue(any(w>>26==42 and (w>>22)&15==0 for w in prefix))
        # These are parser/emitter checks, not evidence of Fabric execution.
# Reuse setup/helpers without rerunning inherited cases.
for name in list(unittest.defaultTestLoader.getTestCaseNames(sub.SubscriptChecks)):
    setattr(GuestFilesCompiler,name,None)
if __name__=='__main__':unittest.main(verbosity=2)
