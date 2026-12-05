#!/usr/bin/env python3
"""Explicit developer/operator provisioning of a separate localhost browser lab.

Never imported/invoked by anka setup or boot. Never changes the KC110 mTLS lab.
"""
import argparse
import hashlib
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
import deployment
import hosted as w

PROFILE='anka-su111-podman-v1'
REALM='anka-setup-lab'
LABEL='org.anka.su111.lab'
IMAGES={'keycloak':'quay.io/keycloak/keycloak:26.8.1','database':'docker.io/library/postgres:17'}


def run(argv, timeout=120):
    return subprocess.run(argv, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE, check=True, timeout=timeout).stdout


def save(path, value):w.write_new(path,w.canonical(value))


def realm(password):
    return dict(realm=REALM,enabled=True,sslRequired='all',registrationAllowed=False,
                resetPasswordAllowed=False,verifyEmail=False,defaultSignatureAlgorithm='RS256',
                accessTokenLifespan=120,clients=[dict(
                    clientId='anka-setup',name='Anka64 local setup',protocol='openid-connect',enabled=True,
                    publicClient=True,standardFlowEnabled=True,implicitFlowEnabled=False,
                    directAccessGrantsEnabled=False,serviceAccountsEnabled=False,
                    redirectUris=['http://127.0.0.1:43821/anka/setup/callback'],webOrigins=[],
                    defaultClientScopes=['basic'],optionalClientScopes=[],
                    attributes={'pkce.code.challenge.method':'S256','id.token.signed.response.alg':'RS256',
                                'exclude.issuer.from.auth.response':'false',
                                'oauth2.device.authorization.grant.enabled':'false'})],
                users=[dict(username='anka-user',enabled=True,emailVerified=True,
                            firstName='Anka',lastName='Local User',email='anka-user@example.invalid',
                            requiredActions=[],credentials=[dict(type='password',value=password,temporary=False)])])


def certificates(root):
    config=root/'ca.cnf'
    w.write_new(config,b'[req]\ndistinguished_name=dn\nx509_extensions=ca\n[dn]\nCN=Anka local setup\n[ca]\nbasicConstraints=critical,CA:TRUE\nkeyUsage=critical,keyCertSign,cRLSign\nsubjectKeyIdentifier=hash\n')
    run(['openssl','req','-new','-x509','-newkey','rsa:2048','-nodes','-sha256','-days','30',
         '-config',str(config),'-subj','/CN=Anka SU111 local laboratory CA',
         '-keyout',str(root/'ca.key'),'-out',str(root/'ca.pem')])
    run(['openssl','req','-new','-newkey','rsa:2048','-nodes','-sha256','-config',str(config),
         '-subj','/CN=localhost','-keyout',str(root/'server.key'),'-out',str(root/'server.csr')])
    ext=root/'server.ext'
    w.write_new(ext,b'basicConstraints=critical,CA:FALSE\nkeyUsage=critical,digitalSignature,keyEncipherment\n'
                    b'extendedKeyUsage=serverAuth\nsubjectKeyIdentifier=hash\nauthorityKeyIdentifier=keyid:always,issuer\n'
                    b'subjectAltName=DNS:localhost,IP:127.0.0.1\n')
    run(['openssl','x509','-req','-in',str(root/'server.csr'),'-CA',str(root/'ca.pem'),
         '-CAkey',str(root/'ca.key'),'-set_serial','101','-days','30','-sha256','-extfile',str(ext),
         '-out',str(root/'server.pem')])
    for p in root.iterdir():p.chmod(0o600)


