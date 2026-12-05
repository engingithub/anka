#!/usr/bin/env python3
"""Explicit local enrollment permission signing/install/revocation. No Keycloak calls."""
import argparse
import os
from pathlib import Path
import secrets
import stat
import sys
import time
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'scripts/keycloak'))
import handoff_operator  # Initializes the fixed shared-module path.
import hosted as w
import issuance as s
import login
import enrollment
import handoff
import local_permit as lp
import deployment


def operator_material(path, private, limit, owner):
    """Root operator validates the selected user's files without changing runtime rules."""
    w.need(os.geteuid()==0 and path.is_absolute() and path==path.resolve(strict=True),11)
    fd=os.open(path,os.O_RDONLY|os.O_NONBLOCK|os.O_NOFOLLOW)
    try:
        mark=os.fstat(fd)
        w.need(stat.S_ISREG(mark.st_mode) and mark.st_nlink==1 and
               mark.st_uid in ((owner,) if private else (owner,0)) and
               not mark.st_mode & (0o077 if private else 0o022) and 0<mark.st_size<=limit,9)
        data=bytearray()
        while len(data)<=limit:
            chunk=os.read(fd,min(65536,limit+1-len(data)))
            if not chunk:break
            data.extend(chunk)
        w.need(len(data)==mark.st_size and w.stamp(mark)==w.stamp(os.fstat(fd)) and
               w.stamp(mark)==w.stamp(os.stat(path,follow_symlinks=False)),6)
        return bytes(data),w.stamp(mark)
    finally:os.close(fd)


def context(installation,tool,privileged=False):
    identity=login.Deployment();selected=enrollment.Selection(identity)
    installation=installation.absolute()
    if privileged:
        w.need(os.geteuid()==0 and installation==installation.resolve(strict=True),11)
        directory=os.stat(installation,follow_symlinks=False)
        w.need(stat.S_ISDIR(directory.st_mode) and not directory.st_mode&0o077,9)
        read=lambda path:operator_material(path,True,w.LIMIT,directory.st_uid)
    else:
        w.private_dir(installation);directory=os.stat(installation,follow_symlinks=False);read=w.read_file
    saved={p:read(installation/p) for p in ('installation.json','machine.pub')}
    draft=w.strict(saved['installation.json'][0])
    s.exact(draft,{'schema','profile','installation_id','state','runtime_sha256','public_key_sha256','files',*w.FLAGS})
    w.need(type(draft['schema']) is int and draft['schema']==1,17)
    s.exact(draft['files'],w.FILES)
    for v in draft['files'].values():s.hashed(v)
    for k in ('installation_id','runtime_sha256','public_key_sha256'):s.hashed(draft[k])
    w.need(draft['files']['machine.pub']==w.digest(saved['machine.pub'][0]),17)
    w.need(draft['profile']=='anka-hosted-setup-v1' and draft['state']=='prepared_not_enrolled' and
           all(draft[k] is False for k in w.FLAGS) and draft['public_key_sha256']==w.digest(saved['machine.pub'][0]) and
           not (installation/'setup.pending').exists(),17)
    # Use the selected runtime image from the prepared installation only for its
    # digest commitment; operator signing does not execute or authorize that image.
    route=type('PermitRoute',(),{})();route.root=selected.directory/'handoff';login.trusted_path(route.root)
    route.installation_uid=directory.st_uid
    route.tool=tool;route.runtime_hash=draft['runtime_sha256'];route.saved={}
    for name in ('provider.json','ca.pem','local-policy.json'):
        path=route.root/name;login.trusted_path(path);route.saved[path]=w.read_file(path,False,s.LIMIT)
    raw=route.saved[route.root/'provider.json'][0];w.need(w.digest(raw)==selected.value['provider'],17)
    route.provider=handoff.ep.configuration(s.decode(raw));route.selection=route.provider['selection']
    w.need(route.selection['installation']==draft['installation_id'] and
           route.selection['issuer']==handoff.identity_handle(identity.profile['issuer']),17)
    route.ca=route.saved[route.root/'ca.pem'][0];route.policy=route.saved[route.root/'local-policy.json'][0]
    w.need(route.ca==identity.saved[identity.directory/'ca.pem'][0],17)
    def recheck():
        identity.recheck();selected.recheck()
        w.need(w.stamp(os.stat(installation,follow_symlinks=False))==w.stamp(directory),6)
        for name,old in saved.items():w.need(read(installation/name)==old,6)
        for path,old in route.saved.items():login.trusted_path(path);w.need(w.read_file(path,False,s.LIMIT)==old,6)
    return route,identity,saved,recheck


