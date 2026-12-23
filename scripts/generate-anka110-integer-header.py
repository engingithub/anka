#!/usr/bin/env python3
"""Generate paired TC152 witnesses with independent Python integer expectations."""
import argparse
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
PREFIX='anka110_integer_header_'
FAMILIES=('types','limits','constants','configuration','portability','resources')
Y,N='cf_yes()','cf_no()'
MAX=(1<<64)-1
def a(f,*args): return f+'('+','.join(map(str,args))+')'
def u(n): return a('cf_u',n & MAX)
def id(n): return a('cf_id',n)
def b(x): return Y if x else N
def eq(x,y): return f'{x}={y}'
def no(e): return '¬('+e+')'
def typ(k): return a('IHKind',k) if k else 'IHUnavailable'
def val(k,v): return a('IHInteger',k,u(v)) if k else 'IHNoValue'
def name(f,w=None,unsigned=False): return a('IH'+f,u(w),b(unsigned)) if w is not None else (a('IH'+f,b(unsigned)) if f in ('Max','Pointer') else 'IH'+f)
def lex(v,radix=10,phase=2,unsigned=False,longs=0,bad=False):
    return a('TDLex',u(radix),u(v),u(phase),b(unsigned),u(longs),u(0),b(bad))
def scanner_claim(t,n,expected):
    # The existing TC137 lexer witnesses bind each intermediate state. This
    # preserves the exact expression while avoiding repeated symbolic expansion.
    prev='seed';parts=[]
    for i,c in enumerate(t,1):
        state='s'+str(i)
        parts.append(f'let {state}={a("td_lex_step",prev,u(ord(c)))} in ')
        prev=state
    return '∀ seed : TDLex . seed=td_lex_start() → ('+''.join(parts)+eq(a('ih_constant',n,prev,Y),expected)+')'
def sample_names():
    for f in ('Exact','Least','Fast'):
        for w in (8,16,32,64):
            for uns in (False,True):
                if f=='Exact' and w==32:k=None
                elif f=='Fast' or w==32:k='TDInt' if not uns else 'TDUInt'
                else:k={8:('TDSChar','TDUChar'),16:('TDShort','TDUShort'),64:('TDLong','TDULong')}[w][uns]
                yield f'{f}{w} {"unsigned" if uns else "signed"}',name(f,w,uns),k
    for uns in (False,True):
        yield 'maximum '+str(uns),name('Max',unsigned=uns),('TDULong' if uns else 'TDLong')
        yield 'pointer integer '+str(uns),name('Pointer',unsigned=uns),None
    for label,k in [('Size','TDULong'),('Difference','TDLong'),('SigAtomic','TDInt'),('WChar','TDInt'),('WInt','TDInt')]:
        yield label,name(label),k
def info(k):
    widths={'TDSChar':8,'TDUChar':8,'TDShort':16,'TDUShort':16,'TDInt':64,'TDUInt':64,'TDLong':64,'TDULong':64}
    w=widths[k];uns=k.startswith('TDU');p='TDInt' if w<64 else k
    return w,uns,p,0 if uns else -(1<<(w-1)),(1<<(w if uns else w-1))-1
def pp(k,v):return val('TDULong' if k.startswith('TDU') else 'TDLong',v)
def header(**kw):
    values=dict(target=id(1),provider=id(2),authorized=Y,guarded=Y,aliases=Y,limits=Y,constants=Y,pp=Y,optional=Y,shared=Y,host=N)
    values.update(kw);return a('IHHeader',*values.values())
def obs(f='THPresent',checked=Y,t=id(1),kind='THHeaderEvidence'):return a('THObservation',t,kind,f,checked)
def cookie(**kw):
    v=dict(o=id(3),g=u(4),extent=u(24),at=u(8),k='TDInt',index=u(7),call=u(9))
    v.update(kw);return a('IHCookie',*v.values())
def ptr(**kw):
    v=dict(o=id(3),g=u(4),lo=u(8),hi=u(16),pos=u(8),rights=u(1))
    v.update(kw);return a('CPPointer',*v.values())
def wire(values):return a('IHWire',*(u(x) for x in values))
def budget(w=100,s=200,e=20):return a('ACBudget',u(w),u(s),u(e))
def usage(w=10,s=20,e=3,failed=N):return a('ACUsage',u(w),u(s),u(e),failed)

