#!/usr/bin/env python3
"""BR110 real file/pipe and local mTLS fixtures. No Rust, Podman or live Keycloak."""
import copy
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


w = module('br110_worker', ROOT / 'scripts/boot/readiness.py')
p = module('br110_preflight', ROOT / 'scripts/keycloak/preflight.py')


class Checks(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='anka br110 ')
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.runtime = self.root / 'runtime'
        self.runtime.write_bytes(b'actual runtime fixture'); self.runtime.chmod(0o600)
        self.path = self.root / 'manifest.json'
        self.m = {'schema': 1, 'installation': '11'*32, 'scope': '22'*32, 'revision': 1,
                  'platform': 'hosted', 'profile': 'online',
                  'clock': 'host-monotonic-seconds+unix-seconds',
                  'closure_policy': 'operator-reviewed-host-closure-v1',
                  'timeout_seconds': 30, 'age_seconds': 5, 'work': 25, 'max_reply_bytes': 16384,
                  'files': [], 'roles': [{'role': r, 'supplier': s, 'files': []}
                      for r, s in zip(w.ROLES, w.SUPPLIERS)], 'identity': None}
        self.file('runtime', self.runtime, 1)
        self.file('python', Path(sys.executable).resolve(), 2)
        self.file('openssl', Path(shutil.which('openssl')).resolve(), 3)
        self.save()

    def file(self, name, path, slot, private=False):
        path = Path(path).resolve()
        self.m['files'].append({'id': name, 'path': str(path), 'sha256': hashlib.sha256(path.read_bytes()).hexdigest(),
                                'private': private, 'uid': path.stat().st_uid})
        self.m['roles'][slot-1]['files'].append(name)

    def save(self, raw=None):
        raw = json.dumps(self.m).encode() if raw is None else raw
        self.path.write_bytes(raw); self.path.chmod(0o600)
        self.pin = hashlib.sha256(raw).digest()

    def request(self, kind=0, slot=0, binding=w.ZERO):
        words = (0, 0, 0, 0, 0, 0) if kind == 0 else (kind, 7, 8, 9, 10, slot)
        raw = b'BR110Q1\0' + struct.pack('<6Q', *words) + self.pin + binding
        for name in (str(self.path), str(self.runtime)):
            b = os.fsencode(name); raw += len(b).to_bytes(4, 'little') + b
        return raw

    def result(self, raw=None):
        raw = self.request() if raw is None else raw
        reply = w.execute(raw, p)
        self.assertEqual(len(reply), len(raw) + 8 + w.PAYLOAD_SIZE)
        self.assertEqual(reply[:8], b'BR110R1\0')
        self.assertEqual(reply[8:8+len(raw)], raw)
        payload = reply[-w.PAYLOAD_SIZE:]
        return struct.unpack('<7Q', payload[:56]), payload[120:152], reply

    def test_real_files_bind_full_manifest_entries_and_snapshot(self):
        words, binding, raw = self.result()
        self.assertEqual(words[:2], (1, 0)); self.assertNotEqual(binding, w.ZERO)
        self.assertEqual(len(raw[-384:]), 384)
        for slot in (1, 2, 3, 4, 5):
            self.assertEqual(self.result(self.request(2, slot, binding))[0][:2], (1, 0))

    def test_manifest_pin_is_not_self_attested(self):
        self.pin = bytes([3])*32
        self.assertEqual(self.result()[0][0], 0)

    def test_unknown_fields_flags_and_native_or_offline_profiles_reject(self):
        original = copy.deepcopy(self.m)
        for change in ({'ready': True}, {'platform': 'native'}, {'profile': 'offline'},
                       {'closure_policy': 'trust-me'}, {'clock': 'guest-clock'}):
            with self.subTest(change=change):
                self.m = dict(copy.deepcopy(original), **change); self.save()
                self.assertEqual(self.result()[0][0], 0)

    def test_bounds_bool_numbers_and_unknown_supplier_reject(self):
        original = copy.deepcopy(self.m)
        for field, value in [('work', True), ('work', 24), ('work', 4097), ('revision', 0),
                             ('age_seconds', 301), ('age_seconds', 0), ('timeout_seconds', 0),
                             ('max_reply_bytes', 65537), ('max_reply_bytes', 1)]:
            self.m = dict(copy.deepcopy(original), **{field: value}); self.save()
            self.assertEqual(self.result()[0][0], 0, field)
        self.m = original; self.m['roles'][0]['supplier'] = 'guest-compiler'; self.save()
        self.assertEqual(self.result()[0][0], 0)

    def test_twelve_ordered_roles_required(self):
        original = copy.deepcopy(self.m)
        for mode in ('missing', 'duplicate', 'swapped'):
            self.m = copy.deepcopy(original)
            if mode == 'missing': self.m['roles'].pop()
            if mode == 'duplicate': self.m['roles'][1] = self.m['roles'][0]
            if mode == 'swapped': self.m['roles'][0], self.m['roles'][1] = self.m['roles'][1], self.m['roles'][0]
            self.save(); self.assertEqual(self.result()[0][0], 0)

    def test_duplicate_json_and_file_ids_and_unused_closure_reject(self):
        raw = self.path.read_bytes().replace(b'"schema": 1', b'"schema": 1, "schema": 1')
        self.save(raw); self.assertEqual(self.result()[0][0], 0)
        self.m['files'].append(copy.deepcopy(self.m['files'][0])); self.save()
        self.assertEqual(self.result()[0][0], 0)
        self.m['files'].pop(); self.m['roles'][2]['files'] = []; self.save()
        self.assertEqual(self.result()[0][0], 0)

    def test_file_substitution_and_same_content_replacement_reject(self):
        _, binding, _ = self.result()
        self.runtime.write_bytes(b'substitution')
        self.assertEqual(self.result(self.request(2, 1, binding))[0][0], 0)
        self.runtime.write_bytes(b'actual runtime fixture')
        _, binding, _ = self.result()
        tmp = self.root/'replacement'; tmp.write_bytes(self.runtime.read_bytes()); tmp.chmod(0o600)
        tmp.replace(self.runtime)
        self.assertEqual(self.result(self.request(2, 1, binding))[0][0], 0)

    def test_changed_input_during_probe_is_rejected(self):
        _, binding, _ = self.result()
        def mutation(*_):
            self.runtime.write_bytes(b'changed during remote work')
            return 1, 0
        with patch.object(w, 'probe', side_effect=mutation):
            self.assertEqual(self.result(self.request(2, 1, binding))[0][0], 0)

    def test_wrong_python_runtime_or_entry_file_binding_rejects(self):
        self.m['files'][1]['path'] = str(self.runtime)
        self.save(); self.assertEqual(self.result()[0][0], 0)

    def test_permissions_symlink_fifo_and_size_fail_without_blocking(self):
        self.path.chmod(0o644); self.assertEqual(self.result()[0][0], 0); self.path.chmod(0o600)
        self.runtime.chmod(0o666); self.assertEqual(self.result()[0][0], 0)
        self.runtime.unlink(); os.mkfifo(self.runtime); self.assertEqual(self.result()[0][0], 0)
        self.runtime.unlink(); self.runtime.symlink_to(self.path); self.assertEqual(self.result()[0][0], 0)
        self.runtime.unlink(); self.runtime.write_bytes(b'actual runtime fixture'); self.runtime.chmod(0o600)
        with patch.object(w, 'TOTAL_LIMIT', 1): self.assertEqual(self.result()[0][0], 0)
        with patch.object(w, 'FILE_LIMIT', 1): self.assertEqual(self.result()[0][0], 0)

    def test_request_every_truncation_tail_kind_and_correlation_reject(self):
        raw = self.request()
        for end in range(len(raw)):
            with self.assertRaises(w.Refused): w.parse_request(raw[:end])
        with self.assertRaises(w.Refused): w.parse_request(raw+b'x')
        raw = bytearray(raw); raw[8] = 99
        with self.assertRaises(w.Refused): w.parse_request(bytes(raw))
        with self.assertRaises(w.Refused): w.parse_request(self.request(2, 13, bytes([1])*32))
        with self.assertRaises(w.Refused): w.parse_request(self.request(2, 1, w.ZERO))

    def test_missing_production_suppliers_cannot_be_overridden(self):
        _, binding, _ = self.result()
        for slot in (10, 11, 12):
            self.assertEqual(self.result(self.request(2, slot, binding))[0][:2], (2, 3))
        self.m['roles'][10]['supplier'] = 'pinned-host-runtime-v1'; self.save()
        self.assertEqual(self.result()[0][0], 0)

    def test_missing_credentials_report_gap_without_network(self):
        _, binding, _ = self.result()
        with patch.object(p, 'verify_identity', side_effect=AssertionError('must not call')):
            self.assertEqual(self.result(self.request(2, 6, binding))[0][:2], (0, 3))

    def test_local_policy_requires_deny_only_exact_scope_and_revision(self):
        policy = {'schema': 1, 'installation': self.m['installation'], 'scope': self.m['scope'],
                  'revision': 1, 'live_admission': False, 'boot_authorized': False}
        path = self.root/'policy.json'; path.write_bytes(json.dumps(policy).encode()); path.chmod(0o600)
        self.file('local_policy', path, 7, True); self.save()
        _, binding, _ = self.result()
        self.assertEqual(self.result(self.request(2, 7, binding))[0][:2], (1, 0))
        for field, val in [('boot_authorized', True), ('revision', 2), ('scope', '33'*32)]:
            x = dict(policy, **{field: val}); path.write_bytes(json.dumps(x).encode())
            self.m['files'][-1]['sha256'] = hashlib.sha256(path.read_bytes()).hexdigest(); self.save()
            _, binding, _ = self.result()
            self.assertEqual(self.result(self.request(2, 7, binding))[0][0], 0)

    def test_worker_exception_is_fixed_code_without_private_details(self):
        _, binding, _ = self.result()
        with patch.object(w, 'probe', side_effect=RuntimeError('secret-token-do-not-print')):
            words, _, raw = self.result(self.request(2, 1, binding))
            self.assertEqual(words[:2], (0, 6)); self.assertNotIn(b'secret-token-do-not-print', raw)

    def test_embedded_worker_real_private_stdin_stdout_protocol(self):
        source = (ROOT/'scripts/keycloak/preflight.py').read_bytes().hex()
        code = (ROOT/'scripts/boot/readiness.py').read_text() + "\nraise SystemExit(main(bytes.fromhex('"+source+"')))"
        raw = self.request()
        result = subprocess.run([sys.executable, '-I', '-c', code], input=raw,
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=10)
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stderr, b'')
        self.assertEqual(result.stdout, w.execute(raw, p))


