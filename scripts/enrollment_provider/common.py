"""EP110 bounded canonical protocol and trusted-launcher file utilities (Python 3.9+)."""
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import time

LIMIT = 65536
MAX = 2**64-1
ZERO = '0'*64
FIELDS = {'installation','revision','root','issuer','trust','credential','policy','bundle','person','platform'}
class Refused(Exception):
    pass

def need(ok, reason='request_rejected'):
    if not ok: raise Refused(reason)

def digest(x):
    need(type(x) is str and re.fullmatch('[0-9a-f]{64}',x) is not None and x != ZERO)
    return x

def uint(x, lo=0, hi=MAX):
    need(type(x) is int and lo <= x <= hi)
    return x

def exact(x, keys):
    need(type(x) is dict and set(x)==set(keys))

def canonical(x):
    return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=True,allow_nan=False).encode()

def hash_value(x):
    return hashlib.sha256(canonical(x)).hexdigest()

def parse(raw):
    need(0 < len(raw) <= LIMIT)
    def pairs(items):
        d={}
        for k,v in items:
            need(k not in d);d[k]=v
        return d
    def reject(_): raise Refused('request_rejected')
    try:
        x=json.loads(raw.decode('ascii'),object_pairs_hook=pairs,parse_float=reject,parse_constant=reject)
        def bound(v, depth=0):
            need(depth<=16)
            if type(v) is dict:
                for k,w in v.items():need(len(k)<=128);bound(w,depth+1)
            elif type(v) is list:
                need(len(v)<=32)
                for w in v:bound(w,depth+1)
            elif type(v) is str:need(len(v)<=4096)
            elif v is not None:need(type(v) in (int,bool))
        bound(x);need(type(x) is dict and canonical(x)==raw)
        return x
    except (ValueError,UnicodeError,RecursionError):raise Refused('request_rejected') from None

def private(path, limit=LIMIT):
    p=Path(path)
    need(p.is_absolute() and str(p)==str(p.resolve(strict=True)), 'unsafe_file')
    fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK)
    try:
        s=os.fstat(fd)
        need(stat.S_ISREG(s.st_mode) and s.st_uid==os.getuid() and not s.st_mode&0o077 and s.st_nlink==1 and 0<s.st_size<=limit,'unsafe_file')
        data=bytearray()
        while len(data)<=limit:
            chunk=os.read(fd,min(4096,limit+1-len(data)))
            if not chunk:break
            data.extend(chunk)
        after=os.fstat(fd)
        stamp=lambda z:(z.st_dev,z.st_ino,z.st_mode,z.st_uid,z.st_nlink,z.st_size,z.st_mtime_ns,z.st_ctime_ns)
        need(stamp(s)==stamp(after) and len(data)==s.st_size,'changed_file')
        data=bytes(data)
        return data
    finally:os.close(fd)

def record(x):
    exact(x,FIELDS)
    for k in FIELDS-{'revision','platform'}:digest(x[k])
    uint(x['revision'],1);need(type(x['platform']) is int and x['platform']==1)

def intent(t,selection):
    exact(t,{'operation','transaction','provider','baseline','candidate'})
    digest(t['transaction']);need(t['provider']==selection['provider'])
    n,b=t['candidate'],t['baseline'];record(n)
    need(n['installation']==selection['installation'])
    if t['operation']=='enroll':
        need(b is None and n['revision']==1 and n['root']==selection['bootstrap'] and n['issuer']==selection['issuer'])
    else:
        record(b);need(t['operation'] in ('rotate-credential','rotate-trust','recover-credential'))
        need(b['revision']<MAX and n['revision']==b['revision']+1 and b['bundle']!=n['bundle'])
        need(all(b[k]==n[k] for k in ('installation','person','platform')))
        if t['operation']=='rotate-trust':need(b['trust']!=n['trust'] and b['credential']==n['credential'])
        else:need(b['credential']!=n['credential'] and all(b[k]==n[k] for k in ('root','issuer','trust','policy')))

def binding(b):
    # Two disjoint protocols: legacy numeric handles or full-width live setup IDs.
    # Never coerce, truncate, hash down, or mix their fields.
    need(type(b) is dict)
    if 'nonce' in b:
        exact(b,{'nonce','owner','incarnation','query'})
        for value in b.values():digest(value)
    else:
        exact(b,{'session','owner','incarnation','query'})
        digest(b['session'])
        for k in ('owner','incarnation','query'):uint(b[k],1)

def fresh_owner(a,b):
    binding(a);binding(b)
    identity=lambda x:('setup' if 'nonce' in x else 'legacy',x.get('nonce',x.get('session')),x['owner'],x['incarnation'])
    return identity(a)!=identity(b) and a['query']!=b['query']

class Deadline:
    def __init__(self,seconds=5):
        need(0<seconds<=300);self.end=time.monotonic()+seconds;self.last=time.monotonic()
    def left(self):
        now=time.monotonic();need(self.last<=now<self.end,'deadline');self.last=now;return self.end-now

def receive(sock,deadline,n):
    out=bytearray()
    while len(out)<n:
        sock.settimeout(deadline.left());b=sock.recv(min(4096,n-len(out)));need(b,'truncated_frame');out.extend(b)
    return bytes(out)

def read_frame(sock,deadline):
    n=int.from_bytes(receive(sock,deadline,4),'big');need(0<n<=LIMIT)
    return parse(receive(sock,deadline,n))

def write_frame(sock,deadline,value):
    raw=canonical(value);need(len(raw)<=LIMIT)
    sock.settimeout(deadline.left());sock.sendall(len(raw).to_bytes(4,'big')+raw);deadline.left()


def configuration(value):
    exact(value,{'schema','selection','roots','people','verifier','reader','max_calls'})
    need(type(value['schema']) is int and value['schema']==1)
    s=value['selection'];exact(s,{'installation','bootstrap','issuer','provider','endpoint','epoch','client_domain','provider_domain'})
    for k in set(s)-{'epoch'}:digest(s[k])
    uint(s['epoch'],1);need(s['client_domain']!=s['provider_domain'])
    need(type(value['roots']) is dict and 1<=len(value['roots'])<=16)
    for root,peer in value['roots'].items():digest(root);digest(peer)
    need(s['bootstrap'] in value['roots'])
    need(type(value['people']) is dict and 1<=len(value['people'])<=16)
    for person,entry in value['people'].items():
        digest(person);exact(entry,{'issuer','kind'});digest(entry['issuer']);need(entry['kind'] in ('person','service'))
    for k in ('verifier','reader'):digest(value[k])
    rolepins=list(value['roots'].values())+[value['verifier'],value['reader']]
    need(len(set(rolepins))==len(rolepins),'roles_not_separate');uint(value['max_calls'],16,100000)
    return value

