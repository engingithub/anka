"""HB117 embedded hosted boot supplier. Fixed root selection, actual machine mTLS.

Only its private parent pipe receives evidence. No browser, Keycloak admin,
credential issuance, compiler, saved owner replay, or local grant minting.
"""
import fcntl
import os
from pathlib import Path
import secrets
import socket
import ssl
import struct
import sys
import tempfile
import time
import hosted as w
import login
import common as ep
import runtime_policy

PROFILE='anka-hosted-boot-v1'
MANIFEST=('anchor','installation','artifact','generation','role','profile','size','image','metadata','dependencies','provenance')

def root():
    return Path('/Library/Application Support/Anka64/Boot' if sys.platform=='darwin' else '/etc/anka64/boot')

def validate(p):
    ep.exact(p,{'schema','profile','record','runtime','selection','address','hostname','port','ca','bootstrap','target','dependencies'} |
             ({'runtime_migration'} if 'runtime_migration' in p else set()))
    ep.need(type(p['schema']) is int and p['schema']==1 and p['profile']==PROFILE)
    ep.record(p['record']);ep.digest(p['runtime']);sel=p['selection']
    if 'runtime_migration' in p:
        m=runtime_policy.validate(p['runtime_migration'])
        ep.need(m['next']==p['runtime'] and m['record']==ep.hash_value(p['record']),'runtime_migration_binding')
    ep.exact(sel,{'installation','bootstrap','issuer','provider','endpoint','epoch','client_domain','provider_domain'})
    for k in set(sel)-{'epoch'}:ep.digest(sel[k])
    ep.uint(sel['epoch'],1);ep.need(sel['client_domain']!=sel['provider_domain'])
    ep.need(p['record']['installation']==p['selection']['installation'])
    ep.need(p['address'] in ('127.0.0.1','::1') and p['hostname']=='localhost');ep.uint(p['port'],1024,65535)
    ep.exact(p['ca'],{'path','sha256'});ep.digest(p['ca']['sha256'])
    for key in ('bootstrap','target'):
        v=p[key];ep.exact(v,{'path','manifest','sha256'});ep.digest(v['sha256']);m=v['manifest'];ep.exact(m,MANIFEST)
        for n in m.values():ep.uint(n,1)
        ep.need(m['role']==2 and m['profile'] in (1,2) and m['size']<=2*1024*1024)
    ep.need(all(p['bootstrap']['manifest'][k]==p['target']['manifest'][k] for k in ('anchor','installation')))
    ep.need(type(p['dependencies']) is list and len(p['dependencies'])==2)
    for d in p['dependencies']:
        ep.exact(d,{'path','sha256'});ep.digest(d['sha256']);ep.need(Path(d['path']).is_absolute())
    return p

