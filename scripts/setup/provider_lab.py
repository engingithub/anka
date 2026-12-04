#!/usr/bin/env python3
"""Explicit operator preparation of an EP110 local reference provider. No network or Keycloak administration."""
import argparse
import importlib.util
import os
from pathlib import Path
import ssl
import sys

ROOT=Path(__file__).resolve().parents[2]
# Locate shared helpers before login imports preflight. Tests and the embedded
# worker must not supply this path for the standalone operator command.
sys.path.insert(0,str(ROOT/'scripts/keycloak'))
import hosted as w
import login
import credential
import issuance

sys.path.insert(0,str(ROOT/'scripts/enrollment_provider'))
import common as ep
from store import Store as ProviderStore
spec=importlib.util.spec_from_file_location('ie110_identity_handles',ROOT/'scripts/boot/enrollment.py')
ie=importlib.util.module_from_spec(spec);spec.loader.exec_module(ie)

ROLES=('server','admin','verifier','reader')
CA_CONFIG=b'[req]\ndistinguished_name=dn\nx509_extensions=ca\n[dn]\nCN=EP110 reference provider\n[ca]\nbasicConstraints=critical,CA:TRUE\nkeyUsage=critical,keyCertSign,cRLSign\nsubjectKeyIdentifier=hash\n'

class Refused(Exception):pass

def need(condition):
    if not condition:raise Refused()

def input_file(path,private=True):
    path=Path(path).absolute()
    # Inputs must not silently traverse a symlink, including the final component.
    need(path==path.resolve(strict=True))
    return path,w.read_file(path,private)

