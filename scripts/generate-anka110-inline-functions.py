#!/usr/bin/env python3
"""Generate paired TC157 witnesses from deterministic reference cases."""
import argparse
from itertools import product
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
PREFIX='anka110_inline_functions_'
FAMILIES=('specifiers','declarations','linkage','identity','calls','resources')
MAX=2**64-1
Y,N='ca_yes()','ca_no()'
def a(f,*xs): return f+'('+','.join(map(str,xs))+')'
def u(x): return a('ca_u',x)
def b(x): return Y if x else N
def eq(x,y): return f'{x}={y}'
def no(x): return '¬('+x+')'
def check(x,y=True): return x if y else no(x)
def spec(k='None',inline=False,valid=True): return a('IFSpecs','IF'+k,b(inline),b(valid))
SIG=a('CASignature','CAInteger(TDInt)',u(0),N,a('CAFill','CAVoid',u(0),'CAVoid'))
OTHER=SIG.replace('TDInt','TDUInt')
def decl(unit=1,name=7,s=SIG,k='None',inline=True,file=True,body=False,main=False,grammar=True,mutable=False,internal=False,visible='Unbound',valid=True):
    return a('IFDecl',u(unit),u(name),s,spec(k,inline,valid),*(b(x) for x in (file,body,main,grammar,mutable,internal)),'IF'+visible)
def tu(unit=1,name=7,s=SIG,link='External',inline=True,allfile=True,file=True,body=True,used=False,mutable=False,internal=False):
    return a('IFTU',u(unit),u(name),s,'IF'+link,*(b(x) for x in (inline,allfile,file,body,used,mutable,internal)))
