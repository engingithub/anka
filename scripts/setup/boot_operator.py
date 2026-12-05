#!/usr/bin/env python3
"""Explicit hosted boot image selection and local boot permission. No Keycloak administration."""
import argparse
import json
import os
from pathlib import Path
import shutil
import stat
import sys
import time
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'keycloak'))
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'enrollment_provider'))
import common as ep
from client import Client
import hosted as w
import login
import boot_worker as boot

class Parser(argparse.ArgumentParser):
    def error(self,message):raise ep.Refused('arguments_rejected')

def descriptor(raw):
    # Rust's offline builder emits JSON without canonical sorting. Canonicalize
    # once, retaining duplicate/type/size rejection before any trusted selection.
    def pairs(items):
        d={}
        for k,v in items:ep.need(k not in d);d[k]=v
        return d
    ep.need(len(raw)<=65536);v=ep.parse(ep.canonical(json.loads(raw,object_pairs_hook=pairs)))
    ep.exact(v,{'schema','profile','expected_exit','bootstrap','target'})
    ep.need(type(v['schema']) is int and v['schema']==1 and v['profile']=='anka-cc2-boot-images-v1' and type(v['expected_exit']) is int and v['expected_exit']==42)
    for name in ('bootstrap','target'):
        ep.exact(v[name],{'manifest','sha256','module_sha256'})
        ep.digest(v[name]['sha256']);ep.digest(v[name]['module_sha256'])
    return v

def stage(output,installation,images,provider,port):
    w.private_dir(installation);w.private_dir(images);w.private_dir(provider)
    r=ep.parse(w.read_file(installation/'enrollment.receipt')[0]);ep.record(r['record'])
    cfg=ep.configuration(ep.parse(w.read_file(provider/'provider.json')[0]));ep.need(r['selection']==cfg['selection'])
    draft=ep.parse(w.read_file(installation/'installation.json')[0]);ep.need(draft['installation_id']==r['record']['installation'])
    d=descriptor(w.read_file(images/'images.json')[0]);ca=w.read_file(provider/'ca.pem')[0]
    p=dict(schema=1,profile=boot.PROFILE,record=r['record'],runtime=draft['runtime_sha256'],selection=cfg['selection'],address='127.0.0.1',hostname='localhost',port=port,ca=dict(path=str(boot.root()/'ca.pem'),sha256=w.digest(ca)))
    copies={'ca.pem':ca};dependencies=[]
    for name in ('bootstrap','target'):
        item=d[name];path=images/name;ep.need(path==path.resolve(strict=True))
        for file in ('artifact.bytes','artifact.record','module.aom'):
            raw=w.read_file(path/file,True,2*1024*1024)[0]
            if file=='artifact.bytes':ep.need(len(raw)==item['manifest']['size'] and w.digest(raw)==item['sha256'])
            if file=='module.aom':ep.need(w.digest(raw)==item['module_sha256'])
            copies[name+'/'+file]=raw
        p[name]=dict(path=str(boot.root()/name),manifest=item['manifest'],sha256=item['sha256'])
        dependencies.append(dict(path=str(boot.root()/name/'module.aom'),sha256=item['module_sha256']))
    p['dependencies']=dependencies;boot.validate(p)
    w.directory_parents(output);output.mkdir(mode=0o700);w.sync_dir(output.parent)
    for name in ('bootstrap','target'):(output/name).mkdir(mode=0o700)
    for name,raw in copies.items():w.write_new(output/name,raw)
    for name in ('bootstrap','target'):w.write_new(output/name/'artifact.lock',b'');w.sync_dir(output/name)
    w.write_new(output/'boot.json',ep.canonical(p));w.sync_dir(output)
    print('Boot selection staged. No authority granted and no boot attempt created.')