def prepare(directory,installation,subject_file,tool):
    # The installed profile is authenticated by the existing root-owned selection.
    deployment=login.Deployment()
    installation=Path(installation).absolute();w.private_dir(installation)
    need(not (installation/'setup.pending').exists())
    saved={installation/name:w.read_file(installation/name) for name in ('installation.json','machine.pub','machine.csr')}
    subject_path,subject_saved=input_file(subject_file)
    subject=subject_saved[0].decode('utf-8')
    login.kc.text(subject,256);need(subject==subject.strip() and '\x00' not in subject and '\n' not in subject and '\r' not in subject)
    saved[subject_path]=subject_saved
    tool=Path(tool).resolve(strict=True);tool_saved=w.read_file(tool,False,w.MAX_FILE)
    w.need(os.access(tool,os.X_OK));w.openssl(tool,['version'])
    value=w.strict(saved[installation/'installation.json'][0])
    issuance.exact(value,{'schema','profile','installation_id','state','runtime_sha256','public_key_sha256','files',*w.FLAGS})
    need(type(value['schema']) is int and value['schema']==1 and value['profile']=='anka-hosted-setup-v1'
         and value['state']=='prepared_not_enrolled' and all(value[k] is False for k in w.FLAGS))
    for k in ('installation_id','runtime_sha256','public_key_sha256'):issuance.hashed(value[k])
    issuance.exact(value['files'],w.FILES)
    for v in value['files'].values():issuance.hashed(v)
    for name in ('machine.pub','machine.csr'):need(w.digest(saved[installation/name][0])==value['files'][name])
    _,public=credential.public_csr(tool,saved[installation/'machine.csr'][0].decode('ascii'))
    need(public==saved[installation/'machine.pub'][0] and w.digest(public)==value['public_key_sha256'])
    directory_mark=w.private_dir(installation)
    def recheck():
        deployment.recheck();need(w.private_dir(installation)==directory_mark)
        need(not (installation/'setup.pending').exists())
        for path,original in saved.items():need(w.read_file(path)==original)
        need(w.read_file(tool,False,w.MAX_FILE)==tool_saved)
    recheck()
    dest=Path(directory).absolute();w.directory_parents(dest)
    # Exclusive creation is also the failure fence; no cleanup/reset on failure.
    dest.mkdir(mode=0o700);w.sync_dir(dest.parent);held=w.private_dir(dest)
    w.write_new(dest/'provision.pending',b'EP110 local provider preparation incomplete\n');w.sync_dir(dest)
    def check():recheck();need(w.private_dir(dest)==held)
    def crypto(args,data=None):
        check();result=w.openssl(tool,args,data);check();return result
    crypto(['req','-new','-x509','-newkey','rsa:3072','-nodes','-sha256','-days','30',
            '-config','/dev/stdin','-subj','/CN=EP110-local-reference-provider',
            '-keyout',str(dest/'ca.key'),'-out',str(dest/'ca.pem')],CA_CONFIG)
    keys=[];pins={}
    for serial,name in enumerate(ROLES,10):
        crypto(['genpkey','-algorithm','RSA','-pkeyopt','rsa_keygen_bits:3072','-out',str(dest/(name+'.key'))])
        keys.append(crypto(['pkey','-in',str(dest/(name+'.key')),'-pubout','-outform','DER']))
        csr=crypto(['req','-new','-batch','-sha256','-config','/dev/stdin','-subj','/CN='+name,'-key',str(dest/(name+'.key'))],w.CSR_CONFIG)
        w.write_new(dest/(name+'.csr'),csr)
        ext=b'basicConstraints=critical,CA:FALSE\nkeyUsage=critical,digitalSignature,keyEncipherment\nsubjectKeyIdentifier=hash\nauthorityKeyIdentifier=keyid,issuer\n'
        ext+=b'extendedKeyUsage=serverAuth\nsubjectAltName=DNS:localhost,IP:127.0.0.1\n' if name=='server' else b'extendedKeyUsage=clientAuth\n'
        w.write_new(dest/(name+'.ext'),ext)
        cert=crypto(['x509','-req','-in',str(dest/(name+'.csr')),'-CA',str(dest/'ca.pem'),'-CAkey',str(dest/'ca.key'),
                     '-set_serial',str(serial),'-days','30','-sha256','-extfile',str(dest/(name+'.ext'))])
        w.write_new(dest/(name+'.pem'),cert)
        crypto(['verify','-CAfile',str(dest/'ca.pem'),'-purpose','sslserver' if name=='server' else 'sslclient',str(dest/(name+'.pem'))])
        context=ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER);context.load_cert_chain(str(dest/(name+'.pem')),str(dest/(name+'.key')))
        pins[name]=w.digest(ssl.PEM_cert_to_DER_cert(cert.decode('ascii')))
    need(len(set(keys))==len(ROLES) and len(set(pins.values()))==len(ROLES))
    bootstrap=os.urandom(32).hex();issuer_handle=ie.identity_handle(deployment.profile['issuer'])
    person=ie.identity_handle(deployment.profile['issuer'],subject)
    cfg=ep.configuration(dict(schema=1,selection=dict(installation=value['installation_id'],bootstrap=bootstrap,
        issuer=issuer_handle,provider=os.urandom(32).hex(),endpoint=pins['server'],epoch=1,
        client_domain=os.urandom(32).hex(),provider_domain=os.urandom(32).hex()),roots={bootstrap:pins['admin']},
        people={person:dict(issuer=issuer_handle,kind='person')},verifier=pins['verifier'],reader=pins['reader'],max_calls=10000))
    raw=ep.canonical(cfg);check();w.write_new(dest/'provider.json',raw)
    database=ProviderStore(dest/'authority.db',cfg,True)
    try:
        state=database.load();database.validate(state)
        need(state['record'] is None and state['grant'] is None and state['observation'] is None and
             state['slot'] is None and all(state[k]==0 for k in ('serial','version','calls','boot','attempts','grants')))
    finally:database.close()
    # The readiness marker is lab metadata, never a runtime authority receipt.
    check()
    inventory={}
    for path in sorted(dest.iterdir()):
        if path.name=='provision.pending':continue
        data,_=w.read_file(path,True,w.MAX_FILE);inventory[path.name]=w.digest(data)
        fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW)
        try:os.fsync(fd)
        finally:os.close(fd)
    report=dict(schema=1,profile='ep110-operator-local-reference-v1',status='prepared',files=inventory,
        identity_profile=deployment.digest,installation=value['installation_id'],draft=w.digest(saved[installation/'installation.json'][0]),
        issuer_identity_handle=issuer_handle,person_handle=person,provider_sha256=w.digest(raw),
        lab_only=True,service_started=False,keycloak_administration=False,independent_retention=False,
        production_registered=False,**{k:False for k in w.FLAGS})
    check();w.write_new(dest/'lab.json',w.canonical(report));w.sync_dir(dest)
    check();(dest/'provision.pending').unlink();w.sync_dir(dest)
    return dest/'provider.json'

class Parser(argparse.ArgumentParser):
    def error(self,message):raise Refused()

def main():
    parser=Parser(description=__doc__)
    parser.add_argument('action',choices=('prepare',))
    parser.add_argument('--directory',required=True);parser.add_argument('--installation',required=True)
    parser.add_argument('--subject-file',required=True);parser.add_argument('--openssl',default='/usr/bin/openssl')
    os.umask(0o077)
    try:
        args=parser.parse_args();path=prepare(args.directory,args.installation,args.subject_file,args.openssl)
        print('Local reference provider prepared: '+str(path))
        print('No service started, Keycloak changed, installation enrolled or boot authorized. Same-host storage is not independent retention.')
        return 0
    except FileExistsError:
        print('Provider preparation refused: destination exists. Preserve it; automatic resume and overwrite are unavailable.',file=sys.stderr);return 1
    except (Exception,KeyboardInterrupt):
        print('Provider preparation refused: input, dependency or preparation check failed. Preserve any partial destination; no automatic retry.',file=sys.stderr);return 1

if __name__=='__main__':raise SystemExit(main())
