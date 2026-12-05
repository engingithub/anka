"""SU113 private supervised Python/Rust proposal dialogue; no public loader.

Only the compiled supervisor selects this entry. Stdin/stdout are private pipes;
no token, credential, grant or serialized approval is accepted from the caller.
"""
import math
import os
import select
import struct
import sys
import hosted as w
import issuance as s
import handoff
import local_permit
import checkpoint

PACKET=640
LIMIT=16384

def micros(value,ceil=False):
    w.need(type(value) in (float,int) and math.isfinite(value) and value>=0,18)
    n,d=value.as_integer_ratio() if type(value) is float else (value,1)
    result=(n*1000000+(d-1 if ceil else 0))//d
    w.need(0<=result<2**64,18);return result

def encode(view,nonce,sequence):
    w.need(type(nonce) is bytes and len(nonce)==32 and any(nonce) and type(sequence) is int and sequence in (1,2,3),18)
    c=view['config'];t=view['intent'];r=t['candidate'];b=view['binding']
    w.need(view['phase']=='open' and t['operation']=='enroll' and t['baseline'] is None and
           r['revision']==1 and r['platform']==1 and c['snapshot']==r['bundle'],18)
    words=(sequence,1,0,view['remaining_work'],micros(view['start']),micros(view['deadline']),
           micros(view['last_mono'],True),view['last_wall'],view['wallfloor'],view['until'],view['size'],
           c['age'],c['bytes'],r['revision'],r['platform'])
    w.need(all(type(v) is int and 0<=v<2**64 for v in words),18)
    digests=[c[k] for k in ('installation','bootstrap','issuer','provider','snapshot')]
    digests+=[t['transaction']]+[r[k] for k in ('trust','credential','policy','bundle','person')]
    digests+=[b[k] for k in ('nonce','owner','incarnation','query')]
    raw=b'SH113P1\0'+nonce+struct.pack('<15Q',*words)+b''.join(bytes.fromhex(s.hashed(d)) for d in digests)
    w.need(len(raw)==PACKET,18);return raw+local_permit.encode(view.get('local_permit'))+checkpoint.encode(view.get('checkpoint'))

class Channel:
    def __init__(self,source,sink,check):self.source=source;self.sink=sink;self.check=check
    def wait(self,fd,writing=False):
        while True:
            seconds=self.check()
            ready=select.select([] if writing else [fd],[fd] if writing else [],[],min(.05,seconds))
            if ready[1 if writing else 0]:return
    def take(self,size):
        data=bytearray()
        while len(data)<size:
            self.wait(self.source);part=os.read(self.source,size-len(data));w.need(part,18);data.extend(part)
        self.check();return bytes(data)
    def receive(self):
        size=struct.unpack('<I',self.take(4))[0];w.need(0<size<=LIMIT,18)
        return self.take(size)
    def send(self,raw):
        w.need(0<len(raw)<=LIMIT,18);data=memoryview(struct.pack('<I',len(raw))+raw)
        while data:
            self.wait(self.sink,True);n=os.write(self.sink,data);w.need(n>0,18);data=data[n:]
        self.check()
    def end(self):
        self.wait(self.source);w.need(os.read(self.source,1)==b'',18);self.check()

class Consumer:
    def __init__(self,nonce,source,sink):
        self.nonce=nonce;self.source=source;self.sink=sink;self.used=False;self.checked=False;self.permit_checked=False;self.checkpoint_checked=False;self.published=False
    def __call__(self,proposal):
        w.need(not self.used and type(proposal) is handoff.Proposal,18);self.used=True
        def check():
            w.need(not proposal._closed,18)
            proposal._check();w.need(proposal._clock.work>0,18)
            return proposal._clock.timeout()
        channel=Channel(self.source,self.sink,check)
        def receipt(reply,tag,packet,work):
            w.need(len(reply)==8+len(packet)+8 and reply[:8]==tag and reply[8:-8]==packet,18)
            remaining=struct.unpack('<Q',reply[-8:])[0]
            w.need(0<remaining<work,18)
            while proposal._clock.work>remaining:proposal._clock.spend()
        first_view=proposal.inspect();first=encode(first_view,self.nonce,1);channel.send(first)
        receipt(channel.receive(),b'SH113A1\0',first,first_view['remaining_work'])
        # Reinspect all actual inputs and live evidence after the private Rust import.
        second_view=proposal.inspect()
        flow=proposal._publication
        if flow is not None:
            proposal._frozen=second_view['checkpoint']
            flow.authorize(proposal,second_view);second_view=proposal.inspect()
        second=encode(second_view,self.nonce,2)+(flow.extension() if flow is not None else b'');channel.send(second)
        receipt(channel.receive(),b'SH116S1\0' if flow is not None else b'SH113C1\0',second,second_view['remaining_work'])
        if flow is not None:
            flow.publish(proposal);third_view=proposal.inspect()
            third=encode(third_view,self.nonce,3)+flow.extension(1);channel.send(third)
            receipt(channel.receive(),b'SH116C1\0',third,third_view['remaining_work'])
        channel.end();final=proposal.inspect();self.checked=True
        self.permit_checked='local_permit' in final;self.checkpoint_checked='checkpoint' in final;self.published=flow is not None and flow.phase=='committed'


def main():
    import time
    os.umask(0o077)
    limit=time.monotonic()+360
    def check():
        remaining=limit-time.monotonic();w.need(remaining>0,18);return remaining
    channel=Channel(sys.stdin.fileno(),sys.stdout.fileno(),check)
    try:
        raw=channel.receive();mode,*_=w.request(raw);w.need(mode==5,10)
    except Exception:return 1
    consumer=Consumer(raw[8:40],sys.stdin.fileno(),sys.stdout.fileno())
    w.HANDOFF_CONSUMER=consumer
    status,reason,fields=w.execute(raw)
    if status in (9,10,11,12) and not consumer.checked:status,reason,fields=0,18,bytes(96)
    # Only a fixed result report leaves the worker after the live lease is closed.
    channel.send(w.RMAGIC+raw+struct.pack('<2Q',status,reason)+fields)
    return 0
