#!/usr/bin/env python3
"""Generate BA155 paired assertions, with exact integer reference outcomes."""
import argparse
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
PREFIX='anka110_byte_access_'
FAMILIES=('routing','authority','effects','scan','copy','resources')
Y,N='st_yes()','st_no()'
MAX=(1<<64)-1
LIMIT=(1<<63)-1
def a(f,*args):return f+'('+','.join(map(str,args))+')'
def u(n):
    assert 0<=n<=MAX
    return a('st_u',int(n))
def b(x):return Y if x else N
def eq(x,y):return f'{x}={y}'
def no(e):return '¬('+e+')'
def make(f,defaults,kw):
    assert set(kw)<=set(defaults)
    defaults.update(kw)
    return a(f,*defaults.values())
def ident(o=1,g=2,p=3,c=4):return a('STIdentity',*(u(n) for n in (o,g,p,c)))
def view(i=ident(),lo=0,hi=8,pos=0,ro=N):return a('STView',i,u(lo),u(hi),u(pos),ro)
def sm(**kw):return make('SMAccess',dict(v=view(),i=ident(),e=u(8),auth=Y,live=Y,r=Y,w=Y,plain=Y),kw)
def anchor(**kw):return make('BAAnchor',dict(o=u(1),g=u(2),map=u(3),tag=u(4),offset=u(16),extent=u(8)),kw)
def access(**kw):return make('BAAccess',dict(s=sm(),h=anchor(),issued=Y,aliases=Y,owner=Y,atomic=Y,union=Y,fabric=Y,user=Y),kw)
def proof(k='BAEnforcedBytes',v=view(),h=anchor()):return a('BAProof',k,v,h)
def req(**kw):return make('BARequest',dict(binding='BAByteCheck',mode=u(2),operand=u(1),canonical=Y,constant=Y,once=Y,scalar=Y),kw)
def wr(n=128,**kw):return req(mode=u(3),operand=u(n),**kw)
def read(n):return a('BARead',u(n))
def written(n):return a('BAWritten',u(n),u(0))
def scan(p=0,d=False,f=False,n=0):return a('BAScan',a('SSScan',u(p),b(d),b(f)),u(n))
def word(*octets):return a('SBWord',u(int.from_bytes(bytes(octets),'little')))
def policy(d=100,q=10,r=20):return a('BAPolicy',u(d),u(q),u(r))
def usage(x=50,y=5,z=3,t=45):return a('BAUsage',u(x),u(y),u(z),u(t))
def shape_oracle(mode,n,canonical=True):
    return 'BADirectRead' if canonical and mode==2 and n==1 else 'BADirectWrite' if canonical and mode==3 and n<=255 else 'BALegacy'
def boundary_oracle(d,q,r,x,y,z,t,pending,enabled):
    if x>=d or q==0 or z==0 or z>r or y>q:return 'BAExhausted'
    if y==q:return 'BAYield' if z<r else 'BAExhausted'
    if pending and enabled:return 'BAEvent'
    return 'BAExhausted' if t==MAX else 'BAProceed'
