#!/usr/bin/env python3
"""Deterministic SM149 paired witnesses; independent protocol-neutral model."""
from pathlib import Path
import argparse

ROOT=Path(__file__).resolve().parents[1]
PREFIX='anka110_session_authority_'
FAMILIES=('identity','membership','authority','attachment','receipts','lifecycle','operations','resources','ne147')
Y='sm_yes()'; N='sm_no()'
def u(n):return f'sm_u({n})'
def g(n):return f'sm_g({n})'
def app(fn,*args):return fn+'('+','.join(map(str,args))+')'
def eq(a,b):return f'{a}={b}'
def no(a):return f'¬({a})'
def implies(a,b):return f'({a}) → ({b})'
def quant(vars,expr):
    for n,t in reversed(vars):expr=f'∀({n} : {t}). ({expr})'
    return expr
def ident(n=10,gen=1):return app('SMId',u(n),u(gen))
def proc(n=30,gen=3):return app('SMProcess',u(n),g(gen))
def actor(subject=None,inc=None):return app('SMActor',subject or ident(21),inc or proc())
def session(si=None,phase='SMOpen'):return app('SMSession',si or ident(),phase)
def member(mi=None,si=None,sub=None,phase='SMMemberActive'):
    return app('SMMember',mi or ident(11),si or ident(),sub or ident(21),phase)
def route(si=None,mi=None,lane=None,epoch=None,link=None,who=None):
    return app('SMRoute',si or ident(),mi or ident(11),lane or ident(12),
               epoch or u(7),link or ident(13),who or actor())
def attachment(r=None,phase='SMAttached'):return app('SMAttachment',r or route(),phase)
def whole(si=None):return app('SMWhole',si or ident())
def member_scope(si=None,mi=None):return app('SMMemberScope',si or ident(),mi or ident(11))
def route_scope(r=None):return app('SMRouteScope',r or route())
def grant(i=None,h=None,s=None,rights=1,origin='SMRoot',phase='SMGranted'):
    return app('SMGrant',i or ident(40),h or actor(),s or whole(),u(rights),origin,phase)
def use(i=None,h=None,auth=Y,live=Y,scope=Y,lineage=Y):
    return app('SMUse',i or ident(40),h or actor(),auth,live,scope,lineage)
def binding(i=None,si=None,src=None,dst=None,recv=None,ep=None,kind=None,policy="SMCurrentOnly"):
    return app('SMBinding',i or ident(50),si or ident(),src or ident(11),dst or ident(14),
               recv or actor(ident(22),proc(31)),ep or ident(15),kind or ident(16),policy)
def receipt(i=None,r=None,b=None,seq=None,payload=None):
    return app('SMReceipt',i or ident(60),r or route(),b or binding(),seq or u(9),payload or ident(17))
def record(r=None,phase='SMQueued'):return app('SMReceiptRecord',r or receipt(),phase)
def opkey(si=None,mi=None,i=None,requester=None,service=None,extent='SMSessionBound'):
    return app('SMOpKey',si or ident(),mi or ident(11),i or ident(70),
               requester or actor(),service or actor(ident(23),app('SMService',ident(24))),extent)
def operation(k=None,p='SMPending',c=N,v=0):return app('SMOperation',k or opkey(),p,c,u(v))

