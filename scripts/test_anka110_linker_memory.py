#!/usr/bin/env python3
"""Validate selected linker geometry before self-hosted compilation."""
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from anka_linker_memory import ROOT, geometry, parse, selected

TEXT = (ROOT / 'config/linker-memory.conf').read_text()


class LinkerMemoryChecks(unittest.TestCase):
    def test_exact_failed_producer_is_rejected_by_old_pool_and_fits_selected_profile(self):
        profiles = parse(TEXT)
        with self.assertRaisesRegex(ValueError, 'required=7860224 available=7340032'):
            geometry(profiles['application'], 157480, [1922536])
        actual = geometry(profiles['producer'], 157480, [1922536])
        self.assertEqual(actual['control_bytes'], 168)
        self.assertEqual(actual['scratch_bytes'], 5767608)
        self.assertEqual(actual['placed_bytes'], 7860224)
        self.assertEqual(actual['virtual_end'], 8011776)

    def test_each_selected_boundary_and_publication_peak(self):
        p = parse(TEXT)['producer']
        result = geometry(p, 157480, [1922536])
        for key, needed in [('placement_bytes', result['placed_bytes']), ('virtual_bytes', result['virtual_end'])]:
            geometry(dict(p, **{key: needed}), 157480, [1922536])
            with self.assertRaises(ValueError):
                geometry(dict(p, **{key: needed - 4096}), 157480, [1922536])
        self.assertEqual(geometry(p, 157480, [1922536], publication_limit=1048576)['publication_bytes'], 1048576 + 8192)
        with self.assertRaises(ValueError):
            geometry(dict(p, placement_bytes=result['placed_bytes']), 157480, [1922536], publication_limit=1048576)

    def test_selected_output_ceiling_and_multiple_input_rounding(self):
        p = parse(TEXT)['producer']
        run = dict(line.split('=', 1) for line in (ROOT / 'config/compiler-run.conf').read_text().splitlines()
                   if line and not line.startswith('#'))
        geometry(p, int(run['bootstrap_output_bytes']), [int(run['producer_output_bytes'])])
        self.assertEqual(geometry(p, 8, [1, 7])['placed_bytes'], 5 * 4096)

    def test_large_default_and_explicit_small_selection(self):
        with patch.dict(os.environ):
            os.environ.pop('ANKA_LINKER_MEMORY_CONFIG', None)
            standard = selected()
            large = selected(large=True)
            self.assertEqual(standard['producer'], large['producer'])
            memory = large['application']
            self.assertGreaterEqual(memory['placement_base'], 0x800000 + 0x200000)
            inputs = [5519296, 7033536 - 5519296]
            result = geometry(memory, 2097152, inputs, publication_limit=8388608)
            for key, name in [('placement_bytes', 'placement_peak_bytes'), ('virtual_bytes', 'virtual_end')]:
                exact = dict(memory, **{key: result[name]})
                geometry(exact, 2097152, inputs, publication_limit=8388608)
                with self.assertRaises(ValueError):
                    geometry(dict(exact, **{key: exact[key]-4096}), 2097152, inputs, publication_limit=8388608)
            os.environ['ANKA_LINKER_MEMORY_CONFIG'] = str(ROOT/'config/linker-memory.conf')
            self.assertEqual(selected(large=True), standard)
            with self.assertRaises(ValueError):
                geometry(selected(large=True)['application'], 2097152, inputs, publication_limit=8388608)

    def test_malformed_missing_overflowed_and_incompatible_profiles_fail(self):
        changes = [('version=1', 'version=2'), ('producer_stack_bytes=16384', ''),
                   ('producer_stack_bytes=16384', 'producer_stack_bytes=0'),
                   ('producer_stack_bytes=16384', 'producer_stack_bytes=16385'),
                   ('producer_stack_bytes=16384', 'producer_stack_bytes=-1'),
                   ('producer_stack_bytes=16384', 'producer_stack_bytes=18446744073709551616'),
                   ('producer_virtual_bytes=67108864', 'producer_virtual_bytes=131072'),
                   ('producer_ram_bytes=67108864', 'producer_ram_bytes=8388608')]
        for old, new in changes:
            with self.subTest(new=new), self.assertRaises(ValueError):
                parse(TEXT.replace(old, new))
        for tail in ['version=1\n', 'other=1\n', 'producer_stack_bytes= 16384\n']:
            with self.assertRaises(ValueError):
                parse(TEXT + tail)
        with self.assertRaises(ValueError):
            geometry(parse(TEXT)['producer'], (1 << 64) - 1, [8])

    def test_override_is_loaded_and_small_selection_fails_without_clamping(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'linker.conf'
            with patch.dict(os.environ, ANKA_LINKER_MEMORY_CONFIG=str(path)):
                path.write_text(TEXT.replace('producer_placement_bytes=58720256', 'producer_placement_bytes=7340032'))
                with self.assertRaisesRegex(ValueError, 'placement_bytes'):
                    geometry(selected()['producer'], 157480, [1922536])
                path.write_text(TEXT.replace('producer_ram_bytes=67108864', 'producer_ram_bytes=83886080')
                               .replace('producer_placement_bytes=58720256', 'producer_placement_bytes=67108864'))
                larger = selected()['producer']
                self.assertEqual(larger['ram_bytes'], 83886080)
                geometry(larger, 157480, [1922536])


if __name__ == '__main__':
    unittest.main(verbosity=2)
