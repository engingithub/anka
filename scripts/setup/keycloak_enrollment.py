#!/usr/bin/env python3
"""Operator-only upgrade of the existing SU111 Podman lab for holder login.

Never imported by the embedded setup/boot worker. Uses administration only when
explicitly invoked by the lab operator. Keeps the original server as a rollback
container and never deletes a container, volume, realm, user or client.
"""
import argparse
from contextlib import contextmanager
import fcntl
import http.client
import json
import os
from pathlib import Path
import re
import secrets
import ssl
import subprocess
import sys
import time
from urllib.parse import urlencode, quote

import podman_lab as lab

w = lab.w
DIRECTORY = 'enrollment-upgrade'
LABEL = 'org.anka.setup.enrollment-upgrade'
HOLDER = 'anka-holder'
RESOURCE = 'anka-resource'
FILES = {'credential-ca.pem', 'keycloak.env', 'resource.secret'}


class Refused(Exception):
    pass


def need(condition, reason):
    if not condition:
        raise Refused(reason)


def read(path):
    return w.read_file(path)[0]


@contextmanager
def locked(root):
    w.private_dir(root)
    fd = os.open(root, os.O_RDONLY | os.O_NOFOLLOW)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield
    finally:
        os.close(fd)


def inspect(name):
    r = subprocess.run(['podman', 'container', 'exists', name],
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=20)
    if r.returncode == 1:
        return None
    need(r.returncode == 0, 'podman_unavailable')
    items = json.loads(lab.run(['podman', 'container', 'inspect', name]))
    need(type(items) is list and len(items) == 1, 'container_inspection')
    return items[0]


def owned(info, v, kind):
    need(info is not None, 'container_missing')
    need(info.get('Config', {}).get('Labels', {}).get(lab.LABEL) == v['name'] and
         info.get('Image', '').removeprefix('sha256:') == v['images'][kind].removeprefix('sha256:'),
         'foreign_container')


def fingerprint(info):
    # State/Name change during stop and rename; the configuration must not.
    return w.digest(w.canonical({k: info.get(k) for k in ('Id', 'Image', 'Config', 'Mounts', 'HostConfig')}))


def environment(raw):
    result = {}
    for line in raw.decode('utf-8').splitlines():
        key, sep, value = line.partition('=')
        # Podman/image defaults include lowercase names (e.g. container=oci).
        # Validate ordinary environment identifiers, not just Keycloak's KC_* names.
        need(sep and key not in result and re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]*', key), 'environment')
        result[key] = value
    return result


def checked_ca(path):
    raw, mark = w.read_file(path, False)
    need(re.fullmatch(rb'-----BEGIN CERTIFICATE-----\r?\n[A-Za-z0-9+/=\r\n]+-----END CERTIFICATE-----\s*', raw)
         is not None, 'credential_ca_shape')
    ssl.PEM_cert_to_DER_cert(raw.decode('ascii'))
    out = lab.run(['openssl', 'x509', '-in', str(path), '-noout', '-text', '-checkend', '300'])
    need(b'CA:TRUE' in out and b'Certificate Sign' in out, 'credential_ca_constraints')
    lab.run(['openssl', 'verify', '-CAfile', str(path), str(path)])
    need(w.read_file(path, False) == (raw, mark), 'credential_ca_changed')
    return raw


