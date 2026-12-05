#!/usr/bin/env python3
"""Connect existing instance-02 identities and provider trust. No provisioning/network."""
import argparse
import json
import os
from pathlib import Path
import sqlite3
import ssl
import stat
import sys
import time
from types import SimpleNamespace
import handoff_operator as ho
import operator_selection as selection
import permit_operator as po
import checkpoint as cp
import publication as pub
import enrollment
import credential

w, s, login, ep = ho.w, ho.s, ho.login, ho.ep
require, Stopped = selection.require, selection.Stopped
PROFILE = 'anka-hosted-connection-v1'
EXTRA_PERMIT = tuple('handoff/enrollment-permit/'+n for n in
                     ('permit.json', 'root.pem', 'signature.bin', 'revoked'))


def defaults(repo):
    return dict(installation=str(repo/'target/setup-enroll-02'),
                provider=str(repo/'target/setup-provider-02'),
                issuer=str(repo/'target/setup-issuer-02'),
                keycloak=str(repo/'target/keycloak-login-01'),
                subject=str(repo/'target/setup-operator-01/person-subject.txt'),
                binary=str(repo/'target/release/anka'))


def sources(paths):
    require(set(paths) == {'installation','provider','issuer','keycloak','subject','binary'},
            'Unexpected connection paths.')
    p = {k: Path(v) for k,v in paths.items()}
    for path in p.values():
        require(path.is_absolute() and path == path.resolve(strict=True), 'Missing or aliased input: '+str(path))
    result = {'subject':(p['subject'],True,65536), 'binary':(p['binary'],False,w.MAX_FILE)}
    for name in ('installation.json','machine.pub','machine.csr'):
        result['installation/'+name] = (p['installation']/name,True,65536)
    for name in ('provider.json','ca.pem','server.pem','server.key','admin.pem','admin.key',
                 'reader.pem','reader.key','verifier.pem','verifier.key'):
        result['provider/'+name] = (p['provider']/name,True,65536)
    for name in ('issuer.json','tls-ca.pem','credential-ca.pem','identity.json','identity-ca.pem','permission.json'):
        result['issuer/'+name] = (p['issuer']/name,True,65536)
    for name in ('plan.json','resource.secret','trust/credential-ca.pem'):
        result['upgrade/'+name] = (p['keycloak']/'enrollment-upgrade'/name,True,65536)
    result['keycloak/lab.json'] = (p['keycloak']/'lab.json',True,65536)
    return result


def capture(paths, privileged=False):
    installation = Path(paths['installation'])
    mark = installation.lstat()
    require(stat.S_ISDIR(mark.st_mode) and not mark.st_mode & 0o077,
            'Installation must remain a private directory.')
    if not privileged:
        w.private_dir(installation)
    read = ((lambda p,private,limit: po.operator_material(p,private,limit,mark.st_uid))
            if privileged else w.read_file)
    saved = {name:read(*args) for name,args in sources(paths).items()}
    def recheck():
        require((installation.lstat().st_dev, installation.lstat().st_ino, installation.lstat().st_uid) ==
                (mark.st_dev,mark.st_ino,mark.st_uid), 'Installation directory replaced.')
        for name,args in sources(paths).items():
            require(read(*args) == saved[name], 'Connection input changed: '+name)
    return {name:value[0] for name,value in saved.items()}, read, recheck


