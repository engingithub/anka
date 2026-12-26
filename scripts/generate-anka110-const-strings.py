#!/usr/bin/env python3
"""Render exact pairs for TC159. No solver or compiler is invoked here."""
import argparse
import json
from pathlib import Path
from itertools import product
ROOT=Path(__file__).resolve().parents[1]
PREFIX='anka110_const_strings_'
FAMILIES=('interfaces','qualifiers','calls','access','scanning','effects','cranelift','resources','pointers','records')
MAX=2**64-1
HIGH=2**63
def call(name,*args): return name+'('+','.join(map(str,args))+')'
def u(x): return call('cf_u',x)
def b(x): return 'cf_yes()' if x else 'cf_no()'
def v(x): return call('st_u',x)
def t(x): return 'st_yes()' if x else 'st_no()'
def vec(name,*xs): return call(name,*map(u,xs))
def word(x): return call('SBWord',v(x))
def neg(x): return '¬('+x+')'
def ident(obj=1,g=2): return call('STIdentity',*map(v,(obj,g,3,4)))
def view(obj=1,pos=0,end=8,ro=False):
    return call('STView',ident(obj),v(0),v(end),v(pos),t(ro))
def acc(obj=1,pos=0,end=8,ro=False,auth=True,live=True,read=True,write=True,plain=True,g=2):
    return call('SMAccess',view(obj,pos,end,ro),ident(obj,g),v(8),*map(t,(auth,live,read,write,plain)))
def api(): return json.loads((ROOT/'docs/CONST_STRINGS_API.json').read_text())