class Admin:
    """Bounded, CA-verified localhost API. Never logs replies or credentials."""
    def __init__(self, root, v):
        self.root, self.v = root, v
        self.context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
        self.context.minimum_version = ssl.TLSVersion.TLSv1_2
        self.context.load_verify_locations(cafile=str(root/'ca.pem'))
        self.token = None
        self.deadline = time.monotonic() + 90
        password = read(root/'admin.secret').decode('ascii')
        result = self.request('POST', '/realms/master/protocol/openid-connect/token',
                              urlencode(dict(grant_type='password', client_id='admin-cli',
                                             username='lab-admin', password=password)).encode(), form=True)
        token = result.get('access_token')
        need(type(token) is str and 0 < len(token) < 16384, 'admin_authentication')
        self.token = token

    def request(self, method, path, body=None, form=False):
        remaining = self.deadline - time.monotonic()
        need(remaining > 0, 'admin_deadline')
        c = http.client.HTTPSConnection('localhost', self.v['port'], context=self.context,
                                       timeout=min(10, remaining))
        headers = {'Accept': 'application/json'}
        if self.token:
            headers['Authorization'] = 'Bearer ' + self.token
        if body is not None:
            headers['Content-Type'] = 'application/x-www-form-urlencoded' if form else 'application/json'
            if not form:
                body = w.canonical(body)
        try:
            c.request(method, path, body=body, headers=headers)
            response = c.getresponse()
            raw = response.read(262145)
            need(len(raw) <= 262144 and time.monotonic() < self.deadline, 'admin_response_limit')
            need(response.status in (200, 201, 204), 'admin_http_'+str(response.status))
            return json.loads(raw) if raw else None
        finally:
            c.close()

    def realm(self):
        value = self.request('GET', '/admin/realms/' + lab.REALM)
        need(value.get('realm') == lab.REALM and value.get('enabled') is True and
             value.get('sslRequired') == 'all', 'realm_configuration')

    def client(self, name):
        path = '/admin/realms/' + lab.REALM + '/clients'
        items = self.request('GET', path + '?' + urlencode({'clientId': name}))
        need(type(items) is list and len(items) <= 1, 'client_lookup')
        if not items:
            return None
        need(items[0].get('clientId') == name, 'client_lookup')
        ident = quote(items[0]['id'], safe='')
        result = self.request('GET', path + '/' + ident)
        for key, endpoint in (('defaultClientScopes', 'default-client-scopes'),
                              ('optionalClientScopes', 'optional-client-scopes')):
            result[key] = sorted(x['name'] for x in self.request('GET', path+'/'+ident+'/'+endpoint))
        return result

    def create(self, value):
        self.request('POST', '/admin/realms/' + lab.REALM + '/clients', value)

    def secret(self, value):
        # GET only: never rotate a secret to recover from a lost create reply.
        result = self.request('GET', '/admin/realms/' + lab.REALM + '/clients/' +
                              quote(value['id'], safe='') + '/client-secret')
        return result.get('value')


def clients(plan, secret):
    common = dict(protocol='openid-connect', enabled=True, implicitFlowEnabled=False,
                  directAccessGrantsEnabled=False, serviceAccountsEnabled=False,
                  bearerOnly=False, consentRequired=False, fullScopeAllowed=False,
                  webOrigins=[], optionalClientScopes=[])
    attributes = {LABEL: plan['owner']}
    resource = dict(common, clientId=RESOURCE, publicClient=False, standardFlowEnabled=False,
                    clientAuthenticatorType='client-secret', secret=secret, redirectUris=[],
                    defaultClientScopes=[], attributes=attributes, protocolMappers=[])
    holder = dict(common, clientId=HOLDER, publicClient=True, standardFlowEnabled=True,
                  redirectUris=['http://127.0.0.1:43822/anka/setup/callback'], defaultClientScopes=['basic'],
                  attributes=dict(attributes, **{'pkce.code.challenge.method': 'S256',
                    'id.token.signed.response.alg': 'RS256', 'access.token.signed.response.alg': 'RS256',
                    'tls.client.certificate.bound.access.tokens': 'true',
                    'exclude.issuer.from.auth.response': 'false',
                    'oauth2.device.authorization.grant.enabled': 'false'}),
                  protocolMappers=[dict(name='Anka resource audience', protocol='openid-connect',
                    protocolMapper='oidc-audience-mapper', consentRequired=False,
                    config={'included.client.audience': RESOURCE, 'access.token.claim': 'true',
                            'id.token.claim': 'false', 'introspection.token.claim': 'true',
                            'userinfo.token.claim': 'false'})])
    return (resource, holder)


