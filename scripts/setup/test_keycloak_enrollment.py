#!/usr/bin/env python3
"""Real certificates; simulated Podman/Admin API effects and crash boundaries."""
import copy
import http.client
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import io
import json
import os
from pathlib import Path
import ssl
import subprocess
import tempfile
import threading
import time
import unittest
from unittest.mock import patch

import keycloak_enrollment as upgrade
import podman_lab as lab


class FakeAdmin:
    def __init__(self, fixture):
        self.f = fixture

    def realm(self):
        self.f.admin_reads += 1

    def client(self, name):
        self.f.admin_reads += 1
        return copy.deepcopy(self.f.clients.get(name))

    def create(self, value):
        name = value['clientId']
        if self.f.fail_create == 'before':
            raise RuntimeError('simulated transport loss')
        if name in self.f.clients:
            raise AssertionError('duplicate create')
        self.f.clients[name] = dict(copy.deepcopy(value), id='id-'+name)
        self.f.created.append(name)
        if self.f.fail_create == 'after':
            self.f.fail_create = None
            raise RuntimeError('simulated reply loss')

    def secret(self, value):
        return value['secret']


class Checks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.crypto = tempfile.TemporaryDirectory(prefix='anka enrollment CAs ')
        cls.crypto_root = Path(cls.crypto.name).resolve()
        for name in ('keycloak', 'credential'):
            directory = cls.crypto_root/name; directory.mkdir(mode=0o700)
            lab.certificates(directory)

    @classmethod
    def tearDownClass(cls):
        cls.crypto.cleanup()

    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix='anka upgrade ')
        self.addCleanup(temporary.cleanup)
        self.parent = Path(temporary.name).resolve(); self.root = self.parent/'lab'
        self.ca = self.crypto_root/'credential/ca.pem'
        self.calls = []; self.created = []; self.clients = {}; self.admin_reads = 0
        self.fail_create = None; self.fail_command = None; self.fail_after = False
        def copy_certs(root):
            for path in (self.crypto_root/'keycloak').iterdir():
                lab.w.write_new(root/path.name, path.read_bytes())
        def prepare_run(args, **kw):
            if args[:3] == ['podman','image','inspect']:
                return json.dumps([{'Id':'sha256:'+'1'*64}]).encode()
            return b'{}'
        with patch.object(lab, 'run', side_effect=prepare_run), patch.object(lab, 'certificates', side_effect=copy_certs):
            lab.prepare(self.root, 9444)
        self.v = lab.load(self.root); self.name = self.v['name']+'-server'
        self.containers = {}
        for name, kind in ((self.name,'keycloak'), (self.v['name']+'-db','database')):
            env = lab.w.read_file(self.root/('keycloak.env' if kind == 'keycloak' else 'postgres.env'))[0]
            self.containers[name] = dict(Id='id-'+kind, Image='sha256:'+'1'*64,
                Config={'Labels':{lab.LABEL:self.v['name']},
                        'Env':env.decode().splitlines()+['container=podman','PATH=/usr/bin:/bin']},
                HostConfig={}, Mounts=[], State={'Status':'running'})
        self.before = {p:p.read_bytes() for p in self.root.rglob('*') if p.is_file()}
        self.original_run = lab.run
        for target, kw in ((patch.object(upgrade, 'inspect', side_effect=lambda name:copy.deepcopy(self.containers.get(name))), {}),
                           (patch.object(upgrade, 'Admin', side_effect=lambda *a:FakeAdmin(self)), {}),
                           (patch.object(lab, 'run', side_effect=self.fake_run), {}),
                           (patch.object(lab, 'probe'), {})):
            target.start(); self.addCleanup(target.stop)

    def fake_run(self, args, **kwargs):
        if args[0] != 'podman':
            return self.original_run(args, **kwargs)
        self.calls.append(args)
        fails = self.fail_command == args[1]
        if fails and not self.fail_after:
            self.fail_command = None
            raise RuntimeError('simulated process interruption')
        if args[1] == 'stop':
            self.containers[args[2]]['State']['Status'] = 'exited'
        elif args[1] == 'start':
            self.containers[args[2]]['State']['Status'] = 'running'
        elif args[1] == 'rename':
            self.assertNotIn(args[3], self.containers)
            self.containers[args[3]] = self.containers.pop(args[2])
        elif args[1] == 'run':
            name = args[args.index('--name')+1]; self.assertNotIn(name, self.containers)
            labels = dict(args[i+1].split('=',1) for i,x in enumerate(args) if x == '--label')
            env = Path(args[args.index('--env-file')+1]).read_text().splitlines()
            mounts = []
            for i, item in enumerate(args):
                if item == '-v':
                    source, dest, options = args[i+1].split(':')
                    mounts.append(dict(Source=source, Destination=dest, RW=not options.startswith('ro')))
            self.containers[name] = dict(Id='id-upgraded', Image='sha256:'+'1'*64,
                Config={'Labels':labels,'Env':env+['container=podman','PATH=/usr/bin:/bin']},
                Mounts=mounts, State={'Status':'running'},
                HostConfig={'PortBindings':{'8443/tcp':[{'HostIp':'127.0.0.1','HostPort':'9444'}]}},
                NetworkSettings={'Networks':{self.v['name']:{}}})
        elif args[1] == 'exec':
            self.assertEqual(args[3:], ['pg_isready','-U','keycloak','-d','keycloak'])
        else:
            raise AssertionError('unexpected podman command')
        if fails:
            self.fail_command = None
            raise RuntimeError('simulated reply loss')
        return b''

    def prepare(self):
        return upgrade.prepare(self.root, self.ca)

    def unchanged_originals(self):
        for path, raw in self.before.items():
            self.assertEqual(path.read_bytes(), raw)
        self.assertEqual(lab.load(self.root), self.v)

    def test_prepare_preserves_files_database_and_clients(self):
        self.prepare(); self.unchanged_originals()
        self.assertEqual(self.calls, []); self.assertEqual(self.clients, {})
        dest = self.root/upgrade.DIRECTORY
        self.assertEqual(set(p.name for p in (dest/'trust').iterdir()), {'credential-ca.pem'})
        self.assertNotEqual((dest/'trust/credential-ca.pem').read_bytes(), (self.root/'ca.pem').read_bytes())
        self.assertTrue(all(p.stat().st_mode & 0o077 == 0 for p in dest.rglob('*') if p.is_file()))
        env = (dest/'keycloak.env').read_text()
        self.assertIn('KC_HTTPS_CLIENT_AUTH=request', env)
        self.assertNotIn('KC_BOOTSTRAP_ADMIN_PASSWORD', env)

    def test_container_environment_accepts_lowercase_without_altering_values(self):
        self.assertEqual(upgrade.environment(b'container=oci\nhttp_proxy=\n_Mixed2=a=b\nKC_HTTPS_CLIENT_AUTH=request\n'),
                         {'container':'oci','http_proxy':'','_Mixed2':'a=b','KC_HTTPS_CLIENT_AUTH':'request'})
        self.prepare(); upgrade.apply(self.root); upgrade.status(self.root)
        self.unchanged_originals()

    def test_environment_duplicates_and_malformed_names_still_refused(self):
        for raw in (b'container=oci\ncontainer=podman\n',b'KC_HTTP_ENABLED=false\nKC_HTTP_ENABLED=true\n',
                    b'=value\n',b'bad-name=value\n',b'1NAME=value\n',b'NAME\n',b' NAME=value\n'):
            with self.subTest(raw=raw), self.assertRaisesRegex(upgrade.Refused,'environment'):
                upgrade.environment(raw)

    def test_apply_creates_exact_clients_and_preserves_database_browser_and_backup(self):
        self.prepare(); upgrade.apply(self.root); self.unchanged_originals()
        self.assertEqual(self.created, [upgrade.RESOURCE, upgrade.HOLDER])
        holder = self.clients[upgrade.HOLDER]; resource = self.clients[upgrade.RESOURCE]
        self.assertTrue(holder['publicClient']); self.assertFalse(resource['serviceAccountsEnabled'])
        self.assertEqual(holder['attributes']['tls.client.certificate.bound.access.tokens'], 'true')
        self.assertEqual(holder['defaultClientScopes'], ['basic'])
        self.assertEqual(holder['redirectUris'], ['http://127.0.0.1:43822/anka/setup/callback'])
        command = next(x for x in self.calls if x[1] == 'run')
        self.assertEqual(command[-1], 'start'); self.assertNotIn('--import-realm', command)
        self.assertIn(self.name+'-before-enrollment', self.containers)
        self.assertEqual(self.containers[self.v['name']+'-db']['Id'], 'id-database')
        self.assertFalse(any(x[1] in ('rm','volume') for x in self.calls))

    def test_repeated_apply_and_status_do_not_rotate_or_recreate(self):
        self.prepare(); upgrade.apply(self.root); before = list(self.calls)
        secret = (self.root/upgrade.DIRECTORY/'resource.secret').read_bytes()
        upgrade.apply(self.root); upgrade.status(self.root)
        self.assertEqual(self.calls, before); self.assertEqual(len(self.created), 2)
        self.assertEqual((self.root/upgrade.DIRECTORY/'resource.secret').read_bytes(), secret)

    def test_lost_client_create_reply_reconciles_exact_owner_and_secret(self):
        self.prepare(); self.fail_create = 'after'
        with self.assertRaises(RuntimeError): upgrade.apply(self.root)
        self.assertEqual(self.created, [upgrade.RESOURCE]); self.assertEqual(self.calls, [])
        upgrade.apply(self.root); self.assertEqual(self.created, [upgrade.RESOURCE, upgrade.HOLDER])

    def test_observed_keycloak_mapper_resumes_without_recreating_clients(self):
        plan=self.prepare()
        secret=(self.root/upgrade.DIRECTORY/'resource.secret').read_text()
        for expected in upgrade.clients(plan,secret):
            self.clients[expected['clientId']]=dict(copy.deepcopy(expected),id='retained-'+expected['clientId'])
        # Exact mapper shape reported by the developer's real Keycloak diagnostic.
        self.clients[upgrade.HOLDER]['protocolMappers']=[{
            'id':'retained-mapper-id', 'name':'Anka resource audience',
            'protocol':'openid-connect', 'protocolMapper':'oidc-audience-mapper',
            'consentRequired':False, 'config':{
                'included.client.audience':'anka-resource', 'access.token.claim':'true',
                'id.token.claim':'false', 'introspection.token.claim':'true',
                'userinfo.token.claim':'false'}}]
        before=copy.deepcopy(self.clients)
        upgrade.apply(self.root);upgrade.status(self.root)
        self.assertEqual(self.created,[]);self.assertEqual(self.clients,before)
        self.assertEqual((self.root/upgrade.DIRECTORY/'resource.secret').read_text(),secret)

    def test_userinfo_setting_requires_exact_string_false_and_no_extra_config(self):
        expected=upgrade.clients({'owner':'test-owner'},'test-secret')[1]
        for value in ('true',True,False,None):
            actual=copy.deepcopy(expected)
            actual['protocolMappers'][0]['config']['userinfo.token.claim']=value
            with self.subTest(value=value),self.assertRaisesRegex(upgrade.Refused,'client_mapper_conflict'):
                upgrade.matches(actual,expected)
        actual=copy.deepcopy(expected);del actual['protocolMappers'][0]['config']['userinfo.token.claim']
        with self.assertRaisesRegex(upgrade.Refused,'client_mapper_conflict'):upgrade.matches(actual,expected)
        actual=copy.deepcopy(expected);actual['protocolMappers'][0]['config']['unreviewed.claim']='false'
        with self.assertRaisesRegex(upgrade.Refused,'client_mapper_conflict'):upgrade.matches(actual,expected)

    def test_crash_after_stop_is_recoverable(self):
        self.prepare(); self.fail_command = 'stop'; self.fail_after = True
        with self.assertRaises(RuntimeError): upgrade.apply(self.root)
        upgrade.apply(self.root); upgrade.status(self.root)

    def test_crash_after_rename_is_recoverable(self):
        self.prepare(); self.fail_command = 'rename'; self.fail_after = True
        with self.assertRaises(RuntimeError): upgrade.apply(self.root)
        upgrade.apply(self.root); upgrade.status(self.root)

    def test_lost_container_run_reply_does_not_create_twice(self):
        self.prepare(); self.fail_command = 'run'; self.fail_after = True
        with self.assertRaises(RuntimeError): upgrade.apply(self.root)
        upgrade.apply(self.root)
        self.assertEqual(sum(x[1] == 'run' for x in self.calls), 1)

    def test_rollback_preserves_clients_database_and_upgraded_container(self):
        self.prepare(); upgrade.apply(self.root); clients = copy.deepcopy(self.clients)
        upgrade.rollback(self.root); upgrade.rollback(self.root)
        self.assertEqual(self.containers[self.name]['Id'], 'id-keycloak')
        self.assertEqual(self.containers[self.name+'-enrollment-paused']['Id'], 'id-upgraded')
        self.assertEqual(clients, self.clients); self.unchanged_originals()
        with self.assertRaisesRegex(upgrade.Refused, 'rolled_back'): upgrade.apply(self.root)

    def test_rollback_recovers_when_new_container_never_created(self):
        self.prepare(); self.fail_command = 'run'
        with self.assertRaises(RuntimeError): upgrade.apply(self.root)
        upgrade.rollback(self.root)
        self.assertEqual(self.containers[self.name]['Id'], 'id-keycloak')

    def test_foreign_client_blocks_before_any_mutation(self):
        self.clients[upgrade.HOLDER] = {'clientId':upgrade.HOLDER}
        with self.assertRaises(upgrade.Refused): self.prepare()
        self.assertEqual(self.calls, []); self.assertEqual(self.created, [])
        self.assertFalse((self.root/upgrade.DIRECTORY).exists())

    def test_conflicting_client_after_prepare_blocks_both_creations(self):
        self.prepare(); self.clients[upgrade.HOLDER] = {'clientId':upgrade.HOLDER}
        with self.assertRaises(upgrade.Refused): upgrade.apply(self.root)
        self.assertEqual(self.calls, []); self.assertEqual(self.created, [])

    def test_replaced_secret_is_not_reset(self):
        self.prepare(); upgrade.apply(self.root); self.calls.clear()
        self.clients[upgrade.RESOURCE]['secret'] = 'changed-by-admin'
        with self.assertRaisesRegex(upgrade.Refused, 'secret_conflict'): upgrade.apply(self.root)
        self.assertEqual(self.calls, [])

    def test_client_scope_mapper_and_redirect_changes_rejected(self):
        self.prepare(); upgrade.apply(self.root)
        holder = self.clients[upgrade.HOLDER]; original = copy.deepcopy(holder)
        for field, value in (('redirectUris',['*']), ('defaultClientScopes', ['basic','roles']),
                             ('protocolMappers', []), ('serviceAccountsEnabled', True)):
            with self.subTest(field=field):
                holder[field] = value
                with self.assertRaises(upgrade.Refused): upgrade.status(self.root)
                holder.clear(); holder.update(copy.deepcopy(original))

    def test_foreign_container_or_changed_database_refused(self):
        self.prepare(); self.containers[self.v['name']+'-db']['Id'] = 'replacement'
        with self.assertRaisesRegex(upgrade.Refused, 'database_replaced'): upgrade.apply(self.root)
        self.assertEqual(self.calls, [])

    def test_changed_upgrade_files_refused_before_admin_or_podman_effect(self):
        self.prepare(); path = self.root/upgrade.DIRECTORY/'keycloak.env'
        path.write_bytes(path.read_bytes()+b'KC_HTTP_ENABLED=true\n')
        reads = self.admin_reads
        with self.assertRaises(upgrade.Refused): upgrade.apply(self.root)
        self.assertEqual(self.admin_reads, reads); self.assertEqual(self.calls, [])

    def test_extra_certificate_in_mounted_trust_directory_refused(self):
        self.prepare(); dest = self.root/upgrade.DIRECTORY/'trust/extra.pem'
        lab.w.write_new(dest, self.ca.read_bytes())
        with self.assertRaisesRegex(upgrade.Refused, 'trust_directory'): upgrade.apply(self.root)

    def test_ca_tail_leaf_and_alias_rejected(self):
        bad = self.parent/'bad.pem'
        for raw in (self.ca.read_bytes()+b'garbage', (self.crypto_root/'credential/server.pem').read_bytes()):
            bad.write_bytes(raw); bad.chmod(0o600)
            with self.assertRaises(Exception): self.prepare_with_ca(bad)
        bad.unlink(); bad.symlink_to(self.ca)
        with self.assertRaises(Exception): self.prepare_with_ca(bad)
        self.assertEqual(self.calls, [])

    def prepare_with_ca(self, path):
        upgrade.prepare(self.root, path)

    def test_exclusive_prepare_and_symlink_upgrade_refused(self):
        self.prepare()
        with self.assertRaisesRegex(upgrade.Refused, 'already_prepared'): self.prepare()
        self.unchanged_originals()

    def test_container_port_mount_and_auth_changes_rejected(self):
        self.prepare(); upgrade.apply(self.root); original = copy.deepcopy(self.containers[self.name])
        mutations = [lambda x:x['HostConfig']['PortBindings']['8443/tcp'][0].update(HostIp='0.0.0.0'),
                     lambda x:x['Mounts'][0].update(RW=True),
                     lambda x:x['Config']['Env'].append('KC_HTTPS_CLIENT_AUTH=none')]
        for mutate in mutations:
            self.containers[self.name] = copy.deepcopy(original); mutate(self.containers[self.name])
            with self.assertRaises(upgrade.Refused): upgrade.status(self.root)

    def test_old_lab_resume_is_fenced_after_prepare(self):
        self.prepare()
        with patch.object(lab.sys, 'argv', ['podman_lab.py','resume','--state',str(self.root)]), patch.object(lab,'start') as start:
            self.assertEqual(lab.main(), 1); start.assert_not_called()

    def test_private_lock_rejects_parallel_operator(self):
        with upgrade.locked(self.root):
            with self.assertRaises(BlockingIOError):
                with upgrade.locked(self.root): pass

    def test_restart_starts_only_retained_database_and_server(self):
        self.prepare(); upgrade.apply(self.root); self.calls.clear()
        self.containers[self.name]['State']['Status'] = 'exited'
        self.containers[self.v['name']+'-db']['State']['Status'] = 'exited'
        upgrade.apply(self.root)
        self.assertEqual([x[1] for x in self.calls], ['start','exec','start'])

    def test_cli_redacts_raw_exception_and_unknown_arguments(self):
        for argv in (['status','--state',str(self.root)], ['status','--password','do-not-echo']):
            error = io.StringIO()
            with patch.object(upgrade.sys, 'argv', ['operator',*argv]), patch.object(upgrade.sys,'stderr',error):
                self.assertEqual(upgrade.main(), 1)
            self.assertNotIn('do-not-echo', error.getvalue())
            self.assertNotIn('Traceback', error.getvalue())