def cases():
    rows={f:[] for f in FAMILIES}
    def add(label,x,y=True):
        claim=(x if y else neg(x)) if isinstance(y,bool) else x+'='+y
        rows[f].append(('TC159-'+f+'-'+label,claim))
    f='interfaces'
    for row in api():
        tag='CSI'+row['tag']
        name=row['name']
        seq=[row['result']]+row['params']
        def sig(seq):
            return call('CSISig',*['CSI'+s for s in seq+['Absent']*(5-len(seq))])
        expected=sig(seq)
        add(name,call('csi_proto',tag),expected)
        add(name+'-arity',call('csi_arity',call('csi_proto',tag)),u(len(seq)-1))
        add(name+'-fixed',call('csi_declarations',tag,expected,expected,b(1)))
        add(name+'-variadic',call('csi_declarations',tag,expected,expected,b(0)),False)
        for i,ty in enumerate(seq):
            bad=seq.copy()
            bad[i]={'CChar':'Char','Char':'CChar','Int':'Size','Size':'Int',
                    'CMem':'Mem','Mem':'CMem','State':'Char'}[ty]
            add(name+'-mismatch-'+str(i),call('csi_declarations',tag,expected,sig(bad),b(1)),False)
            add(name+'-both-wrong-'+str(i),call('csi_declarations',tag,sig(bad),sig(bad),b(1)),False)
    for k,ty in [('Size','TDInteger(TDULong)'),('Int','TDInteger(TDInt)'),
                 ('State','TDPointer(TDPointer(TDInteger(TDChar)))'),
                 ('CChar','TDPointer(TDQualified(TDInteger(TDChar),cf_u(1)))'),
                 ('CMem','TDPointer(TDQualified(TDVoid,cf_u(1)))')]:
        add('td-'+k,call('csi_type','CSI'+k),ty)

    f='qualifiers'
    char='TDInteger(TDChar)'
    for x,y,a,d in product((char,'TDVoid','TDInteger(TDInt)'),(char,'TDVoid'),range(4),range(4)):
        src=call('td_qualify',x,u(a))
        dst=call('td_qualify',y,u(d))
        add('cv-'+str(len(rows[f])),call('csi_arg',src,dst),(x==y or 'TDVoid' in (x,y)) and (a&d)==a)
    for i,(src,dest,ok) in enumerate([
        (char,'CChar',True),('TDQualified(TDInteger(TDChar),cf_u(1))','Char',False),
        ('TDQualified(TDInteger(TDChar),cf_u(1))','CChar',True),
        ('TDQualified(TDInteger(TDChar),cf_u(1))','CMem',True),
        ('TDQualified(TDInteger(TDChar),cf_u(1))','Mem',False),
        ('TDQualified(TDInteger(TDChar),cf_u(3))','CChar',False),
        ('TDPointer(TDInteger(TDChar))','State',True),
        ('TDPointer(TDQualified(TDInteger(TDChar),cf_u(1)))','State',False),
        ('TDQualified(TDPointer(TDInteger(TDChar)),cf_u(1))','State',False),
        ('TDQualified(TDVoid,cf_u(4))','CMem',False)]):
        add('fixed-'+str(i),call('csi_fixed',src,'CSI'+dest),ok)
    for name,cv,generic in product(('Chr','RChr','StrStr','PBrk','MemChr','CaseStr','Dup','Tok'),(0,1),(0,1)):
        base='Mem' if name=='MemChr' else 'Char'
        const=cv and generic and name not in ('CaseStr','Dup','Tok')
        add(name+str(cv)+str(generic),call('csi_result','CSI'+name,b(cv),b(generic)),'CSI'+('C' if const else '')+base)

    for i,(r,a) in enumerate([('Size','CChar'),('Int','Char'),('Size','Char'),('Int','CChar')]):
        declaration=call('csi_one','CSI'+r,'CSI'+a)
        add('gettext-'+str(i),call('csi_gettext',declaration,'TDQualified(TDInteger(TDChar),cf_u(1))'),i==0)
        for cv in (0,1):
            src=call('td_qualify',char,u(cv))
            add('diagnostic-%d-%d'%(i,cv),call('csi_source_length',declaration,src),cv==0 or a=='CChar')

    f='calls'
    keys=vec('CSIKeys',1,2,3,4,5)
    for i in range(5):
        for bad in (0,1+(i+1)%5):
            xs=[1,2,3,4,5]
            xs[i]=bad
            add('keys-%d-%d'%(i,bad),call('csi_keys',vec('CSIKeys',*xs)),False)
    integer='CAInteger(TDInt)'
    size='CAInteger(TDULong)'
    def data(i): return call('CAData',u(i))
    def fill(a,j=1,z='CAVoid'): return call('CAFill',a,u(j),z)
    def sig(ret=size,arg=data(2),n=1,va=False):
        return call('CASignature',ret,u(n),b(va),fill(arg))
    for i,s in enumerate((sig(),sig(integer),sig('CAInteger(TDUInt)'),sig(arg=data(1)),
                           sig(arg=data(4)),sig(arg='CACode(cf_u(2))'),sig(n=0),sig(n=2),sig(va=True))):
        add('signature-'+str(i),call('csi_signature','CSILen',keys,s,u(4)),i==0)
        add('provider-'+str(i),call('csi_link','CSILen',keys,sig(),s,fill(data(2)),u(1),u(4)),i==0)
    for i,z in enumerate([size,integer,'CAInteger(TDULongLong)',data(1)]):
        p=fill(data(4),2,z)
        s=call('CASignature',integer,u(3),b(0),p)
        add('memcmp-'+str(i),call('csi_link','CSIMemCmp',keys,s,s,p,u(3),u(3)),i==0)
    for i,(actual,n,lim) in enumerate([(data(2),1,1),(data(1),1,1),(integer,1,1),(data(2),0,1),(data(2),2,2),(data(2),1,0)]):
        add('packet-'+str(i),call('csi_link','CSILen',keys,sig(),sig(),fill(actual),u(n),u(lim)),i==0)
    control=vec('CAControl',40,99,1)
    binding=call('IFBinding',vec('IFLocal',1,7),u(1))
    target=call('IFTarget',binding,*map(u,(9,1,4,2,16,11,12)))
    code=vec('CACodeValue',9,1,4,2,11,12)
    def transfer(value=code,actual=sig(),flags=(1,)*6,depth=4):
        return call('csi_transfer','CSILen',keys,sig(),actual,fill(data(2)),u(1),u(4),
                    control,value,target,binding,*map(b,flags),u(depth))
    add('transfer',transfer(),vec('CAControl',4,44,2))
    for i,key in enumerate(('metadata','current','execute','entry','packet','reservation')):
        add('deny-'+key,transfer(flags=[j!=i for j in range(6)]),control)
    for i,val in enumerate([vec('CAPlain',9),vec('CANull',2),vec('CACodeValue',9,2,4,2,11,12),
                            vec('CACodeValue',9,1,4,2,11,13)]):
        add('wrong-code-'+str(i),transfer(val),control)
    add('depth',transfer(depth=2),control)
    add('legacy-provider',transfer(actual=sig(integer,data(1))),control)

    f='access'
    for role,ro,wr,n in product(('Char','CChar','Mem','CMem'),(0,1),(0,1),(0,1,8,9)):
        ok=n<=8 and (not wr or (role in ('Char','Mem') and (not n or not ro)))
        add('access-%s-%d%d-%d'%(role,ro,wr,n),call('csi_use',char,'CSI'+role,acc(ro=ro),v(n),t(wr)),ok)
    for i,src in enumerate([acc(auth=False),acc(live=False),acc(g=3),acc(read=False),acc(plain=False),acc(pos=8)]):
        for n in (0,1):
            add('read-%d-%d'%(i,n),call('csi_use',char,'CSICChar',src,v(n),t(0)),i>=3 and n==0)
    anchor=call('BAAnchor',*map(v,(1,2,3,4,16,8)))
    proof=call('BAProof','BASealedRead',view(ro=True),anchor)
    def direct(flags=(1,)*7,write=False,plain=True):
        observed=call('BAAccess',acc(ro=True,plain=plain),anchor,*map(t,flags))
        return call('csi_direct',char,'CSICChar',proof,observed,t(write))
    add('direct',direct())
    add('no-sealed-write',direct(write=True),False)
    add('no-tag-copy',direct(plain=False),False)
    for i,k in enumerate(('issuer','alias','owner','atomic','union','fabric','user')):
        add('no-'+k,direct([j!=i for j in range(7)]),False)
    for i,(pos,seen,index,found,ok) in enumerate([(0,4,3,1,1),(0,4,4,1,1),(0,4,0,0,1),
            (6,3,0,1,1),(6,2,1,1,1),(0,0,0,0,1),(0,1,0,1,0)]):
        answer=call('csi_alias',acc(pos=pos,ro=True),v(seen),v(index),t(found),t(ok))
        expected='SRFault' if not ok or pos+seen>8 or (found and index>=seen) else (
            call('SRPointer',view(pos=pos+index,ro=True)) if found else 'SRNull')
        add('alias-'+str(i),answer,expected)
    for cv,ro,wr in product((0,1),repeat=3):
        ptr=call('SRPointer',view(pos=2,ro=ro))
        add('store-%d%d%d'%(cv,ro,wr),call('csi_store_alias',ptr,t(cv),acc(pos=2,ro=ro,write=wr)),
            bool(wr and not ro and not cv))
    for i,pointer in enumerate(['SRNull','SRFault',call('SRPointer',view(obj=2)),call('SRPointer',view(end=4))]):
        add('rebind-'+str(i),call('csi_store_alias',pointer,t(0),acc()),False)

    for i in range(5):
        empty=call('csi_empty_needle',acc(ro=True,live=i!=1),acc(obj=2,read=i!=2),v(int(i==3)),t(i!=4))
        add('empty-needle-'+str(i),empty,call('SRPointer',view(ro=True)) if i==0 else 'SRFault')

    f='scanning'
    def scan(data,e,limit,bounded,length,reads,done=True,fault=False,source=None,stable=True):
        state=call('BAScan',call('SSScan',v(length),t(done),t(fault)),v(reads))
        return call('csi_scan',source or acc(ro=True),word(data),v(e),v(limit),t(bounded),state,v(length),t(stable))
    for n in range(5):
        bits=int.from_bytes(b'a'*n,'little')
        for bound in (0,1,2,4,5,6,HIGH,MAX):
            k=min(n,bound)
            touches=k+int(k<bound)
            add('bounded-%d-%d'%(n,bound),scan(bits,5,bound,True,k,touches))
            add('extra-%d-%d'%(n,bound),scan(bits,5,bound,True,k,touches+1),False)
        add('nul-'+str(n),scan(bits,n+1,0,False,n,n+1))
        add('missing-nul-read-'+str(n),scan(bits,n+1,0,False,n,n),False)
    for i,bad in enumerate([scan(65,1,2,True,1,1),scan(65,1,0,False,1,2),scan(0,1,0,False,0,1,done=False),
        scan(0,1,0,False,0,1,fault=True),scan(0,1,0,False,0,1,source=acc(read=False)),
        scan(0,1,0,False,0,1,source=acc(pos=8)),scan(0,1,0,False,0,1,stable=False),
        scan(0,0,0,True,0,0,source=acc(live=False)),scan(0,2,0,False,1,2)]):
        add('bad-scan-'+str(i),bad,False)
    add('one-past-zero',scan(0,0,0,True,0,0,source=acc(pos=8)))
    add('utf8-byte-count',scan(0xA9C3,3,0,False,2,3))
    add('limit-law','∀ n : BitVec64 . bvule(csi_horizon(n,st_u(8),st_yes()),st_u(8))')

    f='effects'
    for op,delta,n in product(('Copy','Move'),(0,1,3,4,8),(0,1,3,4,8,MAX)):
        ok=n<=8-delta and (op=='Move' or n<=delta)
        add('%s-%d-%d'%(op,delta,n),call('csi_copy','CSI'+op,acc(),acc(pos=delta),v(n),t(1)),ok)
    for i,(src,dst,custody) in enumerate([(acc(ro=True),acc(obj=2),1),(acc(),acc(obj=2,ro=True),1),
           (acc(plain=False),acc(obj=2),1),(acc(),acc(obj=2,write=False),1),(acc(),acc(obj=2),0)]):
        add('pair-'+str(i),call('csi_copy','CSICopy',src,dst,v(3),t(custody)),i==0)
    for i,(after,done) in enumerate([(0x03020101,3),(0x01010101,3),(0x03020101,2)]):
        move=call('csi_copy_result','CSIMove',acc(),acc(pos=1),v(3),word(0x04030201),word(0x04030201),word(after),v(done),t(1))
        add('move-snapshot-'+str(i),move,call('SRPointer',view(pos=1)) if i==0 else 'SRFault')
    for explicit,ordered,complete,valid in product((0,1),repeat=4):
        row=call('csi_fill','CSIExplicit' if explicit else 'CSISet',acc(pos=1),word(0x12345678),
                 word(0x12AAAA78 if valid else 0x12AAAA00),v(2),v(0x1AA),v(1+complete),t(ordered),t(1))
        add('fill-%d%d%d%d'%(explicit,ordered,complete,valid),row,bool(valid and complete and (ordered or not explicit)))
    add('explicit-empty',call('csi_fill','CSIExplicit',acc(pos=8),word(9),word(9),v(0),v(2),v(0),t(0),t(1)))
    for i,(n,found,semantic) in enumerate([(8,True,True),(8,False,True),(9,True,True),(8,True,False)]):
        x=call('sy_memccpy_return',acc(),acc(obj=2),v(n),t(found),t(semantic),t(1))
        add('memccpy-'+str(i),x,call('SRPointer',view(obj=2,pos=8)) if i==0 else 'SRNull' if i==1 else 'SRFault')
    for i in range(9):
        state=call('TKState',view(ro=i==1),v(9 if i==2 else 1),t(i!=3),v(3),v(4),v(5))
        add('resume-'+str(i),call('csi_resume',state,ident(),v(8),v(3),v(4+(i==4)),v(5+(i==5)),t(i!=6),t(i!=7),t(i!=8)),i==0)
    for i in range(11):
        obj=1 if i==1 else 9
        fresh=view(obj,end=4,ro=i==2)
        x=call('csi_duplicate',acc(ro=True),fresh,ident(obj),v(4),v(2 if i==3 else 3),v(4),
               v(3),v(4+(i==4)),*[t(i!=j) for j in range(5,11)])
        add('owned-'+str(i),x,call('SRPointer',fresh) if i==0 else 'SRNull' if i==6 else 'SRFault')

    f='cranelift'
    kinds=('CSIShared','CSIExclusive','CSIRawConst','CSIRawMut')
    paths=('CSIThinAdapter','CSIWideRust','CSIDirectInteger','CSIFloatProvider','CSIIntrinsicFill')
    for path,enabled in product(paths,(0,1)):
        add('route-'+path+str(enabled),call('csi_adapter',path,t(enabled),t(1),t(1),t(1)),bool(enabled and path==paths[0]))
    for kind,write,n,lease in product(kinds,(0,1),(0,4,5),(0,1)):
        x=call('csi_window',acc(),kind,v(2),v(2),v(4),v(n),t(write),t(lease),t(1),t(1))
        add('window-%s-%d-%d-%d'%(kind,write,n,lease),x,bool(n<=4 and lease and (not write or kind in kinds[1::2])))
    for i,(n,stride,remain,plain,end) in enumerate([(2,4,8,1,1),(2,4,7,1,1),(1,0,8,1,1),
           (HIGH,2,8,1,1),(MAX,8,8,1,1),(1,1,8,0,1),(0,1,0,1,0),(0,1,9,1,1)]):
        add('extent-'+str(i),call('csi_span',acc(),v(n),v(stride),v(remain),t(plain),t(end)),i==0)
    for i in range(10):
        args=[paths[1] if i==1 else paths[0]]+[t(j!=i) for j in range(2,6)]
        args+=[acc(ro=True),'CSIShared',word(0xA9C3),v(2 if i==6 else 3),v(1 if i==7 else 2),t(i!=8),t(i!=9)]
        add('thin-bridge-'+str(i),call('csi_rust_strlen',*args),i==0)
    for i in range(9):
        args=[paths[0] if i==1 else paths[-1],t(i!=2),t(i!=3),acc(ro=i==4,write=i!=5),
              kinds[0] if i==6 else kinds[1],v(4),v(5 if i==7 else 4),t(i!=8)]
        add('intrinsic-fill-'+str(i),call('csi_clif_fill',*args),i==0)
    for i,(width,ty) in enumerate([(64,'TDULong'),(32,'TDULong'),(64,'TDUInt'),(64,'TDInt'),(64,'TDULongLong')]):
        add('usize-'+str(i),call('csi_count',u(width),ty,u(MAX),u(MAX)),i==0)
    add('usize-truncate',call('csi_count',u(64),'TDULong',u(HIGH),u(0)),False)
    add('usize-law','∀ x : BitVec64 . csi_count(cf_u(64),TDULong,x,x)')

    for i,provider in enumerate([sig(),sig(integer),sig(arg=data(1)),sig('CAInteger(TDUInt)')]):
        add('mixed-'+str(i),call('csi_mixed_length',keys,sig(),provider,fill(data(2)),u(1),u(64),'TDULong',u(HIGH),u(HIGH)),i==0)

    state=call('BAScan',call('SSScan',v(2),t(1),t(0)),v(3))
    bridge=[keys,sig(),sig(),fill(data(2)),u(1),paths[0],t(1),t(1),t(1),t(1),
            acc(ro=True),'CSIShared',word(0xA9C3),v(3),t(1),t(1),state,t(1),v(2),v(2)]
    add('bridge',call('csi_bridge',*bridge))
    for i,val in [(2,sig(integer)),(3,fill(data(1))),(4,u(0)),(5,paths[1]),(6,t(0)),(7,t(0)),
                  (8,t(0)),(9,t(0)),(10,acc(live=False)),(12,word(0x01A9C3)),(13,v(2)),
                  (14,t(0)),(15,t(0)),(16,call('BAScan',call('SSScan',v(2),t(1),t(0)),v(2))),
                  (17,t(0)),(18,v(1)),(19,v(1))]:
        args=bridge.copy()
        args[i]=val
        add('bridge-deny-'+str(i),call('csi_bridge',*args),False)

    f='resources'
    for cap in (0,1,7,4096,HIGH-1,HIGH,MAX):
        for n in sorted({0,max(0,cap-1),cap,min(MAX,cap+1)}):
            for extra in (0,1):
                for mode in ('room','transport'):
                    add('%s-%d-%d-%d'%(mode,cap,n,extra),call('csi_'+mode,u(n),u(extra),u(cap)),
                        n+extra<=cap and (mode=='room' or cap<HIGH))
    add('wrap-denied','∀ x : BitVec64 . ¬csi_room(cf_max(),cf_u(1),x)')
    def meter(*xs): return vec('CSIMeter',*xs)
    old=meter(8,3,20,50)
    delta=meter(2,1,4,9)
    final=(10,4,24,59)
    for i,kind in enumerate(('read','write','live','work')):
        for off in (-1,0,1):
            lim=list(final)
            lim[i]+=off
            add(kind+str(off),call('csi_charge',old,delta,meter(*lim),b(1)),old if off<0 else meter(*final))
        bad=[2,1,4,9]
        bad[i]=MAX
        add('overflow-'+kind,call('csi_charge',old,meter(*bad),meter(*final),b(1)),old)
    add('unbound',call('csi_charge',old,delta,meter(*final),b(0)),old)
    add('free-work',call('csi_charge',old,meter(2,1,4,0),meter(*final),b(1)),old)
    for i in range(5):
        add('retire-'+str(i),call('csi_retire',old,u(21 if i==1 else 4),b(i!=2),b(i!=3),b(i!=4)),old if i else meter(8,3,16,50))
    def blob(last=9): return vec('CEFixture',7,23,last)
    def artifact(last=9,entry=4): return call('CEArtifact',blob(last),*map(u,(24,12,16,entry,143)))
    def inputs(policy=2): return call('CEInputs',vec('CEFixture',3,15,6),u(16),'cf_id(1)',call('cf_id',policy),u(143))
    good=[blob(),blob(),u(24),u(24),artifact(),artifact(),inputs(),inputs()]+[b(1)]*5
    add('exact',call('csi_replay',*good))
    for key,i,x in [('object',1,blob(8)),('size',3,u(23)),('linked',5,artifact(8)),('entry',5,artifact(entry=0)),
                    ('policy',7,inputs(3)),('first',8,b(0)),('second',9,b(0)),('lineage',10,b(0)),('abi',11,b(0)),('contracts',12,b(0))]:
        args=good.copy()
        args[i]=x
        add('deny-'+key,call('csi_replay',*args),False)
    f='pointers'
    def large(pos=0,ro=False,auth=True,live=True,read=True,write=True,plain=True,g=2,obj=1):
        return call('SMAccess',view(obj,pos,64,ro),ident(obj,g),v(64),
                    *map(t,(auth,live,read,write,plain)))
    def ptr(**kw): return call('SRPointer',view(**kw))
    def index(n=2,i=1,stride=16,remain=64,mode='CSIThinResult',a=None,lease=True,plain=True,end=True):
        return call('csi_index',a or large(),v(n),v(stride),v(remain),v(i),mode,t(lease),t(plain),t(end))
    # compiler/rs031/scalar_test.rs link_rs031_ptr, with four physical slots.
    for mode in ('CSIThinResult','CSICheckedGet'):
        for n,i in [(2,0),(2,1),(0,0),(2,2),(2,1<<60),(2,MAX)]:
            expected=ptr(pos=i*16,end=64) if i<n else ('SRNull' if mode=='CSICheckedGet' else 'SRFault')
            add(mode+'-%d-%d'%(n,i),index(n,i,mode=mode),expected)
    for j,kwargs in enumerate([dict(stride=0),dict(remain=31),dict(remain=65),dict(n=HIGH),
            dict(a=large(auth=False)),dict(a=large(g=3)),dict(a=large(live=False)),
            dict(lease=False),dict(plain=False),dict(end=False),dict(n=0,mode='CSICheckedGet',lease=False),
            dict(n=MAX,mode='CSICheckedGet',i=MAX),dict(a=large(pos=1))]):
        add('invalid-view-'+str(j),index(**kwargs),'SRFault')
    add('form-without-read',index(a=large(read=False,ro=True)),ptr(pos=16,end=64,ro=True))
    add('interior',index(a=large(pos=16),remain=48),ptr(pos=32,end=64))
    for i in (0,1,2,MAX):
        add('get-f64-'+str(i),index(2,i,8,16,'CSICheckedGet'),ptr(pos=i*8,end=64) if i<2 else 'SRNull')
    for name,r in [('hit',index()),('miss',index(i=2,mode='CSICheckedGet')),('fault',index(i=2))]:
        for derived,read in product((0,1),repeat=2):
            add('trace-%s-%d-%d'%(name,derived,read),call('csi_derive_trace',r,t(derived),t(read)),
                bool(not read and derived==(name=='hit')))
    forwarded=[index(),ptr(pos=16,end=64),v(0),t(1),t(1),t(1),t(1),t(1),t(0)]
    def mutations(name,fn,args,changes):
        add(name,call(fn,*args))
        for label,k,value in changes:
            a=args.copy()
            a[k]=value
            add(name+'-'+label,call(fn,*a),False)
    mutations('pair','csi_forward',forwarded,[
        ('null',0,'SRNull'),('refused',0,'SRFault'),('base',1,ptr(end=64)),
        ('foreign',1,ptr(obj=2,pos=16,end=64)),('bounds',1,ptr(pos=16,end=32)),
        ('register',2,v(2)),('scalar',3,t(0)),('unsaved',5,t(0)),('lost',6,t(0)),
        ('transfer',7,t(0)),('write',8,t(1))])
    add('direct',call('csi_forward',*forwarded[:4],t(0),t(0),t(0),t(1),t(0)))
    through=[large(),v(2),v(16),v(64),v(1),ptr(pos=16,end=64),v(16)]+[t(1)]*8
    mutations('forward','csi_forward_index',through,[
        ('offset',4,v(0)),('length',6,v(48)),('truncated',6,v(15)),('lease',7,t(0)),
        ('layout',8,t(0)),('end',9,t(0)),('tag',10,t(0)),('save',12,t(0)),
        ('restore',13,t(0)),('call',14,t(0))])
    read_args=[large(),v(2),v(16),v(64),v(1),large(pos=16),v(16),t(1),t(1),t(1)]
    mutations('read','csi_index_read',read_args,[
        ('source-denied',0,large(read=False)),('padding',6,v(17)),('wrong-offset',5,large()),('recycled',5,large(pos=16,g=3)),
        ('expired',5,large(pos=16,live=False)),('permission',5,large(pos=16,read=False)),
        ('tag',5,large(pos=16,plain=False)),('lease',7,t(0)),('layout',8,t(0)),('end',9,t(0))])
    base=acc(write=False)
    donor=acc(obj=2)
    meta=[base,donor,v(4),t(1),base,v(4),v(1),v(8),t(1),t(1),t(1)]
    mutations('compose','csi_metadata',meta,[
        ('stale-donor',1,acc(obj=2,g=5)),('unauthenticated',1,acc(obj=2,auth=False)),
        ('count',2,v(5)),('observed',3,t(0)),('authority',4,acc()),('donor-view',4,donor),
        ('cursor',4,acc(pos=1,write=False)),('stride-zero',6,v(0)),('overflow',6,v(HIGH)),
        ('short',7,v(3)),('lease',8,t(0)),('layout',9,t(0)),('unchecked',10,t(0))])
    for kind,can_write,write,used in product(kinds,(0,1),(0,1),(4,5)):
        a=acc(write=can_write)
        x=call('csi_metadata_use',a,donor,v(4),a,v(1),v(8),v(used),kind,t(write),t(1),t(1),t(1),t(1))
        add('use-%s-%d-%d-%d'%(kind,can_write,write,used),x,
            bool(used<=4 and (not write or (can_write and kind in ('CSIExclusive','CSIRawMut')))))
    add('readonly-base',call('csi_metadata_use',acc(ro=True),donor,v(4),acc(ro=True),v(1),v(8),
                            v(1),'CSIRawMut',t(1),t(1),t(1),t(1),t(1)),False)
    for j,(key,k,found,stable,answer) in enumerate([
            (65,0,1,1,ptr(ro=True)),(66,1,1,1,ptr(pos=1,ro=True)),(65,2,1,1,'SRFault'),
            (67,3,0,1,'SRNull'),(67,3,1,1,'SRFault'),(65,0,1,0,'SRFault'),(66,3,0,1,'SRFault')]):
        add('memchr-'+str(j),call('csi_memchr_result',acc(ro=True),word(0x414241),v(3),
            v(key),v(k),t(found),t(stable)),answer)
    # TC134 result semantics for the other search operations on "ABA".
    hay,needle=acc(ro=True),acc(obj=2,ro=True)
    for op,k in [('SGStrchr',0),('SGStrrchr',2)]:
        for j,(key,pos,found,answer) in enumerate([(65,k,1,ptr(pos=k,ro=True)),(65,2-k,1,'SRFault'),
                (67,3,0,'SRNull'),(0,3,1,ptr(pos=3,ro=True))]):
            add(op+str(j),call('sg_find_result',op,hay,word(0x414241),v(0),v(3),v(key),v(pos),
                              t(found),t(1)),answer)
    for j,(key,k,found,answer) in enumerate([(66,1,1,ptr(pos=1,ro=True)),(67,3,0,'SRNull'),
                                            (65,2,1,'SRFault')]):
        add('pbrk-'+str(j),call('sg_pbrk_result',hay,needle,word(0x414241),word(key),v(3),v(1),
            v(k),t(found),t(1)),answer)
    for j,(key,n,k,found,answer) in enumerate([(0x4142,2,1,1,ptr(pos=1,ro=True)),(67,1,3,0,'SRNull'),
                                            (0,0,0,1,ptr(ro=True)),(65,1,2,1,'SRFault')]):
        add('substr-'+str(j),call('sg_substring_result',hay,needle,word(0x414241),word(key),v(n),v(k),
            t(found),t(0),t(1),t(1)),answer)
    def cc(key=66,k=1,found=True,done=2,bits=0x4241,stable=True,custody=True,dst=None):
        return call('csi_memccpy_result',acc(),dst or acc(obj=2,pos=6),word(0x4241),word(0),
                    word(bits),v(2),v(key),v(k),t(found),v(done),t(stable),t(custody))
    add('last-byte',cc(),ptr(obj=2,pos=8))
    add('first-byte',cc(65,0,True,1,65),ptr(obj=2,pos=7))
    add('copy-miss',cc(67,2,False),'SRNull')
    for j,kw in enumerate([dict(bits=65),dict(done=1),dict(stable=False),dict(custody=False),
                            dict(dst=acc(obj=2,pos=7)),dict(dst=acc(obj=2,ro=True)),dict(dst=acc())]):
        add('copy-fault-'+str(j),cc(**kw),'SRFault')
    for n in (0,1):
        add('one-past-access-'+str(n),call('sr_can_access',cc(),ident(2),v(8),v(n),t(1),t(1),t(1),t(1),t(0)),n==0)

    f='records'
    # RS03.1 Borrow, Inner, Outer and the split_inclusive probe.
    for size,refs in [(0,0),(24,1),(48,1),(56,1),(72,1),(17,2),(16,2),(8,1)]:
        cost=((size+15)//16+refs)*16
        for prior in (0,16):
            for limit in sorted({max(0,prior+cost-1),prior+cost,prior+cost+1}):
                add('frame-%d-%d-%d-%d'%(size,refs,prior,limit),
                    call('csi_record_fits',*map(v,(size,refs,prior,limit))),limit>=prior+cost)
    for j,nums in enumerate([(HIGH-1,1,0,HIGH-1),(MAX,1,0,128),(8,1,MAX,128),(16,MAX,0,128),
                              (8,2,0,128),(56,1,0,HIGH),(0,1,0,16),(16,1,HIGH-16,HIGH-1)]):
        add('frame-refuse-'+str(j),call('csi_record_fits',*map(v,nums)),False)
    for j,(size,refs,ordinal,offset,limit,ok) in enumerate([
            (56,1,0,64,80,True),(48,1,0,48,64,True),(24,1,0,32,48,True),
            (56,1,0,56,80,False),(56,1,0,64,79,False),(56,1,1,80,96,False),
            (24,2,1,48,64,True),(24,2,1,32,64,False),(24,2,0,48,64,False)]):
        add('cell-'+str(j),call('csi_cell',*map(v,(size,refs,ordinal,offset,limit))),ok)
    previous=meter(1,2,20,10)
    for j in range(9):
        policy=meter(1,2,99 if j==1 else 100,12 if j==2 else 13)
        x=call('csi_record_charge',previous,policy,v(56),v(MAX if j==3 else 1),v(16),
               v(95 if j==4 else 96),v(0 if j==5 else 3),t(j!=6),t(j!=7))
        if j==8:
            x=call('csi_record_charge',previous,policy,v(MAX),v(1),v(16),v(96),v(3),t(1),t(1))
        add('charge-'+str(j),x,previous if j else meter(1,2,100,13))
    nested=list(map(v,(48,0,56,8,48,7,7)))+[t(1)]*7
    mutations('nest','csi_record_copy',nested,[
        ('source',1,v(1)),('destination',3,v(9)),('wrap',3,v(MAX)),('layout',6,v(8)),
        ('dynamic',7,t(0)),('unknown',8,t(0)),('split-field',9,t(0)),('alias',10,t(0)),
        ('padding',11,t(0)),('pload',12,t(0)),('pstore',13,t(0))])
    for op,src,dst in product(('CSICopy','CSIMove'),(0,1),(0,1)):
        add('plain-%s-%d-%d'%(op,src,dst),call('csi_copy',op,acc(plain=src),acc(obj=2,plain=dst),
            v(1),t(1)),bool(src and dst))
    borrow=[large(write=False),large(write=False),'CSIShared',v(2),v(16),v(32),v(2),v(32)]+[t(1)]*4
    mutations('borrow','csi_record_borrow',borrow,[
        ('origin',1,large(obj=3,write=False)),('write-upgrade',1,large()),('raw',2,'CSIRawConst'),
        ('raw-mut',2,'CSIRawMut'),('exclusive',2,'CSIExclusive'),('overrun',4,v(17)),
        ('count',6,v(3)),('extent',7,v(64)),('tag',8,t(0)),('variant',9,t(0)),
        ('expired',10,t(0)),('nested-pointer',11,t(0))])
    for n in range(1,9):
        width=next(w for w in (1,2,4,8) if w>=n)
        dirty=0xFEDCBA9876543210
        low=dirty%(1<<(8*n))
        cast=[v(n),v(width),v(n),v(dirty),v(low),t(1),t(1),t(1)]
        changes=[('width',1,v(width+1)),('overread',2,v(n+1)),('truncated',2,v(n-1)),
                 ('corrupt',4,v(low^1)),('pointer',5,t(0)),('padded',6,t(0)),('untyped',7,t(0))]
        if n<8: changes.append(('dirty',4,v(dirty)))
        mutations('cast-'+str(n),'csi_cast',cast,changes)
    for n in (0,9,MAX):
        add('reject-cast-'+str(n),call('csi_cast',v(n),v(8),v(n),v(0),v(0),t(1),t(1),t(1)),False)
    for lane,width,other in [('CSIUnsignedLane',8,'CSISignedLane'),('CSISignedLane',2,'CSIUnsignedLane'),
                              ('CSIFloatLane',4,'CSIUnsignedLane')]:
        wrapper=[v(0),v(width),v(width),v(width),v(width),lane,lane,t(1),t(1),t(1)]
        mutations('wrapper-'+lane,'csi_wrapper',wrapper,[
            ('offset',0,v(1)),('size',1,v(width+1)),('alignment',2,v(1)),('lane',6,other),
            ('many',7,t(0)),('pointer',8,t(0)),('unresolved',9,t(0))])
    add('cast-no-padding-law','∀ x : BitVec64 . bvule(csi_clean(st_u(6),x),st_u(281474976710655))')
    add('aligned-law','∀ x : BitVec64 . bvule(csi_padding(x),st_u(15))')
    return rows

def render(family,rows,hostile):
    lines=['// Generated TC159 witnesses. Edit the generator.','import "'+PREFIX+family+'_core.kleis"','']
    for name,claim in rows:
        lines.extend(['example "'+name+'" {','    assert('+(neg(claim) if hostile else claim)+')','}',''])
    return '\n'.join(lines)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    mode=parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--check',action='store_true')
    mode.add_argument('--write',action='store_true')
    args=parser.parse_args()
    total=0
    for family,rows in cases().items():
        for hostile in (False, True):
            file=ROOT/'theories'/(PREFIX+family+('_false_witnesses' if hostile else '')+'.kleis')
            content=render(family,rows,hostile)
            if args.write:
                file.write_bytes(content.encode())
            elif file.read_bytes()!=content.encode():
                raise SystemExit('TC159 generated witness mismatch in '+file.name)
        total+=len(rows)
        print(f'{family}: {len(rows)} positive / {len(rows)} hostile')
    print(f'TC159 inventory: {total} positive / {total} hostile')
if __name__=='__main__':
    main()
