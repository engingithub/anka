"""SU115 pinned read-only provider checkpoint; no grant, mutation or boot supplier."""
from pathlib import Path
import secrets
import socket
import ssl
import struct
import tempfile
import time
import hosted as w
import issuance as s
import login
import enrollment_common as ep

PROFILE='su115-provider-checkpoint-v1'
NAMES=('checkpoint.json',)
FIELDS={'schema','profile','provider','address','port','hostname','cert','key','ca'}

def configuration(raw,provider):
    p=s.decode(raw);s.exact(p,FIELDS)
    w.need(type(p['schema']) is int and p['schema']==1 and p['profile']==PROFILE and
           p['provider']==w.digest(s.encode(provider)),17)
    # Hosted localhost deployment first. Remote transport selection is separate work.
    w.need(p['address'] in ('127.0.0.1','::1') and p['hostname']=='localhost',17)
    w.need(type(p['port']) is int and 1024<=p['port']<=65535,17)
    for name in ('cert','key','ca'):
        s.exact(p[name],{'path','sha256'});s.hashed(p[name]['sha256'])
        path=Path(p[name]['path']);w.need(path.is_absolute(),17)
    return p

def material(p,provider,read=None):
    read=w.read_file if read is None else read
    saved={}
    for name in ('cert','key','ca'):
        path=Path(p[name]['path']);saved[path]=read(path,name=='key',s.LIMIT)
        w.need(saved[path][1][4]==1 and w.digest(saved[path][0])==p[name]['sha256'],17)
    cert=saved[Path(p['cert']['path'])][0]
    w.need(w.digest(ssl.PEM_cert_to_DER_cert(cert.decode('ascii')))==provider['reader'],17)
    with tempfile.TemporaryDirectory(prefix='anka-checkpoint-tls-') as td:
        root=Path(td).resolve()
        for name in ('cert','key','ca'):w.write_new(root/name,saved[Path(p[name]['path'])][0])
        ctx=ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT);ctx.minimum_version=ssl.TLSVersion.TLSv1_2
        ctx.load_verify_locations(str(root/'ca'));ctx.load_cert_chain(str(root/'cert'),str(root/'key'),password='')
    return saved,ctx

class Route:
    def __init__(self,route):
        self.route=route;self.path=route.root/'checkpoint';self.saved={};self.last=int(time.time())
        self.present=self.path.exists() or self.path.is_symlink()
        if self.present:
            login.trusted_path(self.path);w.need(set(p.name for p in self.path.iterdir())==set(NAMES),17)
            self.mark=w.stamp(self.path.stat());path=self.path/'checkpoint.json';login.trusted_path(path)
            self.saved[path]=w.read_file(path,False,s.LIMIT);w.need(self.saved[path][1][4]==1,9)
            self.profile=configuration(self.saved[path][0],route.provider)
            saved,self.context=material(self.profile,route.provider);self.saved.update(saved)
            # Commit selection and reader material to the exact live input bundle.
            w.need(not set(self.saved)&set(route.saved),17);route.saved.update(self.saved)
        self.recheck()
    def recheck(self):
        now=int(time.time());w.need(now>=self.last,18);self.last=now
        if not self.present:
            w.need(not self.path.exists() and not self.path.is_symlink(),6);return
        login.trusted_path(self.path)
        w.need(w.stamp(self.path.stat())==self.mark and set(p.name for p in self.path.iterdir())==set(NAMES),6)
        for path,old in self.saved.items():
            if path.parent==self.path:login.trusted_path(path)
            w.need(w.read_file(path,path==Path(self.profile['key']['path']),s.LIMIT)==old,6)
    def read(self,view,clock,check):
        self.recheck();w.need(self.present and 'local_permit' in view,17)
        permit=view['local_permit'];selection=self.route.selection
        # Charge before any provider I/O. Never create or replenish an owner budget.
        wall,started=clock.spend();check();self.recheck()
        end=min(view['until'],wall+5);w.need(wall<end,18)
        outer=self
        class Deadline:
            def left(self):
                check();outer.recheck();now,tick=clock.check()
                w.need(wall<=now<end and started<=tick<started+5,18)
                return min(clock.timeout(),started+5-tick,end-now)
        d=Deadline();p=self.profile
        body=dict(intent=view['intent'],binding=view['binding'],expected_version=permit['version'])
        q=dict(schema=1,selection=selection,nonce=secrets.token_hex(32),expires=end,action='checkpoint',body=body)
        with socket.create_connection((p['address'],p['port']),timeout=d.left()) as raw:
            raw.settimeout(d.left())
            with self.context.wrap_socket(raw,server_hostname=p['hostname']) as conn:
                w.need(w.digest(conn.getpeercert(binary_form=True))==selection['endpoint'],17)
                ep.write_frame(conn,d,q);reply=ep.read_frame(conn,d)
                conn.settimeout(d.left());w.need(conn.recv(1)==b'',17);d.left()
        ep.exact(reply,{'schema','selection','nonce','request_sha256','result','boot_authorized','live_admission'})
        w.need(type(reply['schema']) is int and reply['schema']==1 and reply['selection']==selection and
               reply['nonce']==q['nonce'] and reply['request_sha256']==ep.hash_value(q) and
               reply['boot_authorized'] is False and reply['live_admission'] is False,17)
        r=reply['result'];ep.exact(r,{'status','record','root','version','serial','epoch','pending','observed','until'})
        for k in ('version','serial','epoch','observed','until'):ep.uint(r[k])
        w.need(r['status']=='checkpoint' and r['record'] is None and r['pending'] is False and
               r['root']==selection['bootstrap'] and r['version']==permit['version'] and
               r['epoch']==selection['epoch'] and wall<=r['observed']<=int(time.time()) and
               r['observed']<r['until']<=r['observed']+5,17)
        d.left();w.need(int(time.time())<r['until'],18)
        # Observation age begins at request start, never when the reply arrives.
        return dict(root=r['root'],provider=selection['provider'],epoch=r['epoch'],version=r['version'],
                    serial=r['serial'],observed=wall,until=min(end,r['until']))

def encode(value):
    if value is None:return b''
    return b'SH115K1\0'+bytes.fromhex(value['root'])+bytes.fromhex(value['provider'])+struct.pack('<5Q',*(value[k] for k in ('epoch','version','serial','observed','until')))+bytes.fromhex(value['journal'])

JOURNAL='enrollment.intent'
class Journal:
    """Durable exact proposed EP110 intent. Never a resume token or commit proof."""
    def __init__(self,route,source):
        self.route=route;self.source=source;self.path=source.directory/JOURNAL;self.saved=None
    def bind(self,view):
        k=view['checkpoint'];w.need(k['serial']<s.MAX and k['version']<s.MAX,18)
        # Grant is a separate CAS. Its successful reply must later confirm this
        # exact proposed successor version; the journal itself grants nothing.
        value=dict(schema=1,selection=self.route.selection,body=dict(intent=view['intent'],binding=view['binding'],serial=k['serial']+1,version=k['version']+1))
        raw=ep.canonical(value)
        if self.saved is None:
            self.source.clock.spend();self.source.recheck();self.route.recheck()
            w.write_new(self.path,raw);w.sync_dir(self.path.parent)
            self.source.remember(JOURNAL);self.saved=w.read_file(self.path)
        self.source.recheck();self.route.recheck()
        w.need(self.saved==w.read_file(self.path) and self.saved[0]==raw,6)
        return w.digest(raw)
