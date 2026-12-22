#!/usr/bin/env python3
"""Structural acceptance-runner checks. Never invokes Cargo or Rust."""
import tempfile
import unittest
from pathlib import Path
from anka_session_authority_runtime import (ROOT, TESTS, MODULE, GUEST, policy,
    selection, focused_pass, fixed_point_pass, preflight, run, check_pins)

def summary(count):
    return f'test result: ok. {count} passed; 0 failed; 0 ignored; 0 measured; 10 filtered out; finished in 0.01s\n'

class SessionAuthorityRuntimeRunner(unittest.TestCase):
    def test_selected_modes_do_not_confuse_focused_guest_or_full(self):
        self.assertEqual(selection('--native'),[])
        self.assertEqual([r[0] for r in selection('--focused')],['build','sm149','ne147','tc145-storage','sa148-storage'])
        self.assertEqual([r[0] for r in selection('--guest')],['build','sm149','ne147','tc145-storage','sa148-storage','fixed-point'])
        self.assertEqual([r[0] for r in selection('--guest-only')],['build','tc145-storage','sa148-storage','fixed-point'])
        self.assertEqual([r[0] for r in selection('--full-regression')],['build','regression'])
        with self.assertRaises(ValueError):selection('--whatever')
    def test_focused_pass_rejects_empty_partial_duplicate_and_unrelated(self):
        lines=[f'test {MODULE+n} ... ok\n' for n in TESTS]
        good=''.join(lines)+summary(len(TESTS))
        self.assertTrue(focused_pass(good))
        for bad in (summary(0),''.join(lines[:-1])+summary(len(TESTS)-1),
                    good+lines[0],good.replace(MODULE,'unrelated::'),good+summary(0)):
            self.assertFalse(focused_pass(bad))
    def test_guest_requires_original_exact_witness_and_accepted_geometry(self):
        good=('running 1 test\n'+f'test {GUEST} ... SA148 exact fixed point: AOM=770520 image=500208 bytes\n'
              +'SA148 guest acceptance passed: exact complete fixed point, Stage-3=42, ABI-2=42, fresh ordinary local adapter launches\n'
              +'ok\n'+summary(1))
        self.assertTrue(fixed_point_pass(good))
        for bad in (summary(0),good.replace('770520','770521'),good.replace('ABI-2=42','ABI-2=0'),
                    good.replace(GUEST,'unrelated::guest'),good.replace('exact complete fixed point','other')):
            self.assertFalse(fixed_point_pass(bad))
    def test_policy_override_and_refusal(self):
        source=(ROOT/'config/session-authority.conf').read_text()
        def changed(key,value):
            return '\n'.join(f'{key}={value}' if line.split('=',1)[0].strip()==key else line for line in source.splitlines())+'\n'
        baseline=policy(ROOT/'config/session-authority.conf')
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'policy.conf'
            chosen=baseline['subjects']+1
            path.write_text(changed('subjects',chosen))
            self.assertEqual(policy(path)['subjects'],chosen)
            for bad in (source+'\nsubjects=1\n',source+'\nunknown=1\n',
                        changed('global_records',0),
                        changed('actors_per_subject',baseline['actors']+1),
                        changed('session_records',baseline['global_records']+1),
                        changed('global_work',2**64)):
                path.write_text(bad)
                with self.assertRaises(ValueError):policy(path)
    def test_exact_pins_and_explicit_selected_profile(self):
        self.assertGreater(len(check_pins(ROOT)),0)
        env={}
        chosen,p,n,names,cost,pins=preflight(ROOT,env)
        self.assertEqual(p,policy(ROOT/'config/session-authority.conf'))
        self.assertEqual(chosen['ANKA_SESSION_AUTHORITY_CONFIG']['path'],str(ROOT/'config/session-authority.conf'))
        self.assertTrue(names);self.assertGreater(cost,0);self.assertTrue(pins)
        with self.assertRaises(ValueError):preflight(ROOT,{'ANKA_SESSION_AUTHORITY_CONFIG':''})
    def test_native_mode_cannot_start_rust(self):
        def forbidden(*args,**kwargs):self.fail('native-only mode attempted subprocess')
        self.assertEqual(run('--native',environment={},runner=forbidden),0)
if __name__=='__main__':unittest.main(verbosity=2)