def all_rows():
    rows={f:[] for f in FAMILIES}
    def add(f,name,expr):rows[f].append((name,expr))
    def denied(f,fn,base,cases):
        for name,kwargs in cases:
            add(f,name,eq(fn(**kwargs),base))
    def refused(f,fn,cases):
        for name,kwargs in cases:
            add(f,name,no(fn(**kwargs)))
    s=session();sid=ident();m=member();mid=ident(11);a=actor();a2=actor(inc=proc(gen=4))
    other=actor(ident(22),proc(31));otherm=member(ident(14),sub=ident(22))
    r=route();att=attachment();det=attachment(phase='SMDetached');closed=session(phase='SMClosed')
    oldid=ident(gen=2);newr=route(epoch=u(8),link=ident(13,2),who=a2)
    # Identity and non-reuse.
    f='identity'
    free=app('SMSlot',sid,'SMFree');occupied=app('SMSlot',sid,'SMOccupied')
    retiring=app('SMSlot',sid,'SMRetiring');newfree=app('SMSlot',oldid,'SMFree')
    def alloc(slot=free,id=sid,auth=Y,res=Y):return app('sm_allocate',slot,id,auth,res)
    add(f,'exact freshly reserved slot',eq(alloc(),occupied))
    denied(f,alloc,free,[('stale generation',{'id':oldid}),('guess without authority',{'auth':N}),('reservation missing',{'res':N})])
    add(f,'occupied slot cannot be reused',eq(alloc(slot=occupied),occupied))
    add(f,'retiring slot cannot reopen',eq(alloc(slot=retiring),retiring))
    add(f,'retirement preserves generation',eq(app('sm_retire',occupied,sid,Y),retiring))
    add(f,'wrong generation cannot retire',eq(app('sm_retire',occupied,oldid,Y),occupied))
    add(f,'retirement denied without authority',eq(app('sm_retire',occupied,sid,N),occupied))
    def recycle(slot=retiring,id=sid,auth=Y,q=Y,ret=Y):return app('sm_recycle',slot,id,auth,q,ret)
    add(f,'quiescent reclamation advances generation',eq(recycle(),newfree))
    denied(f,recycle,retiring,[('wrong slot',{'id':ident(99)}),('old collector denied',{'auth':N}),('references outstanding',{'q':N}),('logical close not reclaim',{'ret':N})])
    add(f,'duplicate reclamation preserves new free slot',eq(recycle(slot=newfree),newfree))
    maxid=app('SMId',u(10),'sm_max()');mx=app('SMSlot',maxid,'SMRetiring')
    add(f,'identity exhaustion retires permanently',eq(recycle(mx,maxid),app('SMSlot',maxid,'SMExhausted')))
    add(f,'retired identity never reopened',eq(alloc(app('SMSlot',maxid,'SMExhausted'),maxid),app('SMSlot',maxid,'SMExhausted')))
    def create(id=sid,slot=free,auth=Y,root=Y,ctrl=Y):return app('sm_create_ok',id,slot,auth,root,ctrl)
    add(f,'new session requires actual provisioning',create())
    refused(f,create,[('stale slot',{'id':oldid}),('no create authority',{'auth':N}),('no root reservation',{'root':N}),('no teardown reserve',{'ctrl':N})])
    add(f,'symbolic generation no wrap',quant([('x','BitVec64')],implies('sm_nextable(x)','bvult(x,bvadd(x,sm_u(1)))')))
    add(f,'same subject new execution not same actor',no(eq(a,a2)))
    add(f,'symbolic subject projection',quant([('p','SMId'),('i','SMIncarnation')],'sm_subject(SMActor(p,i))=p'))
    # Membership, exact session admission/removal.
    f='membership'
    admin=grant(rights=1+2+16+256+512+1024)
    def admit(s=s,m=m,gr=admin,us=use(),verified=Y,fresh=Y,res=Y):return app('sm_admit',s,m,gr,us,verified,fresh,res)
    add(f,'explicit participant admission',admit())
    add(f,'same subject independent second session',admit(session(ident(90)),member(ident(91),ident(90)),grant(s=whole(ident(90)),rights=1)))
    refused(f,admit,[('closed session',{'s':closed}),('wrong session',{'m':member(si=ident(10,2))}),
        ('removed membership not reused',{'m':member(phase='SMMemberRemoved')}),('no admit right',{'gr':grant(rights=2)}),
        ('other session grant',{'gr':grant(s=whole(oldid),rights=1)}),('known subject not authentication',{'verified':N}),
        ('unauthenticated admin',{'us':use(auth=N)}),('membership id already in registry',{'fresh':N}),('no reserved custody',{'res':N})])
    removed=member(phase='SMMemberRemoved')
    def remove(s=s,m=m,id=mid,gr=admin,us=use(),exact=Y):return app('sm_remove',s,m,id,gr,us,exact)
    add(f,'remove exact membership only',eq(remove(),removed))
    denied(f,remove,m,[('other member id',{'id':ident(14)}),('stale member generation',{'id':ident(11,2)}),('wrong session grant',{'gr':grant(s=whole(oldid),rights=2)}),
        ('admit not remove',{'gr':grant(rights=1)}),('wrong admin actor',{'us':use(h=a2)}),('unresolved member record',{'exact':N})])
    add(f,'second member remains active',eq(remove(m=otherm),otherm))
    add(f,'duplicate remove preserves terminal member',eq(remove(m=removed),removed))
    def participate(s=s,m=m,who=a,verified=Y):return app('sm_participate',s,m,who,verified)
    add(f,'current participant',participate())
    add(f,'same subject new incarnation needs fresh verification',participate(who=a2))
    refused(f,participate,[('new incarnation without evidence',{'who':a2,'verified':N}),('other subject',{'who':other}),
        ('removed member cannot participate',{'m':removed}),('closed session denies participation',{'s':closed})])
    # Exact rights and delegation, root issuance/revocation.
    f='authority';parent=grant(rights=1+2+256+512)
    def auth(gr=parent,us=use(),sc=whole(),right='SMAdmit'):return app('sm_auth',gr,us,sc,right)
    add(f,'exact scope and holder authorized',auth())
    refused(f,auth,[('unresolved grant',{'us':use(auth=N)}),('dead actor',{'us':use(live=N)}),('stale scope',{'us':use(scope=N)}),
        ('revoked ancestry',{'us':use(lineage=N)}),('stale grant generation',{'us':use(i=ident(40,2))}),
        ('same principal new incarnation not grant holder',{'us':use(h=a2)}),('other principal',{'us':use(h=other)}),
        ('wrong session',{'sc':whole(oldid)}),('whole session right cannot act as member grant',{'sc':member_scope()}),
        ('admit not close',{'right':'SMClose'}),('unknown bits denied',{'gr':grant(rights=1+2048)}),
        ('wrong scope rights rejected',{'gr':grant(rights=1+64)}),('revoked grant',{'gr':grant(rights=1,phase='SMRevoked')})])
    def root(gr=grant(),sc=whole(),recipient=a,provision=Y,allowed=u(3),fresh=Y,res=Y):
        return app('sm_root_ok',gr,sc,recipient,provision,allowed,fresh,res)
    add(f,'root issued only against selected provisioning',root())
    refused(f,root,[('no independent provisioning',{'provision':N}),('scope mismatch',{'sc':whole(oldid)}),('wrong recipient',{'recipient':other}),
        ('nonroot origin',{'gr':grant(origin=app('SMDelegated',ident(39)))}),('rights amplify provision',{'gr':grant(rights=16)}),
        ('empty grant',{'gr':grant(rights=0)}),('reused grant id',{'fresh':N}),('no allocation',{'res':N})])
    child=grant(ident(41),other,rights=1,origin=app('SMDelegated',ident(40)))
    def delegate(par=parent,ch=child,us=use(),recipient=other,allowed=Y,fresh=Y,res=Y):
        return app('sm_delegate',par,ch,us,recipient,allowed,fresh,res)
    add(f,'delegation narrows rights at same scope',delegate())
    refused(f,delegate,[('no delegate right',{'par':grant(rights=1)}),('retarget scope',{'ch':grant(ident(41),other,whole(oldid),1,app('SMDelegated',ident(40)))}),
        ('amplify rights',{'ch':grant(ident(41),other,rights=16,origin=app('SMDelegated',ident(40)))}),
        ('fake root child',{'ch':grant(ident(41),other)}),('clone parent id',{'ch':grant(ident(40),other,rights=1,origin=app('SMDelegated',ident(40)))}),
        ('wrong ancestry link',{'ch':grant(ident(41),other,rights=1,origin=app('SMDelegated',ident(99)))}),
        ('recipient not admitted',{'allowed':N}),('recipient substitution',{'recipient':a2}),('child not fresh',{'fresh':N}),('child not reserved',{'res':N})])
    rev=grant(ident(41),other,rights=1,origin=app('SMDelegated',ident(40)),phase='SMRevoked')
    def revoke(target=child,i=ident(41),admin=parent,us=use(),exact=Y):return app('sm_revoke',target,i,admin,us,exact)
    add(f,'exact targeted grant revoked',eq(revoke(),rev))
    denied(f,revoke,child,[('target generation mismatch',{'i':ident(41,2)}),('no revocation right',{'admin':grant(rights=1)}),('no current target evidence',{'exact':N})])
    add(f,'revocation stays terminal',eq(revoke(target=rev),rev))
    add(f,'child with revoked lineage cannot operate',no(auth(child,use(ident(41),other,lineage=N))))
    add(f,'symbolic attenuation transitive',quant([('p','BitVec64'),('c','BitVec64'),('d','BitVec64')],implies('sm_subset(c,p) ∧ sm_subset(d,c)','sm_subset(d,p)')))
    # Attachment transitions.
    f='attachment';attachg=grant(s=member_scope(),rights=4);detachg=grant(s=route_scope(),rights=8)
    first=attachment(route(epoch=u(1)))
    def first_attach(s=s,m=m,at=first,gr=attachg,us=use(),who=Y,link=Y,fresh=Y,res=Y):
        return app('sm_attach_new',s,m,at,gr,us,who,link,fresh,res)
    add(f,'first attach from exact provision',first_attach())
    refused(f,first_attach,[('initial epoch wrong',{'at':att}),('not active record',{'at':attachment(route(epoch=u(1)),'SMDetached')}),
        ('wrong member',{'m':otherm}),('removed member',{'m':removed}),('closed session',{'s':closed}),
        ('no attach right',{'gr':grant(s=member_scope(),rights=128)}),('actor unchecked',{'who':N}),
        ('no transport grant',{'link':N}),('lane reused',{'fresh':N}),('no reserve',{'res':N})])
    def detach(s=s,m=m,at=att,r=r,gr=detachg,us=use()):return app('sm_detach',s,m,at,r,gr,us)
    add(f,'explicit detach preserves route identity',eq(detach(),det))
    denied(f,detach,att,[('other attachment lane',{'r':route(lane=ident(99))}),('old epoch',{'r':route(epoch=u(6))}),
        ('wrong endpoint',{'r':route(link=ident(13,2))}),('whole-session grant not detach',{'gr':admin}),('unverified detach',{'us':use(auth=N)})])
    add(f,'duplicate detach stays detached',eq(detach(at=det),det))
    def lost(s=s,m=m,at=att,r=r,verified=Y,terminal=Y):return app('sm_transport_lost',s,m,at,r,verified,terminal)
    add(f,'verified terminal loss detaches only exact link',eq(lost(),det))
    denied(f,lost,att,[('half close is not lost link',{'terminal':N}),('forged transport failure',{'verified':N}),('old transport failure',{'r':route(epoch=u(6))})])
    def reattach(s=s,m=m,at=det,prev=r,link=ident(13,2),who=a2,gr=attachg,us=use(),verified=Y,bound=Y,res=Y):
        return app('sm_reattach',s,m,at,prev,link,who,gr,us,verified,bound,res)
    newatt=attachment(newr)
    add(f,'new link and verified actor advance epoch',eq(reattach(),newatt))
    denied(f,reattach,det,[('reattach closed session',{'s':closed}),('reattach removed member',{'m':removed}),('stale previous route',{'prev':route(epoch=u(6))}),
        ('same transport incarnation not fresh',{'link':ident(13)}),('different participant',{'who':other}),
        ('new actor not verified',{'verified':N}),('unbound transport',{'bound':N}),('no resource reservation',{'res':N}),
        ('old actor grant used by new actor',{'us':use(h=a2)})])
    add(f,'no implicit takeover of active attachment',eq(reattach(at=att),att))
    mxr=route(epoch='sm_max()');mxatt=attachment(mxr,'SMDetached')
    add(f,'epoch overflow refused',eq(reattach(at=mxatt,prev=mxr),mxatt))
    add(f,'delayed failure cannot detach replacement',eq(lost(at=newatt),newatt))
    add(f,'old route grant cannot emit for new route',no(auth(gr=grant(s=route_scope(),rights=64),sc=route_scope(newr),right='SMEmit')))
    add(f,'symbolic epoch increment cannot equal previous',quant([('e','BitVec64')],implies('sm_nextable(e)','sm_epoch_advance(e,SMDetached,sm_yes(),sm_yes(),sm_yes())≠e')))
    # Receipts, authentic route and current-only vs explicit retain.
    f='receipts';b=binding();rec=receipt();rr=record();delivered=record(phase='SMDelivered')
    bindg=grant(s=member_scope(),rights=32)
    def bind(s=s,src=m,dst=otherm,b=b,gr=bindg,us=use(),consent=Y,ep=Y,fresh=Y,res=Y):
        return app('sm_bind_ok',s,src,dst,b,gr,us,consent,ep,fresh,res)
    add(f,'exact authorized routing binding',bind())
    refused(f,bind,[('no receiver consent',{'consent':N}),('no endpoint authorisation',{'ep':N}),('stale endpoint binding record',{'fresh':N}),
        ('source mismatch',{'b':binding(src=ident(11,2))}),('wrong recipient',{'b':binding(recv=a2)}),('recipient in wrong session',{'dst':member(ident(14),oldid,ident(22))}),
        ('closed session',{'s':closed}),('no allocation',{'res':N})])
    emitg=grant(s=route_scope(),rights=64)
    def accept(s=s,src=m,dst=otherm,at=att,b=b,rr=rr,gr=emitg,us=use(),exact=Y,native=Y,fresh=Y,res=Y):
        return app('sm_accept',s,src,dst,at,b,rr,gr,us,exact,native,fresh,res)
    add(f,'authenticated occurrence accepted at origin cut',accept())
    refused(f,accept,[('stale attachment',{'at':newatt}),('detached source',{'at':det}),('accept closed session',{'s':closed}),('forged receipt binding',{'rr':record(receipt(b=binding(ep=ident(15,2))))}),
        ('zero sequence',{'rr':record(receipt(seq=u(0)))}),('native post refused',{'native':N}),('no current binding',{'exact':N}),
        ('duplicate recorded identity',{'fresh':N}),('not reserved',{'res':N}),('wrong route grant',{'gr':grant(s=route_scope(newr),rights=64)}),
        ('not source actor even with grant',{'gr':grant(h=other,s=route_scope(),rights=64),'us':use(h=other)})])
    recvgrant=grant(h=other,s=member_scope(mi=ident(14)),rights=128);recvuse=use(h=other)
    def deliver(s=s,src=m,dst=otherm,at=att,b=b,rr=rr,pre=rec,policy='SMCurrentOnly',gr=recvgrant,us=recvuse,exact=Y,receipt_ok=Y,take=Y):
        return app('sm_deliver',s,src,dst,at,b,rr,pre,policy,gr,us,exact,receipt_ok,take)
    add(f,'current exact take delivers immutable receipt',eq(deliver(),delivered))
    retained_b=binding(policy='SMRetainOriginal')
    retained_rec=receipt(b=retained_b);retained_rr=record(retained_rec)
    def retained_deliver(**kwargs):
        params=dict(b=retained_b,rr=retained_rr,pre=retained_rec,policy='SMRetainOriginal')
        params.update(kwargs)
        return deliver(**params)
    denied(f,deliver,rr,[('old epoch current-only refused',{'at':newatt}),('detached current-only refused',{'at':det}),
        ('caller cannot upgrade binding policy',{'at':newatt,'policy':'SMRetainOriginal'}),
        ('forged payload',{'pre':receipt(payload=ident(99))}),('forged sequence',{'pre':receipt(seq=u(10))}),
        ('recipient changed',{'b':binding(recv=actor(ident(22),proc(31,4)))}),
        ('source membership removed',{'src':removed}),
        ('receiver membership removed',{'dst':member(ident(14),sub=ident(22),phase='SMMemberRemoved')}),
        ('current-only closed session denied',{'s':closed}),
        ('wrong receiver use',{'us':use(h=a)}),('native take stale',{'take':N}),('unresolved receipt',{'receipt_ok':N}),
        ('binding revoked',{'exact':N})])
    add(f,'explicit stored retain permits historical origin unmodified',eq(retained_deliver(at=newatt),record(retained_rec,'SMDelivered')))
    denied(f,retained_deliver,retained_rr,[('retained receipt cannot be relabelled new epoch',{'pre':receipt(r=newr,b=retained_b),'at':newatt}),
        ('retained receipt source membership removed',{'src':removed,'at':newatt}),('closed session refuses retained delivery',{'s':closed}),
        ('replacing stored policy changes binding identity evidence',{'b':b,'at':newatt})])
    add(f,'duplicate delivery no second consume',eq(deliver(rr=delivered),delivered))
    discard=lambda rr=rr,pre=rec,auth=Y,exact=Y,ret=Y:app('sm_discard',rr,pre,auth,exact,ret)
    discarded=record(phase='SMDiscarded')
    add(f,'exact native retirement discards without delivery',eq(discard(),discarded))
    denied(f,discard,rr,[('discard mismatched receipt',{'pre':receipt(seq=u(10))}),('no discard authority',{'auth':N}),
        ('not retired',{'ret':N})])
    add(f,'discard cannot be delivered again',eq(deliver(rr=discarded),discarded))
    # Independent lifecycle.
    f='lifecycle'
    def close(s=s,id=sid,gr=admin,us=use(),reserved=Y):return app('sm_close',s,id,gr,us,reserved)
    add(f,'administrative close ends session only',eq(close(),closed))
    denied(f,close,s,[('wrong session incarnation',{'id':oldid}),('detach right not close',{'gr':detachg}),
        ('no close right',{'gr':grant(rights=1)}),('unprovisioned control reserve',{'reserved':N}),('revoked admin lineage',{'us':use(lineage=N)})])
    add(f,'duplicate close no second cut',eq(close(s=closed),closed))
    add(f,'exact close transition',app('sm_close_cut',s,close(),sid))
    add(f,'closed state is not a new close transition',no(app('sm_close_cut',closed,close(s=closed),sid)))
    add(f,'other session unaffected',eq(close(s=session(oldid)),session(oldid)))
    def collect(s=closed,id=sid,gr=admin,us=use(),members=Y,atts=Y,ops=Y,receipts=Y,q=Y,ret=Y):
        return app('sm_collect_session',s,id,gr,us,members,atts,ops,receipts,q,ret)
    add(f,'all custody retired and exact collector',collect())
    refused(f,collect,[('open session not collectable',{'s':s}),('stale collector target',{'id':oldid}),('close not collect',{'gr':grant(rights=16)}),
        ('members not reclaimed',{'members':N}),('active transport custody',{'atts':N}),('unsettled operation',{'ops':N}),
        ('receipt custody remains',{'receipts':N}),('no quiescence',{'q':N}),('retirement not authenticated',{'ret':N})])
    add(f,'symbolic closed phase absorbing',quant([('a','Bool')],eq('sm_close_phase(SMClosed,a)','SMClosed')))
    # Operations and immutable outcome independent from session state.
    f='operations';ky=opkey();o=operation();requested=operation(c=Y)
    service=actor(ident(23),app('SMService',ident(24)));service2=actor(ident(23),app('SMService',ident(24,2)))
    bound=opkey(extent=app('SMRouteBound',r))
    def begin(s=s,m=m,at=att,op=o,av=Y,sv=Y,auth=Y,fresh=Y,res=Y):return app('sm_begin',s,m,at,op,av,sv,auth,fresh,res)
    add(f,'session-scope operation starts with exact authority',begin())
    add(f,'route-scope operation starts on exact live attachment',begin(op=operation(bound)))
    add(f,'session-bound operation independent of detached transport',begin(at=det))
    refused(f,begin,[('route-bound operation on detached link',{'at':det,'op':operation(bound)}),('route-bound stale origin',{'at':newatt,'op':operation(bound)}),
        ('closed session no new operation',{'s':closed}),('requester not member',{'op':operation(opkey(requester=other))}),
        ('operation key wrong membership',{'op':operation(opkey(mi=ident(14)))}),('no operation right',{'auth':N}),('unverified actor',{'av':N}),
        ('unverified service',{'sv':N}),('nonfresh key',{'fresh':N}),('unfunded custody',{'res':N}),('already committed',{'op':operation(p='SMCommitted')})])
    cancelcap=app('SMCancelGrant',ident(71),a,ky)
    def cancel(op=o,gr=cancelcap,id=ident(71),caller=a,k=ky,auth=Y,live=Y):return app('sm_cancel',op,gr,id,caller,k,auth,live)
    add(f,'exact cancellation grant requests only',eq(cancel(),requested))
    denied(f,cancel,o,[('stale operation',{'k':opkey(i=ident(70,2))}),('new incarnation no cancellation right',{'caller':a2}),
        ('wrong grant id',{'id':ident(71,2)}),('forged grant',{'auth':N}),('caller dead',{'live':N})])
    committed=operation(p='SMCommitted',c=Y,v=42);done=operation(p='SMDone',c=Y,v=42);cancelled=operation(p='SMCancelled',c=Y)
    def commit(op=requested,k=ky,caller=service,auth=Y,value=42):return app('sm_commit',op,k,caller,auth,u(value))
    add(f,'commit can win after request before ack',eq(commit(),committed))
    denied(f,commit,requested,[('replacement service cannot settle',{'caller':service2}),('forged service',{'auth':N}),('wrong operation key',{'k':bound})])
    add(f,'new commit cannot overwrite committed outcome',eq(commit(op=committed,value=99),committed))
    def ack(op=requested,k=ky,caller=service,auth=Y,q=Y,e=Y):return app('sm_ack_cancel',op,k,caller,auth,q,e)
    add(f,'precommit quiescent no-effect ack',eq(ack(),cancelled))
    denied(f,ack,requested,[('service generation mismatch',{'caller':service2}),('not quiescent',{'q':N}),('effect not excluded',{'e':N}),('wrong operation',{'k':bound})])
    add(f,'request must precede ack',eq(ack(op=o),o))
    add(f,'committed outcome cannot be cancelled',eq(ack(op=committed),committed))
    add(f,'cancelled operation cannot commit',eq(commit(op=cancelled),cancelled))
    add(f,'postcommit cancel request leaves outcome',eq(cancel(op=committed),committed))
    def fail(op=o,k=ky,caller=service,auth=Y,q=Y,e=Y,v=9):return app('sm_fail',op,k,caller,auth,q,e,u(v))
    add(f,'no-effect failure settles before commit',eq(fail(),operation(p='SMFailed',v=9)))
    add(f,'failure cannot erase committed effect',eq(fail(op=committed),committed))
    add(f,'failure with unfinished references refused',eq(fail(q=N),o))
    def publish(op=committed,k=ky,caller=service,auth=Y,exact=Y):return app('sm_publish_result',op,k,caller,auth,exact)
    add(f,'original service publishes committed outcome',eq(publish(),done))
    denied(f,publish,committed,[('forged result receipt',{'exact':N}),('recycled service',{'caller':service2}),('attachment operation substitution',{'k':bound})])
    add(f,'result immutable after publish',eq(publish(op=done),done))
    resultg=app('SMResultGrant',ident(72),a,ky)
    def result(op=done,gr=resultg,id=ident(72),caller=a,k=ky,auth=Y,live=Y):
        return app('sm_result_ok',op,gr,id,caller,k,auth,live)
    add(f,'original authorized requester reads terminal result',result())
    refused(f,result,[('unsettled result hidden',{'op':committed}),('new process not original requester',{'caller':a2}),
        ('replacement result grant still cannot retarget',{'caller':a2,'gr':app('SMResultGrant',ident(72),a2,ky)}),
        ('old receipt cannot read other operation',{'k':bound}),('no live requester',{'live':N})])
    def collect_op(op=done,k=ky,auth=Y,q=Y,ret=Y):return app('sm_collect_op',op,k,auth,q,ret)
    add(f,'terminal quiescent operation collectable',collect_op())
    refused(f,collect_op,[('committed in flight',{'op':committed}),('missing retirement',{'ret':N}),('inflight leases',{'q':N}),('not authorized',{'auth':N})])
    add(f,'symbolic committed cannot be acknowledged cancelled',quant([('k','SMOpKey'),('v','BitVec64'),('c','Bool'),('a','SMActor')],
        eq('sm_ack_cancel(SMOperation(k,SMCommitted,c,v),k,a,sm_yes(),sm_yes(),sm_yes())','SMOperation(k,SMCommitted,c,v)')))
    # Configurable budgets, attempt/charge/retire atomic projections.
    f='resources'
    U=lambda r,b,w:app('SMUsage',u(r),u(b),u(w))
    P=lambda r,b,w:app('SMBudget',u(r),u(b),u(w))
    A=lambda l,o,g:app('SMAccount',l,o,g)
    C=lambda l,o,g:app('SMCeilings',l,o,g)
    account=A(U(1,20,5),U(4,80,13),U(10,200,30))
    ceilings=C(P(4,64,20),P(8,128,40),P(14,256,60))
    charged=A(U(1,20,12),U(4,80,20),U(10,200,37))
    reserved=A(U(3,52,12),U(6,112,20),U(12,232,37))
    AR=lambda a,p:app('SMAdmissionResult',a,p)
    def attempt(a=account,p=ceilings,r=2,b=32,w=7,semantic=Y):return app('sm_attempt',a,p,u(r),u(b),u(w),semantic)
    add(f,'work and all three scopes reserve together',eq(attempt(),AR(reserved,'SMPublished')))
    for name,kwargs in [('session record refusal',{'r':4}),('session byte refusal',{'b':45}),('zero record publication',{'r':0}),
        ('zero byte publication',{'b':0}),('semantic refusal',{'semantic':N}),('owner capacity refusal',{'p':C(P(4,64,20),P(4,128,40),P(14,256,60))}),
        ('global capacity refusal',{'p':C(P(4,64,20),P(8,128,40),P(10,256,60))})]:
        add(f,name+' only charged work retained',eq(attempt(**kwargs),AR(charged,'SMRefused')))
    add(f,'data work exhaustion leaves all scopes unchanged',eq(attempt(w=16),AR(account,'SMNoWork')))
    add(f,'zero work not an admitted attempt',eq(attempt(w=0),AR(account,'SMNoWork')))
    incoherent=A(U(1,20,5),U(4,80,13),U(3,60,10))
    add(f,'invalid accounting summary denied',eq(attempt(a=incoherent),AR(incoherent,'SMNoWork')))
    add(f,'session and owner need not contain one another',app('sm_account_consistent',A(U(7,60,14),U(4,80,13),U(10,200,30))))
    add(f,'larger selected profile admits larger request',eq(attempt(p=C(P(9,200,50),P(12,300,80),P(20,500,100)),r=6,b=100,w=25),
        AR(A(U(7,120,30),U(10,180,38),U(16,300,55)),'SMPublished')))
    add(f,'exact selected room',app('sm_admission',account,ceilings,u(3),u(44),u(15)))
    add(f,'first unrepresentable sum denied',no('sm_room(sm_max(),sm_u(1),sm_max())'))
    add(f,'symbolic bounded addition no wrap',quant([('x','BitVec64'),('n','BitVec64'),('cap','BitVec64')],implies('sm_room(x,n,cap)','bvule(x,bvadd(x,n)) ∧ bvule(bvadd(x,n),cap)')))
    scope=app('SMChargeScope',sid,ident(21),ident(80));ti=ident(81);ai=ident(82)
    token=app('SMRelease',ti,ai,scope,u(1),u(20),N);used=app('SMRelease',ti,ai,scope,u(1),u(20),Y)
    refunded=A(U(0,0,5),U(3,60,13),U(9,180,30))
    def release(a=account,t=token,tokenid=ti,alloc=ai,sc=scope,auth=Y,q=Y,ret=Y):
        return app('sm_release_once',a,t,tokenid,alloc,sc,auth,q,ret)
    RS=lambda a,t:app('SMReleaseState',a,t)
    add(f,'actual reclaim consumes exact token and refunds only records bytes',eq(release(),RS(refunded,used)))
    denied(f,release,RS(account,token),[('wrong token',{'tokenid':ident(81,2)}),('allocation generation mismatch',{'alloc':ident(82,2)}),
        ('other accounting scope',{'sc':app('SMChargeScope',sid,ident(22),ident(80))}),('unverified release',{'auth':N}),
        ('not quiescent',{'q':N}),('logical detach not actual reclaim',{'ret':N})])
    add(f,'consumed token cannot refund another allocation',eq(release(t=used),RS(account,used)))
    add(f,'underflow does not consume token',eq(release(a=refunded),RS(refunded,token)))
    cp=app('SMControlBudget',u(2),u(64),u(8))
    add(f,'reserved control profile exact bound',app('sm_control_reservation',U(1,32,4),cp,u(1),u(32),u(4)))
    add(f,'control reserve refuses one record beyond cap',no(app('sm_control_reservation',U(1,32,4),cp,u(2),u(32),u(4))))
    control=app('SMControlReserve',sid,ti,u(1),u(32),u(4),N)
    controlused=app('SMControlReserve',sid,ti,u(1),u(32),u(4),Y)
    def ctrl(s=s,c=control,id=sid,token=ti,gr=admin,us=use(),auth=Y,r=1,b=32,w=4):
        return app('sm_control_close_with_grant',s,c,id,token,gr,us,auth,u(r),u(b),u(w))
    CR=lambda s,c:app('SMControlResult',s,c)
    add(f,'reserved close consumes its own capacity independent of exhausted data',eq(ctrl(),CR(closed,controlused)))
    denied(f,ctrl,CR(s,control),[('wrong control token',{'token':ident(81,2)}),('wrong control session',{'id':oldid}),
        ('not authenticated reserve',{'auth':N}),('ordinary right not administrative close',{'gr':grant(rights=1)}),
        ('control work exceeded',{'w':5}),('control bytes exceeded',{'b':33}),('zero control records',{'r':0})])
    add(f,'reserved close replay no new cut',eq(ctrl(s=closed,c=controlused),CR(closed,controlused)))
    # NE147 compatibility: commuting refinement projections, not new native ABI.
    f='ne147'
    nu=lambda n:app('ne_u',n)
    ng=lambda n:app('ne_g',n)
    ni=lambda s=100,gen=3:app('NEIdentity',nu(s),nu(gen))
    nk=lambda s=7,gen=4:app('NEKey',nu(s),ng(gen))
    ns=lambda phase='NEAttached',epoch=nu(7),id=ni(),key=nk():app('NESession',id,key,epoch,phase)
    view=lambda se:app('sm_ne_view',se)
    # Concrete denials and symbolic equivalence over arbitrary identities/epochs
    # and each finite phase. Avoid unconstrained hidden assumed facts.
    for phase in ('NEAttached','NEDetached','NEClosed'):
        se=ns(phase)
        for label,id,epoch,auth,live in [('exact',ni(),nu(7),Y,Y),('wrong identity',ni(100,4),nu(7),Y,Y),
            ('old epoch',ni(),nu(6),Y,Y),('unauthenticated',ni(),nu(7),N,Y),('application dead',ni(),nu(7),Y,N)]:
            if label!='application dead':
                add(f,phase+' detach '+label,eq(view(app('ne_session_detach',se,id,epoch,auth)),app('sm_ne_detach',view(se),id,epoch,auth)))
            if label!='old epoch':
                add(f,phase+' reattach '+label,eq(view(app('ne_session_reattach',se,id,auth,live)),app('sm_ne_reattach',view(se),id,auth,live)))
            if label not in ('old epoch','application dead'):
                add(f,phase+' close '+label,eq(view(app('ne_session_close',se,id,auth)),app('sm_ne_close',view(se),id,auth)))
    maxs=ns('NEDetached','ne_max()')
    add(f,'exhausted NE epoch projection preserved',eq(view(app('ne_session_reattach',maxs,ni(),Y,Y)),app('sm_ne_reattach',view(maxs),ni(),Y,Y)))
    add(f,'symbolic detach commuting cut',quant([('se','NESession'),('i','NEIdentity'),('e','BitVec64'),('a','Bool')],
        eq('sm_ne_view(ne_session_detach(se,i,e,a))','sm_ne_detach(sm_ne_view(se),i,e,a)')))
    # Exhaustively split the three constructors of the NE session phase.
    # This eliminates the nested phase match from the universally quantified
    # reattach obligation without shrinking any identity/epoch/flag domain.
    for phase in ('NEAttached','NEDetached','NEClosed'):
        symbolic=f'NESession(si,k,e,{phase})'
        add(f,'symbolic reattach commuting cut '+phase,quant([('si','NEIdentity'),('k','NEKey'),('e','BitVec64'),('i','NEIdentity'),('a','Bool'),('l','Bool')],
            eq(f'sm_ne_view(ne_session_reattach({symbolic},i,a,l))',f'sm_ne_reattach(sm_ne_view({symbolic}),i,a,l)')))
    add(f,'symbolic close commuting cut',quant([('se','NESession'),('i','NEIdentity'),('a','Bool')],
        eq('sm_ne_view(ne_session_close(se,i,a))','sm_ne_close(sm_ne_view(se),i,a)')))
    ep=app('NEEndpoint',nk(),nu(9),nu(3));ep2=app('NEEndpoint',nk(),nu(9),nu(4))
    for phase in ('NEAttached','NEDetached','NEClosed'):
        for kind in ('NEGeometry','NEAttention','NECloseNotice'):
            for label,aep,be,bk,auth,cap,live,cut in [('exact',ep,ep,kind,Y,Y,Y,Y if kind=='NECloseNotice' else N),
                ('wrong endpoint generation',ep2,ep,kind,Y,Y,Y,N),('no native grant',ep,ep,kind,Y,N,Y,N)]:
                args=[ni(),nu(7),aep,kind,be,bk,auth,cap,live,cut]
                add(f,phase+' '+kind+' '+label,eq(app('ne_terminal_post',ns(phase),*args),app('sm_ne_post',view(ns(phase)),*args)))
    add(f,'symbolic ingress check is preserved',quant([('se','NESession'),('i','NEIdentity'),('e','BitVec64'),('ep','NEEndpoint'),('k','NETerminalKind'),
        ('be','NEEndpoint'),('bk','NETerminalKind'),('a','Bool'),('c','Bool'),('l','Bool'),('cut','Bool')],
        eq('ne_terminal_post(se,i,e,ep,k,be,bk,a,c,l,cut)','sm_ne_post(sm_ne_view(se),i,e,ep,k,be,bk,a,c,l,cut)')))
    k=nk();pr=app('NEGuest',nk(20,1));cg=app('NEControlGrant',ni(120,1),pr,k,nu(16))
    def ctrl(auth=Y,allow=Y,t=k,op='NEForceEnd'):return app('sm_ne_control_allowed',cg,ni(120,1),pr,t,op,auth,Y,Y,allow)
    add(f,'authorized exact native force may pass session policy',ctrl())
    add(f,'session policy cannot synthesize native process grant',no(ctrl(auth=N)))
    add(f,'session policy may further deny request',no(ctrl(allow=N)))
    add(f,'session cannot retarget native process control',no(ctrl(t=nk(7,5))))
    add(f,'force grant not shutdown grant',no(ctrl(op='NERequestShutdown')))
    add(f,'symbolic native control non-amplification',quant([('g','NEControlGrant'),('i','NEIdentity'),('a','NEPrincipal'),('t','NEKey'),('op','NEControl'),
        ('c','Bool'),('l','Bool'),('p','Bool'),('s','Bool')],
        implies('sm_ne_control_allowed(g,i,a,t,op,c,l,p,s)','ne_control_auth(g,i,a,t,op,c,l,p)')))
    add(f,'symbolic checked room algebra unchanged',quant([('x','BitVec64'),('n','BitVec64'),('l','BitVec64')],
        eq('sm_room(x,n,l)','ne_room(x,n,l)')))
    NU=lambda r,b,w:app('NEUsage',nu(r),nu(b),nu(w))
    NP=lambda r,b,w:app('NEPolicy',nu(r),nu(b),nu(w))
    na=app('NEAccount',NU(1,20,5),NU(4,80,13),NU(10,200,30))
    np=app('NECeilings',NP(4,64,20),NP(8,128,40),NP(14,256,60))
    for name,n,b,w in [('admitted',2,32,7),('record refusal',4,32,7),('byte refusal',2,45,7),('work refusal',2,32,16)]:
        # SM common raw reservation uses precisely the same checked delta.
        add(f,'NE reservation projection '+name,eq(app('sm_ne_account',app('ne_reserve',na,np,nu(n),nu(b),nu(w))),
             app('sm_reserve',app('sm_ne_account',na),app('sm_ne_ceilings',np),u(n),u(b),u(w))))
    # Actual generic SM transitions versus the old restricted NE
    # transitions on one explicitly aligned, separately authorized binding.
    # No mapping of guest-supplied numbers into genuine grants is inferred.
    nsid=app('NEIdentity',nu(10),nu(1))
    nsession=lambda phase='NEAttached',e=nu(7):ns(phase,e,nsid,nk(30,3))
    # Each comparison asserts both exact model results at a selected cut.
    add(f,'restricted terminal detach and generic exact route detach',
        f'({eq(app("ne_session_detach",nsession(),nsid,nu(7),Y),nsession("NEDetached"))}) ∧ ({eq(detach(),det)})')
    add(f,'restricted terminal reattach and generic new attachment',
        f'({eq(app("ne_session_reattach",nsession("NEDetached"),nsid,Y,Y),nsession("NEAttached",nu(8)))}) ∧ ({eq(reattach(),newatt)})')
    add(f,'restricted terminal close and generic independent session close',
        f'({eq(app("ne_session_close",nsession(),nsid,Y),nsession("NEClosed"))}) ∧ ({eq(close(),closed)})')
    neky=app('NEOpKey',nk(30,3),app('NEService',nu(24),nu(1)),ni(70,1))
    neop=lambda p='NEPending',c=N,v=0:app('NEOp',neky,p,c,nu(v))
    def outcome(ne,sm):return eq(app('sm_ne_op_view',ne),app('sm_op_view',sm))
    add(f,'operation request projection',outcome(app('ne_op_request',neop(),neky,Y,Y),cancel()))
    add(f,'postrequest commit wins identically',outcome(app('ne_op_commit',neop('NEPending',Y),neky,Y,nu(42)),commit()))
    add(f,'quiescent no-effect cancel ack projection',outcome(app('ne_op_cancel_ack',neop('NEPending',Y),neky,Y,Y,Y),ack()))
    add(f,'committed operation cannot acknowledge pure cancellation',outcome(app('ne_op_cancel_ack',neop('NECommitted',Y,42),neky,Y,Y,Y),ack(op=committed)))
    add(f,'immutable publication projection',outcome(app('ne_op_publish',neop('NECommitted',Y,42),neky,Y,Y),publish()))
    add(f,'precommit failure projection',outcome(app('ne_op_fail',neop(),neky,Y,Y,Y,nu(9)),fail()))
    return rows

def render(f,rows,hostile=False):
    header=f'// SM149 session authority: {f}; generated by scripts/generate-anka110-session-authority.py.\nimport "{PREFIX}{f}_core.kleis"\n\n'
    return header+'\n'.join(f'example "{("FALSE-" if hostile else "")}SM149 {f} {i:03d}: {name}" {{\n    assert({no(expr) if hostile else expr})\n}}\n' for i,(name,expr) in enumerate(rows,1))
def main():
    p=argparse.ArgumentParser();p.add_argument('--check',action='store_true');args=p.parse_args()
    for f,rows in all_rows().items():
        assert rows and len({n for n,_ in rows})==len(rows) and len({e for _,e in rows})==len(rows)
        for hostile in (False,True):
            path=ROOT/'theories'/(PREFIX+f+('_false_witnesses' if hostile else '')+'.kleis')
            content=render(f,rows,hostile)
            if args.check:
                if path.read_text()!=content:raise SystemExit('stale generated witnesses: '+str(path))
            else:path.write_text(content)
        print(f'{f}: {len(rows)} positive / {len(rows)} hostile',flush=True)
if __name__=='__main__':main()