def matches(actual, expected):
    need(actual is not None, 'client_missing')
    for key, value in expected.items():
        if key in ('secret', 'attributes', 'protocolMappers'):
            continue
        need(type(actual.get(key)) is type(value) and actual.get(key) == value, 'client_configuration_conflict')
    need(all(actual.get('attributes', {}).get(k) == v for k, v in expected['attributes'].items()),
         'client_configuration_conflict')
    mappers = [{k: v for k, v in m.items() if k != 'id'} for m in actual.get('protocolMappers', [])]
    need(mappers == expected['protocolMappers'], 'client_mapper_conflict')


def reconcile_clients(admin, plan, secret, create=False):
    desired = clients(plan, secret)
    # Check both names before making either change. Never adopt/overwrite a foreign client.
    found = [admin.client(x['clientId']) for x in desired]
    for actual, expected in zip(found, desired):
        if actual is not None:
            matches(actual, expected)
            if expected['clientId'] == RESOURCE:
                need(admin.secret(actual) == secret, 'client_secret_conflict')
        else:
            need(create, 'client_missing')
    if create:
        for actual, expected in zip(found, desired):
            if actual is None:
                admin.create(expected)
    # Re-read even after successful POST. Uncertain creation is reconciled on the next apply.
    for expected in desired:
        actual = admin.client(expected['clientId'])
        matches(actual, expected)
        if expected['clientId'] == RESOURCE:
            need(admin.secret(actual) == secret, 'client_secret_conflict')


def prepare(root, ca):
    v = lab.load(root)
    dest = root/DIRECTORY
    need(not dest.exists() and not dest.is_symlink(), 'upgrade_already_prepared')
    raw_ca = checked_ca(ca)
    server = inspect(v['name']+'-server'); database = inspect(v['name']+'-db')
    owned(server, v, 'keycloak'); owned(database, v, 'database')
    need(server['State']['Status'] == database['State']['Status'] == 'running', 'start_original_lab_first')
    need(inspect(v['name']+'-server-before-enrollment') is None and
         inspect(v['name']+'-server-enrollment-paused') is None, 'backup_name_in_use')
    env = environment(read(root/'keycloak.env'))
    need(env.get('KC_HTTPS_CLIENT_AUTH') == 'none', 'original_tls_configuration')
    actual_env = environment(('\n'.join(server['Config']['Env'])+'\n').encode())
    need(all(actual_env.get(k) == val for k, val in env.items()), 'original_container_environment')
    lab.probe(root, v)
    admin = Admin(root, v); admin.realm()
    need(admin.client(HOLDER) is None and admin.client(RESOURCE) is None, 'client_name_already_exists')
    plan = dict(schema=1, owner=secrets.token_hex(16), lab_sha256=w.digest(read(root/'lab.json')),
                original_server=fingerprint(server), database_id=database['Id'], files={})
    env['KC_HTTPS_CLIENT_AUTH'] = 'request'
    env['KC_HTTPS_TRUST_STORE_FILE'] = '/enrollment-trust/credential-ca.pem'
    # Existing database supplies the admin account; never put bootstrap credentials in the new container.
    env.pop('KC_BOOTSTRAP_ADMIN_USERNAME', None); env.pop('KC_BOOTSTRAP_ADMIN_PASSWORD', None)
    data = {'credential-ca.pem': raw_ca,
            'keycloak.env': ''.join(k+'='+val+'\n' for k,val in env.items()).encode(),
            'resource.secret': secrets.token_urlsafe(32).encode()}
    # Exclusive output: an interrupted prepare is preserved, never silently regenerated.
    dest.mkdir(mode=0o700); w.sync_dir(root)
    (dest/'trust').mkdir(mode=0o700)
    for name, raw in data.items():
        path = dest/'trust'/name if name == 'credential-ca.pem' else dest/name
        w.write_new(path, raw); plan['files'][name] = w.digest(raw)
    w.sync_dir(dest/'trust'); lab.save(dest/'plan.json', plan); w.sync_dir(dest)
    return plan


