#!/usr/bin/env python3
"""Target-profile and exact header-authority diagnostics; no guest/Rust build."""
import copy
import json
from pathlib import Path
import tempfile
import unittest

from anka_nano_target import ROOT, load_profile, header, bundle, configuration_slots
from anka_preprocessing_native import Engine


class TargetChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.profile = load_profile(ROOT / 'config/nano-target.json')
        cls.engine = Engine()
        cls.addClassCleanup(cls.engine.close)

    def test_diagnostic_config_requires_explicit_opt_in(self):
        r = self.engine.run(header(self.profile))
        self.assertNotEqual(r.status, 0)
        self.assertEqual(r.output, b'')
        r = self.engine.run(header(self.profile), predefines=b'#define ANKA_NANO_CONFIGURATION_AUDIT 1\n')
        self.assertEqual(r.status, 0)

    def test_feature_intent_and_absent_headers_have_distinct_truth(self):
        source = b'''#include <config.h>
#if ENABLE_UTF8 && ENABLE_NLS && ENABLE_BROWSER && ENABLE_MOUSE
requested
#endif
#ifdef HAVE_SIGNAL_H
wrong_header_claim
#endif
#ifdef NANO_TINY
wrong_tiny_mode
#endif
'''
        r = self.engine.run(source, [('config', header(self.profile))],
                root='main', bindings=[('main', 60, 'config.h', 'config')],
                predefines=b'#define ANKA_NANO_CONFIGURATION_AUDIT 1\n')
        self.assertEqual(r.status, 0)
        self.assertIn(b'requested', r.output)
        self.assertNotIn(b'wrong', r.output)

    def test_header_lookup_is_bound_to_requester_and_delimiter(self):
        with tempfile.TemporaryDirectory() as d:
            source = Path(d) / 'main.c'
            source.write_bytes(b'#include "definitions.h"\n')
            (Path(d) / 'definitions.h').write_bytes(b'#include <config.h>\n#include <dirent.h>\n')
            members, bindings, predefines = bundle(source, self.profile)
            self.assertIn(('definitions.h', 60, 'config.h', '@anka/config.h'), bindings)
            self.assertNotIn(('main.c', 60, 'config.h', '@anka/config.h'), bindings)
            self.assertNotIn(('definitions.h', 34, 'config.h', '@anka/config.h'), bindings)
            receipt=json.loads(members['@anka/config-receipt.json'])
            self.assertEqual(receipt['generation']['bindings'],[list(e) for e in bindings])
            self.assertFalse(any(e[3]=='@anka/config-receipt.json' for e in bindings))
            r = self.engine.run(source.read_bytes(), members.items(), root=source.name,
                                bindings=bindings, predefines=predefines)
            self.assertEqual(r.status, 0)
            self.assertIn(b'struct dirent', r.output)
            denied = [b for b in bindings if b[2] != 'dirent.h']
            r = self.engine.run(source.read_bytes(), members.items(), root=source.name,
                                bindings=denied, predefines=predefines)
            self.assertEqual((r.status, r.member), (2, 'definitions.h'))
            self.assertEqual(r.offset, members['definitions.h'].index(b'<dirent.h>'))
            self.assertEqual(r.output, b'')
            denied = [b for b in bindings if b[2] != 'config.h']
            r = self.engine.run(source.read_bytes(), members.items(), root=source.name,
                                bindings=denied, predefines=predefines)
            self.assertEqual((r.status, r.member), (2, 'definitions.h'))
            self.assertEqual(r.offset, members['definitions.h'].index(b'<config.h>'))

    def test_catalog_namespace(self):
        self.assertIn(b'#define LOCALEDIR "anka:/locale"\n',header(self.profile))
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'config.json'
            for bad in (None,'/usr/share/locale','anka:/locale/..',''):
                profile=copy.deepcopy(self.profile)
                profile['path_configuration']['LOCALEDIR']=bad
                path.write_text(json.dumps(profile))
                with self.assertRaises(ValueError):
                    load_profile(path)

    def test_unknown_config_slots_stay_unresolved(self):
        decisions = configuration_slots('#undef ENABLE_UTF8\n#undef HAVE_STRING_H\n#undef SIZEOF_WCHAR_T\n', self.profile)
        self.assertIn('requested', decisions['ENABLE_UTF8'])
        self.assertIn('header exists', decisions['HAVE_STRING_H'])
        self.assertNotIn('unresolved', decisions['SIZEOF_WCHAR_T'])
        self.assertIn(b'#define SIZEOF_WCHAR_T 8', header(self.profile))
        self.assertIn(b'#define SIZEOF_LONG 8', header(self.profile))

    def test_changed_scope_or_unverified_header_is_rejected(self):
        for group, name, value in [('regex_defines','NANO_REG_EXTENDED','REG_EXTENDED | REG_ENHANCED'),
                                   ('identity_defines','NANO_REG_EXTENDED','1'),
                                   ('regex_defines','_GNU_SOURCE','0'),
                                   ('regex_defines','_REGEX_LARGE_OFFSETS','0'),
                                   ('feature_defines', 'ENABLE_UTF8', '0'),
                                   ('available_header_defines', 'HAVE_NCURSES_H', 'userspace/include/ncurses.h')]:
            p = copy.deepcopy(self.profile)
            p[group][name] = value
            with tempfile.TemporaryDirectory() as d:
                file = Path(d) / 'profile.json'
                file.write_text(json.dumps(p))
                with self.assertRaises(ValueError):
                    load_profile(file)

    def test_editor_and_provider_regex_abi(self):
        from anka_regex_audit import diagnostic_config
        for data in (header(self.profile), diagnostic_config()):
            for flag in (b'_GNU_SOURCE', b'_REGEX_LARGE_OFFSETS'):
                self.assertEqual(data.splitlines().count(b'#define '+flag+b' 1'), 1)

    def test_profile_header_is_deterministic_and_newline_terminated(self):
        a = header(self.profile)
        b = header(json.loads(json.dumps(self.profile, sort_keys=True)))
        self.assertEqual(a, b)
        self.assertTrue(a.endswith(b'\n'))
        self.assertNotIn(b'__GNUC__', a)
        self.assertNotIn(b'__APPLE__', a)


if __name__ == '__main__':
    unittest.main(verbosity=2)