class HTTPChecks(unittest.TestCase):
    """Exercise the real HTTPS adapter with distinct server/credential roots."""
    @classmethod
    def setUpClass(cls):
        cls.temporary = tempfile.TemporaryDirectory(prefix='anka upgrade HTTPS ')
        cls.root = Path(cls.temporary.name).resolve()
        for name in ('tls','credential','foreign'):
            directory = cls.root/name; directory.mkdir(mode=0o700); lab.certificates(directory)
            ext = directory/'client.ext'
            w = lab.w
            w.write_new(ext, b'basicConstraints=critical,CA:FALSE\nkeyUsage=critical,digitalSignature\nextendedKeyUsage=clientAuth\n')
            lab.run(['openssl','x509','-req','-in',str(directory/'server.csr'),'-CA',str(directory/'ca.pem'),
                     '-CAkey',str(directory/'ca.key'),'-set_serial','202','-days','2','-sha256',
                     '-extfile',str(ext),'-out',str(directory/'client.pem')])
        lab.w.write_new(cls.root/'tls/admin.secret', b'private-admin-password')

    @classmethod
    def tearDownClass(cls):
        cls.temporary.cleanup()

    def setUp(self):
        fixture = self; self.requests = []; self.clients = {}; self.redirect = False; self.oversize = False
        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *args): pass
            def do_POST(self): self.respond()
            def do_GET(self): self.respond()
            def respond(self):
                raw = self.rfile.read(int(self.headers.get('Content-Length','0')))
                fixture.requests.append((self.command,self.path,self.headers.get('Authorization'),raw,self.connection.getpeercert()))
                status = 200; result = {}
                if fixture.redirect:
                    status = 302
                elif self.path.endswith('/.well-known/openid-configuration'):
                    result = {'issuer':'https://localhost:'+str(fixture.port)+'/realms/'+lab.REALM}
                elif self.path == '/realms/master/protocol/openid-connect/token':
                    result = {'access_token':'ephemeral-administrator-token'}
                elif self.path == '/admin/realms/'+lab.REALM:
                    result = dict(realm=lab.REALM, enabled=True, sslRequired='all')
                elif self.path.endswith('/clients') and self.command == 'POST':
                    value = json.loads(raw); value['id'] = value['clientId']; fixture.clients[value['id']] = value; status = 201
                elif '/clients?clientId=' in self.path:
                    name = self.path.split('clientId=')[1]
                    result = [fixture.clients[name]] if name in fixture.clients else []
                elif '/clients/' in self.path:
                    parts = self.path.split('/clients/')[1].split('/'); client = fixture.clients[parts[0]]
                    if len(parts) == 1: result = client
                    elif parts[1] == 'client-secret': result = {'value':client['secret']}
                    else:
                        key = 'defaultClientScopes' if parts[1] == 'default-client-scopes' else 'optionalClientScopes'
                        result = [{'name':x} for x in client[key]]
                else:
                    status = 404
                data = b'x'*262145 if fixture.oversize else json.dumps(result).encode()
                self.send_response(status); self.send_header('Content-Length',str(len(data))); self.end_headers()
                try: self.wfile.write(data)
                except OSError: pass
        self.server = ThreadingHTTPServer(('127.0.0.1',0),Handler); self.port = self.server.server_port
        context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        context.load_cert_chain(str(self.root/'tls/server.pem'), str(self.root/'tls/server.key'))
        context.load_verify_locations(cafile=str(self.root/'credential/ca.pem'))
        context.verify_mode = ssl.CERT_OPTIONAL
        self.server.socket = context.wrap_socket(self.server.socket,server_side=True)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True); self.thread.start()
        self.addCleanup(self.close)

    def close(self):
        self.server.shutdown(); self.server.server_close(); self.thread.join(2)

    def test_real_https_admin_create_readback_and_optional_browser_tls(self):
        v = {'port':self.port}; lab.probe(self.root/'tls',v)
        admin = upgrade.Admin(self.root/'tls',v); admin.realm()
        upgrade.reconcile_clients(admin,{'owner':'test-owner'},'private-resource-secret',create=True)
        posts = [r for r in self.requests if r[0] == 'POST']
        self.assertEqual(len(posts),3)
        self.assertTrue(all(r[4] is None for r in self.requests))
        self.assertEqual(len(self.clients),2)
        before = len(posts); upgrade.reconcile_clients(admin,{'owner':'test-owner'},'private-resource-secret')
        self.assertEqual(len([r for r in self.requests if r[0] == 'POST']),before)

    def test_credential_ca_accepts_holder_and_rejects_foreign_holder(self):
        for name, accepted in (('credential',True),('foreign',False)):
            context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
            context.load_verify_locations(cafile=str(self.root/'tls/ca.pem'))
            context.load_cert_chain(str(self.root/name/'client.pem'),str(self.root/name/'server.key'))
            conn = http.client.HTTPSConnection('localhost',self.port,context=context,timeout=3)
            try:
                if accepted:
                    conn.request('GET','/realms/'+lab.REALM+'/.well-known/openid-configuration')
                    self.assertEqual(conn.getresponse().status,200)
                    self.assertTrue(self.requests[-1][4])
                else:
                    with self.assertRaises((ssl.SSLError, OSError, http.client.HTTPException)):
                        conn.request('GET','/'); conn.getresponse()
            finally: conn.close()

    def test_redirect_and_excess_response_refused_without_following(self):
        for attr in ('redirect','oversize'):
            setattr(self,attr,True); before=len(self.requests)
            with self.assertRaises(upgrade.Refused): upgrade.Admin(self.root/'tls',{'port':self.port})
            self.assertEqual(len(self.requests),before+1); setattr(self,attr,False)

    def test_wrong_server_ca_and_expired_admin_budget_refused(self):
        with self.assertRaises(ssl.SSLError):
            # Supply the secret but deliberately choose the wrong HTTPS root.
            secret = self.root/'foreign/admin.secret'
            if not secret.exists(): lab.w.write_new(secret,b'private-admin-password')
            upgrade.Admin(self.root/'foreign',{'port':self.port})
        self.assertEqual(self.requests,[])
        admin=upgrade.Admin(self.root/'tls',{'port':self.port}); admin.deadline=time.monotonic()-1
        before=len(self.requests)
        with self.assertRaisesRegex(upgrade.Refused,'admin_deadline'):admin.realm()
        self.assertEqual(len(self.requests),before)


if __name__ == '__main__':
    os.umask(0o077); unittest.main(verbosity=2)