def build(paths, port, data, read):
    """Pure public selection construction, followed by existing role/scope validators."""
    ep.uint(port,1024,65535)
    identity = login.Deployment()
    selected = s.decode(data['issuer/issuer.json'])
    s.profile(selected, data['issuer/tls-ca.pem'])
    require(selected['identity_profile'] == identity.digest and
            selected['credential_ca_sha256'] == w.digest(data['issuer/credential-ca.pem']),
            'Issuer does not match the installed identity deployment or credential CA.')
    require(data['issuer/identity.json'] == identity.saved[identity.directory/'deployment.json'][0] and
            data['issuer/identity-ca.pem'] == identity.saved[identity.directory/'ca.pem'][0],
            'Existing issuer identity differs from installed deployment.')
    cfg = ep.configuration(s.decode(data['provider/provider.json']))
    draft = w.strict(data['installation/installation.json'])
    s.exact(draft, {'schema','profile','installation_id','state','runtime_sha256','public_key_sha256','files',*w.FLAGS})
    require(type(draft['schema']) is int and draft['schema'] == 1 and
            draft['profile'] == 'anka-hosted-setup-v1' and draft['state'] == 'prepared_not_enrolled' and
            all(draft[k] is False for k in w.FLAGS), 'Invalid prepared installation draft.')
    s.exact(draft['files'],w.FILES)
    for digest in draft['files'].values(): s.hashed(digest)
    for name in ('installation_id','runtime_sha256','public_key_sha256'): s.hashed(draft[name])
    require(w.digest(data['binary']) == draft['runtime_sha256'],
            'Runtime differs from the prepared installation. Preserve the pinned executable; do not rebuild or edit the draft.')
    for name in ('machine.pub','machine.csr'):
        require(w.digest(data['installation/'+name]) == draft['files'][name], 'Prepared public identity changed.')
    require(w.digest(data['installation/machine.pub']) == draft['public_key_sha256'], 'Machine key binding changed.')
    _, public = credential.public_csr(Path('/usr/bin/openssl'), data['installation/machine.csr'].decode('ascii'))
    require(public == data['installation/machine.pub'], 'CSR and public key differ.')
    require(cfg['selection']['installation'] == draft['installation_id'] and
            selected['provider'] == w.digest(data['provider/provider.json']), 'Provider/installation/issuer binding differs.')
    text = data['subject'].decode('utf-8'); login.kc.text(text,256)
    require(text == text.strip() and not any(c in text for c in '\r\n\0'), 'Invalid existing person subject.')
    person = ho.h.identity_handle(identity.profile['issuer'], text)
    require(cfg['people'].get(person) == dict(issuer=cfg['selection']['issuer'],kind='person'), 'Provider person selection differs.')
    permission = s.decode(data['issuer/permission.json'])
    s.exact(permission, {'schema','policy','version','until','person','installation','key','csr','draft','issue','read'})
    require(type(permission['schema']) is int and permission['schema']==1 and
            permission['policy']==selected['policy'] and permission['person']==s.person(identity.profile['issuer'],text) and
            permission['installation']==draft['installation_id'] and permission['key']==draft['public_key_sha256'] and
            permission['csr']==w.digest(data['installation/machine.csr']) and
            permission['draft']==w.digest(data['installation/installation.json']), 'Issuer permission has a different scope.')
    for key in ('version','until'): s.uint(permission[key])
    require(type(permission['issue']) is bool and type(permission['read']) is bool, 'Invalid issuer permission.')
    plan = w.strict(data['upgrade/plan.json'])
    require(type(plan.get('schema')) is int and plan['schema']==1 and
            plan.get('lab_sha256')==w.digest(data['keycloak/lab.json']) and
            plan.get('files',{}).get('resource.secret')==w.digest(data['upgrade/resource.secret']) and
            plan['files'].get('credential-ca.pem')==w.digest(data['issuer/credential-ca.pem']) and
            data['upgrade/trust/credential-ca.pem']==data['issuer/credential-ca.pem'],
            'Existing Keycloak upgrade does not select this resource secret and credential CA.')
    policy = s.encode(dict(schema=1,profile='anka-local-hosted-policy-v1',
                           installation=draft['installation_id'], provider=selected['provider'],
                           runtime=draft['runtime_sha256'], identity_profile=identity.digest))
    # This policy is an input commitment. Only the separately signed permit grants enrollment.
    secret = Path(paths['keycloak'])/'enrollment-upgrade/resource.secret'
    route = dict(schema=1,profile=ho.h.PROFILE,issuer_selection=w.digest(s.encode(selected)),
                 identity_profile=identity.digest,issuer=identity.profile['issuer'],audience='anka-resource',
                 issuing_client='anka-holder',introspection_client='anka-resource',
                 introspection_secret_file=str(secret),introspection_secret_sha256=w.digest(data['upgrade/resource.secret']),
                 ca_sha256=identity.profile['tls_ca_sha256'],policy_sha256=w.digest(policy),age_seconds=5,max_bundle_bytes=65536)
    handoff = {'handoff.json':s.encode(route),'holder-login.json':s.encode(dict(schema=1,profile=ho.holder_login.PROFILE,
                client_id='anka-holder',redirect_port=43822)), 'provider.json':data['provider/provider.json'],
                'local-policy.json':policy,'ca.pem':data['issuer/identity-ca.pem']}
    ho.validate(handoff,SimpleNamespace(digest=route['issuer_selection'],value=selected),identity,
                lambda path:read(path,True,4096)[0])
    files = {name:data['issuer/'+name] for name in ('issuer.json','tls-ca.pem','credential-ca.pem')}
    files.update({'handoff/'+name:raw for name,raw in handoff.items()})
    for role,folder,profile in (('reader','checkpoint',cp.PROFILE),('verifier','publication',pub.PROFILE)):
        p = dict(schema=1,profile=cp.PROFILE,provider=selected['provider'],address='127.0.0.1',hostname='localhost',port=port)
        for name,filename in (('cert',role+'.pem'),('key',role+'.key'),('ca','ca.pem')):
            p[name] = dict(path=str(Path(paths['provider'])/filename),sha256=w.digest(data['provider/'+filename]))
        cp.configuration(s.encode(p),cfg)
        cp.material(p,dict(cfg,reader=cfg[role]),read)
        p['profile'] = profile
        files['handoff/'+folder+'/'+folder+'.json'] = s.encode(p)
    # Validate real provider endpoint and administrator pins and certificate/key pairs.
    for role,pin in (('server',cfg['selection']['endpoint']),('admin',cfg['roots'][cfg['selection']['bootstrap']])):
        require(w.digest(ssl.PEM_cert_to_DER_cert(data['provider/'+role+'.pem'].decode('ascii'))) == pin,
                'Provider '+role+' certificate pin differs.')
    import tempfile
    with tempfile.TemporaryDirectory(prefix='anka-connection-') as td:
        tmp = Path(td).resolve()
        for name in ('server.pem','server.key','ca.pem'):
            w.write_new(tmp/name,data['provider/'+name])
        context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        context.load_cert_chain(str(tmp/'server.pem'),str(tmp/'server.key'),password='')
        context.load_verify_locations(cadata=(data['provider/ca.pem']+b'\n'+data['issuer/credential-ca.pem']).decode('ascii'))
        w.openssl(Path('/usr/bin/openssl'),['verify','-CAfile',str(tmp/'ca.pem'),'-purpose','sslserver',str(tmp/'server.pem')])
    identity.recheck()
    return files, data['provider/ca.pem'].rstrip()+b'\n'+data['issuer/credential-ca.pem'].rstrip()+b'\n'


