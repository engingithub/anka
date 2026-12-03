#!/usr/bin/env python3
"""Acceptance fixture only. No fault switches exist in the production service CLI."""
import fcntl
import os
from pathlib import Path
import sys
import threading
from common import *
from store import Store
from server import Server, tls_context


def main():
    os.umask(0o077)
    raw=sys.stdin.buffer.readline(LIMIT+2);need(raw.endswith(b'\n'));q=parse(raw[:-1])
    exact(q,{'database','config','cert','key','ca','drop_transaction'})
    cfg=configuration(parse(private(q['config'])))
    fault=q['drop_transaction']
    if fault is not None:digest(fault)
    parent=Path(q['database']).parent
    need(parent.is_absolute() and parent==parent.resolve() and not parent.stat().st_mode&0o077)
    lock=os.open(parent,os.O_RDONLY);fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    class FaultStore(Store):
        def boundary(self,name):
            if fault is not None and name=='before_reply':
                s=self.load()
                if s['slot'] and s['slot']['status']=='committed' and s['last']['transaction']==fault:
                    os._exit(73)  # durable effect, no reply; test-only process crash
    store=FaultStore(q['database'],cfg);store.startup()
    context,pin=tls_context(q['cert'],q['key'],q['ca']);need(pin==cfg['selection']['endpoint'])
    server=Server(store,context)
    def parent_pipe():
        sys.stdin.buffer.read(1)
        server.close()  # parent death closes pipe; never leave an orphan fixture
    threading.Thread(target=parent_pipe,daemon=True).start()
    print(canonical({'port':server.address[1]}).decode(),flush=True)
    try:server.serve()
    finally:server.close();store.close();os.close(lock)
    return 0

if __name__=='__main__':
    try:raise SystemExit(main())
    except Exception:raise SystemExit(1)