def prepare(root, port):
    if type(port) is not int or not 1024<=port<=65535:raise ValueError('port')
    run(['podman','info','--format','json'])
    root.mkdir(mode=0o700)  # Refuse reuse, never reset an existing lab or credential.
    certificates(root)
    person,admin,database=(secrets.token_urlsafe(24) for _ in range(3))
    for name,value in [('person.secret',person),('admin.secret',admin),('database.secret',database)]:
        w.write_new(root/name,value.encode())
    imports=root/'import';imports.mkdir(mode=0o700)
    save(imports/(REALM+'-realm.json'),realm(person))
    certdir=root/'server-certs';certdir.mkdir(mode=0o700)
    for name in ('server.key','server.pem'):w.write_new(certdir/name,(root/name).read_bytes())
    w.write_new(root/'postgres.env',('POSTGRES_DB=keycloak\nPOSTGRES_USER=keycloak\nPOSTGRES_PASSWORD='+database+'\n').encode())
    env=['KC_DB=postgres','KC_DB_URL=jdbc:postgresql://database:5432/keycloak','KC_DB_USERNAME=keycloak',
         'KC_DB_PASSWORD='+database,'KC_BOOTSTRAP_ADMIN_USERNAME=lab-admin','KC_BOOTSTRAP_ADMIN_PASSWORD='+admin,
         'KC_HTTP_ENABLED=false','KC_HOSTNAME=https://localhost:'+str(port),
         'KC_HTTPS_CERTIFICATE_FILE=/certs/server.pem','KC_HTTPS_CERTIFICATE_KEY_FILE=/certs/server.key',
         'KC_HTTPS_CLIENT_AUTH=none']
    w.write_new(root/'keycloak.env',('\n'.join(env)+'\n').encode())
    deployment.stage(root/'deployment','https://localhost:'+str(port)+'/realms/'+REALM,
                     'anka-setup',root/'ca.pem',43821)
    images={}
    for kind,ref in IMAGES.items():
        print('Pulling '+ref+' ...',flush=True)
        run(['podman','pull',ref],timeout=600)
        details=json.loads(run(['podman','image','inspect',ref]))[0]
        images[kind]=details['Id']
    pinned={str(p.relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest()
            for p in root.rglob('*') if p.is_file()}
    value=dict(schema=1,profile=PROFILE,name='anka-su111-'+secrets.token_hex(4),port=port,images=images,files=pinned)
    save(root/'lab.json',value);w.sync_dir(root)
    return value


def load(root):
    w.private_dir(root)
    value=w.strict(w.read_file(root/'lab.json')[0])
    if (set(value)!={'schema','profile','name','port','images','files'} or type(value['schema']) is not int
        or value['schema']!=1 or value['profile']!=PROFILE
        or not re.fullmatch(r'anka-su111-[0-9a-f]{8}',value['name'])
        or type(value['port']) is not int or not 1024<=value['port']<=65535):raise ValueError('state')
    if set(value['images'])!=set(IMAGES):raise ValueError('images')
    for image in value['images'].values():
        if not re.fullmatch(r'(sha256:)?[0-9a-f]{64}',image):raise ValueError('image')
    expected={'ca.cnf','ca.key','ca.pem','server.key','server.csr','server.ext','server.pem',
              'person.secret','admin.secret','database.secret','postgres.env','keycloak.env',
              'server-certs/server.key','server-certs/server.pem','deployment/deployment.json',
              'deployment/ca.pem','import/'+REALM+'-realm.json'}
    if set(value['files'])!=expected:raise ValueError('files')
    for name,digest in value['files'].items():
        if hashlib.sha256(w.read_file(root/name)[0]).hexdigest()!=digest:raise ValueError('changed')
    return value


def ensure_resource(kind,name,label):
    r=subprocess.run(['podman',kind,'exists',name],stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=20)
    if r.returncode==0:
        info=json.loads(run(['podman',kind,'inspect',name]))[0]
        if (info.get('Labels') or info.get('labels') or {}).get(LABEL)!=label:raise ValueError('foreign_resource')
    elif r.returncode==1:run(['podman',kind,'create','--label',LABEL+'='+label,name])
    else:raise ValueError('podman_unavailable')


def ensure_container(name,image,label,args):
    r=subprocess.run(['podman','container','exists',name],stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=20)
    if r.returncode==0:
        info=json.loads(run(['podman','container','inspect',name]))[0]
        if ((info.get('Config',{}).get('Labels') or {}).get(LABEL)!=label
            or info.get('Image','').removeprefix('sha256:')!=image.removeprefix('sha256:')):raise ValueError('foreign_container')
        status=info.get('State',{}).get('Status')
        if status=='running':return
        if status not in ('created','configured','exited','stopped'):raise ValueError('container_state')
        run(['podman','start',name]);return
    if r.returncode!=1:raise ValueError('podman_unavailable')
    run(['podman','run','-d','--name',name,'--label',LABEL+'='+label,*args,image,
         *(['start','--import-realm'] if name.endswith('-server') else [])])


def probe(root,v):
    ctx=ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    ctx.load_verify_locations(cafile=str(root/'ca.pem'))
    c=http.client.HTTPSConnection('localhost',v['port'],context=ctx,timeout=3)
    try:
        c.request('GET','/realms/'+REALM+'/.well-known/openid-configuration')
        r=c.getresponse();raw=r.read(65537)
        if r.status!=200 or len(raw)>65536:raise ValueError('readiness')
        info=json.loads(raw)
        if info.get('issuer')!='https://localhost:'+str(v['port'])+'/realms/'+REALM:raise ValueError('issuer')
    finally:c.close()


def start(root,v):
    name=v['name']
    print('Starting/checking the private database ...',flush=True)
    ensure_resource('network',name,name);ensure_resource('volume',name+'-db',name)
    ensure_container(name+'-db',v['images']['database'],name,
                     ['--network',name,'--network-alias','database','--env-file',str(root/'postgres.env'),
                      '-v',name+'-db:/var/lib/postgresql/data'])
    deadline=time.monotonic()+120
    while True:
        try:run(['podman','exec',name+'-db','pg_isready','-U','keycloak','-d','keycloak'],timeout=5);break
        except subprocess.CalledProcessError:
            if time.monotonic()>=deadline:raise ValueError('database_deadline')
            time.sleep(1)
    print('Starting/checking Keycloak HTTPS ...',flush=True)
    ensure_container(name+'-server',v['images']['keycloak'],name,
                     ['--network',name,'--user','0','-p','127.0.0.1:'+str(v['port'])+':8443',
                      '--env-file',str(root/'keycloak.env'),'-v',str(root/'server-certs')+':/certs:ro,Z',
                      '-v',str(root/'import')+':/opt/keycloak/data/import:ro,Z'])
    deadline=time.monotonic()+180
    while True:
        try:probe(root,v);break
        except (OSError,ValueError,http.client.HTTPException):
            if time.monotonic()>=deadline:raise ValueError('https_readiness_deadline')
            time.sleep(1)
    print('Ready: https://localhost:'+str(v['port'])+'/admin/')
    print('Setup login user: anka-user; password is in '+str(root/'person.secret'))
    print('Admin user: lab-admin; password is in '+str(root/'admin.secret'))
    print('Deployment bundle: '+str(root/'deployment'))
    print('Next: trust this lab CA in your browser and install the deployment bundle; see KEYCLOAK_DEPLOYMENT.md#local-podman.')


def main():
    os.umask(0o077)
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('action',choices=('start','resume','status'))
    p.add_argument('--state',type=Path,default=Path('target/keycloak-login-01'))
    p.add_argument('--port',type=int,default=9444)
    a=p.parse_args();root=a.state.resolve()
    try:
        if a.action=='start':
            root.parent.mkdir(parents=True,exist_ok=True)
            prepare(root,a.port)
        v=load(root)
        if (root/'enrollment-upgrade').exists() or (root/'enrollment-upgrade').is_symlink():
            print('Enrollment upgrade state exists. Use scripts/setup/keycloak_enrollment.py apply, status or rollback with the same --state; legacy resume is fenced.',file=sys.stderr)
            return 1
        if a.action=='status':probe(root,v);print('Ready: local HTTPS realm reachable; browser login not yet verified.')
        else:start(root,v)
        return 0
    except Exception as error:
        # Never echo command args, environment, credential-bearing JSON or raw logs.
        reason=('command_failed' if isinstance(error,subprocess.CalledProcessError)
                else 'operation_timed_out' if isinstance(error,subprocess.TimeoutExpired)
                else 'state_or_readiness_rejected')
        print('Local browser lab stopped: '+reason+'. Private state was preserved.',file=sys.stderr)
        print('If lab.json exists, use resume with the same --state. Otherwise use a fresh state directory after inspecting the failure.',file=sys.stderr)
        return 1


if __name__=='__main__':raise SystemExit(main())