def database(path, column):
    """Read-only operator observation. Never opens the issuer Store (which fences owners)."""
    require(column in ('body','value'), 'Invalid database column.')
    w.read_file(path,True,16*1024*1024)
    conn = sqlite3.connect(path.as_uri()+'?mode=ro', uri=True, timeout=.2)
    try:
        conn.execute('PRAGMA query_only=ON')
        rows = conn.execute('SELECT '+column+' FROM state WHERE id=1').fetchall()
        require(len(rows)==1, 'Invalid authority database.')
        return s.decode(rows[0][0])
    finally:
        conn.close()


def unused(paths, data):
    installation = Path(paths['installation'])
    for name in ('setup.pending','issuance.intent','holder.candidate','enrollment.intent','enrollment.receipt','enrollment.inventory'):
        require(not (installation/name).exists() and not (installation/name).is_symlink(),
                'Existing or uncertain enrollment state: '+name+'. Preserve it; no automatic replay.')
    require(not list(installation.glob('boot-*')), 'Installation has prior boot attempts.')
    require(not (Path(paths['provider'])/'provision.pending').exists(), 'Provider preparation is incomplete.')
    provider = database(Path(paths['provider'])/'authority.db','body')
    issuer = database(Path(paths['issuer'])/'issuer.sqlite','value')
    require(provider['config']==w.digest(data['provider/provider.json']) and
            provider['record'] is None and provider['grant'] is None and provider['slot'] is None and
            all(provider[k]==0 for k in ('version','serial','attempts','grants')),
            'Provider is not unused. Preserve its retained authority state.')
    require(issuer['selection']==w.digest(data['issuer/issuer.json']) and issuer['phase']=='empty' and issuer['slot'] is None,
            'Issuer has retained issuance state; cannot rerun enrollment.')
    permission = s.decode(data['issuer/permission.json'])
    require(permission['issue'] is True and permission['read'] is True and time.time()<permission['until'],
            'Existing issuer permission expired or revoked. Explicit operator policy review is required; no identity will be recreated.')
    return provider


def stage(directory, paths, port=9466):
    data,read,recheck = capture(paths)
    unused(paths,data)
    w.inspect(Path(paths['installation']),w.digest(data['binary']),Path('/usr/bin/openssl'))
    files,trust = build(paths,port,data,read); recheck()
    manifest = dict(schema=1,profile=PROFILE,paths=paths,port=port,
                    inputs={k:w.digest(v) for k,v in data.items()},selection=fingerprint(files),trust=w.digest(trust))
    w.directory_parents(directory); directory.mkdir(mode=0o700); w.sync_dir(directory.parent)
    w.write_new(directory/'stage.pending',b'Incomplete connection. Preserve and inspect.\n')
    for name,raw in files.items():
        path=directory/'selection'/name;path.parent.mkdir(mode=0o700,parents=True,exist_ok=True);w.write_new(path,raw)
    w.write_new(directory/'provider-clients.pem',trust)
    w.write_new(directory/'connection.json',s.encode(manifest));recheck()
    for d in sorted([p for p in directory.rglob('*') if p.is_dir()],reverse=True):w.sync_dir(d)
    w.sync_dir(directory);(directory/'stage.pending').unlink();w.sync_dir(directory)
    print('Connection staged. Selection SHA-256: '+manifest['selection'])


