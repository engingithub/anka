#!/usr/bin/env python3
"""Deterministically generate paired TC153 positive and explicitly false claims."""
import argparse
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
PREFIX='anka110_nls_'
FAMILIES=('surface','configuration','binding','catalog','lookup','resources')
Y,N='cf_yes()','cf_no()'
MAX=(1<<64)-1
U32=(1<<32)-1
def a(f,*args):return f+'('+','.join(map(str,args))+')'
def u(n):
    assert 0<=n<=MAX
    return a('cf_u',n)
def ident(n):return a('cf_id',n)
def b(x):return Y if x else N
def eq(x,y):return f'{x}={y}'
def no(e):return '¬('+e+')'
def typ(k):return a('IHKind',k) if k else 'IHUnavailable'
def make(f,defaults,kw):
    defaults.update(kw)
    return a(f,*defaults.values())
def header(**kw):return make('NIHeader',dict(t=ident(1),p=ident(2),auth=Y,guard=Y,sig=Y,link=Y,pp=Y,host=N),kw)
def provider(**kw):return make('NIProvider',dict(t=ident(1),i=ident(3),r=ident(4),link=Y,guard=Y,nls=Y,cleanup=Y,host=N),kw)
def obs(f='THPresent',checked=Y,t=ident(1),kind='THHeaderEvidence'):return a('THObservation',t,kind,f,checked)
def ctx(o=1,e=2,l=3,g=4):return a('NIContext',ident(o),u(e),ident(l),u(g))
def view(kind='FMDirectory',obj=4,gen=5,rev=6,ver=7,size=64):
    return a('FMView',a('FMKey',kind,u(1),u(2),u(3),u(obj),u(gen)),u(rev),u(ver),'FMNoExtent' if kind=='FMDirectory' else a('FMBytes',u(size)))
