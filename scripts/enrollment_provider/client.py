#!/usr/bin/env python3
"""Pinned, bounded EP110 mTLS client. No retry and no promotion to Anka boot authority."""
import argparse
import hashlib
import ipaddress
import os
from pathlib import Path
import secrets
import socket
import ssl
import sys
import tempfile
import time
from common import *
import stat

class Client:
    def __init__(self,address,hostname,selection,cert,key,ca,seconds=5):
        ipaddress.ip_address(address[0]);uint(address[1],1,65535)
        self.address=address;self.hostname=hostname;self.selection=parse(canonical(selection));self.seconds=seconds
        material=[private(x) for x in (cert,key,ca)]
        with tempfile.TemporaryDirectory(prefix='ep110-client-') as td:
            paths=[]
            for i,data in enumerate(material):
                p=Path(td)/str(i);p.write_bytes(data);p.chmod(0o600);paths.append(str(p))
            self.context=ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT);self.context.minimum_version=ssl.TLSVersion.TLSv1_2
            self.context.load_verify_locations(paths[2]);self.context.load_cert_chain(paths[0],paths[1],password='')
        self.peer=hashlib.sha256(ssl.PEM_cert_to_DER_cert(material[0].decode('ascii'))).hexdigest()
    def request(self,action,body,deadline=None):
        original=deadline or Deadline(self.seconds)
        d=Deadline(min(self.seconds,original.left()))
        q=dict(schema=1,selection=self.selection,nonce=secrets.token_hex(32),expires=int(time.time())+max(1,min(5,int(d.left()))),action=action,body=body)
        with socket.create_connection(self.address,timeout=d.left()) as raw:
            raw.settimeout(d.left())
            with self.context.wrap_socket(raw,server_hostname=self.hostname) as sock:
                need(hashlib.sha256(sock.getpeercert(binary_form=True)).hexdigest()==self.selection['endpoint'],'endpoint_pin')
                write_frame(sock,d,q);reply=read_frame(sock,d)
                sock.settimeout(d.left());need(sock.recv(1)==b'','reply_tail');d.left()
        exact(reply,{'schema','selection','nonce','request_sha256','result','boot_authorized','live_admission'})
        need(type(reply['schema']) is int and reply['schema']==1 and canonical(reply['selection'])==canonical(self.selection) and
             reply['nonce']==q['nonce'] and reply['request_sha256']==hash_value(q) and
             reply['boot_authorized'] is False and reply['live_admission'] is False,'reply_binding')
        original.left();need(int(time.time())<q['expires'],'deadline')
        need(type(reply['result']) is dict and type(reply['result'].get('status')) is str,'reply_shape')
        return reply['result']

def journal(path,value):
    """Durable immutable intent before any reservation IO. Never reopen an owner."""
    p=Path(path);parent=p.parent
    need(parent.is_absolute() and parent==parent.resolve(strict=True),'unsafe_journal')
    st=parent.stat();need(st.st_uid==os.getuid() and not st.st_mode&0o077,'unsafe_journal')
    raw=canonical(value);need(len(raw)<=LIMIT)
    fd=os.open(p,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
    try:
        offset=0
        while offset<len(raw):
            count=os.write(fd,raw[offset:]);need(count>0,'journal_write');offset+=count
        os.fsync(fd)
    finally:os.close(fd)
    fd=os.open(parent,os.O_RDONLY)
    try:os.fsync(fd)
    finally:os.close(fd)
    # A failure leaves the journal for read-only diagnosis, never overwrite/retry.
    need(private(str(p))==raw,'journal_changed')
    return p,raw

class Owner:
    """Non-retryable mutation attempt. Remote slot/budget and final clock checks also apply."""
    def __init__(self,client,intent_value,binding_value,serial,version,journal_path,seconds=30):
        intent(intent_value,client.selection);binding(binding_value);uint(serial,1);uint(version,1)
        self.client=client;self.body=dict(intent=intent_value,binding=binding_value,serial=serial,version=version)
        # Freeze caller-owned nested dictionaries before any network use.
        self.body=parse(canonical(self.body));self.deadline=Deadline(seconds);self.phase='open';self.work=2
        self.journal_path,self.journal_bytes=journal(journal_path,dict(schema=1,selection=client.selection,body=self.body))
        self.deadline.left()
    def step(self,action):
        need(self.work>0 and (action,self.phase) in (('reserve','open'),('commit','reserved')),'owner_closed')
        self.work-=1;self.phase='closed'
        need(private(str(self.journal_path))==self.journal_bytes,'journal_changed')
        result=self.client.request(action,self.body,self.deadline)
        if action=='reserve' and canonical(result)==canonical({'status':'reserved','serial':self.body['serial'],'version':self.body['version']}):
            self.phase='reserved'
        elif action=='commit':
            need(canonical(result)==canonical({'status':'committed','serial':self.body['serial'],'version':self.body['version'],'record':self.body['intent']['candidate']}),'commit_unknown')
        else:raise Refused('reservation_unknown')
        return result


def main(argv=None):
    from server import Parser,configuration
    try:
        p=Parser(description=__doc__)
        p.add_argument('--config',required=True);p.add_argument('--config-sha256',required=True)
        p.add_argument('--address',required=True);p.add_argument('--port',type=int,required=True);p.add_argument('--hostname',required=True)
        p.add_argument('--cert',required=True);p.add_argument('--key',required=True);p.add_argument('--ca',required=True)
        p.add_argument('--request',required=True)
        a=p.parse_args(argv);raw=private(a.config)
        need(hashlib.sha256(raw).hexdigest()==digest(a.config_sha256),'config_pin');c=configuration(parse(raw))
        request=parse(private(a.request));exact(request,{'action','body'})
        # Mutations use the non-retryable Owner API, not a shell command that can be replayed.
        need(request['action'] in ('grant','revoke','fence','query'),'owner_api_required')
        reply=Client((a.address,a.port),a.hostname,c['selection'],a.cert,a.key,a.ca).request(request['action'],request['body'])
        print(canonical({'result':reply,'production_registered':False,'boot_authorized':False,'live_admission':False}).decode())
        return int(reply['status']=='denied')
    except (Refused,OSError,ValueError):
        print('{"status":"unknown","reason":"request_failed","boot_authorized":false,"live_admission":false}');return 1

if __name__=='__main__':raise SystemExit(main())