fingerprint = selection.fingerprint


def load(directory, privileged=False):
    require(directory==directory.resolve(strict=True), 'Connection path is aliased.')
    require(set(p.name for p in directory.iterdir())=={'selection','provider-clients.pem','connection.json'},
            'Connection is incomplete or contains unexpected files.')
    raw = ho.deployment.operator_read(directory/'connection.json')
    manifest = s.decode(raw)
    s.exact(manifest,{'schema','profile','paths','port','inputs','selection','trust'})
    require(type(manifest['schema']) is int and manifest['schema']==1 and manifest['profile']==PROFILE,'Invalid connection.')
    data,read,recheck = capture(manifest['paths'],privileged)
    require(manifest['inputs']=={k:w.digest(v) for k,v in data.items()},'Pinned connection input changed. Preserve existing state.')
    files,trust = build(manifest['paths'],manifest['port'],data,read)
    require(selection.tree(directory/'selection')==files and manifest['selection']==fingerprint(files) and
            manifest['trust']==w.digest(trust) and ho.deployment.operator_read(directory/'provider-clients.pem')==trust,
            'Staged selection or provider client trust changed.')
    recheck()
    return manifest,data,files


def selected(files):
    current = selection.tree(enrollment.issuer_directory(),True)
    require(all(current.get(k)==v for k,v in files.items()) and set(current)-set(files)<=set(EXTRA_PERMIT),
            'Installed enrollment connection differs. Run connection status and review explicit installation.')


def review(directory):
    manifest, _, files = load(directory)
    result = selection.review(enrollment.issuer_directory(), files, EXTRA_PERMIT)
    # Loading again revalidates the staged bundle and pinned source inputs before
    # publishing this report. Nothing in the report authorizes a later mutation.
    checked, _, checked_files = load(directory)
    require(checked == manifest and checked_files == files, 'Connection changed during review.')
    require(selection.installed(enrollment.issuer_directory()) == result['installed_sha256'],
            'Installed selection changed during review. No replacement performed.')
    result['installed_permit_files'] = sorted(
        set(result['preserved_extra_files']) & set(EXTRA_PERMIT) |
        {item['path'] for item in result['changes'] if item['installed'] is not None and item['path'] in EXTRA_PERMIT})
    result['permit_handling'] = ('preserved_in_place' if result['disposition'] == 'preserve'
                                else 'retained_only_in_previous_tree' if result['installed_permit_files']
                                else 'no_existing_permit_files')
    result.update(service_contacted=False, identity_created=False, selection_changed=False,
                  permission_granted=False, boot_attempted=False)
    return result


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('action',choices=('stage','status','review','install'))
    p.add_argument('--repo',type=Path,default=Path(__file__).resolve().parents[2])
    p.add_argument('--directory',type=Path,default=Path('target/hosted-connection-02'))
    p.add_argument('--port',type=int,default=9466)
    p.add_argument('--expected-installed-sha256')
    args=p.parse_args();os.umask(0o077)
    try:
        repo=args.repo.resolve(strict=True)
        directory=args.directory if args.directory.is_absolute() else repo/args.directory
        require(args.action == 'install' or args.expected_installed_sha256 is None,
                'Replacement fingerprint is only accepted for install.')
        if args.action=='stage':
            stage(directory,defaults(repo),args.port)
        elif args.action=='review':
            # JSON escapes unusual filenames and emits hashes/sizes, never bytes.
            print(json.dumps(review(directory),sort_keys=True,indent=2,ensure_ascii=True))
        else:
            manifest,data,files=load(directory,args.action=='install')
            if args.action=='install':
                selection.activate(enrollment.issuer_directory(),files,args.expected_installed_sha256,EXTRA_PERMIT)
            else:
                current=selection.installed(enrollment.issuer_directory())
                print('Reviewed selection SHA-256: '+manifest['selection'])
                print('Installed selection SHA-256: '+(current or 'absent'))
                if current:
                    try:selected(files);print('Installed connection matches; existing permit, if any, is preserved.')
                    except Stopped:
                        print('Installed connection differs. No replacement performed.')
                        print('Run hosted_connection.py review with the same --directory to inspect file changes before installation.')
                print('Inputs verified; no service contacted, identity created, permission granted or boot attempted.')
        return 0
    except Stopped as error:
        print('Connection stopped: '+str(error),file=sys.stderr)
    except (Exception,KeyboardInterrupt):
        print('Connection refused: invalid, changing or unavailable inputs. Preserve all state; no automatic retry.',file=sys.stderr)
    return 1


if __name__=='__main__':raise SystemExit(main())
