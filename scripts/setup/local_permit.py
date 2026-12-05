"""Operator-signed initial enrollment permission; never a checkpoint or boot grant.

Only the root-selected route can supply it. The signer is pinned by EP110's
selected bootstrap-root credential, not by a certificate supplied as its own trust.
"""
from datetime import datetime, timezone
from pathlib import Path
import re
import ssl
import struct
import tempfile
import time
import hosted as w
import issuance as s
import login

PROFILE='su114-local-enrollment-permit-v1'
DOMAIN=b'ANKA-SU114-LOCAL-ENROLLMENT-PERMIT-v1\0'
NAMES=('permit.json','root.pem','signature.bin')
FIELDS={'schema','profile','action','platform','permit_id','installation','root','issuer','provider',
        'provider_selection','person','trust','policy','machine_key','runtime','first','until','expected_version'}

def shape(raw):
    p=w.strict(raw);s.exact(p,FIELDS)
    w.need(type(p['schema']) is int and p['schema']==1 and p['profile']==PROFILE and
           p['action']=='enroll' and type(p['platform']) is int and p['platform']==1,17)
    for k in ('permit_id','installation','root','issuer','provider','provider_selection','person','trust','policy','machine_key','runtime'):s.hashed(p[k])
    s.uint(p['first']);s.uint(p['until'])
    w.need(p['first']<p['until']<=p['first']+3600 and type(p['expected_version']) is int and
           0<=p['expected_version']<s.MAX,17)
    return p

def certificate(tool,raw,now):
    w.need(type(raw) is bytes and 0<len(raw)<8192 and
           re.fullmatch(rb'-----BEGIN CERTIFICATE-----\n[A-Za-z0-9+/=\n]+-----END CERTIFICATE-----\n',raw) is not None,17)
    digest=w.digest(ssl.PEM_cert_to_DER_cert(raw.decode('ascii')))
    with tempfile.TemporaryDirectory(prefix='anka-permit-cert-') as td:
        p=Path(td).resolve()/'root.pem';w.write_new(p,raw)
        dates=w.openssl(tool,['x509','-in',str(p),'-dates','-noout']).decode('ascii')
        values=dict(line.split('=',1) for line in dates.splitlines())
        w.need(set(values)=={'notBefore','notAfter'},17)
        def date(v):return int(datetime.strptime(' '.join(v.split()),'%b %d %H:%M:%S %Y GMT').replace(tzinfo=timezone.utc).timestamp())
        first,until=date(values['notBefore']),date(values['notAfter'])
        w.need(first<=now<until,17)
        public=w.openssl(tool,['x509','-in',str(p),'-pubkey','-noout'])
    return digest,public,first,until

def verify(files,route,machine_key,now):
    p=shape(files['permit.json']);sel=route.selection
    expected=dict(installation=sel['installation'],root=sel['bootstrap'],issuer=sel['issuer'],provider=sel['provider'],
                  provider_selection=w.digest(s.encode(sel)),trust=w.digest(route.ca),policy=w.digest(route.policy),
                  machine_key=machine_key,runtime=route.runtime_hash)
    w.need(all(p[k]==v for k,v in expected.items()) and
           route.provider['people'].get(p['person'])=={'issuer':sel['issuer'],'kind':'person'} and
           p['first']<=now<p['until'],17)
    signer,public,first,until=certificate(route.tool,files['root.pem'],now)
    w.need(route.provider['roots'].get(sel['bootstrap'])==signer and
           first<=p['first']<p['until']<=until,17)
    sig=files['signature.bin'];w.need(256<=len(sig)<=512,17)
    with tempfile.TemporaryDirectory(prefix='anka-permit-verify-') as td:
        d=Path(td).resolve();w.write_new(d/'public.pem',public);w.write_new(d/'signature',sig)
        result=w.openssl(route.tool,['dgst','-sha256','-verify',str(d/'public.pem'),'-signature',str(d/'signature')],DOMAIN+files['permit.json'])
        w.need(result.strip()==b'Verified OK',17)
    return p

class LocalPermit:
    def __init__(self,route,directory):
        self.route=route;self.path=route.root/'enrollment-permit';self.files={};self.value=None
        self.last=int(time.time());self.machine_path=directory/'machine.pub'
        self.machine=w.read_file(self.machine_path)
        self.present=self.path.exists() or self.path.is_symlink()
        if self.present:
            login.trusted_path(self.path)
            w.need(set(p.name for p in self.path.iterdir())==set(NAMES),17)
            self.mark=w.stamp(self.path.stat())
            for name in NAMES:
                path=self.path/name;login.trusted_path(path);self.files[path]=w.read_file(path,False,s.LIMIT)
                w.need(self.files[path][1][4]==1,9)
            self.value=verify({p.name:v[0] for p,v in self.files.items()},route,w.digest(self.machine[0]),self.last)
            route.saved.update(self.files)
        self.recheck()
    def recheck(self):
        now=int(time.time());w.need(now>=self.last,18);self.last=now
        w.need(w.read_file(self.machine_path)==self.machine,6)
        if not self.present:
            w.need(not self.path.exists() and not self.path.is_symlink(),6);return
        login.trusted_path(self.path)
        w.need(w.stamp(self.path.stat())==self.mark and set(p.name for p in self.path.iterdir())==set(NAMES),6)
        w.need(self.value['first']<=now<self.value['until'],18)
        for path,saved in self.files.items():
            login.trusted_path(path);w.need(w.read_file(path,False,s.LIMIT)==saved,6)
    def observation(self,person,now):
        self.recheck()
        if self.value is None:return None
        p=self.value;w.need(now<=self.last and self.last-now<=5 and person==p['person'],17)
        return dict(root=p['root'],digest=w.digest(self.files[self.path/'permit.json'][0]),
                    first=p['first'],until=p['until'],observed=now,version=p['expected_version'])

def encode(value):
    if value is None:return b''
    s.exact(value,{'root','digest','first','until','observed','version'})
    return b'SH114L1\0'+bytes.fromhex(s.hashed(value['root']))+bytes.fromhex(s.hashed(value['digest']))+struct.pack('<4Q',*(value[k] for k in ('first','until','observed','version')))
