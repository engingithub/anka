#!/usr/bin/env python3
"""SA148 deterministic contract witnesses; paired exact negations, no assumptions."""
from pathlib import Path
import argparse
ROOT=Path(__file__).resolve().parents[1]
PREFIX='anka110_signal_adapter_'
FAMILIES=('surface','routing','dispatch','interrupt','boundary')
Y='ne_yes()'; N='ne_no()'
def u(n): return f'ne_u({n})'
def g(n): return f'ne_g({n})'
def a(n,*xs): return n+'('+','.join(map(str,xs))+')'
def no(s): return '¬('+s+')'
def eq(x,y): return f'{x}={y}'
def key(gen=4,slot=7): return a('NEKey',u(slot),g(gen))
def ident(s=5,gen=3): return a('NEIdentity',u(s),u(gen))
def all_rows():
    rows={f:[] for f in FAMILIES}
    def add(f,n,e): rows[f].append((n,e))
    k=key();other=key(5);im=ident(10);entry=a('NEEntry',im,u(8))
    ctx=a('NEContext',k,u(1),u(3),im);ctx2=a('NEContext',other,u(1),u(3),im)
    tok=ident(40);ctxbad=a('NEContext',k,u(1),u(3),ident(11))
    intr='SAInterrupt';resize='SAResize';shutdown='SAShutdown';unknown='SAUnsupported'
    h=a('SAHandler',entry)
    def conf(act=h,m=0,f=0):return a('SAConfig',act,u(m),u(f))
    old=conf('SAIgnore');new=conf(m=2);default=conf('SADefault')
    f='surface'
    for s in (intr,resize,shutdown):add(f,'enabled '+s,a('sa_supported',s))
    add(f,'unknown not supported',no(a('sa_supported',unknown)))
    add(f,'fill set exact enabled universe',eq('sa_fullset()',u(7)))
    for m in range(8):add(f,'representable set '+str(m),a('sa_set_ok',u(m)))
    for m in (8,15,64,2**64-1):add(f,'reject stray bits '+str(m),no(a('sa_set_ok',u(m))))
    for s,m,b in ((intr,1,Y),(intr,2,N),(resize,2,Y),(resize,1,N),(shutdown,4,Y),(unknown,7,N)):
        add(f,f'membership {s} {m}',eq(a('sa_masked',u(m),s),b))
    def change(s=intr,c=a('SAReplace',new),owner=Y,spans=Y,active=N,typed=Y,live=Y,charged=Y,context=ctx):
        return a('sa_change',s,old,c,context,owner,spans,active,typed,live,charged)
    denied=a('SAChangeDenied',old)
    add(f,'install returns complete old action',eq(change(),a('SAChanged',new,old)))
    add(f,'query preserves old action',eq(change(c='SAQuery'),a('SAChanged',old,old)))
    add(f,'restore ignore without handler validation',eq(change(c=a('SAReplace',old),typed=N,live=N),a('SAChanged',old,old)))
    for n,kw in [('unsupported label',{'s':unknown}),('wrong owner',{'owner':N}),('bad span',{'spans':N}),
                 ('reentrant mutation',{'active':Y}),('raw entry',{'typed':N}),('revoked entry',{'live':N}),
                 ('wrong image',{'context':ctxbad}),('quota refusal',{'charged':N}),
                 ('unimplemented flags',{'c':a('SAReplace',conf(f=1))}),
                 ('invalid handler mask',{'c':a('SAReplace',conf(m=8))})]:
        add(f,n+' no mutation',eq(change(**kw),denied))
    def mask(old=2,m=1,op='SABlock',owner=Y,span=Y,active=N,charged=Y):
        return a('sa_mask_change',u(old),u(m),op,owner,span,active,charged)
    for op,newm in [('SABlock',3),('SAUnblock',2),('SASetMask',1),('SAQueryMask',2)]:
        add(f,'mask '+op,eq(mask(op=op),a('SAMaskChanged',u(newm),u(2))))
    add(f,'unblock actual member',eq(mask(m=2,op='SAUnblock'),a('SAMaskChanged',u(0),u(2))))
    for n,kw in [('unknown operation',{'op':'SAUnknownMaskOp'}),('unsupported bit',{'m':8}),('wrong owner',{'owner':N}),('invalid span',{'span':N}),('active handler',{'active':Y}),('budget',{'charged':N})]:
        add(f,'mask '+n,eq(mask(**kw),a('SAMaskDenied',u(2))))
    add(f,'query ignores absent input',eq(mask(m=2**64-1,op='SAQueryMask'),a('SAMaskChanged',u(2),u(2))))
    def setedit(old=3,s=resize,op='SAAddSet',writable=Y,charged=Y):
        return a('sa_set_edit',u(old),s,op,writable,charged)
    add(f,'emptyset initializes local output',eq(setedit(old=255,op='SAEmptySet'),a('SASetWritten',u(0))))
    add(f,'fillset initializes only chosen labels',eq(setedit(old=255,op='SAFillSet'),a('SASetWritten',u(7))))
    add(f,'addset preserves prior enabled member',eq(setedit(old=1),a('SASetWritten',u(3))))
    add(f,'duplicate addset is idempotent',eq(setedit(),a('SASetWritten',u(3))))
    for name,kw in [('invalid label',{'s':unknown}),('invalid input set',{'old':8}),('bad output span',{'writable':N}),('work denial',{'charged':N})]:
        add(f,name+' set unchanged',eq(setedit(**kw),a('SASetDenied',u(kw.get('old',3)))))
    flag=a('SAFlag',ctx,N)
    add(f,'ordinary handler sets boolean flag',eq(a('sa_flag_store',flag,ctx,Y,Y,Y,Y),a('SAFlag',ctx,Y)))
    add(f,'wrong incarnation cannot set flag',eq(a('sa_flag_store',flag,ctx2,Y,Y,Y,Y),flag))
    add(f,'no async flag store from adapter',eq(a('sa_flag_store',flag,ctx,Y,Y,N,Y),flag))
    add(f,'symbolic selected masks confined to label set',
        '∀(m : BitVec64). (∀(r : BitVec64). ((sa_set_ok(m) ∧ sa_set_ok(r)) → sa_set_ok(bvor(m,r))))')
    # routing
    f='routing';session=ident(100);ep=a('NEEndpoint',k,u(12),u(1));ep2=a('NEEndpoint',k,u(13),u(1))
    def sess(phase='NEAttached',epoch=7,owner=k):return a('NESession',session,owner,u(epoch),phase)
    def admit(s=sess(),id=session,epoch=7,e=ep,kind='NEGeometry',be=ep,bk='NEGeometry',auth=Y,cap=Y,live=Y,close=N,recv=Y,receipt=Y,charged=Y):
        return a('sa_terminal_admit',s,id,u(epoch),e,kind,be,bk,auth,cap,live,close,recv,receipt,charged)
    add(f,'geometry has resize label',eq(a('sa_terminal_label','NEGeometry'),resize))
    add(f,'attention has interrupt label',eq(a('sa_terminal_label','NEAttention'),intr))
    add(f,'explicit close has no signal label',eq(a('sa_terminal_label','NECloseNotice'),unknown))
    add(f,'authenticated geometry accepted',admit())
    add(f,'authenticated attention on bound channel',admit(kind='NEAttention',bk='NEAttention'))
    for n,kw in [('close never signal',{'s':sess('NEClosed'),'kind':'NECloseNotice','bk':'NECloseNotice','close':Y}),
                 ('detached',{'s':sess('NEDetached')}),('stale epoch',{'epoch':6}),('wrong session',{'id':ident(101)}),
                 ('endpoint mismatch',{'e':ep2}),('kind mismatch',{'kind':'NEAttention'}),('forged origin',{'auth':N}),
                 ('missing post capability',{'cap':N}),('dead guest',{'live':N}),('missing receive',{'recv':N}),
                 ('forged receipt',{'receipt':N}),('storage denial',{'charged':N}),('wrong owner generation',{'s':sess(owner=other)})]:
        add(f,n,no(admit(**kw)))
    def rs(last=3,p=Y,val=80,epoch=7):return a('SAResizeState',session,u(epoch),ep,u(last),p,u(val))
    initial=rs();latest=rs(4,Y,120)
    def ingest(s=initial,id=session,epoch=7,e=ep,seq=4,val=120,accepted=Y,stored=Y):
        return a('sa_resize_ingest',s,id,u(epoch),e,u(seq),u(val),accepted,stored)
    add(f,'latest geometry replaces older pending geometry',eq(ingest(),latest))
    for n,kw in [('duplicate',{'seq':3}),('older sequence',{'seq':2}),('different attachment',{'epoch':8}),
                 ('different endpoint',{'e':ep2}),('different session',{'id':ident(99)}),
                 ('unaccepted receipt',{'accepted':N}),('no storage reservation',{'stored':N})]:
        add(f,n+' preserves geometry',eq(ingest(**kw),initial))
    def consume(epoch=7,seq=4,consumed=Y,exact=Y,s=latest):
        return a('sa_resize_consume',s,u(epoch),u(seq),consumed,exact)
    add(f,'exact dispatch consumes current version',eq(consume(),rs(4,N,120)))
    for n,kw in [('old ack',{'seq':3}),('masked or deferred',{'consumed':N}),('stale attachment',{'epoch':6}),('forged consumption',{'exact':N})]:
        add(f,n+' preserves pending resize',eq(consume(**kw),latest))
    re=a('sa_resize_reattach',latest,session,u(8),ep,Y,Y)
    add(f,'reattach clears old pending keeps high-water',eq(re,rs(4,N,120,8)))
    add(f,'same epoch not replacement',eq(a('sa_resize_reattach',latest,session,u(7),ep,Y,Y),latest))
    add(f,'reattach needs authorization',eq(a('sa_resize_reattach',latest,session,u(8),ep,N,Y),latest))
    add(f,'stale ingress after reattach',eq(ingest(s=rs(4,N,120,8),seq=5),rs(4,N,120,8)))
    def proc(owner=k,paused=N,blocked=N,sh=N,phase='NERunning',reason='NENoEnd'):
        return a('NEProc',owner,phase,paused,blocked,N,sh,reason)
    latch=proc(sh=Y);st=a('SAShutdownState',k,N)
    add(f,'actual native shutdown latch',a('sa_shutdown_ready',st,latch,Y))
    for n,p,auth in [('no latch',proc(),Y),('wrong incarnation',proc(owner=other,sh=Y),Y),('untrusted observation',latch,N)]:
        add(f,n,no(a('sa_shutdown_ready',st,p,auth)))
    add(f,'deferred shutdown remains pending',eq(a('sa_shutdown_consume',st,latch,Y,N),st))
    add(f,'shutdown consumed once',eq(a('sa_shutdown_consume',st,latch,Y,Y),a('SAShutdownState',k,Y)))
    add(f,'no repeated shutdown from persistent latch',no(a('sa_shutdown_ready',a('SAShutdownState',k,Y),latch,Y)))
    # ordinary dispatch and exact return
    f='dispatch'
    def disp(s=intr,c=new,context=ctx,mask=0,p=proc(),receipt=Y,pending=Y,safe=Y,clear=Y,active=N,typed=Y,live=Y,charged=Y):
        return a('sa_dispatch',s,c,context,u(mask),p,receipt,pending,safe,clear,active,typed,live,charged)
    call=a('SACall',entry)
    add(f,'typed ordinary call',eq(disp(),call))
    add(f,'ignore discards only adapter event',eq(disp(c=old),'SADiscard'))
    add(f,'resize default discards',eq(disp(s=resize,c=default),'SADiscard'))
    for s in (intr,shutdown):add(f,'default orderly exit '+s,eq(disp(s=s,c=default),'SAOrderlyExit'))
    for n,kw in [('blocked process',{'p':proc(blocked=Y)}),('paused process',{'p':proc(paused=Y)}),
                 ('not safe point',{'safe':N}),('critical section',{'clear':N}),('nested callback',{'active':Y}),
                 ('masked occurrence',{'mask':1}),('resource unavailable',{'charged':N})]:
        add(f,n,eq(disp(**kw),'SADeferred'))
    for n,kw in [('unsupported label',{'s':unknown}),('bad receipt',{'receipt':N}),('no pending',{'pending':N}),
                 ('wrong process',{'p':proc(owner=other)}),('dead process',{'p':proc(phase='NEZombie',reason='NEForced')}),
                 ('raw entry',{'typed':N}),('stale entry',{'live':N}),('wrong image',{'context':ctxbad}),('unknown mask bits',{'mask':8})]:
        add(f,n,eq(disp(**kw),'SARejected'))
    active=a('SAActive',a('SAFrame',ctx,tok,u(4)),u(7))
    def begin(s=intr,c=new,context=ctx,mask=4,p=proc(),receipt=Y,pending=Y,safe=Y,clear=Y,in_call=N,typed=Y,live=Y,charged=Y,fresh=Y,reserved=Y):
        return a('sa_begin_checked',s,c,context,tok,u(mask),p,receipt,pending,safe,clear,in_call,typed,live,charged,fresh,reserved)
    add(f,'ordinary frame saves mask and blocks self and action mask',eq(begin(),active))
    for n,kw in [('no frame budget',{'reserved':N}),('reused token',{'fresh':N}),('unsafe cut',{'safe':N}),('recursive call',{'in_call':Y}),('ignored',{'c':old})]:
        add(f,n+' no frame',eq(begin(**kw),a('SANoFrame',u(4))))
    def finish(context=ctx,t=tok,live=Y,ret=Y,exact=Y,state=active):
        return a('sa_finish',state,context,t,live,ret,exact)
    add(f,'ordinary exact return restores old mask',eq(finish(),a('SANoFrame',u(4))))
    for n,kw in [('replacement context',{'context':ctx2}),('wrong token',{'t':ident(41)}),('dead owner',{'live':N}),('no ordinary return',{'ret':N}),('forged frame',{'exact':N})]:
        add(f,n+' no restore',eq(finish(**kw),active))
    add(f,'duplicate finish does not restore again',eq(finish(state=a('SANoFrame',u(4))),a('SANoFrame',u(4))))
    # interrupt plan and native service settlement
    f='interrupt';svc=a('NEService',u(30),u(1));caller=svc;opkey=a('NEOpKey',k,svc,ident(80));otherop=a('NEOpKey',k,svc,ident(81))
    wid=ident(90);w=a('SAWindow',wid,opkey,Y);disarmed=a('SAWindow',wid,opkey,N);capid=ident(91)
    cap=a('NECancelGrant',capid,caller,opkey)
    def op(phase='NEPending',c=N,value=0,key=opkey):return a('NEOp',key,phase,c,u(value))
    pend=op();requested=op(c=Y);done=op('NEDone',Y,12);committed=op('NECommitted',Y,12);cancelled=op('NECancelled',Y)
    def arm(c=new,context=ctx,mask=0,registered=Y,typed=Y,live=Y):return a('sa_arm_interrupt',c,context,u(mask),registered,typed,live)
    add(f,'typed opted in unmasked attention plan',arm())
    for n,kw in [('ignored',{'c':old}),('default',{'c':default}),('masked',{'mask':1}),('no opt in',{'registered':N}),('bad entry',{'typed':N}),('stale entry',{'live':N})]:
        add(f,n+' not armed',no(arm(**kw)))
    def window(win=w,context=ctx,o=pend,armed=Y,fresh=Y,charged=Y):return a('sa_window_admit',win,context,o,armed,fresh,charged)
    add(f,'new exact pending operation window admitted',window())
    for n,kw in [('disabled',{'win':disarmed}),('wrong requester',{'context':ctx2}),('different operation',{'o':op(key=otherop)}),
                 ('already cancelling',{'o':requested}),('committed',{'o':committed}),('unarmed',{'armed':N}),
                 ('reused binding',{'fresh':N}),('no budget',{'charged':N})]:
        add(f,n+' no window',no(window(**kw)))
    def cancel(win=w,id=wid,key=opkey,o=pend,grant=cap,presented=capid,who=caller,armed=Y,receipt=Y,auth=Y,live=Y,ol=Y):
        return a('sa_cancel',win,id,key,o,grant,presented,who,armed,receipt,auth,live,ol)
    add(f,'bridge requests exact cancellation, not result',eq(cancel(),requested))
    for n,kw in [('disabled window',{'win':disarmed}),('old registration',{'id':ident(90,2)}),('wrong operation',{'key':otherop}),
                 ('unarmed',{'armed':N}),('forged input',{'receipt':N}),('stale grant',{'auth':N}),('wrong caller',{'who':a('NEGuest',k)}),
                 ('wrong cap id',{'presented':ident(92)}),('dead caller',{'live':N}),('dead operation',{'ol':N})]:
        add(f,n+' no cancellation',eq(cancel(**kw),pend))
    add(f,'commit wins despite attention',eq(cancel(o=committed),committed))
    def result(win=w,id=wid,key=opkey,o=requested,exact=Y,cause=Y):return a('sa_io_result',win,id,key,o,exact,cause)
    add(f,'request is not EINTR',eq(result(),'SAIOPending'))
    add(f,'unpublished commit is not EINTR',eq(result(o=committed),'SAIOPending'))
    add(f,'actual committed partial result preserved',eq(result(o=done),a('SAIOValue',u(12))))
    add(f,'settled cancellation with exact cause is EINTR',eq(result(o=cancelled),'SAInterrupted'))
    add(f,'unrelated cancellation not EINTR',eq(result(o=cancelled,cause=N),'SANativeCancelled'))
    add(f,'native failure kept',eq(result(o=op('NEFailed',Y,9)),a('SAIOFailure',u(9))))
    for n,kw in [('stale binding',{'id':ident(90,2)}),('wrong op',{'key':otherop}),('wrong result',{'o':op(key=otherop)}),('untrusted settlement',{'exact':N})]:
        add(f,n,eq(result(**kw),'SAIORejected'))
    def wait(ready=N,allwake=Y,atomic=Y,deadline=N,interval=3,limit=5,charged=Y):
        return a('sa_wait_plan',ready,allwake,atomic,deadline,u(interval),u(limit),charged)
    add(f,'ready service cut never blocks',eq(wait(ready=Y),'SAWaitReady'))
    add(f,'complete atomic wake route',eq(wait(),'SAWaitOnRoute'))
    add(f,'one endpoint without other source wake is insufficient',eq(wait(allwake=N),'SAWaitRefused'))
    add(f,'lost wake cut refused',eq(wait(atomic=N),'SAWaitRefused'))
    add(f,'enforced bounded poll fallback',eq(wait(allwake=N,deadline=Y),'SAWaitBoundedPoll'))
    add(f,'no invented deadline',eq(wait(allwake=N,deadline=N),'SAWaitRefused'))
    add(f,'zero interval refused',eq(wait(allwake=N,deadline=Y,interval=0),'SAWaitRefused'))
    add(f,'selected interval ceiling',eq(wait(allwake=N,deadline=Y,interval=6),'SAWaitRefused'))
    add(f,'explicit alternate policy',eq(wait(allwake=N,deadline=Y,interval=6,limit=9),'SAWaitBoundedPoll'))
    add(f,'work denial before wait',eq(wait(charged=N),'SAWaitRefused'))
    # boundary and policy
    f='boundary'
    for feat in ('SASigaction','SASigset','SASigprocmask','SAAtomicFlag'):add(f,'selected '+feat,a('sa_feature',feat))
    for feat in ('SAKill','SARaise','SAJobControl','SACrashCatch','SAAsyncUpcall','SAPipeSignal','SARestart'):add(f,'refused '+feat,no(a('sa_feature',feat)))
    def usage(r,b,w):return a('NEUsage',u(r),u(b),u(w))
    def policy(r,b,w):return a('NEPolicy',u(r),u(b),u(w))
    acct=a('NEAccount',usage(1,8,2),usage(2,16,4),usage(3,24,6))
    caps=a('NECeilings',policy(2,16,5),policy(3,24,8),policy(4,32,10))
    def reserve(r=1,b=8,w=3,p=caps,valid=Y):return a('sa_admit',acct,p,u(r),u(b),u(w),valid)
    add(f,'exact admitted resource boundary',eq(reserve(),a('NEAccount',usage(2,16,5),usage(3,24,7),usage(4,32,9))))
    for n,kw in [('record refusal',{'r':2}),('byte refusal',{'b':9}),('work refusal',{'w':4}),('invalid scope',{'valid':N}),
                 ('owner refusal',{'p':a('NECeilings',policy(2,16,5),policy(2,24,8),policy(4,32,10))}),
                 ('global refusal',{'p':a('NECeilings',policy(2,16,5),policy(3,24,8),policy(3,32,10))})]:
        add(f,n+' no partial reservation',eq(reserve(**kw),acct))
    add(f,'larger explicit profile permits larger work',no(eq(reserve(r=2,b=16,w=4,p=a('NECeilings',policy(8,64,30),policy(8,64,30),policy(8,64,30))),acct)))
    add(f,'no reclaim from logical consume',eq(a('ne_release',acct,u(1),u(8),N),acct))
    add(f,'actual retirement leaves cumulative work',eq(a('ne_release',acct,u(1),u(8),Y),a('NEAccount',usage(0,0,2),usage(1,8,4),usage(2,16,6))))
    cg=a('NEControlGrant',tok,caller,k,u(16))
    def force(p=proc(),target=k,grant=cg,auth=Y,cl=Y,cut=Y,mask=7,active=Y,full=Y):
        return a('sa_native_force',p,target,grant,tok,caller,auth,cl,cut,u(mask),active,full)
    zombie=proc(phase='NEZombie',reason='NEForced')
    add(f,'native force independent of full mask and active callback',eq(force(),zombie))
    add(f,'native force independent of queue fullness',eq(force(mask=0,active=N,full=N),zombie))
    for n,kw in [('wrong target',{'target':other}),('missing force right',{'grant':a('NEControlGrant',tok,caller,k,u(8))}),('forged grant',{'auth':N}),('not scheduler cut',{'cut':N})]:
        add(f,n+' no force',eq(force(**kw),proc()))
    add(f,'protection fault remains terminal native result',eq(a('ne_finish',proc(),k,'NEProtectionFault',Y,Y),proc(phase='NEZombie',reason='NEProtectionFault')))
    add(f,'symbolic force independent of mask, active call and queue',
        f'∀(m : BitVec64). (∀(active : Bool). (∀(full : Bool). (sa_native_force({proc()},{k},{cg},{tok},{caller},ne_yes(),ne_yes(),ne_yes(),m,active,full)={zombie})))')
    return rows

def render(f,rows,hostile=False):
    return f'// SA148 user-space adapter: {f}; generated, not kernel semantics.\nimport "{PREFIX}{f}_core.kleis"\n\n'+'\n'.join(
        f'example "{("FALSE-" if hostile else "")}SA148 {f} {i:03d}: {name}" {{\n    assert({no(expr) if hostile else expr})\n}}\n'
        for i,(name,expr) in enumerate(rows,1))
def main():
    p=argparse.ArgumentParser();p.add_argument('--check',action='store_true');args=p.parse_args()
    for f,rows in all_rows().items():
        assert rows and len(set(n for n,e in rows))==len(rows)
        for hostile in (False,True):
            path=ROOT/'theories'/(PREFIX+f+('_false_witnesses' if hostile else '')+'.kleis')
            content=render(f,rows,hostile)
            if args.check:
                if path.read_text()!=content:raise SystemExit('stale generated witnesses: '+str(path))
            else:path.write_text(content)
        print(f'{f}: {len(rows)} positive / {len(rows)} hostile',flush=True)
if __name__=='__main__':main()
