#!/usr/bin/env python3
"""Reviewed runtime succession for an enrolled machine. No enrollment or automatic replay."""
import argparse
import copy
import json
import os
from pathlib import Path
import stat
import sys
import time
import hosted_connection as connection
import operator_selection as selections
import boot_operator
import boot_worker
import boot_acceptance
import runtime_policy
from client import Client

w,ep = connection.w,connection.ep
require,Stopped = selections.require,selections.Stopped
ROOT=Path(__file__).resolve().parents[2]
PROFILE='anka-runtime-migration-plan-v1'


def identity_pins(directory):
    w.private_dir(directory);pins={}
    for p in sorted(directory.rglob('*')):
        mode=p.lstat().st_mode
        require(not stat.S_ISLNK(mode),'Installation contains a symlink; preserve and inspect.')
        if stat.S_ISDIR(mode):w.private_dir(p);continue
        require(stat.S_ISREG(mode) and len(pins)<128,'Unsupported installation state.')
        pins[p.relative_to(directory).as_posix()]=w.digest(w.read_file(p,True,65536)[0])
    return pins


def verify_pins(directory,pins):
    for name,digest in pins.items():
        path=Path(name)
        require(not path.is_absolute() and '..' not in path.parts and path.as_posix()==name,'Unsafe identity pin.')
        require(w.digest(w.read_file(directory/path,True,65536)[0])==digest,
                'Retained installation file changed: '+name)


def validate_files(files):
    p=boot_worker.validate(ep.parse(files['boot.json']))
    require(set(files)=={'boot.json','ca.pem',*(n+'/'+f for n in ('bootstrap','target')
            for f in ('artifact.bytes','artifact.record','module.aom','artifact.lock'))},'Unexpected boot selection files.')
    require(p['ca']['path']==str(boot_worker.root()/'ca.pem') and w.digest(files['ca.pem'])==p['ca']['sha256'],
            'Boot trust selection differs.')
    for i,name in enumerate(('bootstrap','target')):
        require(p[name]['path']==str(boot_worker.root()/name),'Boot image path differs.')
        raw=files[name+'/artifact.bytes'];dep=p['dependencies'][i]
        require(len(raw)==p[name]['manifest']['size'] and w.digest(raw)==p[name]['sha256'] and
                dep['path']==str(boot_worker.root()/name/'module.aom') and
                w.digest(files[name+'/module.aom'])==dep['sha256'] and files[name+'/artifact.lock']==b'',
                'Boot image or dependency differs.')
    return p


def material(directory):
    # Selection images are intentionally large; validate each known member with
    # existing bounded readers instead of accepting arbitrary directory members.
    require(directory==directory.resolve(strict=True),'Aliased migration selection.')
    expected={'boot.json','ca.pem',*(n+'/'+f for n in ('bootstrap','target')
              for f in ('artifact.bytes','artifact.record','module.aom','artifact.lock'))}
    names=set()
    for p in directory.rglob('*'):
        require(not p.is_symlink(),'Symlink in migration selection.')
        if p.is_file():names.add(p.relative_to(directory).as_posix())
        else:require(p.is_dir() and p.relative_to(directory).as_posix() in ('bootstrap','target'),'Unexpected selection member.')
    require(names==expected,'Migration selection is incomplete.')
    files={}
    for name in sorted(expected):
        p=directory/name
        if name.endswith('/artifact.lock'):
            s=p.lstat();require(stat.S_ISREG(s.st_mode) and s.st_nlink==1 and s.st_size==0 and
                               s.st_uid==os.getuid() and not s.st_mode&0o077,'Unsafe image lock.')
            files[name]=b''
        else:files[name]=w.read_file(p,True,2*1024*1024)[0]
    validate_files(files);return files


def predecessor(state,old):
    p=validate_files(old);lane=state.get('boot_lane')
    require(state['record']==p['record'] and lane is not None and lane['active'] and
            lane['version']==state['version'] and lane['grant']['policy']==ep.hash_value(p) and
            lane['grant']['runtime']==p['runtime'],'Existing boot permission/selection differs or is revoked.')
    require(lane['slot'] is None or lane['slot']['phase'] in ('fenced','consumed'),
            'A reserved attempt must be fenced by explicit provider restart before migration; no replay is allowed.')
    for k in ('bootstrap','target'):
        require(lane['grant'][k]==p[k]['manifest'] and lane['grant'][k+'_hash']==p[k]['sha256'],'Selected images differ.')
    require(len(state.get('runtime_history',[]))<16,'Runtime migration history is full; preserve it.')
    return p,lane


