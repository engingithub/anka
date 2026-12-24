#!/usr/bin/env python3
"""Cheap checks of TC154 storage-repair evidence and laptop selection (no Cargo)."""
import hashlib,json,unittest
from pathlib import Path
from anka_uchar_runtime import ROOT,selection,CONTINUATION,GUEST,CONTINUATION_CASES,continuation_evidence,verify_partial_prefix

class StorageRepair(unittest.TestCase):
    def test_native_and_continuation_are_distinct(self):
        native=selection('--native')
        self.assertTrue(all(command[0]!='cargo' for _,command,_ in native))
        focused=selection('--abi2-continuation')
        self.assertEqual([label for label,_,_ in focused],['build','focused','abi2-continuation'])
        self.assertEqual(focused[-1][2],CONTINUATION)
        self.assertEqual(selection('--guest-only')[-1][2],GUEST)
        self.assertNotIn(GUEST,focused[-1][1])
    def test_completion_requires_all_results_and_reclaims(self):
        text='TC154 exact fixed point: AOM=780504 image=509056 bytes\n'
        for name,result in CONTINUATION_CASES.items():
            text+=f'TC154 ABI-2 {name}: {result}\nTC154 ABI-2 {name}: link reclaimed 100 retained bytes\n'
        text+='TC154 ABI-2 continuation passed: complete-byte fixed point\n'
        self.assertTrue(continuation_evidence(text))
        for name,result in CONTINUATION_CASES.items():
            self.assertFalse(continuation_evidence(text.replace(f'TC154 ABI-2 {name}: {result}\n','')))
            self.assertFalse(continuation_evidence(text.replace(f'TC154 ABI-2 {name}: link reclaimed 100 retained bytes\n','')))
        self.assertFalse(continuation_evidence(text.replace('reclaimed 100','reclaimed 0')))
        self.assertFalse(continuation_evidence(text.replace('exact fixed point','unexpected fixed point')))
        self.assertFalse(continuation_evidence(text.replace('continuation passed','continuation failed')))
    def test_original_snapshot_and_historical_charge_projection(self):
        prior=json.loads((ROOT/'docs/UCHAR_NATIVE_VERIFICATION.json').read_text())
        old=prior['source_sha256']
        current={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in old}
        receipt=verify_partial_prefix(ROOT,current)
        self.assertEqual(len(receipt['prefix_completed']['Stage-3']),12)
        self.assertEqual(len(receipt['prefix_completed']['ABI-2']),8)
        self.assertEqual(set(receipt['pending_abi2']),set(CONTINUATION_CASES)-{'C32 conversion probe'})
        current['userspace/lib/uchar.c']='wrong'
        with self.assertRaisesRegex(ValueError,'prior production/witness sources changed'):
            verify_partial_prefix(ROOT,current)
        evidence=json.loads((ROOT/'docs/UCHAR_LAPTOP_PARTIAL_VERIFICATION.json').read_text())
        p=evidence['projection']
        self.assertEqual(p['estimated_full_retained_peak'],p['retained_after_four_libraries']+12*p['max_app_delta']+p['max_link_delta'])
        self.assertLess(p['estimated_full_retained_peak'],p['selected_retained_limit'])
        self.assertLess(p['conservative_combined_peak'],p['selected_owner_limit'])
        self.assertFalse(evidence['aggregate_passed'])

if __name__=='__main__':unittest.main(verbosity=2)
