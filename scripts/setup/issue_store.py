"""SU112 one-slot durable reference issuer. An issuer outcome never publishes IE110."""
import os
from pathlib import Path
import sqlite3
import time
import hosted as w
import issuance as s


class Store:
    def __init__(self, path, selection, initialize=False, wall=time.time, mono=time.monotonic):
        self.path=Path(path);w.private_dir(self.path.parent)
        self.selection=s.hashed(selection);self.wall=wall;self.mono=mono
        self.last_wall=wall();self.last_mono=mono();self.deadline=None;self.observed=None
        if initialize:
            fd=os.open(self.path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600);os.close(fd)
        else:w.read_file(self.path,True,1024*1024)
        self.inode=self.path.stat().st_dev,self.path.stat().st_ino
        self.db=sqlite3.connect(str(self.path),isolation_level=None,timeout=0.1)
        self.db.execute('PRAGMA journal_mode=DELETE');self.db.execute('PRAGMA synchronous=FULL')
        if initialize:
            self.db.execute('CREATE TABLE state (id INTEGER PRIMARY KEY CHECK(id=1), value BLOB NOT NULL)')
            self.save(dict(schema=1,selection=selection,work=4096,phase='empty',slot=None,wall=0,version=0))
            w.sync_dir(self.path.parent)
        w.need(self.db.execute('PRAGMA quick_check').fetchall()==[('ok',)],17)
        v=self.load();w.need(v['selection']==selection,17)
        # A new service incarnation cannot refresh any captured observation or
        # reservation. Issued effects remain, but their original owner is closed.
        if v['slot'] is not None:
            if v['phase']=='reserved':v['phase']='fenced'
            v['slot']['closed']=True;self.save(v)

    def close(self):self.db.close()
    def load(self):
        # Path.stat gained follow_symlinks after our supported Python 3.9.
        # lstat preserves the no-follow check on every supported interpreter.
        st=self.path.lstat()
        w.need((st.st_dev,st.st_ino)==self.inode and not st.st_mode&0o077 and st.st_nlink==1,17)
        rows=self.db.execute('SELECT id,value FROM state').fetchall();w.need(len(rows)==1 and rows[0][0]==1,17)
        v=s.decode(rows[0][1]);s.exact(v,{'schema','selection','work','phase','slot','wall','version'})
        w.need(type(v['schema']) is int and v['schema']==1 and type(v['work']) is int and 0<=v['work']<=4096 and
               v['phase'] in ('empty','reserved','issued','fenced') and type(v['wall']) is int and v['wall']>=0,17)
        s.hashed(v['selection']);w.need(type(v['version']) is int and 0<=v['version']<=s.MAX,17)
        if v['slot'] is None:w.need(v['phase']=='empty',17)
        else:
            a=v['slot'];s.exact(a,{'plan','binding','token','version','until','wall_deadline','closed','certificate','start','end','serial'})
            s.plan(a['plan']);s.binding(a['binding']);s.hashed(a['token']);s.uint(a['version']);s.uint(a['until'])
            s.uint(a['wall_deadline']);s.uint(a['start']);s.uint(a['end']);s.uint(a['serial'])
            w.need(type(a['closed']) is bool and type(a['certificate']) is str,17)
            w.need((v['phase']=='issued') == bool(a['certificate']),17)
        return v
    def checkpoint(self,point):
        pass  # Overridden only by subprocess crash tests; no environment/config hook.
    def save(self,v):
        raw=s.encode(v)
        self.checkpoint('before_write')
        st=self.path.lstat()
        w.need((st.st_dev,st.st_ino)==self.inode and not st.st_mode&0o077 and st.st_nlink==1,17)
        self.db.execute('BEGIN IMMEDIATE')
        try:
            self.db.execute('INSERT OR REPLACE INTO state VALUES (1,?)',(raw,))
            self.checkpoint('before_commit');self.db.execute('COMMIT');self.checkpoint('after_commit')
            st=self.path.lstat()
            w.need((st.st_dev,st.st_ino)==self.inode and st.st_nlink==1 and not st.st_mode&0o077,17)
        except BaseException:
            if self.db.in_transaction:self.db.execute('ROLLBACK')
            raise
    def clock(self,v):
        wall,mono=self.wall(),self.mono()
        w.need(wall>=self.last_wall and wall>=v['wall'] and mono>=self.last_mono,18)
        self.last_wall,self.last_mono=wall,mono
        return int(wall),mono
    def spend(self):
        v=self.load();now,_=self.clock(v);w.need(v['work']>0,18)
        v['work']-=1;v['wall']=now;self.save(v);return v
    def close_owner(self,p,b):
        old=self.load();slot=old['slot']
        if slot is not None and slot['plan']==p and slot['binding']==b:
            slot['closed']=True
            if old['phase']=='reserved':old['phase']='fenced'
            self.save(old)
    def apply(self,q,verify,sign,check):
        self.authenticated=None
        try:return self._apply(q,verify,sign,check)
        except BaseException:
            if self.authenticated is not None and q['action']!='query':self.close_owner(*self.authenticated)
            raise
    def _apply(self,q,verify,sign,check):
        # Persistent ingress budget, including malformed attempts. No reconnect
        # or restart resets this lifetime quota; exhausted stores need operators.
        v=self.spend()
        s.exact(q,{'schema','action','base','plan','binding','login','csr','proof'})
        w.need(type(q['schema']) is int and q['schema']==1 and q['action'] in ('reserve','issue','take','query'),17)
        p=s.plan(q['plan']);b=s.binding(q['binding'])
        w.need(p['selection']==self.selection,17)
        start=self.mono();observation=verify(q)
        s.exact(observation,{'until','version','active','read','recheck'})
        self.authenticated=(p,b)
        now,tick=self.clock(v);w.need(start<=tick<start+5,18)
        s.uint(observation['until']);s.uint(observation['version'])
        w.need(observation['version']>=v['version'],18)
        v['version']=observation['version'];self.save(v)
        w.need(observation['active'] is True and now<observation['until'],18)
        a=v['slot']
        if q['action']=='query':
            w.need(observation['read'] is True,18)
            if a is not None:
                w.need((a['closed'] is True or now>=a['wall_deadline']) and p==a['plan'] and
                       q['base']['original']==w.digest(s.encode(a['binding'])) and
                       all(b[k]!=a['binding'][k] for k in s.BINDING),18)
            else:w.need(q['base']['original']!=w.digest(s.encode(b)),18)
            observation['recheck']();now,tick=self.clock(v);w.need(tick<start+5 and now<observation['until'],18)
            # No certificate, candidate, negative proof of noncommitment, retry,
            # publication, or write to the retained issuance slot.
            return v['phase'] if v['phase'] in ('issued','fenced') else 'unknown',''
        try:
            w.need(observation['read'] is False,18)
            if q['action']=='reserve':
                w.need(v['phase']=='empty' and a is None,18)
                # The original signed nonce carries the pre-login start time.
                begun=s.uint(q['base']['started']);w.need(begun<=now<begun+300,18)
                a=dict(plan=p,binding=b,token=w.digest(s.encode(q['login'])),version=observation['version'],
                       until=observation['until'],wall_deadline=begun+300,closed=False,
                       certificate='',start=now,end=min(now+86400,p['certificate_until']),serial=1)
                w.need(now<a['end'],18);self.observed=start
                self.deadline=tick+min(300,begun+300-now)
                v['slot']=a;v['phase']='reserved'
            else:
                w.need(a is not None and p==a['plan'] and b==a['binding'] and not a['closed'] and
                       a['token']==w.digest(s.encode(q['login'])) and a['version']==observation['version'] and
                       self.deadline is not None and self.observed is not None and tick<self.observed+5 and tick<self.deadline and now<min(a['until'],a['wall_deadline']),18)
                a['until']=min(a['until'],observation['until'])
                if q['action']=='issue':
                    w.need(v['phase']=='reserved',18)
                    certificate=sign(q['csr'],a['serial'],a['start'],a['end'])
                    check(certificate,p['key'],a['serial'],a['start'],a['end'],now)
                    a['certificate']=certificate.decode('ascii');v['phase']='issued'
                else:
                    w.need(v['phase']=='issued',18)
                    check(a['certificate'].encode('ascii'),p['key'],a['serial'],a['start'],a['end'],now)
                    a['closed']=True
            observation['recheck']();now,tick=self.clock(v)
            w.need(tick<start+5 and now<min(a['until'],a['wall_deadline'],a['end']) and tick<self.deadline and tick<self.observed+5,18)
            v['wall']=now;self.save(v)
            outcome=dict(serial=a['serial'],start=a['start'],end=a['end'],until=a['until'],
                         plan=w.digest(s.encode(p)),binding=w.digest(s.encode(b)))
            return outcome, a['certificate'] if q['action']=='take' else ''
        except BaseException:
            # Never roll back an already retained issuer effect. A failed owner
            # is terminal. Only an authenticated matching owner can be closed.
            raise