def stage(directory,connection_dir,binary,seconds):
    require(not directory.exists() and not directory.is_symlink(),'Migration directory exists; preserve it.')
    manifest,_,files=connection.load(connection_dir);connection.selected(files)
    installation=Path(manifest['paths']['installation']);provider=Path(manifest['paths']['provider'])
    binary=binary.absolute();new,mark=w.read_file(binary,False,w.MAX_FILE)
    require(os.access(binary,os.X_OK),'Candidate runtime is not executable.')
    pins=identity_pins(installation)
    draft=ep.parse(w.read_file(installation/'installation.json')[0])
    receipt=ep.parse(w.read_file(installation/'enrollment.receipt')[0])
    old=selections.tree(boot_worker.root(),True);state=connection.database(provider/'authority.db','body')
    p,lane=predecessor(state,old)
    runtime_policy.selected(p,draft['runtime_sha256'])
    require(receipt['record']==p['record'] and receipt['selection']==p['selection'],'Enrollment receipt differs.')
    ep.uint(seconds,60,3600);now=int(time.time())
    m=dict(schema=1,profile=runtime_policy.PROFILE,origin=draft['runtime_sha256'],previous=p['runtime'],
           next=w.digest(new),record=ep.hash_value(p['record']),policy=ep.hash_value(p),version=state['version'],
           serial=lane['serial'],attempts=state['attempts'],lane=ep.hash_value(lane),selection=selections.fingerprint(old))
    runtime_policy.validate(m)
    proposed=copy.deepcopy(p);proposed['runtime']=m['next'];proposed['runtime_migration']=m
    boot_worker.validate(proposed);runtime_policy.selected(proposed,draft['runtime_sha256'])
    newfiles=dict(old,**{'boot.json':ep.canonical(proposed)});validate_files(newfiles)
    grant=copy.deepcopy(lane['grant']);grant.update(runtime=m['next'],policy=ep.hash_value(proposed),
           expected_version=m['version'],first=now,until=now+seconds,work=100000,attempt_limit=32)
    plan=dict(schema=1,profile=PROFILE,connection=str(connection_dir),connection_sha256=w.digest(w.read_file(connection_dir/'connection.json')[0]),
              binary=str(binary),installation=str(installation),provider=str(provider),pins=pins,migration=m,grant=grant,
              proposed=selections.fingerprint(newfiles),previous_state=ep.hash_value(state))
    require(w.read_file(binary,False,w.MAX_FILE)==(new,mark),'Candidate executable changed.')
    verify_pins(installation,pins)
    require(selections.tree(boot_worker.root(),True)==old and connection.database(provider/'authority.db','body')==state,
            'Installed selection or provider changed during staging.')
    w.directory_parents(directory);directory.mkdir(mode=0o700);w.sync_dir(directory.parent)
    w.write_new(directory/'stage.pending',b'Incomplete migration. Preserve and inspect.\n')
    for name,raw in newfiles.items():
        pth=directory/'selection'/name;pth.parent.mkdir(mode=0o700,parents=True,exist_ok=True);w.write_new(pth,raw)
    w.write_new(directory/'previous-provider.json',ep.canonical(state))
    w.write_new(directory/'previous-boot.json',old['boot.json'])
    w.write_new(directory/'plan.json',ep.canonical(plan))
    for pth in sorted((x for x in directory.rglob('*') if x.is_dir()),reverse=True):w.sync_dir(pth)
    w.sync_dir(directory);(directory/'stage.pending').unlink();w.sync_dir(directory)
    print('Migration staged. No selection installed, permission granted or boot attempted.')
    print('Plan SHA-256: '+ep.hash_value(plan))
    print('Expected installed Boot SHA-256: '+m['selection'])


