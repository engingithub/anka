"""SU116 live enrollment publication. Only a private Proposal can enter this flow."""
import copy
import os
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
import checkpoint as cp
import enrollment_common as ep

PROFILE='su116-live-publication-v1'
RECEIPT='enrollment.receipt'
INVENTORY='enrollment.inventory'

class Route:
    def __init__(self,route):
        self.route=route;self.path=route.root/'publication';self.saved={}
        self.present=self.path.exists() or self.path.is_symlink()
        if self.present:
            login.trusted_path(self.path);w.need(set(p.name for p in self.path.iterdir())=={'publication.json'},17)
            self.mark=w.stamp(self.path.stat());p=self.path/'publication.json';login.trusted_path(p)
            self.saved[p]=w.read_file(p,False,s.LIMIT);self.profile=s.decode(self.saved[p][0])
            cfg=copy.deepcopy(self.profile);w.need(cfg.pop('profile')==PROFILE,17);cfg['profile']=cp.PROFILE
            cp.configuration(s.encode(cfg),route.provider)
            w.need(route.checkpoint.present and route.local_permit.value is not None and
                   all(cfg[k]==route.checkpoint.profile[k] for k in ('address','port','hostname','provider','ca')),17)
            verifier=dict(route.provider,reader=route.provider['verifier'])
            files,self.context=cp.material(cfg,verifier);self.saved.update(files)
            for path,old in self.saved.items():
                if path in route.saved:w.need(route.saved[path]==old,6)
                route.saved[path]=old
        self.recheck()
    def recheck(self):
        if not self.present:
            w.need(not self.path.exists() and not self.path.is_symlink(),6);return
        login.trusted_path(self.path);w.need(w.stamp(self.path.stat())==self.mark,6)
        w.need(set(p.name for p in self.path.iterdir())=={'publication.json'},6)
        for p,old in self.saved.items():
            if p.parent==self.path:login.trusted_path(p)
            w.need(w.read_file(p,p==Path(self.profile['key']['path']),s.LIMIT)==old,6)