def stage(output,installation,subject,cert,key,tool,seconds,version):
    w.need(type(seconds) is int and 1<=seconds<=3600 and type(version) is int and 0<=version<s.MAX,17)
    route,identity,saved,recheck=context(installation,tool)
    subject_saved=w.read_file(subject);text=subject_saved[0].decode('utf-8');login.kc.text(text,256)
    w.need(text==text.strip() and '\n' not in text and '\r' not in text and '\0' not in text,17)
    cert_saved=w.read_file(cert);key_saved=w.read_file(key)
    now=int(time.time());sel=route.selection
    p=dict(schema=1,profile=lp.PROFILE,action='enroll',platform=1,permit_id=secrets.token_hex(32),
           installation=sel['installation'],root=sel['bootstrap'],issuer=sel['issuer'],provider=sel['provider'],
           provider_selection=w.digest(s.encode(sel)),person=handoff.identity_handle(identity.profile['issuer'],text),
           trust=w.digest(route.ca),policy=w.digest(route.policy),machine_key=w.digest(saved['machine.pub'][0]),
           runtime=route.runtime_hash,first=now,until=now+seconds,expected_version=version)
    raw=s.encode(p)
    # Sign a private copied key; pathname replacement cannot change the signer.
    import tempfile
    with tempfile.TemporaryDirectory(prefix='anka-permit-sign-') as td:
        k=Path(td).resolve()/'root.key';w.write_new(k,key_saved[0])
        signature=w.openssl(tool,['dgst','-sha256','-sign',str(k)],lp.DOMAIN+raw)
    files={'permit.json':raw,'root.pem':cert_saved[0],'signature.bin':signature}
    lp.verify(files,route,p['machine_key'],now);recheck()
    for path,old in ((subject,subject_saved),(cert,cert_saved),(key,key_saved)):w.need(w.read_file(path)==old,6)
    w.directory_parents(output);output.mkdir(mode=0o700);w.sync_dir(output.parent)
    w.write_new(output/'stage.pending',b'Incomplete local permit; do not install.\n')
    for name,data in files.items():w.write_new(output/name,data)
    w.sync_dir(output);(output/'stage.pending').unlink();w.sync_dir(output)


def install(source,installation,tool):
    w.need(os.geteuid()==0,11);source=source.absolute();w.need(source==source.resolve(strict=True),11)
    w.need(set(p.name for p in source.iterdir())==set(lp.NAMES),17)
    files={name:deployment.operator_read(source/name) for name in lp.NAMES}
    route,_,saved,recheck=context(installation,tool,privileged=True)
    lp.verify(files,route,w.digest(saved['machine.pub'][0]),int(time.time()));recheck()
    dest=route.root/'enrollment-permit';dest.mkdir(mode=0o755);dest.chmod(0o755)
    for name,data in files.items():w.write_new(dest/name,data);(dest/name).chmod(0o644)
    w.sync_dir(dest);w.sync_dir(dest.parent)
    recheck();login.trusted_path(dest)
    for name,data in files.items():
        login.trusted_path(dest/name);w.need(w.read_file(dest/name,False,s.LIMIT)[0]==data,6)
    lp.verify(files,route,w.digest(saved['machine.pub'][0]),int(time.time()))


def revoke():
    w.need(os.geteuid()==0,11)
    path=enrollment.issuer_directory()/'handoff'/'enrollment-permit';login.trusted_path(path)
    # Preserve the signed scope and make revocation an irreversible local tombstone.
    w.write_new(path/'revoked',b'Local enrollment permission revoked. Preserve this directory.\n')
    (path/'revoked').chmod(0o644);w.sync_dir(path)

class Parser(argparse.ArgumentParser):
    def error(self,message):raise w.Refused(10)
def main():
    os.umask(0o077);p=Parser(description=__doc__);sub=p.add_subparsers(dest='action',required=True,parser_class=Parser)
    a=sub.add_parser('stage')
    for name in ('output','installation','subject-file','root-certificate','root-key'):a.add_argument('--'+name,required=True,type=Path)
    a.add_argument('--valid-for',type=int,default=900);a.add_argument('--expected-provider-version',required=True,type=int)
    a.add_argument('--openssl',type=Path,default=Path('/usr/bin/openssl'))
    a=sub.add_parser('install');a.add_argument('--source',required=True,type=Path);a.add_argument('--installation',required=True,type=Path)
    a.add_argument('--openssl',type=Path,default=Path('/usr/bin/openssl'));sub.add_parser('revoke')
    try:
        a=p.parse_args()
        if a.action=='stage':stage(a.output.absolute(),a.installation.absolute(),a.subject_file.absolute(),a.root_certificate.absolute(),a.root_key.absolute(),a.openssl.resolve(strict=True),a.valid_for,a.expected_provider_version)
        elif a.action=='install':install(a.source,a.installation.absolute(),a.openssl.resolve(strict=True))
        else:revoke()
        print('Local enrollment permit '+{'stage':'signed','install':'installed','revoke':'revoked'}[a.action]+'. No provider grant, enrollment publication, boot or Keycloak administration performed.')
        return 0
    except Exception:
        print('Local enrollment permit refused. Preserve existing state; check the selected root and exact scope.',file=sys.stderr);return 1
if __name__=='__main__':raise SystemExit(main())
