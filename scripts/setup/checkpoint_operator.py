#!/usr/bin/env python3
"""Select an existing provider reader for hosted checkpoint reads. No network calls."""
import argparse
import os
from pathlib import Path
import sys
import permit_operator as op
import checkpoint as cp
w,s,login,enrollment,deployment=op.w,op.s,op.login,op.enrollment,op.deployment

def stage(output,installation,tool,cert,key,ca,port):
    route,_,_,recheck=op.context(installation,tool)
    p=dict(schema=1,profile=cp.PROFILE,provider=w.digest(s.encode(route.provider)),
           address='127.0.0.1',port=port,hostname='localhost')
    for name,path in (('cert',cert),('key',key),('ca',ca)):
        raw,_=w.read_file(path,name=='key',s.LIMIT);p[name]=dict(path=str(path),sha256=w.digest(raw))
    cp.configuration(s.encode(p),route.provider);saved,_=cp.material(p,route.provider);recheck()
    for path,old in saved.items():w.need(w.read_file(path,path==key,s.LIMIT)==old,6)
    w.directory_parents(output);output.mkdir(mode=0o700);w.sync_dir(output.parent)
    w.write_new(output/'stage.pending',b'Incomplete checkpoint selection.\n')
    w.write_new(output/'checkpoint.json',s.encode(p));w.sync_dir(output)
    (output/'stage.pending').unlink();w.sync_dir(output)

def install(source,installation,tool):
    w.need(os.geteuid()==0,11);source=source.absolute();w.need(source==source.resolve(strict=True),11)
    w.need(set(p.name for p in source.iterdir())==set(cp.NAMES),17)
    raw=deployment.operator_read(source/'checkpoint.json')
    route,_,_,recheck=op.context(installation,tool,privileged=True)
    read=lambda path,private,limit:op.operator_material(path,private,limit,route.installation_uid)
    p=cp.configuration(raw,route.provider);saved,_=cp.material(p,route.provider,read);recheck()
    for path,old in saved.items():w.need(read(path,path==Path(p['key']['path']),s.LIMIT)==old,6)
    dest=route.root/'checkpoint';dest.mkdir(mode=0o755);dest.chmod(0o755)
    w.write_new(dest/'checkpoint.json',raw);(dest/'checkpoint.json').chmod(0o644)
    w.sync_dir(dest);w.sync_dir(dest.parent);recheck();login.trusted_path(dest);login.trusted_path(dest/'checkpoint.json')
    w.need(w.read_file(dest/'checkpoint.json',False,s.LIMIT)[0]==raw,6)
    for path,old in saved.items():w.need(read(path,path==Path(p['key']['path']),s.LIMIT)==old,6)

def main():
    os.umask(0o077);p=op.Parser(description=__doc__);sub=p.add_subparsers(dest='action',required=True,parser_class=op.Parser)
    a=sub.add_parser('stage')
    for name in ('output','installation','reader-certificate','reader-key','provider-ca'):a.add_argument('--'+name,required=True,type=Path)
    a.add_argument('--port',required=True,type=int);a.add_argument('--openssl',type=Path,default=Path('/usr/bin/openssl'))
    a=sub.add_parser('install')
    for name in ('source','installation'):a.add_argument('--'+name,required=True,type=Path)
    a.add_argument('--openssl',type=Path,default=Path('/usr/bin/openssl'))
    try:
        a=p.parse_args();tool=a.openssl.resolve(strict=True)
        if a.action=='stage':stage(a.output.absolute(),a.installation.absolute(),tool,a.reader_certificate.absolute(),a.reader_key.absolute(),a.provider_ca.absolute(),a.port)
        else:install(a.source,a.installation.absolute(),tool)
        print('Provider checkpoint selection '+('staged' if a.action=='stage' else 'installed')+'. No provider started or contacted, grant, publication or boot performed.')
        return 0
    except Exception:
        print('Provider checkpoint selection refused. Preserve existing state.',file=sys.stderr);return 1
if __name__=='__main__':raise SystemExit(main())
