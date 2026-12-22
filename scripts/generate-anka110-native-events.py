#!/usr/bin/env python3
"""Deterministic paired native-event contract witnesses; no runtime assumptions."""
from pathlib import Path
import argparse

ROOT=Path(__file__).resolve().parents[1]
PREFIX='anka110_native_event_'
FAMILIES=('authority','resources','mailbox','control','delivery','cancellation','session')
Y='ne_yes()';N='ne_no()'
def u(x):return f'ne_u({x})'
def g(x):return f'ne_g({x})'
def app(name,*xs):return name+'('+','.join(map(str,xs))+')'
def key(s=7,gen=4):return app('NEKey',u(s),g(gen))
def ident(s=5,gen=3):return app('NEIdentity',u(s),u(gen))
def principal(s=20,gen=2):return app('NEGuest',key(s,gen))
def svc(s=30,gen=8):return app('NEService',u(s),u(gen))
def endpoint(k=None,s=9,gen=3):return app('NEEndpoint',k or key(),u(s),u(gen))
def eq(a,b):return f'{a}={b}'
def no(a):return f'¬({a})'
def implies(a,b):return f'({a}) → ({b})'
def quant(vars,expr):
    for n,t in reversed(vars):expr=f'∀({n} : {t}). ({expr})'
    return expr
