#!/usr/bin/env python3
"""TC134 output exhaustion and exact self-source bounds; no Rust execution."""
import ctypes
from pathlib import Path
import struct
import unittest

import test_anka110_short_circuit as logic
from test_anka110_bootstrap_tables import BASE, header
from test_anka110_subscript import AbiCompiler

ROOT = Path(__file__).resolve().parents[1]
OUT = 73728
APPLICATION_CAPACITY = int(dict(line.split("=",1) for line in (ROOT/"config/compiler-run.conf").read_text().splitlines() if line and not line.startswith("#"))["application_output_bytes"])
POLICY = {k:int(v) for k,v in (line.split("=",1) for line in
    (ROOT/"config/compiler-run.conf").read_text().splitlines() if line and not line.startswith("#"))}
BOOTSTRAP_CAPACITY = POLICY["bootstrap_output_bytes"]


class OutputBounds(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        logic.NativeLogic.setUpClass()
        cls.addClassCleanup(logic.NativeLogic.doClassCleanups)
        cls.stage = logic.NativeLogic('test_truth_tables_precedence_and_normalization')
        cls.abi = AbiCompiler()
        cls.addClassCleanup(cls.abi.close)
        for name, args in [('qpatch', [ctypes.c_int64]*2), ('q51', [ctypes.c_int64]*2),
                           ('abi_qpatch', [ctypes.c_void_p]+[ctypes.c_int64]*2)]:
            function = getattr(cls.stage.lib, name)
            function.argtypes = args
            function.restype = ctypes.c_int64

    def read_stage(self, at, size):
        return b''.join(struct.pack('<Q', self.stage.lib.tc_get(p) & ((1<<64)-1))
                        for p in range(at, at+size, 8))[:size]

    def self_compile(self, capacity, named_locals=1024):
        source = (ROOT/'userspace/system/compiler/ankacc2_stage3.c').read_bytes()
        # Mirror the critical real layout: the read-only source immediately
        # follows the finite output arena. Tables follow the aligned source.
        source_at = OUT+capacity
        tables_at = (source_at+len(source)+8+4095)&~4095
        self.stage.reset()
        words = header(256,4096,structures=(1048576,131056,4095,2048,64), counts=(256,2048,named_locals))
        for index in (5, 6, 7):
            words[index] += tables_at-BASE
        self.stage.lib.tc_put(73216, tables_at)
        for index, value in enumerate(words):
            self.stage.lib.tc_put(tables_at+8*index, value)
        for at, value in [(68480, 1), (68472, capacity), (68488, source_at),
                          (68496, len(source))]:
            self.stage.lib.tc_put(at, value)
        self.stage.lib.tc_compile(source, len(source))
        self.assertEqual(self.read_stage(source_at, len(source)+8),
                         struct.pack('<Q', len(source))+source)
        self.assertEqual(self.read_stage(tables_at, 128), struct.pack('<16Q', *words))
        return self.stage.lib.tc_get(49176), self.stage.lib.tc_get(49224)

    def test_exhausted_self_compile_preserves_adjacent_source_and_first_error(self):
        error, used = self.self_compile(APPLICATION_CAPACITY)
        self.assertEqual(error, 8)
        self.assertLessEqual(used, APPLICATION_CAPACITY)
        self.assertEqual(self.stage.lib.tc_sealed(), 0)

    def test_self_compile_fits_explicit_bootstrap_reservation(self):
        error, used = self.self_compile(BOOTSTRAP_CAPACITY)
        self.assertEqual(error, 0)
        self.assertGreater(used+BOOTSTRAP_CAPACITY-self.stage.lib.tc_get(68456), APPLICATION_CAPACITY)
        self.assertLessEqual(used, BOOTSTRAP_CAPACITY)
        self.assertEqual(self.stage.lib.tc_sealed(), 1)
        image = self.read_stage(OUT, used)
        self.assertEqual(struct.unpack_from('<Q', image, 24)[0], used)

    def test_exact_self_source_honors_selected_named_local_capacity(self):
        error, used = self.self_compile(BOOTSTRAP_CAPACITY, 8)
        self.assertEqual(error, 8)
        self.assertLess(used, APPLICATION_CAPACITY)
        self.assertEqual(self.stage.lib.tc_sealed(), 0)
        error, used = self.self_compile(BOOTSTRAP_CAPACITY, 2048)
        self.assertEqual(error, 0)
        self.assertGreater(used+BOOTSTRAP_CAPACITY-self.stage.lib.tc_get(68456), APPLICATION_CAPACITY)
        self.assertEqual(self.stage.lib.tc_sealed(), 1)

    def test_patch_writes_require_an_emitted_aligned_slot(self):
        lib = self.stage.lib
        for abi in (False, True):
            for at, end, frontier, error in [(-8, 128, 128, 0), (113, 128, 128, 0),
                                            (128, 128, 128, 0), (120, 128, 120, 0),
                                            (0, 0, 128, 0), (120, 128, 128, 8)]:
                self.stage.reset()
                for address, value in [(49224, end), (68456, frontier), (68472, 128),
                                       (49176, error)]:
                    lib.tc_put(address, value)
                for address in range(OUT, OUT+160, 8):
                    lib.tc_put(address, 12345)
                before = self.read_stage(OUT, 160)
                result = lib.abi_qpatch(None, at, 77) if abi else lib.qpatch(at, 77)
                self.assertEqual(result, 0, (abi, at, end, frontier, error))
                self.assertEqual(lib.tc_get(49176), error or 4)
                self.assertEqual(self.read_stage(OUT, 160), before)
            self.stage.reset()
            lib.tc_put(49224, 128)
            self.assertEqual(lib.abi_qpatch(None, 120, 77) if abi else lib.qpatch(120, 77), 1)
            self.assertEqual(lib.tc_get(OUT+120), 77)
            self.assertEqual(lib.tc_get(49176), 0)

    def test_raw_prologue_preflights_all_four_slots(self):
        self.stage.reset()
        lib = self.stage.lib
        lib.tc_put(49224, 128)
        for at in range(OUT+96, OUT+144, 8):
            lib.tc_put(at, 12345)
        before = self.read_stage(OUT+96, 48)
        self.assertEqual(lib.q51(104, 16), 0)
        self.assertEqual(lib.tc_get(49176), 4)
        self.assertEqual(self.read_stage(OUT+96, 48), before)

    def test_abi2_control_flow_exhaustion_does_not_patch_past_output(self):
        for count in (32, 48, 64, 128):
            source = ('int f(){return 1;}int main(){int n=0;'+
                      'n=n+1;'*count+
                      'while(n<200){if(n==199){n=f();}else{n=n+1;}}return n;}')
            error, image = self.abi.compile(source, 4096)
            self.assertNotEqual(error, 0)
            self.assertEqual(image, b'')
            out = ctypes.create_string_buffer(4096+64)
            self.abi.lib.copy(out, len(out))
            self.assertEqual(out.raw[4096:], bytes(64), count)

    def test_string_probe_still_fits_application_profile(self):
        library = (ROOT/'userspace/lib/string.c').read_text()
        probe = (ROOT/'userspace/bin/string_probe.c').read_text()
        probe = '\n'.join(line for line in probe.splitlines() if not line.startswith('#include'))
        source = library+'\n'+probe
        error, code = self.stage.compile(source, APPLICATION_CAPACITY, protected=True)
        self.assertEqual(error, 0)
        self.assertTrue(code)
        error, image = self.abi.compile(source, APPLICATION_CAPACITY)
        self.assertEqual(error, 0)
        self.assertLessEqual(len(image), APPLICATION_CAPACITY)

    def test_abi2_producer_fits_its_construction_input_and_publication_bounds(self):
        source = (ROOT/'userspace/system/compiler/ankacc2_abi2.c').read_bytes()
        self.assertLessEqual(len(source)+8, POLICY["producer_source_bytes"])
        frames = self.stage.producer_frames()
        self.assertLessEqual(len(frames), 256)
        self.assertLessEqual(self.stage.lib.tc_get(49224), POLICY["producer_output_bytes"])
        self.assertEqual(self.stage.lib.tc_sealed(), 1)


if __name__ == '__main__':
    unittest.main(verbosity=2)