def all_rows():
    rows={f:[] for f in FAMILIES}
    def pos(n,e):rows[f].append((n,e))
    def neg(n,e):pos(n,no(e))
    f='types'
    for label,n,k in sample_names():
        pos(label+' selected alias',eq(a('ih_type',n),typ(k)))
        pos(label+' present status',eq(a('ih_present',n),b(k is not None)))
        if k:
            w,uns,p,low,high=info(k)
            pos(label+' exact object bytes',a('ih_object_bytes',n,k,u(w//8)))
            neg(label+' wrong byte extent',a('ih_object_bytes',n,k,u(w//8+1)))
            pos(label+' canonical declaration',a('ih_compatible',n,a('TDInteger',k)))
            other='TDULongLong' if uns else 'TDLongLong'
            neg(label+' wrong canonical rank',a('ih_compatible',n,a('TDInteger',other)))
        else:
            neg(label+' cannot masquerade as long',a('ih_compatible',n,a('TDInteger','TDLong')))
    for w in (0,1,7,24,63,65,128):
        for f0 in ('Exact','Least','Fast'):
            pos(f'{f0} unsupported {w}',eq(a('ih_type',name(f0,w)),typ(None)))
    for w in (8,16,64):
        n=name('Exact',w)
        neg(f'exact{w} not unsigned',a('ih_export',n,typ({8:'TDUChar',16:'TDUShort',64:'TDULong'}[w])))
    pos('TC137 pointer bytes unchanged',eq(a('th_sizeof','THProtectedPointerSize'),u(16)))
    pos('size_t rank unchanged',eq('td_size_type()','TDULong'))
    pos('ptrdiff_t rank unchanged',eq('td_difference_type()','TDLong'))
    def checked(dst,left,x,right,y):return a('ih_checked_add',dst,left,u(x),right,u(y))
    def result(k,v,overflow):return a('CKComputed',k,u(v),b(overflow))
    u8=name('Exact',8,True); l32=name('Least',32,True); e64=name('Exact',64,True)
    pos('TC146 uint8 overflow',eq(checked(u8,u8,255,u8,1),result('TDUChar',0,True)))
    pos('TC146 least32 holds 2^32',eq(checked(l32,l32,2**32-1,l32,1),result('TDUInt',2**32,False)))
    pos('TC146 uint64 overflow',eq(checked(e64,e64,MAX,e64,1),result('TDULong',0,True)))
    s64=name('Max',unsigned=False)
    pos('TC146 intmax overflow',eq(checked(s64,s64,2**63-1,s64,1),result('TDLong',-2**63,True)))
    for label,dst,left,right in [('absent destination',name('Exact',32),u8,u8),('absent left',u8,name('Pointer'),u8),('absent right',u8,u8,name('Exact',32,True))]:
        pos('TC146 '+label,eq(checked(dst,left,1,right,1),'CKInvalid'))
    f='limits'
    for label,n,k in sample_names():
        for m in ('IHMaximum','IHMinimum','IHWidth'):
            v='IHNoValue'
            if k:
                w,uns,p,low,high=info(k)
                if m=='IHMaximum':v=val(p,high)
                elif m=='IHMinimum' and not uns:v=val(p,low)
                elif m=='IHWidth':v=val('TDInt',w)
            pos(label+' '+m,eq(a('ih_limit',n,m),v))
    for label,n,k in sample_names():
        if k:
            w,uns,p,low,high=info(k)
            pos(label+' PP maximum type/value',a('ih_limit_export',n,'IHMaximum',val(p,high),pp(p,high)))
            neg(label+' wrong PP maximum',a('ih_limit_export',n,'IHMaximum',val(p,high),pp(p,high-1)))
    for n,w in [(name('Least',32),64),(name('Fast',8,True),64)]:
        neg('nominal width not actual '+n,a('ih_limit_export',n,'IHWidth',val('TDInt',32 if w==64 else 8),val('TDLong',32)))
    neg('UINT8_MAX not unsigned int',a('ih_limit_export',name('Exact',8,True),'IHMaximum',val('TDUInt',255),val('TDULong',255)))
    neg('INT64_MIN not positive max',a('ih_limit_export',name('Exact',64),'IHMinimum',val('TDLong',(1<<63)-1),val('TDLong',(1<<63)-1)))
    f='constants'
    for label,n,k in sample_names():
        if 'Least' not in label and 'maximum' not in label:continue
        w,uns,p,low,high=info(k)
        for v in sorted({0,1,high-1,high}):
            pos(label+' constant '+str(v),eq(a('ih_constant',n,lex(v),Y),val(p,v)))
            pos(label+' PP constant '+str(v),a('ih_const_export',n,lex(v),Y,val(p,v),pp(p,v),Y))
        if high<MAX:pos(label+' over limit',eq(a('ih_constant',n,lex(high+1),Y),'IHNoValue'))
        pos(label+' lexer overflow',eq(a('ih_constant',n,lex(0,bad=True),Y),'IHNoValue'))
    n=name('Least',8,True)
    for token,v in [('0',0),('0377',255),('0xff',255),('0b101',5),("1'2",12)]:
        pos('actual scanner '+token,scanner_claim(token,n,val('TDInt',v)))
    for token in ('0x','09','1U','1L','-1','1+2','1.0','0b2'):
        pos('reject token '+token,scanner_claim(token,n,'IHNoValue'))
    for label,s,one in [('two tokens',lex(2),N),('incomplete',lex(0,phase=3),Y),('suffix',lex(1,phase=5,unsigned=True),Y),('wrong radix',lex(1,radix=3),Y)]:
        pos(label+' rejected',eq(a('ih_constant',n,s,one),'IHNoValue'))
    for bad in (name('Exact',8),name('Fast',8),name('Pointer'),name('Least',128),'IHSize'):
        pos('macro absent '+bad,eq(a('ih_constant',bad,lex(1),Y),'IHNoValue'))
    neg('narrow unsigned macro has promoted signed type',a('ih_const_export',n,lex(255),Y,val('TDUChar',255),pp('TDInt',255),Y))
    neg('not ICE',a('ih_const_export',n,lex(255),Y,val('TDInt',255),pp('TDInt',255),N))
    neg('reject cannot be ICE',a('ih_const_export',n,lex(256),Y,'IHNoValue','IHNoValue',Y))
    f='configuration'
    h=header()
    def fact(h=h,o=obs(),t=id(1),p=id(2)):return a('ih_have_stdint',h,t,p,o)
    pos('checked current target publishes presence',eq(fact(),'THDefineOne'))
    for field in ('authorized','guarded','aliases','limits','constants','pp','optional','shared','host'):
        bad=header(**{field:Y if field=='host' else N})
        pos('incomplete '+field+' remains unknown',eq(fact(bad),'THUnresolved'))
        neg('incomplete '+field+' version claim',a('ih_version_claim',bad,id(1),id(2),Y,val('TDLong',202311)))
    for label,o in [('unknown',obs('THUnknown')),('unchecked',obs(checked=N)),('wrong target',obs(t=id(8))),('runtime evidence',obs(kind='THRuntimeEvidence')),('compiler evidence',obs(kind='THCompilerEvidence'))]:
        pos(label+' remains unknown',eq(fact(o=o),'THUnresolved'))
    pos('checked absent is undefined',eq(fact(o=obs('THAbsent')),'THUndefine'))
    pos('stale provider unknown',eq(fact(p=id(3)),'THUnresolved'))
    pos('zero selected target unknown',eq(fact(t=id(0)),'THUnresolved'))
    pos('unreviewed version claim invalid',no(a('ih_version_claim',h,id(1),id(2),N,val('TDLong',202311))))
    pos('reviewed C23 version claim',a('ih_version_claim',h,id(1),id(2),Y,val('TDLong',202311)))
    neg('wrong version',a('ih_version_claim',h,id(1),id(2),Y,val('TDLong',202000)))
    neg('wrong version rank',a('ih_version_claim',h,id(1),id(2),Y,val('TDInt',202311)))
    f='portability'
    def read(p=ptr(),c=cookie(),call=u(9),k='TDInt',live=Y,auth=Y,load=Y):return a('ih_cookie_read',p,c,call,k,live,auth,load)
    pos('live exact typed scalar cookie',eq(read(),val('TDInt',7)))
    pos('long Idx route',eq(read(c=cookie(k='TDLong'),k='TDLong'),val('TDLong',7)))
    pos('zero scalar not null pointer',eq(read(c=cookie(index=u(0))),val('TDInt',0)))
    for label,kw in [('wrong object',dict(p=ptr(o=id(8)))),('stale generation',dict(p=ptr(g=u(3)))),('wrong position',dict(p=ptr(pos=u(9)))),('short view',dict(p=ptr(hi=u(15)))),('wrong rights',dict(p=ptr(rights=u(2)))),('short object',dict(c=cookie(extent=u(15)))),('dead',dict(live=N)),('unauthentic',dict(auth=N)),('untyped load',dict(load=N)),('expired call',dict(call=u(10))),('negative index',dict(c=cookie(index=u(-1)))),('wrong rank',dict(k='TDLong')),('unsigned index',dict(c=cookie(k='TDUInt'),k='TDUInt')),('fabricated bytes',dict(p=a('CPBytes',id(7)))),('unaligned pointer',dict(p=ptr(lo=u(7),pos=u(7),hi=u(15)),c=cookie(at=u(7))))]:
        pos(label+' read refused',eq(read(**kw),'IHNoValue'))
    for typed in (False,True):
        for sync in (False,True):
            for escape in (False,True):
                for roundtrip in (False,True):
                    pos('cookie route '+str((typed,sync,escape,roundtrip)),eq(a('ih_cookie_route',b(typed),b(sync),b(escape),b(roundtrip)),b(typed and sync and not escape and not roundtrip)))
    for label,v,k,node,sub,prior,expected in [('matching',val('TDInt',7),'TDInt',7,Y,N,Y),('different',val('TDInt',7),'TDInt',8,Y,N,N),('non-subexp',val('TDInt',7),'TDInt',7,N,N,N),('invalid','IHNoValue','TDInt',7,Y,N,N),('preserve set','IHNoValue','TDInt',7,Y,Y,Y),('rank mismatch',val('TDLong',7),'TDInt',7,Y,N,N)]:
        pos('mark '+label,eq(a('ih_mark_optional',v,k,u(node),sub,prior),expected))
    for order,bo in [('IHLittle','little'),('IHBig','big')]:
        for v in (0,1,255,256,65535,65536,0x12345678,0x80000000,0xfffffffe,0xffffffff):
            w=wire(v.to_bytes(4,bo))
            pos(order+' decode '+str(v),eq(a('ih_decode32',w,order,u(1),u(5),Y),val('TDUInt',v)))
            pos(order+' encode '+str(v),eq(a('ih_encode32',u(v),order,u(1),u(5),Y),w))
        for label,v,off,extent,write in [('overflow',1<<32,0,4,Y),('short',1,1,4,Y),('wrap',1,MAX-1,MAX,Y),('unwritable',1,0,4,N)]:
            pos(order+' '+label,eq(a('ih_encode32',u(v),order,u(off),u(extent),write),'IHBadWire'))
        for label,w,off,extent,readok in [('nonbyte',wire([256,0,0,0]),0,4,Y),('short',wire([1,0,0,0]),1,4,Y),('no read',wire([1,0,0,0]),0,4,N),('wrap',wire([1,0,0,0]),MAX-1,MAX,Y)]:
            pos(order+' reject '+label,eq(a('ih_decode32',w,order,u(off),u(extent),readok),'IHNoValue'))
    f='resources'
    def reserve(w,s,e,used=usage(),policy=budget()):return a('ih_reserve',used,policy,u(w),u(s),u(e))
    pos('exact limit',eq(reserve(90,180,17),usage(100,200,20)))
    pos('work refusal',eq(reserve(91,180,17),usage(10,20,3,Y)))
    pos('scratch refusal charged work',eq(reserve(90,181,17),usage(100,20,3,Y)))
    pos('entry refusal charged work',eq(reserve(90,180,18),usage(100,20,3,Y)))
    pos('sticky failure',eq(reserve(1,1,1,usage(failed=Y)),usage(failed=Y)))
    pos('larger configurable limits',eq(reserve(91,181,18,policy=budget(101,201,21)),usage(101,201,21)))
    pos('smaller configurable limits',eq(reserve(1,1,1,policy=budget(10,20,3)),usage(10,20,3,Y)))
    pos('work cannot wrap',eq(reserve(1,0,0,usage(MAX,0,0),budget(MAX,MAX,MAX)),usage(MAX,0,0,Y)))
    pos('scratch cannot wrap',eq(reserve(1,1,0,usage(0,MAX,0),budget(MAX,MAX,MAX)),usage(1,MAX,0,Y)))
    pos('entries cannot wrap',eq(reserve(1,0,1,usage(0,0,MAX),budget(MAX,MAX,MAX)),usage(1,0,MAX,Y)))
    pos('finish releases transient',eq(a('ac_finish',usage(),usage(100,200,20),Y),usage(100,20,3)))
    pos('failure releases transient only',eq(a('ac_finish',usage(),usage(100,200,20),N),usage(100,20,3,Y)))
    def publication(h=header(),used=usage(),prod=budget(),cons=budget(),valid=Y):return a('ih_publish',h,id(1),id(2),used,prod,cons,valid)
    pos('checked publication',publication())
    for label,kw in [('failed reservation',dict(used=usage(failed=Y))),('header missing aliases',dict(h=header(aliases=N))),('unvalidated',dict(valid=N)),('work mismatch',dict(cons=budget(101,200,20))),('scratch mismatch',dict(cons=budget(100,201,20))),('entry mismatch',dict(cons=budget(100,200,21))),('unaccounted work',dict(used=usage(101,20,3))),('unaccounted scratch',dict(used=usage(10,201,3))),('unaccounted entries',dict(used=usage(10,20,21)))]:neg(label,publication(**kw))
    return rows
def render(f,rows,hostile=False):
    return f'// TC152 {f}; generated, formal only.\nimport "{PREFIX}{f}_core.kleis"\n\n'+'\n'.join(
        f'example "{("FALSE-" if hostile else "")}TC152 {f} {i:03d}: {n}" {{\n    assert({no(e) if hostile else e})\n}}\n' for i,(n,e) in enumerate(rows,1))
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
