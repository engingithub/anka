#!/usr/bin/env python3
"""Selected service geometry must reach native preflight without hidden ceilings."""
import importlib.util
from pathlib import Path
import struct
import unittest

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('preflight',ROOT/'scripts/preflight-anka110-static-storage.py')
p=importlib.util.module_from_spec(spec);spec.loader.exec_module(p)

class Geometry(unittest.TestCase):
    def setUp(self):
        self.run={'service_jobs':2}
        self.shapes={'compiler_stack_bytes':1048576}
        self.memory={'version':1,'provenance_bytes':12582912,'heap_bytes':33554432,'reserved_bytes':16777216}
    def layout(self):
        return p.service_geometry(self.run,self.shapes,self.memory,3323112,0,716800)
    def test_selected_jobs_and_pool_beyond_old_eight_slot_and_sixteen_mib_limits(self):
        a=self.layout();self.run['service_jobs']=9;self.memory['provenance_bytes']=33554432
        b=self.layout()
        self.assertEqual(b['compiler_admission_end']-a['compiler_admission_end'],7*1048576)
        self.assertEqual(b['service_provenance_end'],0x2400000)
        self.assertEqual(b['service_slots'],9)
    def test_selected_small_pool_refuses_and_larger_identical_input_succeeds(self):
        self.memory['provenance_bytes']=4096
        with self.assertRaises(ValueError):self.layout()
        self.memory['provenance_bytes']=12582912;self.assertGreater(self.layout()['service_provenance_headroom'],0)
    def test_large_selection_cannot_overflow_address_representation(self):
        self.run['service_jobs']=1<<63
        with self.assertRaises(ValueError):self.layout()
    def test_static_bytes_are_added_to_every_slot_before_page_rounding(self):
        a=self.layout();b=p.service_geometry(self.run,self.shapes,self.memory,3323112,17,716800)
        self.assertEqual(b['compiler_admission_end']-a['compiler_admission_end'],2*4096)
        words=[0,2,0, 0,1,1,1,0,0,0, 0, 1,17,1,1,0,0,0, 0,0,0]
        meta=b''.join(struct.pack('<Q',w) for w in words)
        self.assertEqual(p.static_backing(meta,0),48)
if __name__=='__main__':unittest.main(verbosity=2)
