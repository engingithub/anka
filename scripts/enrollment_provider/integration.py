"""EP110 supervised acceptance adapter. No production registration or boot grant.

Loaded exclusively from sources embedded in the Rust executable. A caller's
pinned acceptance manifest selects a disposable, loopback provider installation.
"""
import copy
import ipaddress
import signal
import struct
import subprocess
import sys
import time
from common import *
from client import Client, Owner
import verifier

OBSERVER=None  # Filled only by the embedded bootstrap, never by input JSON.
QMAGIC=b'EP110Q2\0'
RMAGIC=b'EP110R2\0'
PAYLOAD=296


def request(raw):
    need(80<=len(raw)<=10000 and raw[:8]==QMAGIC)
    nonce,pin=raw[8:40],raw[40:72]
    need(any(nonce) and any(pin));offset=72;paths=[]
    for _ in range(2):
        need(offset+4<=len(raw));n=int.from_bytes(raw[offset:offset+4],'little');offset+=4
        need(0<n<=4096 and offset+n<=len(raw))
        path=os.fsdecode(raw[offset:offset+n]);offset+=n
        need(os.path.isabs(path) and '\0' not in path);paths.append(path)
    need(offset==len(raw));return paths[0],pin.hex(),paths[1]


class Inputs:
    def __init__(self):self.files={}
    def read(self,path):
        raw=private(path);s=os.stat(path,follow_symlinks=False)
        stamp=(s.st_dev,s.st_ino,s.st_mode,s.st_uid,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
        old=self.files.get(path);need(old is None or old==(stamp,raw),'input_changed')
        self.files[path]=(stamp,raw);return raw
    def check(self):
        for path in list(self.files):self.read(path)


def load(path,pin,runtime):
    inputs=Inputs();raw=inputs.read(path);need(hashlib.sha256(raw).hexdigest()==pin)
    m=parse(raw)
    exact(m,{'schema','profile','action','runtime','python','provider_config','provider_sha256','address','port','hostname','parameters'})
    need(type(m['schema']) is int and m['schema']==1 and m['profile']=='ep110-local-acceptance-v1')
    need(m['runtime']==runtime and str(Path(sys.executable).resolve())==m['python'])
    need(m['action'] in ('publish','query'))
    need(m['address'] in ('127.0.0.1','::1') and m['hostname']=='localhost');uint(m['port'],1024,65535)
    raw=inputs.read(m['provider_config']);need(hashlib.sha256(raw).hexdigest()==digest(m['provider_sha256']))
    cfg=configuration(parse(raw))
    return m,cfg,inputs


def tls(m,cfg,inputs,paths):
    exact(paths,{'cert','key','ca'})
    for path in paths.values():inputs.read(path)
    return Client((m['address'],m['port']),m['hostname'],cfg['selection'],paths['cert'],paths['key'],paths['ca'])


def supervised(q,deadline):
    # Descendants stay in Rust capture's process group. A timeout kills the whole
    # acceptance worker group, so neither crypto nor observation escapes cleanup.
    need(OBSERVER is not None and os.getpgrp()==os.getpid(),'supervision_required')
    child=None
    try:
        raw=canonical(q);need(len(raw)<=LIMIT)
        child=subprocess.Popen(OBSERVER,stdin=subprocess.PIPE,stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,env={'PATH':'/usr/bin:/bin:/usr/sbin:/sbin'},close_fds=True)
        output,_=child.communicate(raw,timeout=deadline.left());deadline.left()
        need(child.returncode==0 and len(output)<=1024)
        result=parse(output);exact(result,{'input_binding','journal','serial','request_sha256'})
        for k in ('input_binding','journal','request_sha256'):digest(result[k])
        uint(result['serial'],1);need(result['request_sha256']==hash_value(q));return result
    except subprocess.TimeoutExpired:
        os.killpg(os.getpgrp(),signal.SIGKILL)
        raise
    finally:
        if child is not None:
            if child.poll() is None:child.kill()
            child.communicate()


def execute(raw):
    path,pin,runtime=request(raw);m,cfg,inputs=load(path,pin,runtime)
    p=m['parameters'];d=Deadline(25)
    if m['action']=='publish':
        exact(p,{'candidate','candidate_sha256','caller','verifier','binding','serial','version','until','journal'})
        candidate_raw=inputs.read(p['candidate']);need(hashlib.sha256(candidate_raw).hexdigest()==digest(p['candidate_sha256']))
        # IE110's existing parser accepts its own bounded JSON candidate format.
        import enrollment, readiness, preflight
        q=b'IE110Q1\0'+bytes(64)+bytes.fromhex(p['candidate_sha256'])+bytes(32)
        for value in (p['candidate'],runtime):
            b=os.fsencode(value);q+=len(b).to_bytes(4,'little')+b
        value=enrollment.load(enrollment.request(q),readiness,preflight)
        t={k:value[0][k] for k in ('operation','transaction','provider','baseline','candidate')}
        intent(t,cfg['selection']);binding(p['binding']);uint(p['serial'],1);uint(p['version'],1);uint(p['until'],1)
        caller=tls(m,cfg,inputs,p['caller']);observer=tls(m,cfg,inputs,p['verifier'])
        need(caller.peer==t['candidate']['credential'] and observer.peer==cfg['verifier'],'role_binding')
        owner=Owner(caller,t,p['binding'],p['serial'],p['version'],p['journal'],seconds=min(25,d.left()))
        verifier.supervised=supervised
        try:
            for action in ('reserve','commit'):
                inputs.check();owner.deadline.left()
                verifier.publish(observer,p['candidate'],p['candidate_sha256'],runtime,t,p['binding'],caller.peer,
                    p['version'],p['until'],owner.journal_path,owner.deadline)
                inputs.check();owner.deadline.left();result=owner.step(action)
            inputs.check();d.left()
            need(result['record']==t['candidate']);return 1,p['serial'],p['version'],t['candidate']
        finally:owner.phase='closed'
    exact(p,{'journal','reader','reader_binding','version'})
    j=parse(inputs.read(p['journal']));exact(j,{'schema','selection','body'})
    need(type(j['schema']) is int and j['schema']==1 and canonical(j['selection'])==canonical(cfg['selection']))
    b=j['body'];exact(b,{'intent','binding','serial','version'})
    intent(b['intent'],cfg['selection']);binding(b['binding']);uint(b['serial'],1);uint(b['version'],1)
    binding(p['reader_binding']);uint(p['version'],1)
    reader=tls(m,cfg,inputs,p['reader']);need(reader.peer==cfg['reader'])
    body=dict(intent=b['intent'],binding=b['binding'],serial=b['serial'],reader=p['reader_binding'],version=p['version'])
    inputs.check();result=reader.request('query',body,d);inputs.check();d.left()
    status={'committed':1,'uncommitted':2,'unknown':3}.get(result.get('status'))
    need(status is not None and canonical(result)==canonical(dict(status=result['status'],serial=b['serial'],version=p['version'])))
    return status,b['serial'],p['version'],b['intent']['candidate'] if status==1 else None


def reply(raw,result):
    status,serial,version,r=result
    payload=struct.pack('<3Q',status,serial,version)
    if r is None:payload+=bytes(272)
    else:
        record(r);payload+=struct.pack('<2Q',r['revision'],r['platform'])
        payload+=b''.join(bytes.fromhex(r[k]) for k in ('installation','root','issuer','trust','credential','policy','bundle','person'))
    need(len(payload)==PAYLOAD);return RMAGIC+raw+payload


def main():
    raw=sys.stdin.buffer.read(10001)
    try:request(raw)
    except Exception:return 1
    try:
        need(os.getpgrp()==os.getpid(),'supervision_required')
        result=execute(raw)
    except Exception:result=(0,0,0,None)
    sys.stdout.buffer.write(reply(raw,result));return 0
