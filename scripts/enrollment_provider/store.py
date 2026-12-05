"""EP110 single-installation durable lane. Only authenticated server code calls apply.

No IO/crypto callback occurs inside a transaction. Fault hooks are test-owned Python
subclasses, never public request fields, environment switches or CLI flags.
"""
import copy
import os
from pathlib import Path
import sqlite3
import stat
import time
from common import *
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import boot_authority

class Store:
    def __init__(self,path,config,create=False):
        self.path=Path(path);self.config=copy.deepcopy(config);self.poisoned=False
        d=self.path.parent
        need(d.is_absolute() and d==d.resolve(strict=True),'unsafe_store')
        st=d.stat();need(st.st_uid==os.getuid() and not st.st_mode&0o077,'unsafe_store')
        self.dir_id=(st.st_dev,st.st_ino)
        if create:
            fd=os.open(self.path,os.O_CREAT|os.O_EXCL|os.O_WRONLY|os.O_NOFOLLOW,0o600);os.close(fd)
        st=self.path.lstat()
        need(stat.S_ISREG(st.st_mode) and st.st_uid==os.getuid() and st.st_nlink==1 and not st.st_mode&0o077,'unsafe_store')
        self.file_id=(st.st_dev,st.st_ino)
        self.db=sqlite3.connect(self.path.as_uri()+'?mode=rw',uri=True,timeout=.2,isolation_level=None)
        self.db.execute('PRAGMA journal_mode=DELETE')
        self.db.execute('PRAGMA synchronous=EXTRA')
        self.db.execute('PRAGMA fullfsync=ON')
        self.db.execute('PRAGMA max_page_count=4096')
        self.db.execute('PRAGMA trusted_schema=OFF')
        need(self.db.execute('PRAGMA synchronous').fetchone()[0]==3,'durability_unavailable')
        need(self.db.execute('PRAGMA journal_mode').fetchone()[0]=='delete','durability_unavailable')
        self.db.set_progress_handler(lambda: int(self.poisoned),1000)
        if create:
            s=dict(schema=1,config=hash_value(config),record=None,last=None,serial=0,version=0,grant=None,
                   observation=None,slot=None,wall=int(time.time()),calls=0,boot=0,attempts=0,grants=0)
            self.db.execute('BEGIN IMMEDIATE')
            self.db.execute('CREATE TABLE state (id INTEGER PRIMARY KEY CHECK(id=1), body BLOB NOT NULL)')
            self.db.execute('INSERT INTO state VALUES (1,?)',(canonical(s),));self.db.execute('COMMIT')
            fd=os.open(d,os.O_RDONLY)
            try:os.fsync(fd)
            finally:os.close(fd)
        need(self.db.execute('PRAGMA quick_check').fetchall()==[('ok',)],'corrupt_store')
        self.validate(self.load())
        self.tick=time.monotonic()

    def close(self):self.db.close()
    def boundary(self,name):pass
    def load(self):
        rows=self.db.execute('SELECT body FROM state WHERE id=1').fetchall()
        need(len(rows)==1,'corrupt_store');return parse(rows[0][0])
    def validate(self,s):
        exact(s,{'schema','config','record','last','serial','version','grant','observation','slot','wall','calls','boot','attempts','grants'} | ({'boot_lane'} if 'boot_lane' in s else set()) | ({'runtime_history'} if 'runtime_history' in s else set()))
        boot_authority.validate(s.get('boot_lane'))
        boot_authority.validate_history(s)
        need(type(s['schema']) is int and s['schema']==1 and s['config']==hash_value(self.config),'selection_changed')
        for k in ('serial','version','wall','calls','boot','attempts','grants'):uint(s[k])
        need((s['record'] is None)==(s['last'] is None),'corrupt_store')
        if s['record'] is not None:record(s['record'])
        if s['last'] is not None:intent(s['last'],self.config['selection']);need(s['record']==s['last']['candidate'],'corrupt_store')
        if s['slot'] is not None:
            q=s['slot'];exact(q,{'status','intent','binding','serial','version','peer','deadline','remaining'})
            need(q['status'] in ('reserved','committed','aborted') and q['serial']==s['serial'],'corrupt_store')
            intent(q['intent'],self.config['selection']);binding(q['binding']);digest(q['peer'])
            for k in ('serial','version','deadline'):uint(q[k],1)
            uint(q['remaining'])
            need(q['remaining']<=4096 and q['version']<=s['version'],'corrupt_store')
            if q['status']=='committed':need(s['record']==q['intent']['candidate'] and s['last']==q['intent'],'corrupt_store')
            else:need(s['record']==q['intent']['baseline'],'corrupt_store')
        else:need(s['serial']==0,'corrupt_store')
        g=s['grant']
        if g is not None:
            exact(g,{'intent','binding','peer','until','work','expected_version','active','version'})
            intent(g['intent'],self.config['selection']);binding(g['binding']);digest(g['peer'])
            uint(g['until'],1);uint(g['work'],2,4096);uint(g['expected_version']);uint(g['version'],1)
            need(type(g['active']) is bool and g['expected_version']<MAX and
                 g['version']==g['expected_version']+1 and g['version']<=s['version'],'corrupt_store')
            if g['active']:need(g['version']==s['version'],'corrupt_store')
        o=s['observation']
        if o is not None:
            exact(o,{'intent','binding','peer','version','observed','until','input_binding','journal','serial'})
            intent(o['intent'],self.config['selection']);binding(o['binding']);digest(o['peer']);digest(o['input_binding']);digest(o['journal']);uint(o['serial'],1)
            uint(o['version'],1);uint(o['observed'],1);uint(o['until'],o['observed']+1,o['observed']+5)
            need(g and g['active'] and all(o[k]==g[k] for k in ('intent','binding','peer','version')) and
                 o['until']<=g['until'],'corrupt_store')

    def check_files(self):
        d=self.path.parent.stat();f=self.path.lstat()
        need((d.st_dev,d.st_ino)==self.dir_id and (f.st_dev,f.st_ino)==self.file_id and
             stat.S_ISREG(f.st_mode) and f.st_nlink==1 and not f.st_mode&0o077 and not d.st_mode&0o077,'store_replaced')
        for suffix in ('-journal','-wal','-shm'):
            p=Path(str(self.path)+suffix)
            if p.exists() or p.is_symlink():
                z=p.lstat();need(stat.S_ISREG(z.st_mode) and z.st_uid==os.getuid() and z.st_nlink==1 and not z.st_mode&0o077,'unsafe_store')

    def startup(self):
        # Opening a daemon fences only pending reservations; never resumes a write.
        self.db.execute('BEGIN IMMEDIATE')
        try:
            s=self.load();self.validate(s);now=int(time.time());need(now>=s['wall'],'clock_rollback')
            if s['slot'] and s['slot']['status']=='reserved':s['slot']['status']='aborted'
            s['observation']=None;s['wall']=now;boot_authority.startup(s)
            self.db.execute('UPDATE state SET body=? WHERE id=1',(canonical(s),));self.db.execute('COMMIT')
        except BaseException:
            self.db.execute('ROLLBACK');raise

    def root_peer(self,s,peer):
        root=s['record']['root'] if s['record'] else self.config['selection']['bootstrap']
        need(self.config['roots'].get(root)==peer,'local_authority_required')

    def apply(self,request,peer,now=None,evidence=None):
        need(not self.poisoned,'provider_poisoned');digest(peer);self.check_files()
        tick=time.monotonic();need(tick>=self.tick,'clock_rollback');self.tick=tick
        sample_now=now is None
        if now is not None:uint(now,1)
        self.db.execute('BEGIN IMMEDIATE')
        try:
            s=self.load();self.validate(s)
            if sample_now:now=int(time.time())
            need(now>=s['wall'],'clock_rollback')
            if 'expires' in request:need(type(request['expires']) is int and now<request['expires'],'deadline')
            # Read-only reconciliation changes no provider state, including quotas.
            if request.get('action') in ('query','checkpoint','boot-inspect'):
                try:
                    answer=boot_authority.transition(self,s,request,peer,now) if request['action']=='boot-inspect' else (self.query if request['action']=='query' else self.checkpoint)(s,request,peer,now)
                except Refused as e:answer={'status':'denied','reason':str(e)}
                self.db.execute('ROLLBACK');return answer
            need(s['calls']<self.config['max_calls'],'service_budget')
            s['calls']+=1;s['wall']=now
            # Retained work is spent on every mutation attempt by its owner peer.
            exhausted=False
            if s['slot'] and s['slot']['peer']==peer:
                exhausted=s['slot']['remaining']==0
                s['slot']['remaining']=max(0,s['slot']['remaining']-1)
            answer={'status':'denied','reason':'request_rejected'}
            try:
                if request.get('action')=='commit':need(not exhausted,'owner_exhausted')
                if request.get('action','').startswith('boot-'):
                    answer=boot_authority.transition(self,s,request,peer,now)
                elif request.get('action')=='setup-authorize':
                    from live_authority import Verified
                    need(type(evidence) is Verified,'signed_permission_required')
                    grant,observation=evidence.take(request,peer,self.config,now)
                    # Validate on a copy: a failed composite never leaves a grant
                    # behind. Service/owner work charged above is still retained.
                    candidate=copy.deepcopy(s)
                    root=self.config['roots'][self.config['selection']['bootstrap']]
                    answer=self.transition(candidate,dict(action='grant',body=grant),root,now)
                    self.transition(candidate,dict(action='observe',body=observation),peer,now)
                    s=candidate
                    answer=dict(status='authorized',version=s['version'],serial=observation['serial'],observed=observation['observed'],until=observation['until'])
                else:answer=self.transition(s,request,peer,now)
            except Refused as e:answer={'status':'denied','reason':str(e)}
            self.validate(s);self.boundary('before_write')
            if sample_now:
                late=int(time.time());need(late>=now,'clock_rollback')
                need(late<request['expires'],'deadline')
                if answer['status'] in ('boot_reserved','boot_consumed','boot_current'):
                    lane,grant=boot_authority.current(s,peer,late);need(late<lane['slot']['until'],'deadline')
                if answer['status'] in ('reserved','committed','authorized'):
                    need(late<s['grant']['until'] and late<s['observation']['until'],'deadline')
            self.db.execute('UPDATE state SET body=? WHERE id=1',(canonical(s),))
            self.boundary('before_commit');self.db.execute('COMMIT');self.boundary('after_commit')
            self.check_files();return answer
        except BaseException:
            if self.db.in_transaction:self.db.execute('ROLLBACK')
            self.poisoned=True
            raise

    def transition(self,s,q,peer,now):
        action=q['action'];body=q['body']
        if action=='grant':
            self.root_peer(s,peer)
            exact(body,{'intent','binding','peer','until','work','expected_version'})
            intent(body['intent'],self.config['selection']);binding(body['binding']);digest(body['peer'])
            uint(body['until'],now+1,now+300);uint(body['work'],2,4096)
            need(body['expected_version']==s['version'] and type(body['expected_version']) is int and s['version']<MAX,'stale_authority')
            need(body['peer'] not in list(self.config['roots'].values())+[self.config['verifier'],self.config['reader']],'roles_not_separate')
            need(body['intent']['baseline']==s['record'],'baseline_changed')
            person=body['intent']['candidate']['person']
            need(person in self.config['people'] and self.config['people'][person]['issuer']==body['intent']['candidate']['issuer'],'unknown_person')
            if body['intent']['operation']=='enroll':need(self.config['people'][person]['kind']=='person','person_required')
            if s['slot']:
                need(body['intent']['transaction']!=s['slot']['intent']['transaction'] and fresh_owner(body['binding'],s['slot']['binding']),'fresh_owner_required')
            boot_authority.revoke(s)
            s['version']+=1;s['grant']=copy.deepcopy(body);s['grant']['active']=True;s['grant']['version']=s['version'];s['observation']=None
            return {'status':'granted','version':s['version']}
        if action=='revoke':
            exact(body,{'expected_version'});self.root_peer(s,peer)
            need(type(body['expected_version']) is int and body['expected_version']==s['version'],'stale_authority')
            boot_authority.revoke(s)
            s['version']=min(MAX,s['version']+1)
            if s['grant']:s['grant']['active']=False
            s['observation']=None
            return {'status':'revoked','version':s['version']}
        if action=='observe':
            need(peer==self.config['verifier'],'verifier_required')
            exact(body,{'intent','binding','peer','version','observed','until','input_binding','journal','serial'})
            intent(body['intent'],self.config['selection']);binding(body['binding']);digest(body['peer']);digest(body['input_binding']);digest(body['journal']);uint(body['serial'],1);uint(body['version'],1)
            self.granted(s,body['intent'],body['binding'],body['peer'],body['version'],now)
            uint(body['observed'],max(1,now-5),now);uint(body['until'],now+1,body['observed']+5)
            need(body['until']<=s['grant']['until'],'expired_grant')
            s['observation']=copy.deepcopy(body)
            return {'status':'observed'}
        if action=='fence':
            exact(body,{'serial'});self.root_peer(s,peer);uint(body['serial'],1)
            need(s['slot'] and s['serial']==body['serial'],'unknown_transaction')
            if s['slot']['status']=='reserved':s['slot']['status']='aborted'
            return {'status':s['slot']['status'],'serial':s['serial']}
        need(action in ('reserve','commit'))
        exact(body,{'intent','binding','serial','version'})
        intent(body['intent'],self.config['selection']);binding(body['binding']);uint(body['serial'],1);uint(body['version'],1)
        self.granted(s,body['intent'],body['binding'],peer,body['version'],now)
        obs=s['observation'];need(obs is not None,'observation_required')
        need(all(obs[k]==body[k] for k in ('intent','binding','version')) and obs['peer']==peer and
             obs['serial']==body['serial'] and obs['observed']<=now<obs['until'] and now-obs['observed']<=5,'stale_observation')
        need(s['record']==body['intent']['baseline'],'baseline_changed')
        old=s['slot']
        if action=='reserve':
            need(s['serial']<MAX and body['serial']==s['serial']+1,'serial_exhausted_or_stale')
            if old:
                need(old['status']!='reserved','busy')
                need(s['version']>old['version'] and body['intent']['transaction']!=old['intent']['transaction'] and
                     fresh_owner(body['binding'],old['binding']),'fresh_owner_required')
            s['serial']=body['serial']
            s['slot']=dict(status='reserved',intent=copy.deepcopy(body['intent']),binding=copy.deepcopy(body['binding']),
                           serial=s['serial'],version=s['version'],peer=peer,deadline=s['grant']['until'],remaining=s['grant']['work']-1)
            return {'status':'reserved','serial':s['serial'],'version':s['version']}
        need(old and old['status']=='reserved' and old['serial']==body['serial'] and old['version']==s['version'] and
             old['intent']==body['intent'] and old['binding']==body['binding'] and old['peer']==peer,'reservation_required')
        need(now<old['deadline'],'owner_exhausted')
        s['record']=copy.deepcopy(body['intent']['candidate']);s['last']=copy.deepcopy(body['intent']);old['status']='committed'
        return {'status':'committed','serial':s['serial'],'version':s['version'],'record':s['record']}

    def granted(self,s,t,b,peer,version,now):
        g=s['grant'];need(g and g['active'] and g['version']==s['version']==version and g['peer']==peer and
                          g['intent']==t and g['binding']==b and now<g['until'],'local_authority_required')
        root=s['record']['root'] if s['record'] else self.config['selection']['bootstrap']
        need((t['baseline']['root'] if t['baseline'] else self.config['selection']['bootstrap'])==root,'root_changed')

    def query(self,s,q,peer,now):
        b=q['body'];exact(b,{'intent','binding','reader','serial','version'})
        intent(b['intent'],self.config['selection']);binding(b['binding']);binding(b['reader']);uint(b['serial'],1);uint(b['version'])
        # Read permission is a separate pinned service role. It survives mutation revocation,
        # but the caller must select the CURRENT authority generation in each fresh query.
        need(peer==self.config['reader'],'read_permission_required')
        need(b['version']==s['version'] and fresh_owner(b['reader'],b['binding']),'stale_reader')
        o=s['slot'];status='unknown'
        if o and o['serial']==b['serial'] and o['intent']==b['intent'] and o['binding']==b['binding']:
            if o['status']=='committed' and s['record']==b['intent']['candidate'] and s['last']==b['intent']:status='committed'
            elif o['status']=='aborted' and s['record']==b['intent']['baseline']:status='uncommitted'
        return {'status':status,'serial':b['serial'],'version':s['version']}

    def checkpoint(self,s,q,peer,now):
        """Fresh state inspection, not absence-of-commit proof or an action grant.

        Authenticated dedicated readers only. BEGIN IMMEDIATE serializes this
        snapshot with grant/revoke/CAS; apply rolls back without changing state.
        Full-width setup bindings use a separate grammar, never legacy integers.
        """
        b=q['body'];exact(b,{'intent','binding','expected_version'})
        need(peer==self.config['reader'],'read_permission_required')
        intent(b['intent'],self.config['selection']);uint(b['expected_version'])
        binding=b['binding'];exact(binding,{'nonce','owner','incarnation','query'})
        for value in binding.values():digest(value)
        need(b['expected_version']==s['version'],'stale_reader')
        root=s['record']['root'] if s['record'] else self.config['selection']['bootstrap']
        return dict(status='checkpoint',record=copy.deepcopy(s['record']),root=root,
                    version=s['version'],serial=s['serial'],epoch=self.config['selection']['epoch'],
                    pending=bool(s['slot'] and s['slot']['status']=='reserved'),observed=now,until=now+5)