class Flow:
    def __init__(self,route,source,certificate):
        self.route=route;self.source=source;self.certificate=certificate
        self.phase='new';self.approval=None;self.body=None
        with tempfile.TemporaryDirectory(prefix='anka-enroll-client-') as td:
            p=Path(td).resolve()/'holder.pem';w.write_new(p,certificate)
            self.holder=ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT);self.holder.minimum_version=ssl.TLSVersion.TLSv1_2
            self.holder.load_verify_locations(cadata=route.route.checkpoint.saved[Path(route.profile['ca']['path'])][0].decode('ascii'))
            self.holder.load_cert_chain(str(p),str(source.directory/'machine.key'),password='')
        source.recheck();route.recheck()
    def request(self,action,body,proposal,context):
        proposal._check();self.route.recheck();wall,started=proposal._clock.spend()
        end=min(proposal._ceiling,wall+5)
        class Deadline:
            def left(inner):
                proposal._check();self.route.recheck();now,tick=proposal._clock.check()
                w.need(wall<=now<end and started<=tick<started+5,18)
                return min(proposal._clock.timeout(),end-now,started+5-tick)
        d=Deadline();p=self.route.profile;selection=self.route.route.selection
        q=dict(schema=1,selection=selection,nonce=secrets.token_hex(32),expires=end,action=action,body=body)
        with socket.create_connection((p['address'],p['port']),timeout=d.left()) as raw:
            raw.settimeout(d.left())
            with context.wrap_socket(raw,server_hostname=p['hostname']) as sock:
                w.need(w.digest(sock.getpeercert(binary_form=True))==selection['endpoint'],17)
                ep.write_frame(sock,d,q);reply=ep.read_frame(sock,d)
                sock.settimeout(d.left());w.need(sock.recv(1)==b'',17);d.left()
        ep.exact(reply,{'schema','selection','nonce','request_sha256','result','boot_authorized','live_admission'})
        w.need(type(reply['schema']) is int and reply['schema']==1 and reply['selection']==selection and
               reply['nonce']==q['nonce'] and reply['request_sha256']==ep.hash_value(q) and
               reply['boot_authorized'] is False and reply['live_admission'] is False,17)
        return reply['result']
    def authorize(self,proposal,view):
        w.need(self.phase=='new' and self.route.present,18);self.phase='authorizing'
        route=self.route.route;k=view['checkpoint'];w.need(k['version']<s.MAX and k['serial']<s.MAX,18)
        self.body=dict(intent=view['intent'],binding=view['binding'],serial=k['serial']+1,version=k['version']+1)
        permit={p.name:old[0].hex() for p,old in route.local_permit.files.items()}
        b=dict(self.body,until=view['until'],work=view['remaining_work'],permit=permit,
               certificate=self.certificate.decode('ascii'),bundle=view['bundle'],trust=route.ca.decode('ascii'),policy=route.policy.decode('ascii'))
        result=self.request('setup-authorize',b,proposal,self.route.context)
        ep.exact(result,{'status','version','serial','observed','until'})
        for key in ('version','serial','observed','until'):ep.uint(result[key])
        wall,_=proposal._clock.check()
        w.need(result['status']=='authorized' and result['version']==self.body['version'] and result['serial']==self.body['serial'] and
               k['observed']<=result['observed']<=wall<result['until']<=view['until'] and result['until']<=result['observed']+5,17)
        self.approval={key:result[key] for key in ('version','serial','observed','until')}
        proposal._ceiling=min(proposal._ceiling,result['until']);self.phase='authorized'
    def extension(self,outcome=0):
        w.need(self.phase in ('authorized','committed'),18)
        a=self.approval
        return b'SH116A1\0'+struct.pack('<5Q',a['version'],a['serial'],a['observed'],a['until'],outcome)
    def publish(self,proposal):
        w.need(self.phase=='authorized',18);self.phase='publishing'
        for action in ('reserve','commit'):
            view=proposal.inspect();wall,_=proposal._clock.check()
            observed=dict(self.body,peer=view['intent']['candidate']['credential'],observed=wall,
                          until=self.approval['until'],input_binding=view['intent']['candidate']['bundle'],journal=view['checkpoint']['journal'])
            w.need(self.request('observe',observed,proposal,self.route.context)=={'status':'observed'},17)
            result=self.request(action,self.body,proposal,self.holder)
            expected=dict(status='reserved' if action=='reserve' else 'committed',serial=self.body['serial'],version=self.body['version'])
            if action=='commit':expected['record']=self.body['intent']['candidate']
            # Whole reply equality rejects missing fields, substitutions and tails.
            w.need(type(result) is dict and s.encode(result)==s.encode(expected),17)
        self.phase='committed';proposal.inspect()
        # Cache evidence for exact recovery and measured readiness. It is not a
        # fresh boot grant; readiness must requery the selected provider.
        receipt=dict(schema=1,profile=PROFILE,selection=self.route.route.selection,body=self.body,
                     record=self.body['intent']['candidate'],journal=view['checkpoint']['journal'])
        inventory=dict(schema=1,profile='su116-enrollment-inventory-v1',record=receipt['record'],
                       receipt=w.digest(s.encode(receipt)),runtime=view['bundle']['runtime'],files=view['bundle']['files'])
        for name,value in ((RECEIPT,receipt),(INVENTORY,inventory)):
            self.source.clock.spend();self.source.recheck();w.write_new(self.source.directory/name,s.encode(value))
            w.sync_dir(self.source.directory);self.source.remember(name)
        proposal.inspect()

def inspect_saved(directory,value):
    """Offline shape only. Retained files never grant boot or resume mutation."""
    if not (directory/RECEIPT).exists():
        w.need(not (directory/INVENTORY).exists(),17);return
    receipt=ep.parse(w.read_file(directory/RECEIPT)[0]);ep.exact(receipt,{'schema','profile','selection','body','record','journal'})
    w.need(type(receipt['schema']) is int and receipt['schema']==1 and receipt['profile']==PROFILE,17)
    journal=ep.parse(w.read_file(directory/cp.JOURNAL)[0])
    w.need(receipt['selection']==journal['selection'] and receipt['body']==journal['body'] and
           receipt['journal']==w.digest(ep.canonical(journal)) and receipt['record']==journal['body']['intent']['candidate'] and
           receipt['record']['installation']==value['installation_id'],17)
    if (directory/INVENTORY).exists():
        inv=ep.parse(w.read_file(directory/INVENTORY)[0]);ep.exact(inv,{'schema','profile','record','receipt','runtime','files'})
        w.need(type(inv['schema']) is int and inv['schema']==1 and inv['profile']=='su116-enrollment-inventory-v1' and
               inv['record']==receipt['record'] and inv['receipt']==w.digest(ep.canonical(receipt)) and
               inv['runtime']==value['runtime_sha256'] and type(inv['files']) is list and len(inv['files'])<=64,17)