def all_rows():
    rows={f:[] for f in FAMILIES}
    def add(f,name,expr):rows[f].append((name,expr))
    # Authority: same generation is naming alone, exact presented grant is authority.
    f='authority';p=principal();k=key();e=endpoint();id=ident()
    eg=app('NEEventGrant',id,p,e,u(5))
    def A(grant=eg,presented=id,caller=p,ep=e,need=u(1),auth=Y,cl=Y,el=Y,ol=Y):
        return app('ne_event_auth',grant,presented,caller,ep,need,auth,cl,el,ol)
    add(f,'exact post grant admitted',A())
    for name,kwargs in [('forged cap',{'auth':N}),('recycled cap',{'presented':ident(5,4)}),
        ('other cap',{'presented':ident(6,3)}),('other holder',{'caller':principal(21,2)}),
        ('stale holder',{'caller':principal(20,3)}),('other channel',{'ep':endpoint(s=10)}),
        ('stale endpoint',{'ep':endpoint(gen=4)}),('recycled target',{'ep':endpoint(key(7,5))}),
        ('receive is not post',{'grant':app('NEEventGrant',id,p,e,u(2))}),
        ('post is not receive',{'need':u(2)}),('unknown event right',{'need':u(16)}),
        ('unknown bits in grant',{'grant':app('NEEventGrant',id,p,e,u(129))}),
        ('dead caller',{'cl':N}),('closed channel',{'el':N}),('dead owner',{'ol':N})]:
        add(f,name,no(A(**kwargs)))
    cg=app('NEControlGrant',id,p,k,u(20))
    def C(grant=cg,op='NEForceEnd',target=k,auth=Y):return app('ne_control_auth',grant,id,p,target,op,auth,Y,Y)
    add(f,'force right admitted',C())
    for op in ('NERequestShutdown','NEPause','NEResume'):add(f,'force does not imply '+op,no(C(op=op)))
    add(f,'generation qualified control target',no(C(target=key(7,5))))
    add(f,'known control key without registry evidence',no(C(auth=N)))
    recipient=principal(22,3)
    def delegate(grant=eg,child=None,fresh=Y):return app('ne_delegate_event',grant,child or app('NEEventGrant',ident(6,1),recipient,e,u(1)),id,p,recipient,Y,Y,Y,Y,fresh)
    add(f,'delegate narrow post right',delegate())
    add(f,'delegate cannot add receive',no(delegate(child=app('NEEventGrant',ident(6,1),recipient,e,u(3)))))
    add(f,'delegate cannot retarget',no(delegate(child=app('NEEventGrant',ident(6,1),recipient,endpoint(gen=4),u(1)))))
    add(f,'delegate cannot clone identity',no(delegate(child=app('NEEventGrant',id,recipient,e,u(1)))))
    add(f,'delegate requires fresh registry allocation',no(delegate(fresh=N)))
    add(f,'post alone cannot delegate',no(delegate(grant=app('NEEventGrant',id,p,e,u(1)))))
    dc=lambda rights,target=k: app('ne_delegate_control',cg,app('NEControlGrant',ident(6,1),recipient,target,u(rights)),id,p,recipient,Y,Y,Y,Y,Y)
    add(f,'control delegation narrows',dc(16));add(f,'control delegation cannot escalate',no(dc(48)));add(f,'control delegation exact target',no(dc(16,key(8,4))))
    occurrence=app('NEOccurrence',e,u(9),p)
    add(f,'admitted immutable occurrence',app('ne_deliver_receipt',occurrence,e,u(9),p,Y,Y,Y,Y))
    add(f,'old event no delivery to reused endpoint',no(app('ne_deliver_receipt',occurrence,endpoint(gen=4),u(9),p,Y,Y,Y,Y)))
    add(f,'receipt cannot bypass receiving grant',no(app('ne_deliver_receipt',occurrence,e,u(9),p,Y,Y,Y,N)))
    ch=app('NEChannel',e,'NEOrderedChannel','NEOpenChannel');closing=app('NEChannel',e,'NEOrderedChannel','NEClosingChannel')
    add(f,'ordered only on ordered channel',app('ne_ordered_allowed',ch,e,Y))
    add(f,'coalescing not allowed on ordered channel',no(app('ne_latest_allowed',ch,e,Y)))
    add(f,'close enters non-deliverable custody',eq(app('ne_channel_close',ch,e,Y),closing))
    add(f,'closed channel denies routing',no(app('ne_channel_live',closing,e,Y)))
    add(f,'cannot reclaim while charged',eq(app('ne_channel_reclaim',closing,e,Y,Y,N),closing))
    free=app('NEChannel',endpoint(gen=4),'NEOrderedChannel','NEFreeChannel')
    add(f,'reclaim advances channel generation',eq(app('ne_channel_reclaim',closing,e,Y,Y,Y),free))
    add(f,'reopen only new endpoint identity',eq(app('ne_channel_reopen',free,e,'NELatestChannel',Y,Y),free))
    add(f,'reopen changes explicit channel kind',eq(app('ne_channel_reopen',free,endpoint(gen=4),'NELatestChannel',Y,Y),app('NEChannel',endpoint(gen=4),'NELatestChannel','NEOpenChannel')))
    maxep=app('NEEndpoint',k,u(9),'ne_max()');maxch=app('NEChannel',maxep,'NEOrderedChannel','NEClosingChannel')
    add(f,'channel generation exhaustion retires',eq(app('ne_channel_reclaim',maxch,maxep,Y,Y,Y),app('NEChannel',maxep,'NEOrderedChannel','NERetiredChannel')))
    add(f,'symbolic rights attenuation',quant([('a','BitVec64'),('b','BitVec64'),('c','BitVec64')],implies('ne_subset(b,a) ∧ ne_subset(c,b)','ne_subset(c,a)')))
    add(f,'symbolic absence of right never rescued',quant([('r','BitVec64')],implies('bvand(r,ne_u(16))=ne_u(0)','¬ne_has(r,ne_u(16))')))
    # Resources: concrete transaction projection and universally checked room algebra.
    f='resources'
    U=lambda r,b,w:app('NEUsage',u(r),u(b),u(w))
    P=lambda r,b,w:app('NEPolicy',u(r),u(b),u(w))
    account=app('NEAccount',U(1,20,5),U(4,80,13),U(10,200,30))
    policies=app('NECeilings',P(4,64,20),P(8,128,40),P(14,256,60))
    R=lambda r,b,w,pol=policies:app('ne_reserve',account,pol,u(r),u(b),u(w))
    add(f,'exact scope reservation',eq(R(2,32,7),app('NEAccount',U(3,52,12),U(6,112,20),U(12,232,37))))
    for name,r,b,w,pol in [('local record exhaustion',4,1,1,policies),('local byte exhaustion',1,45,1,policies),
        ('local cumulative work exhaustion',1,1,16,policies),('owner budget exhaustion',1,1,1,app('NECeilings',P(4,64,20),P(4,128,40),P(14,256,60))),
        ('global budget exhaustion',1,1,1,app('NECeilings',P(4,64,20),P(8,128,40),P(10,256,60)))]:
        add(f,name+' no partial charge',eq(R(r,b,w,pol),account))
    add(f,'admission exact limit',app('ne_admission',account,policies,u(3),u(44),u(15)))
    add(f,'alternate selected ceilings',app('ne_admission',account,app('NECeilings',P(9,200,50),P(12,300,80),P(20,500,100)),u(6),u(100),u(25)))
    add(f,'attempt charges work before semantic result',eq(app('ne_attempt',account,policies,u(7)),app('NEAccount',U(1,20,12),U(4,80,20),U(10,200,37))))
    add(f,'failed work admission preserves state',eq(app('ne_attempt',account,policies,u(16)),account))
    add(f,'actual retirement refunds live charge not work',eq(app('ne_release',account,u(1),u(20),Y),app('NEAccount',U(0,0,5),U(3,60,13),U(9,180,30))))
    for name,r,b,ret in [('logical removal no refund',1,20,N),('unmatched record refund',2,20,Y),('unmatched byte refund',1,21,Y)]:
        add(f,name,eq(app('ne_release',account,u(r),u(b),ret),account))
    add(f,'u64 overflow cannot reserve',no('ne_room(ne_max(),ne_u(1),ne_max())'))
    add(f,'exact u64 max fits', 'ne_room(bvsub(ne_max(),ne_u(1)),ne_u(1),ne_max())')
    add(f,'symbolic admitted sum bounded without wrap',quant([('x','BitVec64'),('n','BitVec64'),('l','BitVec64')],implies('ne_room(x,n,l)','bvule(x,bvadd(x,n)) ∧ bvule(bvadd(x,n),l)')))
    scope=ident(99,5);token=app('NEReleaseToken',id,scope,u(1),u(20),N)
    used=app('NEReleaseToken',id,scope,u(1),u(20),Y)
    refunded=app('NEAccount',U(0,0,5),U(3,60,13),U(9,180,30))
    release=lambda a=account,t=token,tid=id,sc=scope,auth=Y,ret=Y:app('ne_release_once',a,t,tid,sc,auth,ret)
    add(f,'release consumes protected receipt atomically',eq(release(),app('NEReleaseState',refunded,used)))
    add(f,'used receipt cannot refund another live allocation',eq(release(t=used),app('NEReleaseState',account,used)))
    for name,kwargs in [('other release identity',{'tid':ident(5,4)}),('other accounting scope',{'sc':ident(99,6)}),('forged release',{'auth':N}),('not actually retired',{'ret':N})]:
        add(f,name,eq(release(**kwargs),app('NEReleaseState',account,token)))
    add(f,'refund underflow does not consume receipt',eq(release(a=refunded),app('NEReleaseState',refunded,token)))
    # Ordered and latest-state mailbox ledgers.
    f='mailbox'
    Q=lambda h,n,b:app('NEQueue',u(h),u(n),u(b))
    L=lambda s,o,b,p:app('NELatest',u(s),u(o),u(b),u(p))
    q=Q(1,1,0)
    post=lambda q,c=4,records=2,bytes=8,auth=Y,res=Y:app('ne_queue_post',q,u(c),u(records),u(bytes),auth,res)
    take=lambda q,s=1,c=4,receipt=Y,auth=Y:app('ne_queue_take',q,u(s),u(c),receipt,auth)
    add(f,'ordered empty valid',app('ne_queue_valid',q))
    q1=Q(1,2,4);q2=Q(1,3,8)
    add(f,'ordered post advances exact sequence',eq(post(q),q1))
    add(f,'second identical-size ordered post does not coalesce',eq(post(q1),q2))
    add(f,'ordered full records refused',eq(post(q2),q2))
    add(f,'ordered byte cap refused',eq(post(q1,c=5),q1))
    add(f,'ordered zero charge refused',eq(post(q,c=0),q))
    add(f,'ordered unauth refused',eq(post(q,auth=N),q))
    add(f,'ordered missing reservation refused',eq(post(q,res=N),q))
    add(f,'ordered consume exact head',eq(take(q2),Q(2,3,4)))
    add(f,'ordered cannot skip head',eq(take(q2,s=2),q2))
    add(f,'ordered forged receipt refused',eq(take(q2,receipt=N),q2))
    add(f,'ordered cannot consume without receive',eq(take(q2,auth=N),q2))
    add(f,'ordered duplicate consume no mutation',eq(take(Q(2,3,4)),Q(2,3,4)))
    add(f,'ordered last record charge exact',eq(take(q1,c=3),q1))
    add(f,'ordered drain to empty',eq(take(q1),Q(2,2,0)))
    add(f,'ordered sequence exhaustion rejects before wrap',eq(post('NEQueue(ne_max(),ne_max(),ne_u(0))'),'NEQueue(ne_max(),ne_max(),ne_u(0))'))
    add(f,'ordered malformed summary refuses',eq(post(Q(4,2,0)),Q(4,2,0)))
    add(f,'ordered nonempty charged minimum',no(app('ne_queue_valid',Q(1,3,1))))
    latest=L(0,0,0,0);s1=L(1,0,4,10);s2=L(2,0,6,11)
    lp=lambda q,c=4,p=10,records=1,bytes=8,auth=Y,res=Y:app('ne_latest_post',q,u(c),u(p),u(records),u(bytes),auth,res)
    lt=lambda q,s,exact=Y,auth=Y:app('ne_latest_take',q,u(s),exact,auth)
    add(f,'latest post',eq(lp(latest),s1));add(f,'latest replaces one latest version',eq(lp(s1,6,11),s2))
    add(f,'latest stale ack preserves newer payload',eq(lt(s2,1),s2))
    add(f,'latest exact ack clears logical pending',eq(lt(s2,2),L(2,2,0,0)))
    add(f,'latest forged ack denied',eq(lt(s2,2,N),s2))
    for name,kwargs in [('latest new bytes exceed policy',{'c':9}),('latest no record allowance',{'records':0}),('latest reservation rejected',{'res':N}),('latest unauthorized',{'auth':N})]:
        add(f,name,eq(lp(s1,**kwargs),s1))
    add(f,'latest exact sequence max refuses',eq(lp('NELatest(ne_max(),ne_max(),ne_u(0),ne_u(0))'),'NELatest(ne_max(),ne_max(),ne_u(0),ne_u(0))'))
    add(f,'symbolic ordered successful post preserves valid summary',quant([('q','NEQueue'),('c','BitVec64'),('r','BitVec64'),('b','BitVec64')],implies('ne_queue_post_ok(q,c,r,b,ne_yes(),ne_yes())','ne_queue_valid(ne_queue_post(q,c,r,b,ne_yes(),ne_yes()))')))
    add(f,'symbolic exact take preserves queue invariant',quant([('q','NEQueue'),('s','BitVec64'),('c','BitVec64')],implies('ne_queue_take_ok(q,s,c,ne_yes(),ne_yes())','ne_queue_valid(ne_queue_take(q,s,c,ne_yes(),ne_yes()))')))
    add(f,'symbolic stale latest ack no-op',quant([('n','BitVec64'),('o','BitVec64'),('b','BitVec64'),('p','BitVec64'),('s','BitVec64')],implies('s≠n','ne_latest_take(NELatest(n,o,b,p),s,ne_yes(),ne_yes())=NELatest(n,o,b,p)')))
    # Process lifecycle/scheduler transitions.
    f='control'
    def proc(k=k,phase='NERunning',pause=N,block=N,up=N,sh=N,result='NENoEnd'):
        return app('NEProc',k,phase,pause,block,up,sh,result)
    running=proc();active=proc(up=Y);blocked=proc(block=Y);paused=proc(pause=Y,block=Y,up=Y)
    forced=proc(phase='NEZombie',result='NEForced')
    ctl=lambda p,op,target=k,auth=Y,bound=Y:app('ne_apply_control',p,target,op,auth,bound)
    add(f,'ordinary active process schedulable',app('ne_schedulable',running))
    add(f,'blocked not schedulable',no(app('ne_schedulable',blocked)))
    add(f,'paused not schedulable',no(app('ne_schedulable',paused)))
    add(f,'shutdown request latches independent of queue',eq(ctl(active,'NERequestShutdown'),proc(up=Y,sh=Y)))
    add(f,'shutdown latch is idempotent',eq(ctl(proc(sh=Y),'NERequestShutdown'),proc(sh=Y)))
    add(f,'force ends active handler',eq(ctl(active,'NEForceEnd'),forced))
    add(f,'force ends blocked wait',eq(ctl(blocked,'NEForceEnd'),forced))
    add(f,'force ends paused blocked handler',eq(ctl(paused,'NEForceEnd'),forced))
    add(f,'unauthorized force denial',eq(ctl(active,'NEForceEnd',auth=N),active))
    add(f,'unsafe boundary defers force',eq(ctl(active,'NEForceEnd',bound=N),active))
    add(f,'old owner cannot affect new incarnation',eq(ctl(active,'NEForceEnd',target=key(7,5)),active))
    add(f,'pause preserves accepted wait',eq(ctl(blocked,'NEPause'),proc(pause=Y,block=Y)))
    add(f,'pause preserves active handler',eq(ctl(active,'NEPause'),proc(pause=Y,up=Y)))
    add(f,'resume does not erase wait',eq(ctl(paused,'NEResume'),proc(block=Y,up=Y)))
    add(f,'resume does not revive zombie',eq(ctl(forced,'NEResume'),forced))
    add(f,'wait completion while paused preserves pause',eq(app('ne_complete_wait',paused,k,Y),proc(pause=Y,up=Y)))
    add(f,'completion with wrong token no mutation',eq(app('ne_complete_wait',paused,k,N),paused))
    add(f,'completion after death no resurrection',eq(app('ne_complete_wait',forced,k,Y),forced))
    fault=proc(phase='NEZombie',result='NEProtectionFault')
    add(f,'architectural fault terminal independent of active handler',eq(app('ne_finish',active,k,'NEProtectionFault',Y,Y),fault))
    add(f,'guest cannot fabricate fault',eq(app('ne_finish',active,k,'NEProtectionFault',N,Y),active))
    add(f,'terminal result immutable',eq(app('ne_finish',fault,k,app('NEExited',u(0)),Y,Y),fault))
    reclaim=lambda p,target=k,auth=Y,cleanup=Y,quiet=Y:app('ne_reclaim',p,target,auth,cleanup,quiet)
    free=proc(k=key(7,5),phase='NEFree')
    add(f,'reap advances generation',eq(reclaim(forced),free))
    add(f,'reap before cleanup denied',eq(reclaim(forced,cleanup=N),forced))
    add(f,'reap before operation quiescence denied',eq(reclaim(forced,quiet=N),forced))
    add(f,'unauth collector denied',eq(reclaim(forced,auth=N),forced))
    mx='NEKey(ne_u(7),ne_gmax())';mxf=proc(k=mx,phase='NEZombie',result='NEForced')
    add(f,'generation exhaustion permanently retires',eq(reclaim(mxf,target=mx),proc(k=mx,phase='NERetired')))
    add(f,'reused slot starts clean',eq(app('ne_spawn',free,key(7,5),Y),proc(k=key(7,5))))
    add(f,'old generation rejected at spawn',eq(app('ne_spawn',free,k,Y),free))
    add(f,'force explicitly authorized through grant',eq(app('ne_control_with_grant',active,cg,id,p,k,'NEForceEnd',Y,Y,Y),forced))
    add(f,'cap rights not inferred from identity',eq(app('ne_control_with_grant',active,app('NEControlGrant',id,p,k,u(8)),id,p,k,'NEForceEnd',Y,Y,Y),active))
    add(f,'symbolic rejected control unchanged',quant([('p','NEProc'),('k','NEKey'),('c','NEControl')],'ne_apply_control(p,k,c,ne_no(),ne_yes())=p'))
    add(f,'symbolic force active or blocked always terminal',quant([('p','NEProc'),('k','NEKey')],implies('ne_control_ready(p,k,ne_yes(),ne_yes())','¬ne_schedulable(ne_apply_control(p,k,NEForceEnd,ne_yes(),ne_yes())) ∧ ne_proc_valid(ne_apply_control(p,k,NEForceEnd,ne_yes(),ne_yes()))')))
    # Wait and optional upcall.
    f='delivery'
    wait=lambda ob=5,cur=5,pending=N,auth=Y,live=Y,cb=Y,res=Y,ep=e,target=k:app('ne_wait_decide',target,ep,u(ob),u(cur),pending,auth,live,cb,res)
    add(f,'atomic check then install empty wait',eq(wait(),'NEBlock'))
    add(f,'pending event ready without wait allocation',eq(wait(cur=6,pending=Y,res=N),'NEReady'))
    add(f,'ordered pending ready at current cursor',eq(wait(pending=Y),'NEReady'))
    add(f,'nonblocking empty receive would block',eq(wait(cb=N),'NEWouldBlock'))
    add(f,'missing wait capacity denied',eq(wait(res=N),'NEWaitDenied'))
    add(f,'future observed cursor refused',eq(wait(ob=6),'NEWaitDenied'))
    add(f,'unauthorized poll denied even if ready',eq(wait(pending=Y,auth=N),'NEWaitDenied'))
    add(f,'dead owner denied',eq(wait(live=N),'NEWaitDenied'))
    add(f,'wait for another owner denied',eq(wait(target=key(8,4)),'NEWaitDenied'))
    w=app('NEWait',k,e,u(5),id)
    install=lambda ob=5,cur=5,pending=N,auth=Y,live=Y,cb=Y,res=Y,fresh=Y:app('ne_install_wait',k,e,u(ob),u(cur),id,pending,auth,live,cb,res,fresh)
    add(f,'empty wait installed with exact token',eq(install(),app('NEInstalled',w)))
    add(f,'wait installation denies reused token',eq(install(fresh=N),app('NEWaitOutcome','NEWaitDenied')))
    add(f,'ready path installs no wait',eq(install(pending=Y,res=N,fresh=N),app('NEWaitOutcome','NEReady')))
    add(f,'callback cannot install blocking wait',eq(install(cb=N),app('NEWaitOutcome','NEWouldBlock')))
    wake=lambda target=k,ep=e,token=id,cur=6,act=Y,live=Y,ready=Y,auth=Y:app('ne_wait_wake',w,target,ep,token,u(cur),act,live,ready,auth)
    add(f,'post after check-and-install wakes exact waiter',wake())
    for name,kwargs in [('no new cursor',{'cur':5}),('new sequence but empty ledger',{'ready':N}),('other endpoint',{'ep':endpoint(gen=4)}),
                        ('other waiter',{'token':ident(5,4)}),('dead process',{'live':N}),('reused process',{'target':key(7,5)}),
                        ('inactive waiter',{'act':N}),('no authenticated completion',{'auth':N})]:
        add(f,name,no(wake(**kwargs)))
    im=ident(20,9);ctx=app('NEContext',k,u(1),u(2),im);entry=app('NEEntry',im,u(7))
    def admit(pr=running,ct=ctx,en=entry,pending=Y,received=Y,enabled=Y,bound=Y,critical=Y,res=Y,typed=Y,live=Y):
        return app('ne_upcall_admit',pr,ct,en,pending,received,enabled,bound,critical,res,typed,live)
    add(f,'safe typed optional upcall',admit())
    for name,kwargs in [('nested callback',{'pr':active}),('blocked context',{'pr':blocked}),('paused context',{'pr':paused}),
        ('dead context',{'pr':forced}),('other image',{'en':app('NEEntry',ident(20,10),u(7))}),
        ('wrong callback type',{'typed':N}),('retired callback target',{'live':N}),('no pending occurrence',{'pending':N}),
        ('no receive authorization',{'received':N}),('disabled callback',{'enabled':N}),('outside safe point',{'bound':N}),
        ('critical region active',{'critical':N}),('private context capacity denied',{'res':N})]:
        add(f,name,no(admit(**kwargs)))
    add(f,'upcall begin sets one marker',eq(app('ne_begin_upcall',running,ctx,entry,Y,Y,Y,Y,Y,Y,Y,Y),active))
    add(f,'upcall begin denied preserves process',eq(app('ne_begin_upcall',running,ctx,entry,Y,Y,Y,Y,N,Y,Y,Y),running))
    snap=ident(50,2);frame=app('NEFrame',ctx,id,snap)
    ret=lambda pp=active,fr=frame,ct=ctx,token=id,exact=Y,unwound=Y,live=Y:app('ne_return',pp,fr,ct,token,exact,unwound,live)
    add(f,'exact private return restores full snapshot reference',eq(ret(),app('NERestore',snap)))
    for name,kwargs in [('stale token',{'token':ident(5,4)}),('wrong context',{'ct':app('NEContext',k,u(3),u(2),im)}),
        ('wrong domain',{'ct':app('NEContext',k,u(1),u(4),im)}),('changed image',{'ct':app('NEContext',k,u(1),u(2),ident(20,10))}),
        ('forged snapshot',{'exact':N}),('outstanding callback frames',{'unwound':N}),('retired snapshot',{'live':N}),
        ('no active upcall',{'pp':running}),('dead context return',{'pp':forced})]:
        add(f,name,eq(ret(**kwargs),'NERejectReturn'))
    add(f,'valid return consumes active marker',eq(app('ne_return_proc',active,frame,ctx,id,Y,Y,Y),running))
    add(f,'failed return consumes nothing',eq(app('ne_return_proc',active,frame,ctx,id,N,Y,Y),active))
    add(f,'duplicate return rejected',eq(ret(pp=running),'NERejectReturn'))
    for effect in ('NEFlagStore','NEAck','NENonblockingPost'):add(f,'bounded callback '+effect,app('ne_handler_effect',effect,Y,Y))
    for effect in ('NEBlockingWait','NEAllocate','NELock','NEFileMutation'):add(f,'callback cannot '+effect,no(app('ne_handler_effect',effect,Y,Y)))
    add(f,'callback cannot exceed selected work',no(app('ne_handler_effect','NENonblockingPost',Y,N)))
    # Operation cancellation/commit arbitration.
    f='cancellation';opkey=app('NEOpKey',k,svc(),ident(80,1));other=app('NEOpKey',key(7,5),svc(),ident(80,1))
    def op(phase='NEPending',c=N,value=0,key=opkey):return app('NEOp',key,phase,c,u(value))
    pending=op();requested=op(c=Y);committed=op('NECommitted',Y,42);done=op('NEDone',Y,42);cancelled=op('NECancelled',Y)
    req=lambda state=pending,ky=opkey,auth=Y,live=Y:app('ne_op_request',state,ky,auth,live)
    ca=lambda state=requested,ky=opkey,serv=Y,quiet=Y,noeff=Y:app('ne_op_cancel_ack',state,ky,serv,quiet,noeff)
    commit=lambda state=requested,ky=opkey,serv=Y,value=42:app('ne_op_commit',state,ky,serv,u(value))
    pub=lambda state=committed,ky=opkey,serv=Y,receipt=Y:app('ne_op_publish',state,ky,serv,receipt)
    add(f,'request records intent only',eq(req(),requested))
    add(f,'request alone has no terminal result',eq(app('ne_op_result',requested),'NEInFlight'))
    add(f,'duplicate request idempotent',eq(req(requested),requested))
    add(f,'unrelated request denied',eq(req(ky=other),pending))
    add(f,'missing cancel authority denied',eq(req(auth=N),pending))
    add(f,'ack before request denied',eq(ca(pending),pending))
    add(f,'ack while in flight denied',eq(ca(quiet=N),requested))
    add(f,'ack after irreversible effect denied',eq(ca(noeff=N),requested))
    add(f,'ack by forged service denied',eq(ca(serv=N),requested))
    add(f,'cancel wins before commit',eq(ca(),cancelled))
    add(f,'late commit after cancellation cannot mutate',eq(commit(cancelled),cancelled))
    add(f,'commit can win pending request',eq(commit(),committed))
    add(f,'committed but unpublished not pure cancellation',eq(app('ne_op_result',committed),'NEInFlight'))
    add(f,'late cancel ack cannot erase commit',eq(ca(committed),committed))
    add(f,'late request cannot rewrite committed state',eq(req(committed),committed))
    add(f,'publish exact committed outcome',eq(pub(),done))
    add(f,'published outcome preserved',eq(app('ne_op_result',done),app('NEHasResult',u(42))))
    add(f,'duplicate publish immutable',eq(pub(done),done))
    add(f,'stale publish denied',eq(pub(ky=other),committed))
    add(f,'forged publication refused',eq(pub(receipt=N),committed))
    add(f,'ordinary failure cannot erase committed effect',eq(app('ne_op_fail',committed,opkey,Y,Y,Y,u(1)),committed))
    add(f,'quiescent precommit failure',eq(app('ne_op_fail',pending,opkey,Y,Y,Y,u(1)),op('NEFailed',N,1)))
    add(f,'cancellation reported only after ack',eq(app('ne_op_result',cancelled),'NEWasCancelled'))
    add(f,'reclaim requires terminal',no(app('ne_op_reclaim',committed,opkey,Y,Y,Y)))
    add(f,'reclaim requires quiescence',no(app('ne_op_reclaim',done,opkey,Y,N,Y)))
    add(f,'reclaim requires one-use retirement receipt',no(app('ne_op_reclaim',done,opkey,Y,Y,N)))
    add(f,'terminal receipt and quiescence allow reclaim',app('ne_op_reclaim',done,opkey,Y,Y,Y))
    cancelcap=app('NECancelGrant',id,p,opkey)
    add(f,'operation-scoped grant works',eq(app('ne_cancel_with_grant',pending,cancelcap,id,p,opkey,Y,Y,Y),requested))
    add(f,'operation grant cannot authorize another generation',eq(app('ne_cancel_with_grant',pending,cancelcap,id,p,other,Y,Y,Y),pending))
    add(f,'service exact identity',app('ne_service_owns',opkey,svc(),Y))
    add(f,'service generation mismatch',no(app('ne_service_owns',opkey,svc(gen=9),Y)))
    add(f,'symbolic committed outcome cannot be cancelled',quant([('k','NEOpKey'),('v','BitVec64'),('c','Bool')],'ne_op_cancel_ack(NEOp(k,NECommitted,c,v),k,ne_yes(),ne_yes(),ne_yes())=NEOp(k,NECommitted,c,v)'))
    add(f,'symbolic cancelled outcome cannot be committed',quant([('k','NEOpKey'),('v','BitVec64'),('c','Bool')],'ne_op_commit(NEOp(k,NECancelled,c,ne_u(0)),k,ne_yes(),v)=NEOp(k,NECancelled,c,ne_u(0))'))
    # Terminal session identity and attachment epoch.
    f='session';sessionid=ident(100,3)
    def ses(phase='NEAttached',a=7,si=sessionid):return app('NESession',si,k,u(a),phase)
    attached=ses();detached=ses('NEDetached');reattached=ses(a=8);closed=ses('NEClosed')
    det=lambda s=attached,si=sessionid,a=7,auth=Y:app('ne_session_detach',s,si,u(a),auth)
    rea=lambda s=detached,si=sessionid,auth=Y,live=Y:app('ne_session_reattach',s,si,auth,live)
    cl=lambda s=attached,si=sessionid,auth=Y:app('ne_session_close',s,si,auth)
    add(f,'transport detach preserves logical session and target',eq(det(),detached))
    add(f,'old attachment cannot detach replacement',eq(det(reattached),reattached))
    add(f,'forged detach refused',eq(det(auth=N),attached))
    add(f,'authenticated reattach advances epoch',eq(rea(),reattached))
    add(f,'reattach cannot use old session incarnation',eq(rea(si=ident(100,4)),detached))
    add(f,'dead target cannot reattach',eq(rea(live=N),detached))
    add(f,'unauth reattach denied',eq(rea(auth=N),detached))
    add(f,'reattach cannot wrap epoch',eq(rea('NESession('+sessionid+','+k+',ne_max(),NEDetached)'),'NESession('+sessionid+','+k+',ne_max(),NEDetached)'))
    add(f,'authorized explicit close terminal',eq(cl(),closed))
    add(f,'detach may later explicitly close',eq(cl(detached),closed))
    add(f,'closed session cannot reattach',eq(rea(closed),closed))
    add(f,'duplicate close no mutation',eq(cl(closed),closed))
    add(f,'unauthorized close refused',eq(cl(auth=N),attached))
    def terminal(s=attached,si=sessionid,a=7,ep=e,kind='NEGeometry',be=e,bk='NEGeometry',auth=Y,cap=Y,live=Y,cut=N):
        return app('ne_terminal_post',s,si,u(a),ep,kind,be,bk,auth,cap,live,cut)
    add(f,'live attached geometry event',terminal())
    add(f,'attention scoped to its dedicated channel',terminal(kind='NEAttention',bk='NEAttention'))
    for name,kwargs in [('other channel',{'ep':endpoint(s=10)}),('other kind',{'kind':'NEAttention'}),('wrong target',{'ep':endpoint(key(8,4)),'be':endpoint(key(8,4))}),
        ('no event grant',{'cap':N}),('session identity alone insufficient',{'auth':N}),('stale transport epoch',{'s':reattached}),
        ('detached old transport cannot notify',{'s':detached}),('closed transport cannot notify',{'s':closed}),
        ('dead application',{'live':N}),('transport detach is not close notice',{'s':detached,'kind':'NECloseNotice','bk':'NECloseNotice','cut':Y}),
        ('close notice requires exact close cut',{'s':closed,'kind':'NECloseNotice','bk':'NECloseNotice'})]:
        add(f,name,no(terminal(**kwargs)))
    add(f,'explicit close notice allowed on its bound channel',terminal(s=closed,kind='NECloseNotice',bk='NECloseNotice',cut=Y))
    return rows

def render(f,rows,hostile=False):
    header=f'// NE147 native events: {f}; generated by scripts/generate-anka110-native-events.py.\nimport "{PREFIX}{f}_core.kleis"\n\n'
    return header+'\n'.join(f'example "{("FALSE-" if hostile else "")}NE147 {f} {i:03d}: {name}" {{\n    assert({no(expr) if hostile else expr})\n}}\n' for i,(name,expr) in enumerate(rows,1))
def main():
    p=argparse.ArgumentParser();p.add_argument('--check',action='store_true');args=p.parse_args()
    for f,rows in all_rows().items():
        assert rows and len({name for name,_ in rows})==len(rows)
        for hostile in False,True:
            path=ROOT/'theories'/(PREFIX+f+('_false_witnesses' if hostile else '')+'.kleis')
            content=render(f,rows,hostile)
            if args.check:
                if path.read_text()!=content:raise SystemExit('stale generated witnesses: '+str(path))
            else:path.write_text(content)
        print(f'{f}: {len(rows)} positive / {len(rows)} hostile',flush=True)
if __name__=='__main__':main()
