#!/usr/bin/env python3
"""Deterministic TC151 positive / exact-negation witnesses."""
import argparse
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
PREFIX = 'anka110_array_count_'
FAMILIES = ('shape', 'operand', 'lowering', 'resources', 'surface')
Y, N = 'cf_yes()', 'cf_no()'
MAX = (1 << 64) - 1
FIELD = (1 << 30) - 1
REJECT = 'ACRejected'
def u(n): return f'cf_u({n})'
def a(n,*xs): return n+'('+','.join(map(str,xs))+')'
def eq(x,y): return f'{x}={y}'
def no(s): return '¬('+s+')'
def scalar(k='TDInt'): return a('na_scalar',k)
def typ(t): return a('nadc_type',t)
def ptr(t): return a('na_pointer',t)
def arr(e,n,bytes=2**40,depth=64): return a('na_array',e,u(n),u(bytes),u(depth))
def desc(t,size,align,depth=1,valid=Y): return a('NAType',t,u(size),u(align),u(depth),valid)
def const(n,k='TDULong'): return a('ACConstant',k,u(n))
def query(t,e,bound='ACFixed',checked=Y,el=FIELD,bytes=2**40,depth=64):
    return a('ac_query',t,e,bound,checked,u(el),u(bytes),u(depth))
def boundq(selected,t,e,bound='ACFixed',checked=Y,el=FIELD,bytes=2**40,depth=64):
    return a('ac_bound_query',selected,t,e,bound,checked,u(el),u(bytes),u(depth))
def immediate(n,k='TDULong'): return a('ACImmediate',k,u(n))
def usage(w=0,s=0,e=0,f=N): return a('ACUsage',u(w),u(s),u(e),f)
def budget(w=100,s=100,e=10): return a('ACBudget',u(w),u(s),u(e))
def reserve(used=usage(),p=budget(),w=1,s=1,e=1): return a('ac_reserve',used,p,u(w),u(s),u(e))

