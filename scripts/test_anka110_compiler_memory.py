#!/usr/bin/env python3
"""Selected compiler memory must cover all live storage and relative CALLs."""
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import anka_compiler_memory as m

ROOT = Path(__file__).resolve().parents[1]
DEFAULT = (ROOT/'config/compiler-memory.conf').read_text()


def replace(text, key, value):
    assert sum(line.startswith(key+'=') for line in text.splitlines()) == 1
    return '\n'.join((key+'='+value if value is not None else '') if line.startswith(key+'=') else line
                     for line in text.splitlines())+'\n'


class Memory(unittest.TestCase):
    def setUp(self):
        self.profiles = m.parse(DEFAULT)
        self.memory = self.profiles['producer']
    def layout(self, **kw):
        args = dict(compiler_bytes=470200, source_payload=182180, output_bytes=8388608,
                    tables_bytes=307200, child_stack=1048576, entry=261232)
        args.update(kw)
        return m.geometry(self.memory, **args)
    def test_real_failure_small_placement_refuses_before_use_and_selected_profile_fits(self):
        self.memory = self.profiles['application']
        with self.assertRaisesRegex(ValueError, r'placement_bytes: required=9383936 available=7340032'):
            self.layout()
        self.memory = self.profiles['producer']
        result = self.layout()
        self.assertEqual(result['placed_bytes'], 9383936)
        self.assertGreater(result['compiler_base'], 8388608)
        self.assertEqual(result['call_displacement_words'], -52452)
    def test_exact_placement_and_profile_object_rounding(self):
        result = self.layout()
        self.memory = dict(self.memory, placement_bytes=result['placed_bytes'])
        self.assertEqual(self.layout()['placement_headroom'], 0)
        with self.assertRaisesRegex(ValueError, 'placement_bytes'):
            self.layout(profile_bytes=1)
        self.memory['placement_bytes'] += 4096
        self.assertEqual(self.layout(profile_bytes=1)['placement_headroom'], 0)
    def test_kernel_stacks_and_traps_are_in_addition_to_the_placement_pool(self):
        direct = self.layout(); parent = self.layout(linked=False)
        self.assertEqual(parent['kernel_physical_end'] - direct['kernel_physical_end'], self.memory['supervisor_stack_bytes']+4096)
        self.memory['ram_bytes'] = direct['kernel_physical_end']
        self.assertEqual(self.layout()['ram_headroom'], 0)
        with self.assertRaisesRegex(ValueError, 'ram_bytes'):
            self.layout(linked=False)
    def test_larger_output_and_tables_above_sixteen_mib_have_no_hidden_virtual_ceiling(self):
        for output in (8<<20, 16<<20, 24<<20):
            result = self.layout(output_bytes=output)
            self.assertGreater(result['tables_base'], output)
            self.assertEqual(result['call_displacement_words'], -52452)
            exact = dict(self.memory, virtual_bytes=result['virtual_end'])
            previous = self.memory; self.memory = exact
            self.assertEqual(self.layout(output_bytes=output)['virtual_headroom'], 0)
            self.memory['virtual_bytes'] -= 4096
            with self.assertRaisesRegex(ValueError, 'virtual_bytes'):
                self.layout(output_bytes=output)
            self.memory = previous
    def test_signed_call_boundaries_and_both_address_alignments(self):
        base = 32<<20
        for words in (-(1<<21), -1, 0, 1, (1<<21)-1):
            self.assertEqual(m.call_displacement(base, base+words*4, 0), words)
        for launcher, code, entry in ((base, base-(1<<23)-4, 0), (base, base+(1<<23), 0),
                                     (base+1, base, 0), (base, base+2, 0), (base, (1<<64)-4, 4)):
            with self.assertRaises(ValueError): m.call_displacement(launcher, code, entry)
    def test_config_is_complete_strict_bounded_and_never_clamped(self):
        for key, value in (('version','2'), ('producer_ram_bytes','18446744073709551616'),
                           ('producer_ram_bytes','-1'), ('producer_ram_bytes','8388608'),
                           ('producer_supervisor_stack_bytes','0'), ('producer_supervisor_stack_bytes','4097'),
                           ('producer_virtual_bytes','4096'), ('producer_placement_base','9223372036854771712'),
                           ('producer_ram_bytes',None)):
            with self.subTest(key=key,value=value), self.assertRaises(ValueError): m.parse(replace(DEFAULT,key,value))
        for text in (DEFAULT+'version=1\n', DEFAULT+'unknown=1\n', '#'*8193):
            with self.assertRaises(ValueError): m.parse(text)
        with tempfile.TemporaryDirectory() as d:
            path = Path(d)/'memory.conf'
            text = replace(DEFAULT,'producer_placement_bytes','8388608'); path.write_text(text)
            with patch.dict(os.environ, {'ANKA_COMPILER_MEMORY_CONFIG':str(path)}):
                self.memory = m.selected()['producer']
                self.assertEqual(self.memory['placement_bytes'],8388608)
                with self.assertRaisesRegex(ValueError, 'placement_bytes'): self.layout()
                path.write_text(DEFAULT);self.memory = m.selected()['producer'];self.layout()
    def test_overflow_and_large_source_refuse_without_allocating(self):
        for kw in ({'source_payload':(1<<64)-1}, {'output_bytes':(1<<64)-4096},
                   {'tables_bytes':(1<<64)-1}, {'child_stack':(1<<64)-4096}):
            with self.subTest(kw=kw), self.assertRaises(ValueError): self.layout(**kw)


class GuestTables(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Give the native adapter explicit backing for tables beyond the old
        # sixteen-MiB ceiling. No unbounded allocation or hidden clamp.
        import ctypes
        from test_anka110_short_circuit import NativeLogic
        with tempfile.TemporaryDirectory() as d:
            path = Path(d)/'compiler-run.conf'
            original = Path(os.environ.get('ANKA_COMPILER_RUN_CONFIG', ROOT/'config/compiler-run.conf')).read_text()
            path.write_text(replace(original, 'producer_output_bytes', str(24<<20)))
            with patch.dict(os.environ, {'ANKA_COMPILER_RUN_CONFIG':str(path)}): NativeLogic.setUpClass()
        cls.addClassCleanup(NativeLogic.doClassCleanups)
        cls.lib = NativeLogic.lib; cls.lib.btinit.argtypes = []; cls.lib.btinit.restype = ctypes.c_int64
    def test_actual_guest_initializer_accepts_tables_above_sixteen_mib_and_rejects_extent_overflow(self):
        from test_anka110_bootstrap_tables import header, BASE
        for base in (1<<20, 16<<20, 24<<20):
            self.lib.tc_reset(); self.lib.tc_put(73216,base)
            words = header()
            for i in (5,6,7): words[i] += base-BASE
            for i,v in enumerate(words): self.lib.tc_put(base+8*i,v)
            self.assertEqual(self.lib.btinit(),1,base)
            self.assertEqual(self.lib.tc_get(73224),base+128)
        base = 1<<20;self.lib.tc_reset();self.lib.tc_put(73216,base)
        words = header();words[2]=(1<<63)-4096
        for i,v in enumerate(words):self.lib.tc_put(base+8*i,v)
        self.lib.tc_put(73224,777)
        self.assertEqual(self.lib.btinit(),0)
        self.assertEqual(self.lib.tc_get(49176),29)
        self.assertEqual(self.lib.tc_get(73224),777)


if __name__ == '__main__': unittest.main(verbosity=2)