def empty(unit=1,name=7,s=SIG): return a('inl_tu',u(unit),u(name),s)
def append(t,d,limit=8): return a('inl_declare',t,d,u(limit))
def finish(t): return a('inl_finish',t)
def program(name=7,s=SIG): return a('inl_program',u(name),s)
def ext(p,t): return a('inl_external',p,t)
def resolve(p,closed=True): return a('inl_resolve',p,b(closed))
def local(unit=1,name=7): return a('IFLocal',u(unit),u(name))
def glob(name=7): return a('IFGlobal',u(name))
def binding(key=local(),unit=1): return a('IFBinding',key,u(unit))
def counts(*ns): return a('IFCounts',*(u(n) for n in ns))
def all_rows():
    rows={f:[] for f in FAMILIES}
    def add(f,n,e): rows[f].append((f'TC157-{f}-{n}',e))
    f='specifiers'
    for k,i,v,token in product(('None','Static','Extern','Other'),(False,True),(False,True),('Inline','Static','Extern','Other')):
        nk=k if token=='Inline' else token
        ni=i or token=='Inline'
        nv=v and (token=='Inline' or (token in ('Static','Extern') and k=='None'))
        add(f,f'{k}-{int(i)}-{int(v)}-{token}',eq(a('inl_step',spec(k,i,v),'IFSp'+token),spec(nk,ni,nv)))
    for kind,main in product(('Function','Object','Typedef','Parameter','Member'),(False,True)):
        add(f,f'surface-{kind}-{main}',check(a('inl_surface',spec(inline=True),'IF'+kind,b(main),Y),kind=='Function' and not main))
    add(f,'ordinary-main',a('inl_surface',spec(),'IFFunction',Y,Y))
    add(f,'grammar-refused',no(a('inl_surface',spec(inline=True),'IFFunction',N,N)))
    for k,file,body in product(('None','Static','Extern'),(False,True),(False,True)):
        add(f,f'decl-{k}-{file}-{body}',check(a('inl_function_decl',spec(k,True),b(file),b(body),N,Y),(file or (not body and k!='Static'))))
    for l,k in product(('Unbound','Internal','External','Conflict'),('None','Static','Extern','Other')):
        expect='Conflict' if l=='Conflict' or k=='Other' or (l=='External' and k=='Static') else 'Internal' if k=='Static' or l=='Internal' else 'External'
        add(f,f'link-{l}-{k}',eq(a('inl_link','IF'+l,'IF'+k),'IF'+expect))
    add(f,'order-independent',eq(a('inl_step',a('inl_step','inl_empty_specs()','IFSpInline'),'IFSpStatic'),a('inl_step',a('inl_step','inl_empty_specs()','IFSpStatic'),'IFSpInline')))
    f='declarations'
    for k,i,body in product(('None','Static','Extern'),(False,True),(False,True)):
        t=append(empty(),decl(k=k,inline=i,body=body))
        l='Internal' if k=='Static' else 'External'
        expect=tu(link=l,inline=i,allfile=i and k!='Extern',body=body)
        add(f,f'first-{k}-{i}-{body}',eq(t,expect))
    for link,inline,allfile,body,used in product(('Internal','External'),(False,True),(False,True),(False,True),(False,True)):
        # Only reachable file-scope states: all-inline implies some inline.
        if allfile and not inline: continue
        typ=('IFInternalBody' if body else 'IFRejected' if used else 'IFNoBody') if link=='Internal' else ('IFInlineOnly' if allfile else 'IFExternalBody') if body else 'IFRejected' if inline else 'IFNoBody'
        add(f,f'finish-{link}-{inline}-{allfile}-{body}-{used}',eq(finish(tu(link=link,inline=inline,allfile=allfile,body=body,used=used)),typ))
    for m,h in product((False,True),repeat=2):
        if not (m or h): continue # already covered by finish matrix
        for link,allfile in (('Internal',True),('External',True),('External',False)):
            typ='IFInternalBody' if link=='Internal' else 'IFExternalBody' if not allfile else 'IFRejected' if m or h else 'IFInlineOnly'
            add(f,f'body-restrictions-{link}-{allfile}-{m}-{h}',eq(finish(tu(link=link,allfile=allfile,mutable=m,internal=h)),typ))
    t=tu(body=True)
    for name,d in [('ordinary-later',decl(inline=False,visible='External')),('extern-later',decl(k='Extern',visible='External'))]:
        add(f,name,eq(finish(append(t,d)),'IFExternalBody'))
    for name,d in [('duplicate-body',decl(body=True,visible='External')),('wrong-tu',decl(unit=2,visible='External')),('wrong-name',decl(name=8,visible='External')),('wrong-type',decl(s=OTHER,visible='External')),('external-then-static',decl(k='Static',visible='External')),('bad-spec',decl(valid=False,visible='External')),('body-in-block',decl(file=False,body=True,visible='External')),('body-flags-on-prototype',decl(mutable=True,visible='External')),('bad-visible-prior',decl(visible='Internal')),('inline-main',decl(main=True,visible='External'))]:
        add(f,name,eq(append(t,d),'IFInvalidTU'))
    for k in ('None','Extern','Static'):
        add(f,'internal-inherit-'+k,eq(finish(append(tu(link='Internal',body=False),decl(k=k,body=True,visible='Internal'))),'IFInternalBody'))
    add(f,'block-extern-does-not-convert',eq(finish(append(t,decl(k='Extern',file=False,visible='External'))),'IFInlineOnly'))
    add(f,'ordinary-first-inline-body',eq(finish(append(tu(inline=False,allfile=False,body=False),decl(body=True,visible='External'))),'IFExternalBody'))
    add(f,'invalid-sticky',eq(append('IFInvalidTU',decl()),'IFInvalidTU'))
    add(f,'zero-unit',eq(empty(unit=0),'IFInvalidTU'))
    add(f,'zero-name',eq(empty(name=0),'IFInvalidTU'))
    sig1=a('CASignature','CAInteger(TDInt)',u(1),N,a('CAFill','CAInteger(TDInt)',u(0),'CAInteger(TDInt)'))
    add(f,'selected-parameter-limit',eq(append(empty(s=sig1),decl(s=sig1,body=True),0),'IFInvalidTU'))
    add(f,'nondefault-parameter-limit',eq(finish(append(empty(s=sig1),decl(s=sig1,body=True),1)),'IFInlineOnly'))
    add(f,'missing-internal-used',eq(finish(a('inl_use',tu(link='Internal',body=False))),'IFRejected'))
    f='linkage'
    typ={'inline':lambda u:tu(unit=u,used=True),'external':lambda u:tu(unit=u,allfile=False),'decl':lambda u:tu(unit=u,inline=False,allfile=False,body=False),'unused-inline':lambda u:tu(unit=u),'internal':lambda u:tu(unit=u,link='Internal'),'used-decl':lambda u:tu(unit=u,inline=False,allfile=False,body=False,used=True)}
    # Program resolution tests exercise both orders, duplicate providers,
    # no-provider used and unused cases, and inline-only alternatives.
    for x,y in product(typ,repeat=2):
        ns=[x,y]; providers=[i+1 for i,t in enumerate(ns) if t=='external']
        expected='IFLinkRejected' if 'internal' in ns or len(providers)>1 or (not providers and any(t in ('inline','used-decl') for t in ns)) else a('IFResolved',u(providers[0]),u(7)) if providers else 'IFUnused'
        add(f,f'{x}-{y}',eq(resolve(ext(ext(program(),typ[x](1)),typ[y](2))),expected))
    p=ext(program(),typ['external'](1))
    add(f,'noncanonical-tu-order',eq(resolve(ext(ext(program(),typ['external'](2)),typ['unused-inline'](1))),'IFLinkRejected'))
    add(f,'duplicate-tu',eq(resolve(ext(p,typ['unused-inline'](1))),'IFLinkRejected'))
    add(f,'wrong-symbol',eq(resolve(ext(p,tu(unit=2,name=8))),'IFLinkRejected'))
    add(f,'wrong-signature',eq(resolve(ext(p,tu(unit=2,s=OTHER))),'IFLinkRejected'))
    add(f,'incomplete-set',eq(resolve(p,False),'IFLinkRejected'))
    add(f,'missing-body',eq(resolve(ext(program(),tu(body=False))),'IFLinkRejected'))
    add(f,'empty-unused',eq(resolve(program()),'IFUnused'))
    f='identity'
    x=binding(); z=binding(local(2),2); g=binding(glob(),3)
    add(f,'ordinary-static-same-key',eq(a('inl_bind_local',tu(link='Internal',inline=False,allfile=False)),x))
    add(f,'static-inline-same-key',eq(a('inl_bind_local',tu(link='Internal')),x))
    add(f,'other-unit-different-key',eq(a('inl_bind_local',tu(unit=2,link='Internal')),z))
    add(f,'internal-no-body',eq(a('inl_bind_local',tu(link='Internal',body=False)),'IFNoBinding'))
    add(f,'inline-only-not-local',eq(a('inl_bind_local',tu()),'IFNoBinding'))
    add(f,'external-provider',eq(a('inl_bind_global',a('IFResolved',u(3),u(7))),g))
    for r in ('IFUnused','IFLinkRejected',a('IFResolved',u(0),u(7))):
        add(f,'no-global-'+str(len(rows[f])),eq(a('inl_bind_global',r),'IFNoBinding'))
    for bind,bi in ((x,'local'),(z,'otherlocal'),(g,'global'),('IFNoBinding','none')):
        for requester,k,ki in product((1,2,3),(local(),local(2),glob()),('key',)):
            expected=(bi=='local' and requester==1 and k==local()) or (bi=='otherlocal' and requester==2 and k==local(2)) or (bi=='global' and k==glob())
            add(f,f'direct-{bi}-{requester}-{k}',check(a('inl_direct',bind,u(requester),k),expected))
    for i,j in product((x,z,g,'IFNoBinding'),repeat=2):
        add(f,'equality-'+str(len(rows[f])),check(a('inl_same_binding',i,j),i==j and i!='IFNoBinding'))
    for invalid in (binding(local(),2),binding(glob(),0),binding('IFNoKey',1),binding(local(0),0)):
        add(f,'malformed-binding-'+str(len(rows[f])),no(a('inl_same_binding',invalid,invalid)))
    f='calls'
    c=a('CAControl',u(40),u(99),u(1)); success=a('CAControl',u(4),u(44),u(2))
    v=a('CACodeValue',*(u(n) for n in (9,1,4,2,11,12)))
    t=a('IFTarget',x,*(u(n) for n in (9,1,4,2,16,11,12)))
    def invoke(val=v,target=t,bind=x,flags=(True,)*6,limit=4):
        return a('inl_indirect_call',c,val,target,bind,*(b(z) for z in flags),u(limit))
    add(f,'transported-protected-pointer',eq(invoke(),success))
    for i,n in enumerate(('metadata','current','execute','entry','packet','reserved')):
        flags=[True]*6;flags[i]=False
        add(f,n+'-denied',eq(invoke(flags=flags),c))
    for val in [a('CAPlain',u(4)),a('CANull',u(2)),a('CADataValue',u(7),'bvconst(1,32)',u(0),u(0),u(8),u(0))]:
        add(f,'kind-'+str(len(rows[f])),eq(invoke(val=val),c))
    fields=[9,1,4,2,11,12]
    for i,n in enumerate(('object','generation','entry','signature','context','domain')):
        vals=fields[:];vals[i]+=1
        add(f,n+'-mismatch',eq(invoke(val=a('CACodeValue',*(u(y) for y in vals))),c))
    add(f,'binding-mismatch',eq(invoke(bind=z),c))
    eg=binding(glob(),3)
    et=a('IFTarget',eg,*(u(n) for n in (9,1,4,2,16,11,12)))
    add(f,'canonical-global',eq(invoke(target=et,bind=eg),success))
    add(f,'alternate-provider-refused',eq(invoke(target=et,bind=binding(glob(),2)),c))
    add(f,'exclusive-depth',eq(invoke(limit=2),c))
    for req,k,expected in ((1,local(),success),(2,local(),c),(1,local(2),c),(1,glob(),c)):
        add(f,f'direct-{req}-{k}',eq(a('inl_direct_call',c,v,t,x,u(req),k,*([Y]*6),u(4)),expected))
    # Symbolic refinement: even a perfect binding does not replace TC144.
    add(f,'tc144-no-privilege-shortcut','∀ current : Bool . '+eq(a('inl_indirect_call',c,v,t,x,Y,'current',Y,Y,Y,Y,u(4)),a('ca_invoke',c,v,*(u(n) for n in (9,1,4,2,16,11,12)),'current',Y,Y,Y,Y,u(4))))
    f='resources'
    old=(2,3,1,128,9); delta=(1,1,1,32,2); cap=tuple(x+y for x,y in zip(old,delta))
    for idx in range(5):
        for diff in (-1,0,1):
            if diff==0 and idx!=0: continue # same exact boundary
            lim=list(cap);lim[idx]+=diff
            add(f,f'quota-{idx}-{diff}',check(a('inl_fits',counts(*old),counts(*delta),counts(*lim)),diff>=0))
            add(f,f'atomic-{idx}-{diff}',eq(a('inl_reserve',counts(*old),counts(*delta),counts(*lim),Y),counts(*(cap if diff>=0 else old))))
    add(f,'policy-unbound',eq(a('inl_reserve',counts(*old),counts(*delta),counts(*cap),N),counts(*old)))
    add(f,'work-must-be-charged',no(a('inl_fits',counts(*old),counts(1,1,1,32,0),counts(*cap))))
    add(f,'work-wrap',no(a('inl_fits',counts(0,0,0,0,MAX),counts(0,0,0,0,1),counts(1,1,1,1,MAX))))
    add(f,'byte-representation',no(a('inl_fits',counts(0,0,0,0,0),counts(1,1,1,1,1),counts(1,1,1,2**63,1))))
    add(f,'retire-live-only',eq(a('inl_retire',counts(*cap),counts(1,1,1,32,0),Y),counts(*old[:-1],cap[-1])))
    for d,auth in (((1,1,1,32,1),True),((10,1,1,32,0),True),((1,1,1,32,0),False)):
        add(f,'retire-refused-'+str(len(rows[f])),eq(a('inl_retire',counts(*cap),counts(*d),b(auth)),counts(*cap)))
    # Exact publication and fixed-point obligations are inherited unchanged.
    fixture=a('CEFixture',u(7),u(23),u(9))
    other=a('CEFixture',u(7),u(23),u(8))
    for change in ('none','bytes','length','epoch','format','policy','validation','authority','quota'):
        args=[fixture,other if change=='bytes' else fixture,u(24),u(25 if change=='length' else 24),u(2),u(3 if change=='epoch' else 2),u(144),u(143 if change=='format' else 144),*(b(change!=k) for k in ('policy','validation','authority','quota'))]
        add(f,'publication-'+change,check(a('ca_publish',*args),change=='none'))
    artifact=a('CEArtifact',fixture,u(24),u(12),u(16),u(4),u(143))
    changed=a('CEArtifact',other,u(24),u(12),u(16),u(4),u(143))
    inputs=a('CEInputs',a('CEFixture',u(3),u(15),u(6)),u(16),'cf_id(1)','cf_id(2)',u(143))
    for mode in ('none','bytes','first','second','lineage','abi'):
        add(f,'fixed-point-'+mode,check(a('ca_exact_fixed_point',artifact,changed if mode=='bytes' else artifact,inputs,inputs,*(b(mode!=x) for x in ('first','second','lineage','abi'))),mode=='none'))
    return rows
def render(f,rows,hostile=False):
    return ('// Generated TC157 witnesses. Do not edit.\nimport "'+PREFIX+f+'_core.kleis"\n\n'+''.join('example "'+n+('" {\n    assert('+ (no(e) if hostile else e)+')\n}\n\n') for n,e in rows)).rstrip()+'\n'
def main():
    p=argparse.ArgumentParser();p.add_argument('--check',action='store_true');args=p.parse_args()
    for f,rows in all_rows().items():
        if not rows or len({n for n,e in rows})!=len(rows) or len({e for n,e in rows})!=len(rows):
            raise ValueError(f'empty or duplicate witness: {f}')
        for hostile in (False,True):
            path=ROOT/'theories'/(PREFIX+f+('_false_witnesses' if hostile else '')+'.kleis')
            data=render(f,rows,hostile)
            if args.check:
                if path.read_text()!=data: raise ValueError(f'generated drift: {path}')
            else: path.write_text(data)
        print(f'{f}: {len(rows)} positive / {len(rows)} hostile')
if __name__=='__main__': main()