class Session:
    def __init__(self,directory,runtime,nonce):
        ep.need(len(nonce)==32 and nonce!=bytes(32));self.nonce=nonce;self.directory=directory
        self.started=time.monotonic();self.last_wall=int(time.time());self.last_tick=self.started;self.deadline=self.started+120
        self.work=100000;self.sequence=0;self.phase='new';self.cached=None;self.saved={};self.paths={}
        self.mark=w.private_dir(directory)
        # A live lock prevents two local processes from consuming the same local
        # installation concurrently. Remote CAS remains the independent boundary.
        self.lock=os.open(directory/'installation.json',os.O_RDONLY|os.O_NOFOLLOW)
        fcntl.flock(self.lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        path=root()/'boot.json';login.trusted_path(path);self.profile=validate(ep.parse(self.keep(path,False)))
        p=self.profile;self.root_mark=w.stamp(root().stat())
        ep.need(w.digest(self.keep(runtime,False,w.MAX_FILE))==p['runtime'],'runtime_changed')
        draft=ep.parse(self.keep(directory/'installation.json'));ep.need(draft['installation_id']==p['record']['installation'])
        runtime_policy.selected(p,draft['runtime_sha256'])
        receipt=ep.parse(self.keep(directory/'enrollment.receipt'));ep.need(receipt['record']==p['record'] and receipt['selection']==p['selection'])
        candidate=ep.parse(self.keep(directory/'holder.candidate'));cert=candidate['certificate'].encode('ascii')
        ep.need(w.digest(ssl.PEM_cert_to_DER_cert(cert.decode('ascii')))==p['record']['credential'],'holder_binding')
        self.keep(directory/'machine.key');ca=Path(p['ca']['path']);login.trusted_path(ca)
        ca_raw=self.keep(ca,False);ep.need(w.digest(ca_raw)==p['ca']['sha256'])
        for name in ('bootstrap','target'):
            image=Path(p[name]['path']);login.trusted_path(image)
            # The installed immutable record and envelope are both pinned. The
            # Rust file backend reopens, locks and verifies its exact ledger too.
            raw=self.keep(image/'artifact.bytes',False,2*1024*1024)
            self.keep(image/'artifact.record',False);ep.need(len(raw)==p[name]['manifest']['size'] and w.digest(raw)==p[name]['sha256'])
            self.paths[name]=image
        for d in p['dependencies']:
            path=Path(d['path']);login.trusted_path(path);ep.need(w.digest(self.keep(path,False,2*1024*1024))==d['sha256'])
        self.context=ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT);self.context.minimum_version=ssl.TLSVersion.TLSv1_2
        self.context.load_verify_locations(cadata=ca_raw.decode('ascii'))
        with tempfile.TemporaryDirectory(prefix='anka-boot-holder-') as td:
            cp=Path(td).resolve()/'holder.pem';w.write_new(cp,cert)
            self.context.load_cert_chain(str(cp),str(directory/'machine.key'),password='')
        self.check();r=self.request('boot-inspect',dict(record=ep.hash_value(p['record']),runtime=p['runtime']))
        self.check_selection(r);self.grant=r['grant'];self.version=r['version'];self.serial=r['serial']+1
        ep.uint(self.serial,1);self.until=min(self.last_wall+120,self.grant['until']);self.incarnation=secrets.token_hex(32)
        body=dict(record=ep.hash_value(p['record']),runtime=p['runtime'],policy=self.grant['policy'],image=p['target']['sha256'],bootstrap=p['bootstrap']['sha256'],nonce=nonce.hex(),incarnation=self.incarnation,version=self.version,serial=self.serial,until=self.until)
        self.ticket={k:v for k,v in body.items() if k!='until'};self.ticket['installation']=p['record']['installation']
        # Immutable intention before network mutation; each process gets a new
        # directory. Uncertain completion is retained and never auto-resumed.
        attempt=directory/('boot-'+nonce.hex());attempt.mkdir(mode=0o700);w.sync_dir(directory)
        w.write_new(attempt/'intent.json',ep.canonical(dict(schema=1,selection=p['selection'],body=body)));w.sync_dir(attempt)
        r=self.request('boot-reserve',body)
        ep.need(ep.canonical(r)==ep.canonical(dict(status='boot_reserved',ticket=self.ticket,until=self.until)),'reservation_unknown')
        self.phase='reserved';self.attempt=attempt
    def keep(self,path,private=True,limit=65536):
        raw,mark=w.read_file(path,private,limit);self.saved[path]=(mark,private,limit,w.digest(raw));return raw
    def check(self):
        now=int(time.time());tick=time.monotonic()
        ep.need(now>=self.last_wall and tick>=self.last_tick and tick<self.deadline and self.work>0,'boot_deadline')
        self.last_wall=now;self.last_tick=tick;self.work-=1
        ep.need(w.private_dir(self.directory)==self.mark,'installation_changed')
        if hasattr(self,'root_mark'):
            login.trusted_path(root());ep.need(w.stamp(root().stat())==self.root_mark,'selection_changed')
        for path,(mark,private,limit,digest) in self.saved.items():
            # Identity and metadata are checked on every boundary. Full content
            # was hashed at acquisition; Rust also hashes each admitted envelope.
            ep.need(w.stamp(path.lstat())==mark,'input_changed')
        if hasattr(self,'until'):ep.need(now<self.until,'boot_expired')
        return now
    def request(self,action,body):
        start=self.check();end=min(start+5,getattr(self,'until',start+5));outer=self
        class Deadline:
            def left(self):
                now=outer.check();ep.need(now<end,'rpc_deadline');return min(end-now,outer.deadline-time.monotonic())
        d=Deadline();p=self.profile;q=dict(schema=1,selection=p['selection'],nonce=secrets.token_hex(32),expires=end,action=action,body=body)
        with socket.create_connection((p['address'],p['port']),timeout=d.left()) as raw:
            raw.settimeout(d.left())
            with self.context.wrap_socket(raw,server_hostname=p['hostname']) as sock:
                ep.need(w.digest(sock.getpeercert(binary_form=True))==p['selection']['endpoint'],'endpoint_pin')
                ep.write_frame(sock,d,q);r=ep.read_frame(sock,d);sock.settimeout(d.left());ep.need(sock.recv(1)==b'','reply_tail');d.left()
        ep.exact(r,{'schema','selection','nonce','request_sha256','result','boot_authorized','live_admission'})
        ep.need(type(r['schema']) is int and r['schema']==1 and ep.canonical(r['selection'])==ep.canonical(q['selection']) and r['nonce']==q['nonce'] and r['request_sha256']==ep.hash_value(q) and r['boot_authorized'] is False and r['live_admission'] is False,'reply_binding')
        return r['result']
    def check_selection(self,r):
        ep.exact(r,{'status','grant','version','serial','observed','until'});ep.need(r['status']=='boot_selection')
        for key in ('version','serial','observed','until'):ep.uint(r[key])
        now=self.check();ep.need(r['observed']<=now<r['until']<=r['observed']+5)
        g=r['grant'];p=self.profile
        ep.need(g['record']==p['record'] and g['runtime']==p['runtime'] and g['bootstrap']==p['bootstrap']['manifest'] and g['target']==p['target']['manifest'] and g['bootstrap_hash']==p['bootstrap']['sha256'] and g['target_hash']==p['target']['sha256'])
        ep.need(g['policy']==ep.hash_value(p),'boot_policy_selection');ep.digest(g['policy']);ep.uint(g['first'],1);ep.uint(g['until'],g['first']+1);ep.need(g['first']<=now<g['until'])
        if hasattr(self,'grant'):ep.need(ep.canonical(g)==ep.canonical(self.grant) and r['version']==self.version and r['serial']==self.serial,'boot_superseded')
    def initial(self):
        p=self.profile;r=p['record'];ids=[r['root'],r['installation'],r['person'],r['credential'],self.grant['policy'],p['runtime'],p['target']['sha256'],p['bootstrap']['sha256'],self.nonce.hex(),self.incarnation,p['selection']['provider']]
        raw=b'HB117B1\0'+b''.join(bytes.fromhex(x) for x in ids)+struct.pack('<5Q',self.version,self.serial,self.check(),self.until,r['revision'])
        for name in ('bootstrap','target'):raw+=struct.pack('<11Q',*(p[name]['manifest'][k] for k in MANIFEST))
        for name in ('bootstrap','target'):
            b=str(self.paths[name]).encode('utf8');ep.need(0<len(b)<=4096);raw+=struct.pack('<I',len(b))+b
        return raw
    def step(self,raw):
        ep.need(len(raw)==41 and raw[9:]==self.nonce,'pipe_binding')
        op=raw[0];seq=struct.unpack_from('<Q',raw,1)[0];ep.need(seq==self.sequence+1 and seq<=100000,'pipe_sequence');self.sequence=seq
        now=self.check()
        if op==1:
            ep.need(self.phase=='reserved');r=self.request('boot-inspect',dict(record=ep.hash_value(self.profile['record']),runtime=self.profile['runtime']));self.check_selection(r)
        elif op in (2,3,4):
            ep.need(self.phase==('reserved' if op==2 else 'consumed'),'boot_phase')
            if op!=3 or self.cached is None or time.monotonic()>=self.cached[0] or now>=self.cached[1]:
                if op==2:self.phase='uncertain'  # no retry, even after a lost reply
                r=self.request('boot-consume' if op==2 else 'boot-current',dict(ticket=self.ticket))
                ep.exact(r,{'status','ticket','observed','until'})
                ep.need(r['status']==('boot_consumed' if op==2 else 'boot_current') and ep.canonical(r['ticket'])==ep.canonical(self.ticket))
                ep.uint(r['observed'],1);ep.uint(r['until'],1);now=self.check()
                ep.need(r['observed']<=now<r['until']<=min(r['observed']+5,self.until))
                # Cache reuse has its own 250 ms monotonic bound. Keep the
                # provider's original expiry on the pipe: floor(wall)+1 can
                # expire during this final check or before Rust receives it.
                # Reusing a cache entry never extends either bound.
                self.cached=(time.monotonic()+0.25,r['until'])
                if op==2:self.phase='consumed';w.write_new(self.attempt/'consumed.json',ep.canonical(r));w.sync_dir(self.attempt)
        else:raise ep.Refused('pipe_operation')
        observed=self.check();until=min(self.until,self.cached[1] if op!=1 else r['until'])
        ep.need(observed<until,'boot_observation_expired')
        return raw+struct.pack('<2Q',observed,until)
    def __del__(self):
        self.close()
    def close(self):
        if hasattr(self,'lock'):os.close(self.lock);del self.lock

def read_frame():
    def read(n):
        b=bytearray()
        while len(b)<n:
            x=os.read(0,n-len(b));ep.need(x,'pipe_eof');b.extend(x)
        return bytes(b)
    n=struct.unpack('<I',read(4))[0];ep.need(0<n<=16384,'pipe_size');return read(n)
def write_frame(b):
    raw=struct.pack('<I',len(b))+b
    while raw:
        n=os.write(1,raw);ep.need(n>0);raw=raw[n:]
def main(directory,runtime,nonce):
    os.umask(0o077);session=None
    try:
        session=Session(Path(directory),Path(runtime),bytes.fromhex(nonce));write_frame(session.initial())
        while True:write_frame(session.step(read_frame()))
    except Exception:return 1
    finally:
        if session:session.close()