def install(source, expected=None):
    ep.need(os.geteuid()==0,'operator_required');source=source.absolute();ep.need(source==source.resolve(strict=True))
    # sudo can read the invoking operator's private staging files, but rejects
    # symlinks and writable-by-other principals before copying reviewed bytes.
    def read(path,limit):
        ep.need(path==path.resolve(strict=True));fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK)
        try:
            st=os.fstat(fd);ep.need(stat.S_ISREG(st.st_mode) and st.st_nlink==1 and not st.st_mode&0o022 and st.st_size<=limit)
            b=os.read(fd,limit+1);ep.need(len(b)==st.st_size and w.stamp(st)==w.stamp(os.fstat(fd)) and w.stamp(st)==w.stamp(path.lstat()));return b
        finally:os.close(fd)
    raw=read(source/'boot.json',65536);p=boot.validate(ep.parse(raw));dest=boot.root()
    ep.need(p['ca']['path']==str(dest/'ca.pem') and all(p[n]['path']==str(dest/n) for n in ('bootstrap','target')))
    copies={'ca.pem':read(source/'ca.pem',65536)};ep.need(w.digest(copies['ca.pem'])==p['ca']['sha256'])
    for name in ('bootstrap','target'):
        for file in ('artifact.bytes','artifact.record','module.aom','artifact.lock'):copies[name+'/'+file]=read(source/name/file,2*1024*1024)
        ep.need(w.digest(copies[name+'/artifact.bytes'])==p[name]['sha256'] and len(copies[name+'/artifact.bytes'])==p[name]['manifest']['size'])
        dep=p['dependencies'][0 if name=='bootstrap' else 1];ep.need(dep['path']==str(dest/name/'module.aom') and w.digest(copies[name+'/module.aom'])==dep['sha256'])
    if expected is not None:
        # Explicit operator rotation only, after validating every new image above.
        # Preserve the exact previous tree; never change machine/provider identity.
        import operator_selection
        operator_selection.activate(dest,dict(copies,**{'boot.json':raw}),expected,file_mode=0o444)
        return
    if not dest.parent.exists():dest.parent.mkdir(mode=0o755,parents=True)
    login.trusted_path(dest.parent);dest.mkdir(mode=0o755);dest.chmod(0o755)
    for name in ('bootstrap','target'):(dest/name).mkdir(mode=0o755);(dest/name).chmod(0o755)
    # Install descriptor last. An interrupted installation stays incomplete.
    for name,data in copies.items():w.write_new(dest/name,data);(dest/name).chmod(0o444)
    for name in ('bootstrap','target'):w.sync_dir(dest/name)
    w.write_new(dest/'boot.json',raw);(dest/'boot.json').chmod(0o444);w.sync_dir(dest);w.sync_dir(dest.parent)
    print('Boot selection installed. No authority granted and no boot attempt created.')

def authorize(provider,version,seconds):
    p=boot.validate(ep.parse(w.read_file(boot.root()/'boot.json',False)[0]));login.trusted_path(boot.root()/'boot.json')
    cfg=ep.configuration(ep.parse(w.read_file(provider/'provider.json')[0]));ep.need(cfg['selection']==p['selection'])
    ep.uint(seconds,1,86400);now=int(time.time())
    g=dict(record=p['record'],runtime=p['runtime'],bootstrap=p['bootstrap']['manifest'],bootstrap_hash=p['bootstrap']['sha256'],target=p['target']['manifest'],target_hash=p['target']['sha256'],policy=ep.hash_value(p),first=now,until=now+seconds,work=100000,attempt_limit=32,expected_version=version)
    c=Client((p['address'],p['port']),p['hostname'],p['selection'],str(provider/'admin.pem'),str(provider/'admin.key'),str(provider/'ca.pem'))
    r=c.request('boot-grant',g);ep.exact(r,{'status','version','serial'});ep.need(r['status']=='boot_granted' and type(r['version']) is int and r['version']==version+1);ep.uint(r['serial'])
    print('Local boot permission granted at version %d; retained attempt sequence %d. No boot performed.'%(r['version'],r['serial']))

def main():
    os.umask(0o077);p=Parser(description=__doc__);sub=p.add_subparsers(dest='action',required=True,parser_class=Parser)
    a=sub.add_parser('stage')
    for name in ('output','installation','images','provider-directory'):a.add_argument('--'+name,type=Path,required=True)
    a.add_argument('--port',type=int,required=True)
    a=sub.add_parser('install');a.add_argument('--source',type=Path,required=True);a.add_argument('--expected-installed-sha256')
    a=sub.add_parser('authorize');a.add_argument('--provider-directory',type=Path,required=True);a.add_argument('--expected-version',type=int,required=True);a.add_argument('--seconds',type=int,default=3600)
    try:
        a=p.parse_args()
        if a.action=='stage':stage(a.output.absolute(),a.installation.absolute(),a.images.absolute(),a.provider_directory.absolute(),a.port)
        elif a.action=='install':install(a.source,a.expected_installed_sha256)
        else:authorize(a.provider_directory.absolute(),a.expected_version,a.seconds)
        return 0
    except Exception as error:
        import operator_selection
        if isinstance(error,operator_selection.Stopped):print(str(error),file=sys.stderr)
        print('Boot operator action stopped. Preserve state; no automatic retry or overwrite.',file=sys.stderr);return 1
if __name__=='__main__':raise SystemExit(main())
