#!/usr/bin/env python3
"""Explicit operator selection of the existing verifier role. No root signing key."""
import os
from pathlib import Path
import sys
import permit_operator as op
import checkpoint as cp
import publication as pub
w,s,login=op.w,op.s,op.login

def stage(output,installation,tool,cert,key,ca,port):
    route,_,_,check=op.context(installation,tool)
    p=dict(schema=1,profile=cp.PROFILE,provider=w.digest(s.encode(route.provider)),address='127.0.0.1',hostname='localhost',port=port)
    for name,path in (('cert',cert),('key',key),('ca',ca)):
        raw,_=w.read_file(path,name=='key',s.LIMIT);p[name]=dict(path=str(path),sha256=w.digest(raw))
    cp.configuration(s.encode(p),route.provider)
    saved,_=cp.material(p,dict(route.provider,reader=route.provider['verifier']));check()
    for path,old in saved.items():w.need(w.read_file(path,path==key,s.LIMIT)==old,6)
    p['profile']=pub.PROFILE
    w.directory_parents(output);output.mkdir(mode=0o700);w.sync_dir(output.parent)
    w.write_new(output/'publication.json',s.encode(p));w.sync_dir(output)

def install(source,installation,tool):
    w.need(os.geteuid()==0,11);source=source.absolute();w.need(source==source.resolve(strict=True),11)
    w.need(set(p.name for p in source.iterdir())=={'publication.json'},17)
    raw=op.deployment.operator_read(source/'publication.json');p=s.decode(raw)
    w.need(p['profile']==pub.PROFILE,17);p['profile']=cp.PROFILE
    route,_,_,check=op.context(installation,tool,privileged=True)
    read=lambda path,private,limit:op.operator_material(path,private,limit,route.installation_uid)
    cp.configuration(s.encode(p),route.provider)
    saved,_=cp.material(p,dict(route.provider,reader=route.provider['verifier']),read);check()
    checkpoint=s.decode(w.read_file(route.root/'checkpoint'/'checkpoint.json',False,s.LIMIT)[0])
    w.need(all(p[k]==checkpoint[k] for k in ('address','port','hostname','provider','ca')),17)
    dest=route.root/'publication';dest.mkdir(mode=0o755);dest.chmod(0o755)
    w.write_new(dest/'publication.json',raw);(dest/'publication.json').chmod(0o644);w.sync_dir(dest);w.sync_dir(dest.parent)
    check();login.trusted_path(dest/'publication.json')
    for path,old in saved.items():w.need(read(path,path==Path(p['key']['path']),s.LIMIT)==old,6)

def main():
    os.umask(0o077);p=op.Parser(description=__doc__);sub=p.add_subparsers(dest='action',required=True,parser_class=op.Parser)
    a=sub.add_parser('stage')
    for n in ('output','installation','verifier-certificate','verifier-key','provider-ca'):a.add_argument('--'+n,type=Path,required=True)
    a.add_argument('--port',type=int,required=True);a.add_argument('--openssl',type=Path,default=Path('/usr/bin/openssl'))
    a=sub.add_parser('install')
    for n in ('source','installation'):a.add_argument('--'+n,type=Path,required=True)
    a.add_argument('--openssl',type=Path,default=Path('/usr/bin/openssl'))
    try:
        a=p.parse_args();tool=a.openssl.resolve(strict=True)
        if a.action=='stage':stage(a.output.absolute(),a.installation.absolute(),tool,a.verifier_certificate.absolute(),a.verifier_key.absolute(),a.provider_ca.absolute(),a.port)
        else:install(a.source,a.installation.absolute(),tool)
        print('Live enrollment verifier selected. No Keycloak administration, provider mutation or boot performed.');return 0
    except Exception:
        print('Publication selection refused. Preserve existing state.',file=sys.stderr);return 1
if __name__=='__main__':raise SystemExit(main())