class IdentityChecks(Checks):
    # Only the two identity-specific tests are selected below; reuse fixtures,
    # not the entire inherited test suite a second time.
    @classmethod
    def setUpClass(cls):
        with patch.object(sys, 'path', [str(ROOT/'scripts/keycloak'), *sys.path]):
            cls.fixtures = module('br110_kc_fixtures', ROOT/'scripts/keycloak/test_preflight.py')
        cls.fixtures.Checks.setUpClass()

    @classmethod
    def tearDownClass(cls):
        cls.fixtures.Checks.tearDownClass()

    def setUp(self):
        super().setUp()
        self.fixture = self.fixtures.Checks('test_real_rs256_mtls_and_correlated_post_without_authority')
        self.fixture.setUp()
        config = self.fixture.path.resolve()
        self.file('identity_config', config, 6, True)
        c = p.load_config(config, p.Inputs())
        for key in c:
            if key.endswith('_file'):
                self.file(key, c[key], 6, key in ('token_file', 'holder_key_file', 'introspection_secret_file'))
        self.m['identity'] = {'config': 'identity_config', 'subject': self.fixture.claims['sub'],
                              'holder_sha256': p.unb64(self.fixture.holder).hex()}
        self.save()

    def test_br110_real_mtls_rs256_identity_and_correlated_introspection(self):
        _, binding, _ = self.result()
        with patch.dict(os.environ):
            words, _, raw = self.result(self.request(2, 9, binding))
        self.assertEqual(words[:2], (1, 0))
        self.assertEqual(len(self.fixture.server.requests), 1)
        self.assertNotIn(self.fixture.raw_token.encode(), raw)
        self.assertTrue(self.fixture.server.requests[0][3])

    def test_br110_real_tls_discovery_rejects_wrong_endpoint_and_outage(self):
        self.fixture.server.jwks = {
            'issuer': self.fixture.config['issuer'],
            'jwks_uri': self.fixture.config['issuer'] + '/protocol/openid-connect/certs',
            'introspection_endpoint': self.fixture.config['issuer'] + '/protocol/openid-connect/token/introspect'}
        _, binding, _ = self.result()
        self.assertEqual(self.result(self.request(2, 8, binding))[0][:2], (1, 0))
        self.fixture.server.jwks['issuer'] = 'https://wrong.invalid/realms/other'
        self.assertEqual(self.result(self.request(2, 8, binding))[0][0], 0)
        self.fixture.server.mode = 'outage'
        self.assertEqual(self.result(self.request(2, 8, binding))[0][0], 0)

    def test_br110_real_private_certificate_key_and_ca_probe(self):
        _, binding, _ = self.result()
        self.assertEqual(self.result(self.request(2, 6, binding))[0][:2], (1, 0))
        self.assertEqual(self.fixture.server.requests, [])

    def test_br110_identity_wrong_holder_and_mid_request_change_fail_closed(self):
        self.m['identity']['holder_sha256'] = '44'*32; self.save()
        _, binding, _ = self.result()
        with patch.dict(os.environ):
            self.assertEqual(self.result(self.request(2, 9, binding))[0][0], 0)
        self.assertEqual(self.fixture.server.requests, [])
        self.m['identity']['holder_sha256'] = p.unb64(self.fixture.holder).hex(); self.save()
        _, binding, _ = self.result()
        self.fixture.server.callback = lambda: self.runtime.write_bytes(b'changed during introspection')
        with patch.dict(os.environ):
            self.assertEqual(self.result(self.request(2, 9, binding))[0][0], 0)


if __name__ == '__main__':
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(Checks)
    suite.addTests(IdentityChecks(name) for name in (
        'test_br110_real_mtls_rs256_identity_and_correlated_introspection',
        'test_br110_identity_wrong_holder_and_mid_request_change_fail_closed',
        'test_br110_real_tls_discovery_rejects_wrong_endpoint_and_outage',
        'test_br110_real_private_certificate_key_and_ca_probe'))
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    raise SystemExit(not result.wasSuccessful())