def load(directory):
    w.private_dir(directory);require(not (directory/'stage.pending').exists(),'Incomplete migration; preserve it.')
    plan=ep.parse(w.read_file(directory/'plan.json')[0])
    ep.exact(plan,{'schema','profile','connection','connection_sha256','binary','installation','provider','pins','migration','grant','proposed','previous_state'})
    require(type(plan['schema']) is int and plan['schema']==1 and plan['profile']==PROFILE,'Invalid migration plan.')
    m=runtime_policy.validate(plan['migration']);ep.digest(plan['proposed'])
    manifest,_,files=connection.load(Path(plan['connection']));connection.selected(files)
    require(w.digest(w.read_file(Path(plan['connection'])/'connection.json')[0])==plan['connection_sha256'] and
            manifest['paths']['installation']==plan['installation'] and manifest['paths']['provider']==plan['provider'],
            'Original connection changed.')
    require(w.digest(w.read_file(Path(plan['binary']),False,w.MAX_FILE)[0])==m['next'] and os.access(plan['binary'],os.X_OK),
            'Candidate runtime changed.')
    installation=Path(plan['installation']);verify_pins(installation,plan['pins'])
    draft=ep.parse(w.read_file(installation/'installation.json')[0]);receipt=ep.parse(w.read_file(installation/'enrollment.receipt')[0])
    proposed=material(directory/'selection');p=validate_files(proposed);runtime_policy.selected(p,draft['runtime_sha256'])
    require(selections.fingerprint(proposed)==plan['proposed'] and p['runtime_migration']==m and p['record']==receipt['record'],
            'Staged migration selection changed.')
    prior=ep.parse(w.read_file(directory/'previous-provider.json')[0])
    old=dict(proposed,**{'boot.json':w.read_file(directory/'previous-boot.json')[0]})
    oldp,lane=predecessor(prior,old)
    require(ep.hash_value(prior)==plan['previous_state'] and selections.fingerprint(old)==m['selection'] and
            ep.hash_value(lane)==m['lane'] and prior['version']==m['version'] and prior['attempts']==m['attempts'] and
            lane['serial']==m['serial'] and oldp['runtime']==m['previous'] and
            ep.hash_value(oldp)==m['policy'] and ep.hash_value(oldp['record'])==m['record'],
            'Retained predecessor changed.')
    runtime_policy.selected(oldp,draft['runtime_sha256'])
    g=plan['grant'];boot_operator.ep.uint(g['first'],1);boot_operator.ep.uint(g['until'],g['first']+60,g['first']+3600)
    expected=copy.deepcopy(lane['grant']);expected.update(runtime=m['next'],policy=ep.hash_value(p),expected_version=m['version'],
             first=g['first'],until=g['until'],work=100000,attempt_limit=32)
    require(g==expected,'Staged grant changed.')
    return plan,proposed


def current_state(plan):return connection.database(Path(plan['provider'])/'authority.db','body')


def committed(plan,state):
    m=plan['migration'];lane=state.get('boot_lane');history=state.get('runtime_history',[])
    return (lane is not None and lane['grant']==plan['grant'] and lane['active'] and state['version']==m['version']+1 and
            state['record']==plan['grant']['record'] and len(history)>0 and history[-1]['migration']==m and
            ep.hash_value(history[-1]['lane'])==m['lane'] and lane['serial']>=m['serial'] and state['attempts']>=m['attempts'])


def status(directory):
    plan,_=load(directory);state=current_state(plan);m=plan['migration'];lane=state.get('boot_lane') or {}
    print(json.dumps(dict(plan_sha256=ep.hash_value(plan),origin_runtime=m['origin'],previous_runtime=m['previous'],
          proposed_runtime=m['next'],expected_installed_sha256=m['selection'],proposed_selection_sha256=plan['proposed'],
          installed_sha256=selections.installed(boot_worker.root()),provider_version=state['version'],
          boot_serial=lane.get('serial'),consumed_attempts=state['attempts'],slot_phase=(lane.get('slot') or {}).get('phase'),
          migration_committed=committed(plan,state),authorization_started=(directory/'authorize.started').exists(),
          authorization_reply_recorded=(directory/'authorize.completed').exists(),
          boot_acceptance_started=(directory/'accept.started').exists(),selection_changed=False,permission_granted=False),indent=2))