def load(root):
    v = lab.load(root); dest = root/DIRECTORY; w.private_dir(dest); w.private_dir(dest/'trust')
    plan = w.strict(read(dest/'plan.json'))
    need(set(plan) == {'schema','owner','lab_sha256','original_server','database_id','files'} and
         type(plan['schema']) is int and plan['schema'] == 1 and
         re.fullmatch(r'[0-9a-f]{32}', plan['owner']) is not None and
         set(plan['files']) == FILES and plan['lab_sha256'] == w.digest(read(root/'lab.json')), 'upgrade_plan')
    need(set(p.name for p in (dest/'trust').iterdir()) == {'credential-ca.pem'}, 'trust_directory')
    for name, digest in plan['files'].items():
        path = dest/'trust'/name if name == 'credential-ca.pem' else dest/name
        need(w.digest(read(path)) == digest, 'upgrade_input_changed')
    return v, plan


def current_database(v, plan, start=False):
    database = inspect(v['name']+'-db'); owned(database, v, 'database')
    need(database['Id'] == plan['database_id'], 'database_replaced')
    if database['State']['Status'] != 'running' and start:
        need(database['State']['Status'] in ('created','configured','exited','stopped'), 'container_state')
        lab.run(['podman','start',v['name']+'-db'])
        deadline = time.monotonic() + 120
        while True:
            try:
                lab.run(['podman','exec',v['name']+'-db','pg_isready','-U','keycloak','-d','keycloak'], timeout=5)
                break
            except subprocess.CalledProcessError:
                need(time.monotonic() < deadline, 'database_readiness_deadline')
                time.sleep(1)
    else:
        need(database['State']['Status'] == 'running', 'database_not_running')


def new_server(info, root, v, plan):
    owned(info, v, 'keycloak')
    need(info['Config'].get('Labels', {}).get(LABEL) == plan['owner'], 'foreign_upgrade_container')
    env = environment(('\n'.join(info['Config'].get('Env', []))+'\n').encode())
    expected = environment(read(root/DIRECTORY/'keycloak.env'))
    need(all(env.get(k) == val for k, val in expected.items()) and
         not any(k in env for k in ('KC_BOOTSTRAP_ADMIN_USERNAME', 'KC_BOOTSTRAP_ADMIN_PASSWORD')),
         'upgrade_container_environment')
    mounts = {m.get('Destination'): m for m in info.get('Mounts', [])}
    for target, source in (('/certs', root/'server-certs'), ('/enrollment-trust', root/DIRECTORY/'trust')):
        need(target in mounts and mounts[target].get('Source') == str(source) and
             mounts[target].get('RW') is False, 'upgrade_container_mounts')
    need(set(mounts) == {'/certs','/enrollment-trust'}, 'upgrade_container_mounts')
    need(info.get('HostConfig', {}).get('PortBindings') ==
         {'8443/tcp': [{'HostIp':'127.0.0.1','HostPort':str(v['port'])}]}, 'upgrade_container_ports')
    need(v['name'] in info.get('NetworkSettings', {}).get('Networks', {}), 'upgrade_container_network')


def wait_ready(root, v):
    deadline = time.monotonic() + 180
    while True:
        try:
            lab.probe(root, v); return
        except (OSError, ValueError, http.client.HTTPException):
            need(time.monotonic() < deadline, 'https_readiness_deadline')
            time.sleep(1)


