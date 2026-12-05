#!/usr/bin/env python3
"""Continue the local instance-02 preparation after anka setup returned 3.

Operator convenience command, never called by Anka setup/boot. Existing provider,
issuer and upgrade directories are refused, not deleted or silently resumed.
"""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys


class Stopped(Exception):
    pass


def require(value, message):
    if not value:
        raise Stopped(message)


def commands(root):
    python = sys.executable
    def script(name, *args):
        return [python, str(root/'scripts/setup'/name), *args]
    return [
        ('Prepare provider', script('provider_lab.py', 'prepare',
            '--directory','target/setup-provider-02','--installation','target/setup-enroll-02',
            '--subject-file','target/setup-operator-01/person-subject.txt')),
        ('Provision credential issuer', script('issuer.py','provision',
            '--directory','target/setup-issuer-02','--deployment','target/keycloak-login-01/deployment',
            '--installation','target/setup-enroll-02',
            '--subject-file','target/setup-operator-01/person-subject.txt',
            '--provider-profile','target/setup-provider-02/provider.json','--port','9455')),
        ('Resume existing Keycloak lab', script('podman_lab.py','resume','--state','target/keycloak-login-01')),
        ('Prepare Keycloak upgrade', script('keycloak_enrollment.py','prepare',
            '--state','target/keycloak-login-01','--credential-ca','target/setup-issuer-02/credential-ca.pem')),
        ('Apply Keycloak upgrade', script('keycloak_enrollment.py','apply','--state','target/keycloak-login-01')),
        ('Verify Keycloak upgrade configuration', script('keycloak_enrollment.py','status','--state','target/keycloak-login-01')),
    ]


def check(root, invoke=subprocess.run):
    require((root/'Cargo.toml').is_file(), 'Run against the Anka repository.')
    files = ('target/release/anka','target/setup-enroll-02/installation.json',
             'target/setup-operator-01/person-subject.txt',
             'target/keycloak-login-01/lab.json',
             'target/keycloak-login-01/deployment/deployment.json',
             'target/keycloak-login-01/deployment/ca.pem',
             'scripts/setup/provider_lab.py','scripts/setup/issuer.py',
             'scripts/setup/podman_lab.py','scripts/setup/keycloak_enrollment.py')
    for name in files:
        path = root/name
        require(path.is_file() and not path.is_symlink(), 'Missing or symlinked prerequisite: '+name)
    require(os.access(root/'target/release/anka', os.X_OK), 'The release binary is not executable.')
    for name in ('target/setup-provider-02','target/setup-issuer-02','target/keycloak-login-01/enrollment-upgrade'):
        path = root/name
        require(not path.exists() and not path.is_symlink(),
                'Existing state requires inspection; nothing will be overwritten: '+name)
    # Status is read-only. Exit 3 alone is insufficient: require the actual
    # prepared result and false authority flags from the compiled public CLI.
    result = invoke([str(root/'target/release/anka'),'setup','status','--directory',
                     str(root/'target/setup-enroll-02'),'--json'], cwd=str(root),
                    stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE, timeout=90)
    require(result.returncode == 3 and len(result.stdout) <= 65536,
            'Existing installation status was refused; preserve setup-enroll-02.')
    try:
        def pairs(items):
            value = {}
            for key, item in items:
                if key in value: raise ValueError('duplicate')
                value[key] = item
            return value
        value = json.loads(result.stdout, object_pairs_hook=pairs)
    except (ValueError, UnicodeError):
        raise Stopped('Installation status was not valid JSON.') from None
    require(type(value) is dict and type(value.get('schema')) is int and value['schema'] == 1
            and value.get('status') == 'prepared_not_enrolled'
            and all(value.get(k) is False for k in
                    ('login_verified','enrolled','boot_authorized','attempt_consumed','live_admission')),
            'Installation is not an unused prepared draft; preserve existing state.')


def execute(root, invoke=subprocess.run):
    check(root, invoke)
    print('Existing installation verified: expected exit 3, prepared and not enrolled.', flush=True)
    for label, argv in commands(root):
        print('STEP: '+label, flush=True)
        result = invoke(argv, cwd=str(root), stdin=subprocess.DEVNULL, timeout=600)
        require(result.returncode == 0, label+' failed. Stop here and preserve all generated state.')
    print('Local issuer/provider prepared and Keycloak configuration upgraded.')
    print('No root Anka selections were replaced, installation enrolled, or boot performed.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument('--run', action='store_true', help='Perform the documented operator steps after checks.')
    args = parser.parse_args()
    os.umask(0o077)
    try:
        root = args.repo.resolve(strict=True)
        if args.run:
            execute(root)
        else:
            check(root)
            print('Inputs checked. Existing installation preserved; no provisioning performed. Use --run to proceed.')
        return 0
    except Stopped as error:
        print('Preparation stopped: '+str(error), file=sys.stderr)
    except subprocess.TimeoutExpired:
        print('Preparation timed out. Preserve partial state; do not restart the whole sequence.', file=sys.stderr)
    except (OSError, KeyboardInterrupt):
        print('Preparation interrupted or dependency unavailable. Preserve existing state.', file=sys.stderr)
    return 1


if __name__ == '__main__':
    raise SystemExit(main())
