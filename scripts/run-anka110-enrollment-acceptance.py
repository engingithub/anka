#!/usr/bin/env python3
"""Interactive EP110 input preparation, online checking and real acceptance.

Run from your Anka checkout. Uses an existing realm and existing credentials only.
No Rust build, Keycloak provisioning, token issuance or automatic mutation retry.
"""
import argparse
import getpass
import importlib
import os
from pathlib import Path
import secrets
import sys
import tempfile


def selected_path(label):
    value = input(label + ': ').strip()
    if not value:
        raise ValueError('missing_path')
    # No shell evaluation or symlink resolution of selected credential paths.
    return str(Path(value).expanduser().absolute())


def run(repo, binary, inputs, acceptance):
    if not binary.is_file() or not os.access(binary, os.X_OK):
        print('The existing release binary is missing or not executable.')
        print('Run the previously supplied --rust gate on your laptop first, then rerun this helper.')
        return 1
    print('Uses your existing Keycloak realm; does not create realms, clients, users or tokens.')
    print('You need existing person tokens, matching holder certificates/keys, CA files, and an ordinary introspection credential.')
    print('Enter plain file paths, without shell quotes or backslash escaping. Spaces are supported.')
    target = repo/'target'; target.mkdir(exist_ok=True)
    work = Path(tempfile.mkdtemp(prefix='ep110-guided-', dir=str(target))).resolve()
    have_configs = input('Do you already have three KC110 JSON configuration files? [y/N]: ').strip().lower()
    if have_configs not in ('', 'n', 'no', 'y', 'yes'):
        print('Expected y or n. No provider was started.')
        return 1
    if have_configs in ('y', 'yes'):
        paths = {role: selected_path(role.capitalize() + ' KC110 configuration file')
                 for role in ('initial', 'replacement', 'recovery')}
    else:
        print('I will write private local configuration files referencing your existing credentials.')
        issuer = input('Existing realm issuer URL (https://.../realms/NAME): ').strip()
        audience = input('Existing audience / introspection client ID (KC110 requires these to match): ').strip()
        client = input('Existing issuing client ID: ').strip()
        server_ca = selected_path('Keycloak HTTPS server CA bundle file')
        intro_secret = selected_path('Ordinary-client introspection secret FILE (not the secret itself)')
        paths = {}
        for role in ('initial', 'replacement', 'recovery'):
            print(role.capitalize() + ' holder:')
            cfg = dict(schema=1, profile=inputs.kc.PROFILE, issuer=issuer, audience=audience,
                       issuing_client=client, introspection_client=audience,
                       ca_file=server_ca, introspection_secret_file=intro_secret,
                       token_file=selected_path('  Existing exact access-token file'),
                       holder_cert_file=selected_path('  Existing holder certificate file'),
                       holder_key_file=selected_path('  Existing holder private-key file'),
                       timeout_seconds=20, max_observation_age_seconds=5)
            path = work/(role+'-config.json')
            acceptance.a.put(path, cfg)
            paths[role] = str(path)
    paths['holder_ca'] = selected_path('Existing holder CA bundle file')
    subject = getpass.getpass('Existing person subject (sub; input hidden): ')
    if not subject or len(subject) > 256 or any(ord(c) < 32 for c in subject):
        print('A nonempty existing person subject is required. No provider was started.')
        return 1
    subject_file = work/'subject.txt'
    acceptance.a.put(subject_file, subject.encode('utf-8'))
    bundle = work/'identity.json'
    prepare = dict(mode='prepare', nonce=secrets.token_hex(32), minimum=120,
                   subject_file=str(subject_file), output=str(bundle), **paths)
    print('Checking local files and preparing the private identity bundle...')
    prepared = inputs.supervise(prepare)
    acceptance.a.put(work/'prepare-report.json', prepared)
    if prepared.get('status') != 'prepared':
        failed(prepared, work)
        return 1
    pin = prepared['bundle_sha256']
    print('Verifying the three existing identities through ordinary Keycloak endpoints...')
    online = inputs.supervise(dict(mode='online', nonce=secrets.token_hex(32), minimum=120,
                                  identity=str(bundle), identity_sha256=pin))
    acceptance.a.put(work/'online-report.json', online)
    if online.get('status') != 'online_checked':
        failed(online, work)
        return 1
    print('Input checks passed. Starting the disposable Anka provider acceptance run...')
    print('Private working directory: ' + str(work))
    print('This directory contains sensitive input material; do not commit or share it.')
    # One attempt only. The existing runner rechecks identity and local authority.
    return acceptance.main(['--identity', str(bundle), '--identity-sha256', pin,
                            '--run', str(work/'acceptance'), '--binary', str(binary)])


def failed(result, work):
    role = result.get('role') or 'inputs'
    print('Stopped at ' + role + '/' + result.get('stage', 'unknown') + '. No provider was started.')
    print('Private diagnostic directory: ' + str(work))
    print('See ENROLLMENT_PROVIDER.md#identity-inputs-redacted-failures for the stage checklist. No token was refreshed or replaced.')


class Parser(argparse.ArgumentParser):
    def error(self, _):
        self.exit(2, 'Arguments rejected. Use --help; do not pass credentials as arguments.\n')


def main(argv=None):
    os.umask(0o077)
    parser = Parser(description=__doc__)
    parser.add_argument('--repo', default='.', help='Anka checkout (default: current directory)')
    parser.add_argument('--binary', default='target/release/anka', help='existing binary, relative to checkout or absolute')
    args = parser.parse_args(argv)
    try:
        repo = Path(args.repo).expanduser().resolve(strict=True)
        helpers = repo/'scripts/enrollment_provider'
        if not (helpers/'identity_inputs.py').is_file() or not (helpers/'acceptance.py').is_file():
            print('Run from the updated Anka checkout, or pass --repo /path/to/anka.')
            return 1
        binary = Path(args.binary).expanduser()
        if not binary.is_absolute(): binary = repo/binary
        binary = binary.resolve()
        os.environ['PATH'] = '/usr/bin:/bin:/usr/sbin:/sbin:' + os.environ.get('PATH', '')
        sys.path.insert(0, str(helpers))
        inputs = importlib.import_module('identity_inputs')
        acceptance = importlib.import_module('acceptance')
        return run(repo, binary, inputs, acceptance)
    except (KeyboardInterrupt, EOFError):
        print('\nStopped. No automatic retry will be attempted.')
        return 1
    except Exception:
        print('Workflow stopped. Check the selected paths and private file permissions locally.')
        print('No raw error or credential has been printed; no automatic retry will be attempted.')
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