def all_rows():
    rows={f:[] for f in FAMILIES}
    def pos(n,e):rows[f].append((n,e))
    def neg(n,e):pos(n,no(e))
    def route(r=req(),p=proof(),s=access()):return a('ba_route',r,p,s)
    f='routing'
    for m,ns in [(0,(0,1,8)),(1,(0,1,8)),(2,(0,1,2,MAX)),(3,(0,1,127,128,255,256,MAX)),(4,(1,16)),(5,(1,)),(MAX,(1,))]:
        for n in ns:
            pos(f'mode {m} argument {n}',eq(route(req(mode=u(m),operand=u(n))),shape_oracle(m,n)))
    for field,value in [('binding','BAOrdinary'),('binding','BABytePair'),('binding','BACursor'),('canonical',N),('constant',N),('once',N),('scalar',N)]:
        pos('not authorized '+field+' '+value,eq(route(req(**{field:value})),'BALegacy'))
    pos('no trusted proof',eq(route(p=proof('BAUnproved')),'BALegacy'))
    for r in ('BALegacy','BADirectRead','BADirectWrite'):
        pos('width '+r,eq(a('ba_width',r),u(r!='BALegacy')))
        pos('traps '+r,eq(a('ba_traps',r),u(r=='BALegacy')))
    f='authority'
    def ok(p=proof(),s=access(),w=N):return a('ba_direct_ok',p,s,w)
    pos('enforced byte read',ok())
    pos('enforced byte write',ok(w=Y))
    ro=view(ro=Y)
    seal=proof('BASealedRead',ro)
    readonly=access(s=sm(v=ro,w=N))
    pos('sealed read-only literal',ok(seal,readonly))
    neg('sealed cannot write',ok(seal,readonly,Y))
    neg('sealed cannot describe mutable view',ok(proof('BASealedRead')))
    neg('no proof kind',ok(proof('BAUnproved')))
    for field in ('issued','aliases','owner','atomic','union','fabric','user'):
        neg('missing current '+field,ok(s=access(**{field:N})))
    for field in ('auth','live','r','plain'):
        neg('read missing '+field,ok(s=access(s=sm(**{field:N}))))
    neg('write permission denied',ok(s=access(s=sm(w=N)),w=Y))
    pos('write-only permitted write',ok(s=access(s=sm(r=N)),w=Y))
    neg('write through readonly view',ok(proof(v=ro),access(s=sm(v=ro)),Y))
    for name,i in [('object',ident(o=9)),('generation',ident(g=9)),('process',ident(p=9)),('context',ident(c=9))]:
        neg('changed current '+name,ok(s=access(s=sm(i=i))))
        neg('different valid proof '+name,ok(p=proof(v=view(i=i))))
    for field in ('o','g','map','tag','offset','extent'):
        neg('changed anchor '+field,ok(s=access(h=anchor(**{field:u(9)}))))
    for field in ('o','g','map','tag'):
        h=anchor(**{field:u(0)})
        neg('zero anchor '+field,ok(proof(h=h),access(h=h)))
    h=anchor(offset=u(MAX),extent=u(8))
    neg('physical overflow',ok(proof(h=h),access(h=h)))
    neg('anchor extent differs from observed extent',ok(s=access(s=sm(e=u(9)))))
    for lo,hi,p in [(0,8,7),(0,8,8),(0,8,9),(2,8,1),(2,8,2),(0,9,0),(8,8,8),(0,8,MAX)]:
        v=view(lo=lo,hi=hi,pos=p)
        pos(f'geometry {lo}/{hi}/{p}',eq(ok(proof(v=v),access(s=sm(v=v))),b(lo<=p<hi<=8)))
    neg('proof cannot widen view',ok(proof(v=view(hi=7))))
    neg('proof cannot replace lower bound',ok(proof(v=view(lo=1))))
    pos('derived cursor same scope',ok(s=access(s=sm(v=view(pos=4)))))
    pos('raw read may accept tagged payload',a('ba_scalar_access',access(s=sm(plain=N)),N))
    pos('raw write may clear a tag',a('ba_scalar_access',access(s=sm(plain=N)),Y))
    neg('legacy rejects tagged read',a('ba_legacy_ok',access(s=sm(plain=N)),N))
    neg('legacy rejects tagged write',a('ba_legacy_ok',access(s=sm(plain=N)),Y))
    # Universal checks, independent of the example data.
    pos('all direct byte admissions imply TC134',
        '∀ p : BAProof . ∀ x : BAAccess . ∀ w : Bool . ba_direct_ok(p,x,w) → ba_legacy_ok(x,w)')
    f='effects'
    def fast(r=req(),s=access(),p=proof(),old=0):return a('ba_fast',r,p,s,u(old))
    def dispatch(r=req(),s=access(),p=proof(),old=0):return a('ba_dispatch',r,p,s,u(old))
    for n in (0,1,127,128,255,256,511,MAX):
        pos('unsigned read '+str(n),eq(fast(old=n),read(n&255)))
    for n in (0,1,127,128,255,256,MAX):
        pos('write '+str(n),eq(fast(wr(n)),written(n) if n<=255 else 'BARefused'))
    pos('wrapper mask before raw mode3',eq(fast(wr(511&255),old=2),written(255)))
    for label,s in [('tagged',access(s=sm(plain=N))),('expired',access(s=sm(live=N))),('foreign',access(s=sm(i=ident(p=9)))),('union inactive',access(union=N)),('fabric refused',access(fabric=N))]:
        for r in (req(),wr()):
            pos(label+' fault '+r,eq(dispatch(r,s),'BARefused'))
    pos('unproved read uses legacy',eq(dispatch(p=proof('BAUnproved'),old=255),read(255)))
    pos('unproved write uses legacy',eq(dispatch(wr(),p=proof('BAUnproved')),written(128)))
    pos('invalid proof epoch uses checked legacy',eq(dispatch(p=proof(h=anchor(tag=u(99))),old=128),read(128)))
    pos('invalid proof does not rescue denied access',eq(dispatch(s=access(s=sm(plain=N)),p=proof(h=anchor(tag=u(9)))),'BARefused'))
    def effect(r,query=2,old=7,new=7,t0=8,t1=8,commit=True,scalar=True):
        return a('ba_effect',r,u(2),u(query),u(old),u(new),u(t0),u(t1),b(commit),b(scalar))
    pos('write changes exact byte',effect(written(128),new=128))
    pos('neighbor unchanged',effect(written(128),query=3))
    neg('neighbor cannot change',effect(written(128),query=3,new=128))
    neg('write cannot clear kind tags',effect(written(128),new=128,t1=0))
    neg('read cannot add kind tags',effect(read(7),t1=9))
    pos('read has no memory effect',effect(read(255)))
    neg('read cannot write',effect(read(255),new=255))
    pos('fault has no commit or result',effect('BARefused',commit=False,scalar=False))
    neg('fault cannot publish scalar',effect('BARefused',commit=False))
    neg('fault cannot commit',effect('BARefused',scalar=False))
    neg('fault cannot mutate byte',effect('BARefused',new=0,commit=False,scalar=False))
    neg('fault cannot mutate tags',effect('BARefused',t1=0,commit=False,scalar=False))
    pos('union write matches legacy effect',a('ba_union_effect',written(128),u(1),u(2),u(2)))
    neg('union write may not omit required commit',a('ba_union_effect',written(128),u(1),u(2),u(1)))
    pos('union refusal unchanged',a('ba_union_effect','BARefused',u(1),u(2),u(1)))
    neg('union read cannot activate another member',a('ba_union_effect',read(1),u(1),u(2),u(2)))
    pos('universal direct outcome equivalence',
        '∀ r : BARequest . ∀ p : BAProof . ∀ x : BAAccess . ∀ old : BitVec64 . ba_refines(r,p,x,old)')
    f='scan'
    pos('empty entry still authentic',eq(a('ba_scan_start',access(s=sm(v=view(pos=8),r=N,plain=N)),Y),scan()))
    for field in ('auth','live'):
        pos('empty entry rejects '+field,eq(a('ba_scan_start',access(s=sm(**{field:N})),Y),scan(f=True)))
    pos('empty entry rejects out of bounds',eq(a('ba_scan_start',access(s=sm(v=view(pos=9))),Y),scan(f=True)))
    pos('entry rejects failed actual span check',eq(a('ba_scan_start',access(),N),scan(f=True)))
    def step(s=scan(),byte=65,bound=8,bounded=False,allowed=True):
        return a('ba_scan_step',s,u(byte),u(bound),b(bounded),b(allowed))
    pos('first byte',eq(step(),scan(1,n=1)))
    pos('zero byte counted',eq(step(byte=0),scan(d=True,n=1)))
    pos('high byte nonzero',eq(step(byte=255),scan(1,n=1)))
    pos('terminator after three',eq(step(scan(3,n=3),byte=0),scan(3,d=True,n=4)))
    pos('no reads after done',eq(step(scan(3,d=True,n=4)),scan(3,d=True,n=4)))
    pos('sticky failure',eq(step(scan(2,f=True,n=2)),scan(2,f=True,n=2)))
    pos('read revoked before terminator',eq(step(scan(2,n=2),byte=0,allowed=False),scan(2,f=True,n=2)))
    pos('bound zero no read',eq(step(bound=0,bounded=True,allowed=False),scan(d=True)))
    pos('no terminator at end faults',eq(step(scan(8,n=8),byte=0),scan(8,f=True,n=8)))
    pos('bounded limit success without read',eq(step(scan(8,n=8),bounded=True,allowed=False),scan(8,d=True,n=8)))
    pos('oversized signed profile count rejected',eq(step(bound=LIMIT+1),scan(f=True)))
    pos('counter cannot overflow',eq(step(scan(n=MAX)),scan(f=True,n=MAX)))
    pos('arbitrary large legitimate cursor',eq(step(scan(LIMIT-1,n=LIMIT-1),bound=LIMIT),scan(LIMIT,n=LIMIT)))
    for s,bd,allowed in [(scan(),0,False),(scan(),1,True),(scan(d=True),8,False),(scan(f=True),8,False),(scan(8,n=8),8,False),(scan(n=MAX),8,False)]:
        pos('read horizon '+s+' '+str(bd),eq(a('ba_scan_can_access',s,u(bd)),b(allowed)))
    pos('derived exact cursor',a('ba_scan_at',view(),scan(3,n=3),access(s=sm(v=view(pos=3)))))
    neg('wrong next byte',a('ba_scan_at',view(),scan(3,n=3),access(s=sm(v=view(pos=4)))))
    neg('wider view is not derivation',a('ba_scan_at',view(hi=4),scan(3,n=3),access(s=sm(v=view(pos=3)))))
    def complete(s,bytes,extent,bound,bounded):return a('ba_scan_complete',s,bytes,u(extent),u(bound),b(bounded))
    pos('strlen actual first nul',complete(scan(2,d=True,n=3),word(65,255,0,7),4,4,False))
    neg('strlen claims later nul',complete(scan(3,d=True,n=4),word(65,0,255,0),4,4,False))
    neg('strlen must count terminator',complete(scan(2,d=True,n=2),word(65,255,0,7),4,4,False))
    pos('strnlen ends at bound',complete(scan(2,d=True,n=2),word(65,255,0,7),4,2,True))
    neg('strnlen may not inspect after bound',complete(scan(2,d=True,n=3),word(65,255,0,7),4,2,True))
    pos('strnlen zero bound',complete(scan(d=True),word(65),1,0,True))
    f='copy'
    src=sm(); dst=sm(v=view(pos=2)); separate=sm(v=view(i=ident(o=9)),i=ident(o=9))
    def entry(s=src,d=dst,n=4,m=True,c=True):return a('ba_copy_entry',s,d,u(n),b(m),b(c))
    pos('overlap move accepted',entry())
    neg('overlap memcpy refused',entry(m=False))
    pos('separate memcpy',entry(d=separate,m=False))
    neg('destination tag before any write',entry(d=sm(v=view(pos=2),plain=N)))
    neg('source tag before any read',entry(s=sm(plain=N)))
    neg('custody missing',entry(c=False))
    neg('full destination not admitted',entry(n=7))
    pos('zero span at one past still valid',entry(s=sm(v=view(pos=8),r=N,plain=N),d=sm(v=view(pos=8),w=N,plain=N),n=0,m=False))
    neg('zero count forged rejected',entry(s=sm(auth=N),n=0))
    for i in range(4):
        pos('backward offset '+str(i),eq(a('ba_copy_offset',view(),view(pos=2),u(4),u(i)),u(3-i)))
        pos('forward offset '+str(i),eq(a('ba_copy_offset',view(pos=2),view(),u(4),u(i)),u(i)))
    def copystep(c=0,readpos=3,writepos=5,rd=Y,wt=Y,move=Y):
        return a('ba_copy_step',src,dst,u(4),u(c),move,Y,
                 access(s=sm(v=view(pos=readpos),r=rd)),access(s=sm(v=view(pos=writepos),w=wt)))
    pos('backward first exact',copystep())
    pos('backward second exact',copystep(1,2,4))
    neg('incorrect forward read on overlap',copystep(readpos=0))
    neg('incorrect forward write on overlap',copystep(writepos=2))
    neg('revoked read',copystep(rd=N))
    neg('revoked write',copystep(wt=N))
    neg('overlap not copy',copystep(move=N))
    neg('no step after completion',copystep(4,0,2))
    for i,rd,wt in [(0,1,1),(1,1,0),(1,0,1),(2,1,1),(4,1,1)]:
        pos(f'commit progress {i}/{rd}/{wt}',eq(a('ba_copy_progress',u(4),u(i),b(rd),b(wt)),u(i+(i<4 and rd and wt))))
    before=word(1,2,3,4,5,6,7,8)
    def effect(after,completed):return a('ba_copy_effect',src,dst,before,before,after,u(4),u(completed))
    pos('entry failure no changed bytes',effect(before,0))
    pos('backward committed suffix',effect(word(1,2,3,4,3,4,7,8),2))
    neg('backward partial not rolled back',effect(before,2))
    pos('all writes correct',effect(word(1,2,1,2,3,4,7,8),4))
    neg('copy may not alter neighbor',effect(word(1,2,1,2,3,4,0,8),4))
    pos('explicit zero writes permitted',a('ba_explicit',u(0),u(0),N))
    pos('explicit full ordered writes',a('ba_explicit',u(4),u(4),Y))
    neg('explicit missing writes',a('ba_explicit',u(4),u(3),Y))
    neg('explicit optimization drops ordered effects',a('ba_explicit',u(4),u(4),N))
    f='resources'
    def bound(p=policy(),s=usage(),pend=False,enable=True):return a('ba_boundary',p,s,b(pend),b(enable))
    pos('available configured budget',eq(bound(),'BAProceed'))
    for label,p,s,pe,en in [
        ('dispatch exhausted',policy(),usage(x=100),False,True),
        ('zero dispatch',policy(d=0),usage(x=0),False,True),
        ('quantum zero',policy(q=0),usage(y=0),False,True),
        ('over quantum',policy(),usage(y=11),False,True),
        ('round zero',policy(),usage(z=0),False,True),
        ('round over',policy(),usage(z=21),False,True),
        ('round final full slice',policy(),usage(y=10,z=20),False,True),
        ('round final partial slice',policy(),usage(z=20),False,True),
        ('slice full',policy(),usage(y=10),False,True),
        ('pending event',policy(),usage(),True,True),
        ('masked pending',policy(),usage(),True,False),
        ('retired counter cannot wrap',policy(),usage(t=MAX),False,True),
        ('maximum dispatch',policy(d=MAX),usage(x=MAX),False,True),
        ('enlarged quantum',policy(q=11),usage(y=10),False,True),
        ('enlarged dispatch',policy(d=101),usage(x=100),False,True),
        ('enlarged rounds',policy(r=21),usage(y=10,z=20),False,True)]:
        result={'slice full':'BAYield','pending event':'BAEvent','masked pending':'BAProceed','round final partial slice':'BAProceed','enlarged quantum':'BAProceed','enlarged dispatch':'BAProceed','enlarged rounds':'BAYield'}.get(label,'BAExhausted')
        pos(label,eq(bound(p,s,pe,en),result))
    def attempt(p=policy(),s=usage(),pend=False,enable=True,commit=True):return a('ba_attempt',p,s,b(pend),b(enable),b(commit))
    pos('successful direct instruction counted',eq(attempt(),usage(51,6,3,46)))
    pos('fault attempt not retired',eq(attempt(commit=False),usage(51,6,3,45)))
    pos('event before access no progress',eq(attempt(pend=True),usage()))
    pos('full slice waits',eq(attempt(s=usage(y=10)),usage(y=10)))
    pos('exhaustion before access',eq(attempt(s=usage(x=100)),usage(x=100)))
    pos('exact last dispatch',eq(attempt(s=usage(x=99)),usage(100,6,3,46)))
    pos('resume next round',eq(a('ba_resume',policy(),usage(y=10),N,Y),usage(y=0,z=4)))
    pos('resume cannot ignore limit',eq(a('ba_resume',policy(),usage(y=10,z=20),N,Y),usage(y=10,z=20)))
    for used,n,limit,e,ne,el in [(0,0,0,0,0,0),(5,5,10,1,1,2),(5,6,10,1,1,2),(5,5,10,2,1,2),(MAX,1,MAX,0,0,0),(0,0,0,MAX,1,MAX),(MAX,0,MAX,MAX,0,MAX),(7,1,6,0,0,0)]:
        pos(f'metadata {used}/{n}/{limit}/{e}/{ne}/{el}',eq(a('ba_metadata_room',*(u(i) for i in (used,n,limit,e,ne,el))),b(used+n<=limit and e+ne<=el)))
    return rows
def render(f,rows,hostile=False):
    return f'// BA155 {f}; generated, formal only.\nimport "{PREFIX}{f}_core.kleis"\n\n'+'\n'.join(
        f'example "{("FALSE-" if hostile else "")}BA155 {f} {i:03d}: {n}" {{\n    assert({no(e) if hostile else e})\n}}\n' for i,(n,e) in enumerate(rows,1))
def main():
    parser=argparse.ArgumentParser();parser.add_argument('--check',action='store_true');args=parser.parse_args()
    for f,rows in all_rows().items():
        assert rows and len({n for n,e in rows})==len(rows) and len({e for n,e in rows})==len(rows),f
        for hostile in (False,True):
            p=ROOT/'theories'/(PREFIX+f+('_false_witnesses' if hostile else '')+'.kleis')
            contents=render(f,rows,hostile)
            if args.check:
                if p.read_text()!=contents:raise SystemExit('stale '+str(p))
            else:p.write_text(contents)
        print(f'{f}: {len(rows)} positive / {len(rows)} hostile',flush=True)
if __name__=='__main__':main()