def bind(c=ctx(),d=8,v=view(),g=9):return a('NIBinding',c,ident(d),v,u(g))
def cat(binding=bind(),v=view('FMOrdinary',obj=12)):return a('NICatalog',binding,v)
def mo(**kw):return make('NIMo',dict(order='NILittle',rev=u(0),extent=u(64),count=u(1),orig=u(28),tran=u(36),hc=u(1),ho=u(44)),kw)
def wire(*x):return a('IHWire',*(u(i) for i in x))
def ptr(**kw):return make('CPPointer',dict(o=ident(3),g=u(4),lo=u(0),hi=u(8),pos=u(0),rights=u(1)),kw)
def string(**kw):return make('NIString',dict(p=ptr(),o=ident(3),g=u(4),e=u(8),l=u(7)),kw)
def hit(i=0,n=1,v=Y,p=Y):return a('NIHit',u(i),u(n),v,p)
def budget(w=100,t=200,r=300,e=20):return a('NIBudget',u(w),u(t),u(r),u(e))
def usage(w=10,t=20,r=30,e=3,f=N):return a('NIUsage',u(w),u(t),u(r),u(e),f)
def req(w=90,t=180,r=270,e=17):return a('NIRequest',u(w),u(t),u(r),u(e))
def table_oracle(n,o,s,e):return 0<=n<=U32 and 0<=o<=U32 and s>0 and o+n*s<=e
def all_rows():
    rows={f:[] for f in FAMILIES}
    def pos(n,e):rows[f].append((n,e))
    def neg(n,e):pos(n,no(e))
    f='surface'
    apis=[('NIGettext',1,False,False),('NIDgettext',2,False,False),('NIDCgettext',2,False,True),('NINgettext',2,True,False),('NIDngettext',3,True,False),('NIDcngettext',3,True,True),('NITextdomain',1,False,False),('NIBindtextdomain',2,False,False),('NICodeset',2,False,False)]
    for api,n,plural,category in apis:
        def shape(ns=n,ct=typ('TDULong' if plural else None),cg=typ('TDInt' if category else None),rt=Y,ci=Y,va=N):return a('NIShape',u(ns),ct,cg,rt,ci,va)
        pos(api+' exact declaration',a('ni_declaration',api,api,shape(),Y,Y))
        neg(api+' wrong arity',a('ni_declaration',api,api,shape(ns=n+1),Y,Y))
        if plural:neg(api+' same width wrong count rank',a('ni_declaration',api,api,shape(ct=typ('TDUInt')),Y,Y))
        if category:neg(api+' same width wrong category rank',a('ni_declaration',api,api,shape(cg=typ('TDLong')),Y,Y))
    for label,sh,p,g,link in [('nonpointer',shape(rt=N),Y,Y,'NICodeset'),('nonconst inputs',shape(ci=N),Y,Y,'NICodeset'),('variadic',shape(va=Y),Y,Y,'NICodeset'),('unprefixed',shape(),N,Y,'NICodeset'),('unprotected',shape(),Y,N,'NICodeset'),('wrong symbol',shape(),Y,Y,'NIBindtextdomain')]:
        neg(label,a('ni_declaration','NICodeset',link,sh,p,g))
    for api in ('NIDCgettext','NIDcngettext'):
        for c in (0,5,6,MAX):pos(api+' category '+str(c),eq(a('ni_category_ready',api,u(c)),b(c==5)))
    neg('domain query is not message lookup',a('ni_category_ready','NITextdomain',u(5)))
    f='configuration'
    def hf(h=header(),o=obs(),t=ident(1),p=ident(2)):return a('ni_header_fact',h,t,p,o)
    pos('verified target header present',eq(hf(),'THPresent'))
    for field,wrong in [('t',ident(9)),('p',ident(9)),('auth',N),('guard',N),('sig',N),('link',N),('pp',N),('host',Y)]:
        pos('header rejects '+field,eq(hf(header(**{field:wrong})),'THUnknown'))
    for label,o in [('unchecked',obs(checked=N)),('foreign',obs(t=ident(9))),('runtime not header',obs(kind='THRuntimeEvidence')),('unknown',obs('THUnknown'))]:
        pos(label,eq(hf(o=o),'THUnknown'))
    pos('absent header undefines',eq(a('ni_header_macro',header(),ident(1),ident(2),obs('THAbsent')),'THUndefine'))
    pos('present header defines one',eq(a('ni_header_macro',header(),ident(1),ident(2),obs()),'THDefineOne'))
    pos('unknown header unresolved',eq(a('ni_header_macro',header(),ident(1),ident(2),obs('THUnknown')),'THUnresolved'))
    def rf(p=provider(),o=obs(kind='THRuntimeEvidence')):return a('ni_runtime_fact',p,ident(1),ident(3),ident(4),o)
    pos('runtime accepted independently',eq(rf(),'THPresent'))
    for field,wrong in [('t',ident(8)),('i',ident(8)),('r',ident(8)),('link',N),('guard',N),('nls',N),('cleanup',N),('host',Y)]:
        pos('runtime rejects '+field,eq(rf(provider(**{field:wrong})),'THUnknown'))
    pos('header fact not runtime',eq(rf(o=obs()),'THUnknown'))
    pos('verified header diagnostic only',a('ni_diagnostic_ready',Y,Y,'THPresent',N))
    for enabled,utf8,h,r,dep,host in [(1,1,'THPresent','THPresent',1,0),(0,1,'THPresent','THPresent',1,0),(1,0,'THPresent','THPresent',1,0),(1,1,'THAbsent','THPresent',1,0),(1,1,'THUnknown','THPresent',1,0),(1,1,'THPresent','THUnknown',1,0),(1,1,'THPresent','THAbsent',1,0),(1,1,'THPresent','THPresent',0,0),(1,1,'THPresent','THPresent',1,1)]:
        pos(f'production {enabled}/{utf8}/{h}/{r}/{dep}/{host}',eq(a('ni_production_ready',b(enabled),b(utf8),h,r,b(dep),b(host)),b(enabled and utf8 and h==r=='THPresent' and dep and not host)))
    f='binding'
    def current(candidate=bind(),selected=bind(),context=ctx(),auth=Y):return a('ni_binding_current',candidate,selected,context,auth)
    pos('exact binding',current())
    for label,v in [('foreign owner',bind(c=ctx(o=6))),('other execution',bind(c=ctx(e=6))),('locale changed',bind(c=ctx(g=6))),('domain changed',bind(d=6)),('revision changed',bind(v=view(rev=8))),('binding generation changed',bind(g=8)),('ordinary not directory',bind(v=view('FMOrdinary')))]:
        neg(label,current(v))
    neg('no grant',current(auth=N))
    neg('wrong current context',current(context=ctx(l=6)))
    neg('zero execution even exact',current(bind(c=ctx(e=0)),bind(c=ctx(e=0)),ctx(e=0)))
    def change(old=bind(),expect=bind(),new=bind(g=10),flags=(Y,Y,Y,Y,Y)):return a('ni_change_binding',old,expect,new,ctx(),*flags)
    pos('fresh next generation',eq(change(),bind(g=10)))
    for i,label in enumerate(('authority','directory grant','copy','budget','atomicity')):
        flags=[Y]*5;flags[i]=N
        pos('mutation missing '+label,eq(change(flags=flags),bind()))
    pos('stale selection unchanged',eq(change(expect=bind(g=8)),bind()))
    pos('wrong domain unchanged',eq(change(new=bind(d=2,g=10)),bind()))
    pos('no generation wrap',eq(change(old=bind(g=MAX),expect=bind(g=MAX),new=bind(g=1)),bind(g=MAX)))
    def dom(q,r,c=Y,auth=Y,rs=Y):return a('ni_domain_change',ident(8),ident(9),ident(10),b(q),b(r),c,auth,rs)
    pos('null query',eq(dom(1,0),ident(8)))
    pos('default reset',eq(dom(0,1),ident(10)))
    pos('select named',eq(dom(0,0),ident(9)))
    pos('refused selection',eq(dom(0,0,auth=N),ident(8)))
    pos('UTF8 codeset chosen',a('ni_codeset_ready','NIUtf8',Y,Y,Y))
    neg('unsupported codeset refused',a('ni_codeset_ready','NIOtherCodeset',Y,Y,Y))
    pos('codeset query nonmutating',a('ni_codeset_ready','NIQueryCodeset',Y,N,N))
    neg('UTF8 mutation needs owned copy',a('ni_codeset_ready','NIUtf8',Y,N,Y))
    def selected(c=cat(),s=cat(),binding=bind(),flags=(Y,Y,Y,Y)):return a('ni_catalog_current',c,s,binding,ctx(),*flags)
    pos('exact ordinary catalog',selected())
    for i,label in enumerate(('authority','descendant','pin','readability')):
        flags=[Y]*4;flags[i]=N
        neg('catalog missing '+label,selected(flags=flags))
    neg('stale cached binding',selected(binding=bind(g=10)))
    neg('same size different version',selected(c=cat(v=view('FMOrdinary',obj=12,ver=8))))
    wrong=cat(v=view('FMModule',obj=12))
    neg('AOM cannot be ordinary catalog',selected(c=wrong,s=wrong))
    f='catalog'
    for label,w,e,rd,result in [('little',wire(222,18,4,149),4,Y,'NILittle'),('big',wire(149,4,18,222),4,Y,'NIBig'),('wrong',wire(0,18,4,149),4,Y,'NIBadOrder'),('short',wire(222,18,4,149),3,Y,'NIBadOrder'),('denied',wire(222,18,4,149),4,N,'NIBadOrder'),('nonbyte',wire(256,18,4,149),4,Y,'NIBadOrder')]:
        pos('magic '+label,eq(a('ni_magic',w,u(e),rd),result))
    for n,o,s,e in [(1,28,8,36),(1,28,8,35),(0,36,8,36),(0,37,8,36),(1,0,0,36),(U32,0,8,U32*8),(U32,0,8,U32*8-1),(U32+1,0,8,MAX),(1,U32+1,8,MAX),(2,U32,MAX,MAX),(1,0,MAX,MAX),(0,0,1,0),(2,24,8,40),(3,24,8,40)]:
        pos(f'table {n}/{o}/{s}/{e}',eq(a('ni_table',u(n),u(o),u(s),u(e)),b(table_oracle(n,o,s,e))))
    pos('revision0 little valid',a('ni_mo_ready',mo(),Y,Y))
    pos('revision0 big valid',a('ni_mo_ready',mo(order='NIBig'),Y,Y))
    for label,changes in [('bad order',dict(order='NIBadOrder')),('extension revision',dict(rev=u(1))),('truncated header',dict(extent=u(27))),('bad originals',dict(orig=u(63))),('bad translations',dict(tran=u(63))),('bad hash',dict(ho=u(63))),('count too wide',dict(count=u(U32+1)))]:
        neg(label,a('ni_mo_ready',mo(**changes),Y,Y))
    pos('optional hash omitted',a('ni_mo_ready',mo(hc=u(0),ho=u(U32)),Y,Y))
    neg('unvalidated decode',a('ni_mo_ready',mo(),N,Y))
    neg('unreadable catalog',a('ni_mo_ready',mo(),Y,N))
    for l,o,e,nul,rd in [(0,0,1,1,1),(0,1,1,1,1),(3,4,8,1,1),(4,4,8,1,1),(3,4,8,0,1),(3,4,8,1,0),(U32,U32,U32*2+1,1,1),(U32,U32,U32*2,1,1),(U32+1,0,MAX,1,1)]:
        pos(f'descriptor {l}/{o}/{e}/{nul}/{rd}',eq(a('ni_string_desc',u(l),u(o),u(e),b(nul),b(rd)),b(l<=U32 and o<=U32 and o+l+1<=e and nul and rd)))
    for i,n in [(0,0),(0,5),(1,5),(5,5),(6,5),(U32,U32),(U32+1,U32)]:
        pos(f'hash index {i}/{n}',eq(a('ni_hash_index',u(i),u(n)),b(i<=n<=U32)))
    f='lookup'
    def live(s=string(),cur=Y,auth=Y,nul=Y):return a('ni_string_live',s,cur,auth,nul)
    pos('validated string and terminator',live())
    for label,s,flags in [('missing terminator',string(),(Y,Y,N)),('stale',string(),(N,Y,Y)),('unauthenticated',string(),(Y,N,Y)),('short view',string(p=ptr(hi=u(7))),(Y,Y,Y)),('generation mismatch',string(p=ptr(g=u(5))),(Y,Y,Y)),('size overflow',string(l=u(MAX)),(Y,Y,Y)),('at end',string(p=ptr(pos=u(8))),(Y,Y,Y))]:
        neg(label,live(s,*flags))
    pos('catalog pointer readonly',a('ni_catalog_return',string(),ident(3),u(4),Y,Y,Y))
    neg('catalog pointer not granting write',a('ni_catalog_return',string(p=ptr(rights=u(3))),ident(3),u(4),Y,Y,Y))
    neg('catalog other object',a('ni_catalog_return',string(),ident(7),u(4),Y,Y,Y))
    neg('catalog other generation',a('ni_catalog_return',string(),ident(3),u(5),Y,Y,Y))
    def lookup(api='NINgettext',n=2,category=5,first=Y,second=Y,admitted=Y,outcome='NIHitFound',catalog=Y,record=hit(1,2),ro=Y):return a('ni_lookup',api,u(category),u(n),first,second,admitted,outcome,catalog,record,ro)
    pos('plural translated checked second form',eq(lookup(),a('NITranslated',u(1))))
    pos('singular translated first',eq(lookup(api='NIGettext',second=N,record=hit()),a('NITranslated',u(0))))
    for outcome in ('NIMissingCatalog','NIMissingMessage','NIMalformed','NIUnsupportedEncoding','NICatalogDenied','NIResourceRefusal'):
        for n in (0,1,2,MAX):
            pos(f'{outcome} n={n}',eq(lookup(n=n,outcome=outcome),'NIOriginalFirst' if n==1 else 'NIOriginalSecond'))
    for label,kw in [('bad catalog',dict(catalog=N)),('bad record',dict(record=hit(1,2,N))),('unchecked plural',dict(record=hit(1,2,Y,N))),('zero forms',dict(record=hit(0,0))),('out of range',dict(record=hit(2,2))),('writable result',dict(ro=N))]:
        pos(label,eq(lookup(**kw),'NIOriginalSecond'))
    for label,kw in [('first pointer invalid',dict(first=N)),('second pointer invalid',dict(second=N)),('unadmitted request',dict(admitted=N)),('wrong category',dict(api='NIDcngettext',category=6)),('binding not lookup',dict(api='NITextdomain'))]:
        pos(label,eq(lookup(**kw),'NIRefused'))
    f='resources'
    def res(q=req(),used=usage(),pol=budget()):return a('ni_reserve',used,pol,q)
    pos('exact all capacities',eq(res(),usage(100,200,300,20)))
    pos('work refusal',eq(res(req(w=91)),usage(f=Y)))
    for label,q in [('transient',req(t=181)),('retained',req(r=271)),('entries',req(e=18))]:
        pos(label+' refusal charges work only',eq(res(q),usage(w=100,f=Y)))
    pos('zero work refused',eq(res(req(w=0)),usage(f=Y)))
    pos('sticky failure',eq(res(used=usage(f=Y)),usage(f=Y)))
    pos('larger configured limits',eq(res(req(91,181,271,18),pol=budget(101,201,301,21)),usage(101,201,301,21)))
    for i,label in enumerate(('work','transient','retained','entries')):
        values=[0]*4;values[i]=MAX
        qs=[0]*4;qs[0]=1;qs[i]=1
        expected=values.copy();expected[0]=MAX if i==0 else 1
        pos(label+' overflow refused',eq(res(req(*qs),usage(*values),budget(MAX,MAX,MAX,MAX)),usage(*expected,f=Y)))
    def finish(q=req(),producer=budget(),consumer=budget(),valid=Y,auth=Y):return a('ni_finish',usage(),producer,consumer,q,valid,auth)
    pos('commit retained only releases scratch',eq(finish(),usage(100,20,300,20)))
    for label,kw in [('unvalidated',dict(valid=N)),('unauthorized',dict(auth=N)),('consumer work mismatch',dict(consumer=budget(w=101))),('consumer transient mismatch',dict(consumer=budget(t=201))),('consumer retained mismatch',dict(consumer=budget(r=301))),('consumer entries mismatch',dict(consumer=budget(e=21))),('reservation refused',dict(q=req(t=181)))]:
        pos(label+' exact rollback',eq(finish(**kw),usage(100,20,30,3,Y)))
    return rows
def render(f,rows,hostile=False):
    return f'// TC153 {f}; generated, formal only.\nimport "{PREFIX}{f}_core.kleis"\n\n'+'\n'.join(
        f'example "{("FALSE-" if hostile else "")}TC153 {f} {i:03d}: {n}" {{\n    assert({no(e) if hostile else e})\n}}\n' for i,(n,e) in enumerate(rows,1))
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
