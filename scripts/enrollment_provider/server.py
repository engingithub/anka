#!/usr/bin/env python3
"""EP110 reference authority service. Not registered as a production Anka supplier."""
import argparse
import fcntl
import hashlib
import ipaddress
import os
from pathlib import Path
import signal
import socket
import ssl
import sqlite3
import sys
import time
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common import *
from store import Store



def envelope(q,selection,now):
    exact(q,{'schema','selection','nonce','expires','action','body'})
    need(type(q['schema']) is int and q['schema']==1 and canonical(q['selection'])==canonical(selection),'selection_changed')
    digest(q['nonce']);uint(q['expires'],now+1,now+5)
    need(q['action'] in ('grant','revoke','observe','reserve','commit','fence','query','checkpoint','setup-authorize','boot-grant','boot-migrate','boot-inspect','boot-reserve','boot-consume','boot-current'))
    need(type(q['body']) is dict)

class Server:
    def __init__(self,store,context,address=('127.0.0.1',0),limit=4096):
        self.store=store;self.context=context;self.limit=uint(limit,1,4096);self.stopped=False
        # Literal addresses avoid unbounded resolver work in the trusted transport.
        ipaddress.ip_address(address[0])
        self.listener=socket.socket(socket.AF_INET6 if ':' in address[0] else socket.AF_INET)
        self.listener.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1)
        self.listener.bind(address);self.listener.listen(8);self.listener.settimeout(.2)
        self.address=self.listener.getsockname()[:2]
    def close(self):self.stopped=True;self.listener.close()
    def once(self,raw):
        deadline=Deadline(5)
        with raw:
            raw.settimeout(deadline.left())
            with self.context.wrap_socket(raw,server_side=True) as sock:
                peer=hashlib.sha256(sock.getpeercert(binary_form=True)).hexdigest()
                q=read_frame(sock,deadline);deadline.left();now=int(time.time())
                envelope(q,self.store.config['selection'],now)
                try:
                    evidence=None
                    if q['action']=='setup-authorize':
                        import live_authority
                        evidence=live_authority.verify(q,peer,self.store.config)
                    answer=self.store.apply(q,peer,evidence=evidence)
                except Refused as e:answer={'status':'denied','reason':str(e)}
                # No second frame dispatch: one connection, one effect, one reply.
                deadline.left();late=int(time.time());need(now<=late<q['expires'],'deadline')
                if q['action'] in ('boot-reserve','boot-consume','boot-current','boot-inspect') and answer['status']!='denied':
                    import boot_authority
                    b,g=boot_authority.current(self.store.load(),peer,late)
                    if q['action']!='boot-inspect':need(b['slot'] and late<b['slot']['until'],'deadline')
                if q['action'] in ('reserve','commit') and answer['status'] in ('reserved','committed'):
                    state=self.store.load();need(state['grant']['active'] and late<state['grant']['until'] and
                        state['observation'] is not None and late<state['observation']['until'],'disclosure_expired')
                reply=dict(schema=1,selection=self.store.config['selection'],nonce=q['nonce'],
                           request_sha256=hash_value(q),result=answer,boot_authorized=False,live_admission=False)
                self.store.boundary('before_reply');write_frame(sock,deadline,reply)
    def serve(self):
        remaining=self.limit
        while remaining and not self.stopped and not self.store.poisoned:
            try:raw,_=self.listener.accept()
            except socket.timeout:continue
            except OSError:
                if self.stopped:break
                raise
            remaining-=1  # TLS failures and malformed traffic also spend a slot.
            try:self.once(raw)
            except (Refused,OSError,ValueError,ssl.SSLError):pass
        self.close()


def tls_context(cert,key,ca):
    # Launcher paths are canonical, private, bounded regular files. TLS reads frozen copies.
    import tempfile
    material=[private(x) for x in (cert,key,ca)]
    with tempfile.TemporaryDirectory(prefix='ep110-tls-') as td:
        paths=[]
        for i,data in enumerate(material):
            p=Path(td)/str(i);p.write_bytes(data);p.chmod(0o600);paths.append(str(p))
        c=ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER);c.minimum_version=ssl.TLSVersion.TLSv1_2
        c.verify_mode=ssl.CERT_REQUIRED;c.load_cert_chain(paths[0],paths[1],password='');c.load_verify_locations(paths[2])
    return c,hashlib.sha256(ssl.PEM_cert_to_DER_cert(material[0].decode('ascii'))).hexdigest()

class Parser(argparse.ArgumentParser):
    def error(self,message):raise Refused('arguments_rejected')

def main(argv=None):
    os.umask(0o077);store=None;service=None;lock=None
    try:
        parser=Parser(description=__doc__)
        parser.add_argument('action',choices=('init','serve'))
        parser.add_argument('--config',required=True);parser.add_argument('--config-sha256',required=True)
        parser.add_argument('--database',required=True)
        parser.add_argument('--cert');parser.add_argument('--key');parser.add_argument('--ca')
        parser.add_argument('--listen',default='127.0.0.1');parser.add_argument('--port',type=int,default=0)
        parser.add_argument('--connections',type=int,default=4096)
        args=parser.parse_args(argv)
        raw=private(args.config);need(hashlib.sha256(raw).hexdigest()==digest(args.config_sha256),'config_pin')
        cfg=configuration(parse(raw))
        # Lock the private directory, without creating a lock file beside an unvalidated path.
        parent=Path(args.database).parent;need(parent.is_absolute() and parent==parent.resolve(strict=True),'unsafe_store')
        st=parent.stat();need(st.st_uid==os.getuid() and not st.st_mode&0o077,'unsafe_store')
        lock=os.open(parent,os.O_RDONLY);fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        store=Store(args.database,cfg,create=args.action=='init')
        if args.action=='init':print('{"status":"initialized","production_registered":false}');return 0
        need(args.cert and args.key and args.ca,'tls_required');uint(args.port,0,65535)
        ctx,pin=tls_context(args.cert,args.key,args.ca);need(pin==cfg['selection']['endpoint'],'endpoint_pin')
        store.startup();service=Server(store,ctx,(args.listen,args.port),args.connections)
        def stop(*_):service.close()
        signal.signal(signal.SIGTERM,stop);signal.signal(signal.SIGINT,stop)
        print(canonical({'status':'listening','port':service.address[1],'production_registered':False}).decode(),flush=True)
        service.serve();return 0
    except (Refused,OSError,ValueError,sqlite3.Error) as e:
        print('{"status":"denied","reason":"provider_failed","production_registered":false}',file=sys.stderr);return 1
    finally:
        if service:service.close()
        if store:store.close()
        if lock is not None:os.close(lock)

if __name__=='__main__':raise SystemExit(main())
