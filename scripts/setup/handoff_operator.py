#!/usr/bin/env python3
"""Explicit Anka operator route installation. No Keycloak administration or grants."""
import argparse
import importlib.util
import os
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'scripts/keycloak'))
import hosted as w
import login
import issuance as s
import enrollment
import deployment
spec=importlib.util.spec_from_file_location('enrollment_common',ROOT/'scripts/enrollment_provider/common.py')
ep=importlib.util.module_from_spec(spec);sys.modules[spec.name]=ep;spec.loader.exec_module(ep)
import handoff as h
import holder_login

NAMES=('handoff.json','holder-login.json','provider.json','local-policy.json','ca.pem')

def validate(files, selected, identity, secret_read):
    p=s.decode(files['handoff.json']);a=s.decode(files['holder-login.json'])
    s.exact(p, {'schema','profile','issuer_selection','identity_profile','issuer','audience','issuing_client',
               'introspection_client','introspection_secret_file','introspection_secret_sha256',
               'ca_sha256','policy_sha256','age_seconds','max_bundle_bytes'})
    w.need(type(p['schema']) is int and p['schema']==1 and p['profile']==h.PROFILE,17)
    w.need(type(p['age_seconds']) is int and p['age_seconds']==5 and
           type(p['max_bundle_bytes']) is int and p['max_bundle_bytes']==65536,17)
    w.need(p['issuer_selection']==selected.digest and p['identity_profile']==identity.digest and
           p['issuer']==identity.profile['issuer'] and p['audience']==p['introspection_client'],17)
    for key in ('audience','issuing_client','introspection_client'):login.kc.text(p[key])
    w.need(p['ca_sha256']==w.digest(files['ca.pem']) and p['policy_sha256']==w.digest(files['local-policy.json']) and
           selected.value['provider']==w.digest(files['provider.json']),17)
    w.need(files['ca.pem']==identity.saved[identity.directory/'ca.pem'][0],17)
    login.kc.strict_json(files['local-policy.json'])
    cfg=ep.configuration(s.decode(files['provider.json']))
    w.need(cfg['selection']['issuer']==h.identity_handle(p['issuer']),17)
    s.exact(a,{'schema','profile','client_id','redirect_port'})
    w.need(type(a['schema']) is int and a['schema']==1 and a['profile']==holder_login.PROFILE and
           a['client_id']==p['issuing_client'] and a['client_id']!=identity.profile['client_id'],17)
    login.validate_profile(w.canonical(dict(identity.profile,client_id=a['client_id'],redirect_port=a['redirect_port'])),files['ca.pem'])
    secret=Path(login.kc.text(p['introspection_secret_file']))
    w.need(secret.is_absolute() and secret==secret.resolve(strict=True),17)
    raw=secret_read(secret);w.need(w.digest(raw)==p['introspection_secret_sha256'],17)
    login.kc.text(raw.decode('utf-8'),4096)
    return secret

def stage(output,provider,policy,secret,client,resource,port):
    identity=login.Deployment();selected=enrollment.Selection(identity)
    saved={}
    for path,private,limit in ((provider,False,s.LIMIT),(policy,False,s.LIMIT),(secret,True,4096)):
        saved[path]=w.read_file(path,private,limit)
    p=dict(schema=1,profile=h.PROFILE,issuer_selection=selected.digest,identity_profile=identity.digest,
           issuer=identity.profile['issuer'],audience=resource,issuing_client=client,introspection_client=resource,
           introspection_secret_file=str(secret),introspection_secret_sha256=w.digest(saved[secret][0]),
           ca_sha256=identity.profile['tls_ca_sha256'],policy_sha256=w.digest(saved[policy][0]),age_seconds=5,max_bundle_bytes=65536)
    files={'handoff.json':s.encode(p),'holder-login.json':s.encode(dict(schema=1,profile=holder_login.PROFILE,client_id=client,redirect_port=port)),
           'provider.json':saved[provider][0],'local-policy.json':saved[policy][0],
           'ca.pem':identity.saved[identity.directory/'ca.pem'][0]}
    validate(files,selected,identity,lambda path:w.read_file(path,True,4096)[0])
    identity.recheck();selected.recheck()
    for path,old in saved.items():w.need(w.read_file(path,path==secret,4096 if path==secret else s.LIMIT)==old,6)
    w.directory_parents(output);output.mkdir(mode=0o700);w.sync_dir(output.parent)
    # Partial output is preserved and cannot be mistaken for a complete selection.
    w.write_new(output/'stage.pending',b'Incomplete route; do not install.\n')
    for name,raw in files.items():w.write_new(output/name,raw)
    w.sync_dir(output);(output/'stage.pending').unlink();w.sync_dir(output)

def install(source):
    w.need(os.geteuid()==0,11)
    source=source.absolute();w.need(source==source.resolve(strict=True),11)
    w.need(set(p.name for p in source.iterdir())==set(NAMES),17)
    files={name:deployment.operator_read(source/name) for name in NAMES}
    identity=login.Deployment();selected=enrollment.Selection(identity)
    def secret_read(path):
        st=path.lstat();w.need(not st.st_mode&0o077 and st.st_nlink==1,9)
        return deployment.operator_read(path)
    validate(files,selected,identity,secret_read)
    identity.recheck();selected.recheck()
    dest=selected.directory/'handoff';dest.mkdir(mode=0o755);dest.chmod(0o755)
    # If installation fails midway, runtime validation refuses the partial route.
    for name,raw in files.items():
        w.write_new(dest/name,raw);(dest/name).chmod(0o644)
    w.sync_dir(dest);w.sync_dir(dest.parent)
    for name,raw in files.items():
        login.trusted_path(dest/name);w.need(w.read_file(dest/name,False,s.LIMIT)[0]==raw,6)

class Parser(argparse.ArgumentParser):
    def error(self,message):raise w.Refused(10)

def main():
    os.umask(0o077);p=Parser(description=__doc__);sub=p.add_subparsers(dest='action',required=True,parser_class=Parser)
    a=sub.add_parser('stage')
    for name in ('output','provider-profile','local-policy','resource-secret-file'):a.add_argument('--'+name,required=True,type=Path)
    a.add_argument('--holder-client',required=True);a.add_argument('--resource-client',required=True)
    a.add_argument('--redirect-port',type=int,default=43822)
    a=sub.add_parser('install');a.add_argument('--source',required=True,type=Path)
    try:
        a=p.parse_args()
        if a.action=='stage':stage(a.output.absolute(),a.provider_profile.absolute(),a.local_policy.absolute(),
                                  a.resource_secret_file.absolute(),a.holder_client,a.resource_client,a.redirect_port)
        else:install(a.source)
        print('Handoff route '+('staged' if a.action=='stage' else 'installed')+'. No Keycloak administration, enrollment permission or boot authority created.')
        return 0
    except Exception:
        print('Handoff route refused. Check reviewed inputs and an unused destination. Preserve existing or partial state.',file=sys.stderr);return 1
if __name__=='__main__':raise SystemExit(main())