def all_rows():
    rows={f:[] for f in FAMILIES}
    def pos(n,e): rows[f].append((n,e))
    def neg(n,e): pos(n,no(e))
    f='shape'
    i=scalar(); c=scalar('TDChar'); p=ptr(typ(i))
    for k in ('TDBool','TDChar','TDSChar','TDUChar','TDShort','TDUShort','TDInt','TDUInt','TDLong','TDULong','TDLongLong','TDULongLong'):
        e=scalar(k)
        pos('element kind '+k,eq(query(arr(e,17),e),const(17)))
    for n in (1,2,7,65536,65537,FIELD):
        pos('extent '+str(n),eq(query(arr(c,n),c),const(n)))
    for n in (0,FIELD+1,MAX):
        pos('invalid extent '+str(n),eq(query(arr(c,n,MAX),c,bytes=MAX),REJECT))
    for e,n in ((i,7),(p,7),(desc(a('TDStruct',a('cf_id',1)),144,8,0),7)):
        pos('count independent of element width '+e[:50],eq(query(arr(e,n),e),const(n)))
    row=arr(i,4); matrix=arr(row,3); cube=arr(matrix,2)
    for name,t,e,n in [('row',row,i,4),('matrix',matrix,row,3),('cube',cube,matrix,2)]:
        pos(name+' outer only',eq(query(t,e),const(n)))
    pos('matrix bytes predecessor',eq(a('na_sizeof',matrix),u(96)))
    pos('matrix count not flat elements',no(eq(query(matrix,row),const(12))))
    pos('size_t identity not merely width',eq(a('td_size_type'),'TDULong'))
    pos('size_t 64 bit unsigned',a('td_unsigned','TDULong')+' ∧ '+eq(a('td_width','TDULong'),u(64)))
    for kind in ('TDInt','TDUInt','TDLong','TDULongLong'):
        neg('distinct result kind '+kind,eq(query(row,i),const(4,kind)))
    t=typ(row)
    for name,ty,sz,al,dep,valid in [
        ('wrong bytes',t,31,8,1,Y),('wrong alignment',t,32,16,1,Y),
        ('wrong depth',t,32,8,2,Y),('invalid node',t,32,8,1,N),
        ('wrong element',a('TDArray',typ(c),u(4)),32,8,1,Y),
        ('scalar descriptor',typ(i),32,8,1,Y),
        ('unknown qualifier',a('TDQualified',t,u(4)),32,8,1,Y)]:
        pos(name+' rejected',eq(query(desc(ty,sz,al,dep,valid),i),REJECT))
    for q in (1,2,3):
        pos('qualified array '+str(q),eq(query(desc(a('TDQualified',t,u(q)),32,8),i),const(4)))
    for name,kw in [('variable',{'bound':'ACVariable'}),('incomplete',{'bound':'ACIncomplete'}),('unchecked',{'checked':N}),('count budget',{'el':3}),('byte budget',{'bytes':31}),('depth budget',{'depth':0})]:
        pos(name+' rejected',eq(query(row,i,**kw),REJECT))
    pos('exact budgets accepted',eq(query(row,i,el=4,bytes=32,depth=1),const(4)))
    pos('enlarged selected count allowed',eq(query(arr(c,65537),c,el=65537),const(65537)))
    pos('smaller selected count refused',eq(query(arr(c,65537),c,el=65536),REJECT))
    huge=desc(a('TDStruct',a('cf_id',2)),2**63,8,0)
    pos('product overflow refused',eq(query(arr(huge,2,MAX),huge,bytes=MAX),REJECT))
    invalid=desc('TDVoid',0,1,0,N)
    pos('incomplete element refused',eq(query(arr(invalid,4),invalid),REJECT))
    pos('pointer is not array',eq(query(p,i),REJECT))
    f='operand'
    for context in ('ACDirect','ACTypeName'):
        pos(context+' suppresses decay',eq(a('ac_operand',t,context),t))
        pos(context+' yields count',eq(boundq(a('ac_operand',t,context),row,i),const(4)))
    for context in ('ACParameter','ACPointerValue','ACAddress'):
        selected=a('ac_operand',t,context)
        neg(context+' not array',a('ac_array_type',selected))
        pos(context+' cannot substitute descriptor',eq(boundq(selected,row,i),REJECT))
    pos('alias retained',eq(a('na_type_alias',row),row))
    pos('parameter array of arrays adjusts one layer',eq(a('ac_operand',typ(matrix),'ACParameter'),a('TDPointer',t)))
    pos('pointer to array is a pointer',eq(query(ptr(t),row),REJECT))
    pos('dereference pointer to array selects row',eq(boundq(a('ac_deref',a('TDPointer',t)),row,i),const(4)))
    pos('ordinary pointer dereference is scalar',eq(boundq(a('ac_deref',a('TDPointer',typ(i))),row,i),REJECT))
    pos('subscript matrix selects row type',eq(boundq(a('ac_subscript',typ(matrix),Y),row,i),const(4)))
    pos('subscript pointer to matrix selects matrix type',eq(boundq(a('ac_subscript',a('TDPointer',typ(matrix)),Y),matrix,row),const(3)))
    pos('scalar subscript not array',eq(boundq(a('ac_subscript',t,Y),row,i),REJECT))
    pos('invalid index type refused',eq(boundq(a('ac_subscript',typ(matrix),N),row,i),REJECT))
    pos('address of array then type-only dereference',eq(a('ac_deref',a('ac_address',t)),t))
    pos('qualified element retained by decay',eq(a('ac_operand',a('TDQualified',t,u(1)),'ACPointerValue'),a('TDPointer',a('td_qualify',typ(i),u(1)))))
    pos('inferred bound admitted after completion',a('na_array_completion',u(0),u(4),Y))
    neg('unchecked inference refused',a('na_array_completion',u(0),u(4),N))
    neg('cannot complete with zero',a('na_array_completion',u(0),u(0),Y))
    for n in (0,1,3,4,129):
        pos('decoded string count includes NUL '+str(n),a('ac_literal',u(n),u(n+1),u(n+1)))
        pos('string array count '+str(n),eq(query(arr(c,n+1),c),const(n+1)))
        neg('string storage missing terminator '+str(n),a('ac_literal',u(n),u(n),u(n+1)))
    neg('literal size overflow',a('ac_literal',u(MAX),u(0),u(MAX)))
    neg('literal budget too small',a('ac_literal',u(3),u(4),u(3)))
    f='lowering'
    r=query(row,i); plan=immediate(4); pure='ac_pure()'
    def emission(r=r,p=plan,e=pure,rt=N,ice=Y): return a('ac_emission',r,p,e,rt,ice)
    pos('query emits immediate',eq(a('ac_plan',r),plan))
    pos('rejection has no plan',eq(a('ac_plan',REJECT),'ACNoPlan'))
    pos('pure compile time constant',emission())
    pos('rejected no effect no constant',emission(REJECT,'ACNoPlan',ice=N))
    for n in (0,3,5,32,MAX):
        neg('wrong immediate '+str(n),emission(p=immediate(n)))
    neg('signed immediate',emission(p=immediate(4,'TDLong')))
    neg('no compile time constant',emission(ice=N))
    neg('runtime query path',emission(rt=Y))
    neg('rejection cannot emit result',emission(r=REJECT,ice=N))
    neg('rejection is not ICE',emission(REJECT,'ACNoPlan',ice=Y))
    neg('zero fabricated constant',emission(const(0),immediate(0)))
    neg('signed fabricated constant',emission(const(4,'TDLong'),immediate(4,'TDLong')))
    for j,name in enumerate(('evaluation','read','write','call','pointer check','allocation','authority change','operand relocation')):
        effect=a('ACEffects',*[u(int(k==j)) for k in range(8)])
        neg('forbidden '+name,emission(e=effect))
        neg('rejected query no '+name,emission(REJECT,'ACNoPlan',effect,ice=N))
        neg('ABI2 effect mismatch '+name,a('ac_pair',r,plan,plan,pure,effect,Y,Y))
    pos('both paths same pure immediate',a('ac_pair',r,plan,plan,pure,pure,Y,Y))
    pos('both paths reject',a('ac_pair',REJECT,'ACNoPlan','ACNoPlan',pure,pure,N,N))
    neg('Stage3 wrong value',a('ac_pair',r,immediate(3),plan,pure,pure,Y,Y))
    neg('ABI2 wrong value',a('ac_pair',r,plan,immediate(3),pure,pure,Y,Y))
    neg('ABI2 lacks ICE',a('ac_pair',r,plan,plan,pure,pure,Y,N))
    f='resources'
    start=usage(10,20,3)
    admitted=reserve(start,budget(),90,80,7)
    pos('exact reservation',eq(admitted,usage(100,100,10)))
    pos('finish restores transient charges only',eq(a('ac_finish',start,admitted,Y),usage(100,20,3)))
    pos('error sticky after finish',eq(a('ac_finish',start,admitted,N),usage(100,20,3,Y)))
    for name,w,s,e,w_after in [('work',91,80,7,10),('scratch',90,81,7,100),('entries',90,80,8,100),('zero work',0,1,1,10)]:
        pos(name+' refusal atomic',eq(reserve(start,budget(),w,s,e),usage(w_after,20,3,Y)))
    pos('prior failure cannot recover',eq(reserve(usage(10,20,3,Y)),usage(10,20,3,Y)))
    for i,name in enumerate(('work','scratch','entries')):
        values=[0,0,0]; values[i]=MAX
        pos(name+' cannot wrap',eq(reserve(usage(*values),budget(MAX,MAX,MAX)),usage(*(values if i==0 else [1,*values[1:]]),Y)))
    pos('larger selected policy accepted',eq(reserve(start,budget(200,200,30),91,81,8),usage(101,101,11)))
    pos('smaller policy no hidden default',eq(reserve(start,budget(11,20,3),1,1,0),usage(11,20,3,Y)))
    good=usage(100,20,3); b=budget()
    pos('validated publication',a('ac_publish',r,good,b,b,Y))
    for name,rr,uu,bb,v in [('reject',REJECT,good,b,Y),('failed query',r,usage(100,20,3,Y),b,Y),('unvalidated module',r,good,b,N),
         ('work mismatch',r,good,budget(101,100,10),Y),('scratch mismatch',r,good,budget(100,101,10),Y),('entries mismatch',r,good,budget(100,100,11),Y)]:
        neg(name+' cannot publish',a('ac_publish',rr,uu,b,bb,v))
    f='surface'
    def header(binding='ACIntrinsic',auth=Y,guard=Y,k='TDULong',copies=1,claim=N):
        return a('ACHeader',binding,auth,guard,k,u(copies),claim)
    h=header()
    pos('target-owned header admitted',a('ac_header',h))
    def hquery(h,result=const(4)):
        return a('ac_header_result',h,result)
    for name,kw in [('sizeof ratio',{'binding':'ACSizeRatio'}),('runtime function',{'binding':'ACFunction'}),('host header',{'binding':'ACHostHeader'}),('absent',{'binding':'ACAbsent'}),('unauthorized',{'auth':N}),('no include guard',{'guard':N}),('wrong result kind',{'k':'TDUInt'}),('lost operand',{'copies':0}),('duplicated operand',{'copies':2}),('false C23 header claim',{'claim':Y})]:
        bad=header(**kw)
        neg(name+' not target binding',a('ac_header',bad))
        pos(name+' cannot produce count',eq(hquery(bad),REJECT))
    pos('public header binds array query',eq(hquery(h),const(4)))
    pos('public header preserves rejected operand decision',eq(hquery(h,REJECT),REJECT))
    pos('public header preserves singleton count',eq(hquery(h,const(1)),const(1)))
    pos('public header preserves maximum representable checked count',eq(hquery(h,const(FIELD)),const(FIELD)))
    return rows

def render(f,rows,hostile=False):
    return f'// TC151 {f}; generated, formal only.\nimport "{PREFIX}{f}_core.kleis"\n\n'+'\n'.join(
        f'example "{("FALSE-" if hostile else "")}TC151 {f} {i:03d}: {name}" {{\n    assert({no(expr) if hostile else expr})\n}}\n'
        for i,(name,expr) in enumerate(rows,1))

def main():
    p=argparse.ArgumentParser();p.add_argument('--check',action='store_true');args=p.parse_args()
    for f,rows in all_rows().items():
        assert rows and len({n for n,e in rows})==len(rows) and len({e for n,e in rows})==len(rows)
        for hostile in (False,True):
            path=ROOT/'theories'/(PREFIX+f+('_false_witnesses' if hostile else '')+'.kleis')
            content=render(f,rows,hostile)
            if args.check:
                if path.read_text()!=content: raise SystemExit('stale generated witnesses: '+str(path))
            else: path.write_text(content)
        print(f'{f}: {len(rows)} positive / {len(rows)} hostile',flush=True)
if __name__=='__main__':main()