def apply(root):
    v, plan = load(root); current_database(v, plan, start=True)
    name = v['name']+'-server'; backup = name+'-before-enrollment'; paused = name+'-enrollment-paused'
    need(inspect(paused) is None, 'rolled_back_preserve_state')
    old = inspect(backup); active = inspect(name)
    if old is None:
        owned(active, v, 'keycloak')
        need(fingerprint(active) == plan['original_server'], 'original_container_changed')
        if active['State']['Status'] != 'running':
            need(active['State']['Status'] in ('created','configured','exited','stopped'), 'container_state')
            lab.run(['podman','start',name]); wait_ready(root, v)
        admin = Admin(root, v); admin.realm()
        reconcile_clients(admin, plan, read(root/DIRECTORY/'resource.secret').decode(), create=True)
        # Recheck local inputs/containers after administration, before stopping anything.
        need(load(root) == (v, plan), 'upgrade_input_changed'); current_database(v, plan)
        need(fingerprint(inspect(name)) == plan['original_server'], 'original_container_changed')
        lab.run(['podman', 'stop', name]); lab.run(['podman', 'rename', name, backup])
        old = inspect(backup); active = None
    need(fingerprint(old) == plan['original_server'], 'backup_container_changed')
    need(old['State']['Status'] != 'running', 'backup_still_running')
    if active is None:
        lab.run(['podman','run','-d','--name',name,'--label',lab.LABEL+'='+v['name'],
                 '--label',LABEL+'='+plan['owner'],'--network',v['name'],'--user','0',
                 '-p','127.0.0.1:'+str(v['port'])+':8443',
                 '--env-file',str(root/DIRECTORY/'keycloak.env'),
                 '-v',str(root/'server-certs')+':/certs:ro,Z',
                 '-v',str(root/DIRECTORY/'trust')+':/enrollment-trust:ro,Z',
                 v['images']['keycloak'],'start'])
        active = inspect(name)
    new_server(active, root, v, plan)
    if active['State']['Status'] != 'running':
        need(active['State']['Status'] in ('created','configured','exited','stopped'), 'container_state')
        lab.run(['podman','start',name])
    wait_ready(root, v)
    admin = Admin(root, v); admin.realm()
    reconcile_clients(admin, plan, read(root/DIRECTORY/'resource.secret').decode())
    need(load(root) == (v, plan), 'upgrade_input_changed')


def status(root):
    v, plan = load(root); current_database(v, plan)
    new_server(inspect(v['name']+'-server'), root, v, plan)
    lab.probe(root, v)
    admin = Admin(root, v); admin.realm()
    reconcile_clients(admin, plan, read(root/DIRECTORY/'resource.secret').decode())


def rollback(root):
    v, plan = load(root); current_database(v, plan, start=True)
    name = v['name']+'-server'; backup = name+'-before-enrollment'; paused = name+'-enrollment-paused'
    old, active, saved = inspect(backup), inspect(name), inspect(paused)
    if old is None:
        need(active is not None and fingerprint(active) == plan['original_server'], 'rollback_original_missing')
    else:
        need(fingerprint(old) == plan['original_server'], 'backup_container_changed')
        if active is not None:
            need(saved is None, 'rollback_name_in_use')
            new_server(active, root, v, plan)
            lab.run(['podman','stop',name]); lab.run(['podman','rename',name,paused])
        elif saved is not None:
            new_server(saved, root, v, plan)
        lab.run(['podman','rename',backup,name])
    lab.run(['podman','start',name]); wait_ready(root, v)


class Parser(argparse.ArgumentParser):
    def error(self, message):
        raise Refused('arguments')


def main():
    os.umask(0o077)
    parser = Parser(description=__doc__)
    parser.add_argument('action', choices=('prepare','apply','status','rollback'))
    parser.add_argument('--state', type=Path, default=Path('target/keycloak-login-01'))
    parser.add_argument('--credential-ca', type=Path)
    try:
        args = parser.parse_args(); root = args.state.absolute()
        need((args.action == 'prepare') == (args.credential_ca is not None), 'arguments')
        with locked(root):
            if args.action == 'prepare':
                prepare(root, args.credential_ca.absolute())
                print('Prepared private operator plan. No Keycloak or container changes made.')
            else:
                globals()[args.action](root)
                print('Keycloak enrollment lab '+args.action+' completed. No Anka enrollment or boot performed.')
        if args.action in ('prepare','apply'):
            print('Resource secret file: '+str(root/DIRECTORY/'resource.secret'))
        return 0
    except Exception as error:
        reason = (str(error) if isinstance(error, Refused)
                  else 'required_file_missing' if isinstance(error, FileNotFoundError)
                  else 'tls_certificate_verification' if isinstance(error, ssl.SSLCertVerificationError)
                  else 'operation_timed_out' if isinstance(error, (TimeoutError, subprocess.TimeoutExpired))
                  else 'local_command_failed' if isinstance(error, subprocess.CalledProcessError)
                  else 'operation_failed')
        print('Keycloak enrollment operator stopped: '+reason+'. Existing state preserved.', file=sys.stderr)
        print('After apply failure, retry apply to reconcile, or rollback to restore the original server. See KEYCLOAK_DEPLOYMENT.md.', file=sys.stderr)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