def authorize(directory,expected):
    plan,files=load(directory);m=plan['migration']
    require(expected==ep.hash_value(plan),'Review the exact plan SHA-256 before authorization.')
    require(selections.tree(boot_worker.root(),True)==files,'Install the reviewed Boot selection first.')
    state=current_state(plan);lane=state.get('boot_lane')
    require(lane and ep.hash_value(lane)==m['lane'] and state['version']==m['version'] and state['attempts']==m['attempts'],
            'Provider predecessor changed. Preserve state; do not rebase this plan.')
    require(plan['grant']['first']<=int(time.time())<plan['grant']['until'],'Staged permission expired; no grant sent.')
    require(not (directory/'authorize.started').exists() and not (directory/'authorize.started').is_symlink(),
            'Authorization already attempted. Use status; never resend an uncertain mutation.')
    w.write_new(directory/'authorize.started',ep.canonical(dict(plan=expected)));w.sync_dir(directory)
    p=validate_files(files);provider=Path(plan['provider'])
    c=Client((p['address'],p['port']),p['hostname'],p['selection'],str(provider/'admin.pem'),str(provider/'admin.key'),str(provider/'ca.pem'))
    reply=c.request('boot-migrate',dict(migration=m,grant=plan['grant']))
    w.write_new(directory/'authorize.reply',ep.canonical(reply));w.sync_dir(directory)
    require(reply==dict(status='runtime_migrated',version=m['version']+1,serial=m['serial'],attempts=m['attempts'],migration=ep.hash_value(m)),
            'Migration reply did not confirm the exact commit. Preserve state; use status without retry.')
    state=current_state(plan)
    require(committed(plan,state) and state['attempts']==m['attempts'] and state['boot_lane']['serial']==m['serial'],
            'Retained migration outcome differs; preserve and inspect.')
    w.write_new(directory/'authorize.completed',ep.canonical(reply));w.sync_dir(directory)
    print('Runtime migration committed; enrollment and prior attempt history retained. No boot attempted.')


def accept(directory,revoke):
    plan,files=load(directory);state=current_state(plan)
    require((directory/'authorize.completed').is_file() and committed(plan,state),'Exact completed migration required before acceptance.')
    require(selections.tree(boot_worker.root(),True)==files,'Installed Boot selection changed.')
    m=plan['migration']
    reply=ep.parse(w.read_file(directory/'authorize.completed')[0])
    require(reply==dict(status='runtime_migrated',version=m['version']+1,serial=m['serial'],
                       attempts=m['attempts'],migration=ep.hash_value(m)), 'Completed authorization differs.')
    require(plan['grant']['first']<=int(time.time())<plan['grant']['until'],
            'Migration permission expired; no boot attempted.')
    require(state['attempts']==m['attempts'] and state['boot_lane']['serial']==m['serial'] and state['boot_lane']['slot'] is None,
            'A boot already touched this migration. Preserve it; no automatic retry.')
    require(not (directory/'acceptance').exists(),'Acceptance directory exists; preserve it.')
    w.write_new(directory/'accept.started',ep.canonical(dict(plan=ep.hash_value(plan),exercise_revocation=revoke)));w.sync_dir(directory)
    boot_acceptance.run(Path(plan['binary']),Path(plan['installation']),Path(plan['provider']),directory/'acceptance',revoke)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('action',choices=('stage','status','authorize','accept'))
    p.add_argument('--directory',type=Path,default=ROOT/'target/hosted-runtime-03')
    p.add_argument('--connection',type=Path,default=ROOT/'target/hosted-connection-02')
    p.add_argument('--binary',type=Path)
    p.add_argument('--seconds',type=int,default=3600)
    p.add_argument('--expected-plan-sha256')
    p.add_argument('--exercise-revocation',action='store_true')
    a=p.parse_args();os.umask(0o077)
    try:
        require(os.geteuid()!=0,'Run migration as the installation owner. Only the existing Boot installer uses sudo.')
        directory=a.directory.absolute()
        if a.action=='stage':
            require(a.binary is not None,'Stage requires --binary pointing to the separately built candidate.')
            stage(directory,a.connection.absolute(),a.binary,a.seconds)
        elif a.action=='status':status(directory)
        elif a.action=='authorize':authorize(directory,a.expected_plan_sha256)
        else:accept(directory,a.exercise_revocation)
        return 0
    except Stopped as error:print('Runtime migration stopped: '+str(error),file=sys.stderr)
    except (Exception,KeyboardInterrupt):print('Runtime migration refused. Preserve all state and journals; do not retry an uncertain operation.',file=sys.stderr)
    return 1

if __name__=='__main__':raise SystemExit(main())
