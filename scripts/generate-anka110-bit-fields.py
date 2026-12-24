#!/usr/bin/env python3
"""Generate TC156 paired bit-field witnesses."""
import argparse
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
PREFIX='anka110_bit_fields_'
FAMILIES=('types','layout','values','access','effects','aggregates','metadata','resources')
MAX=(1<<64)-1
Y,N='cf_yes()','cf_no()'
def a(f,*args):return f+'('+','.join(map(str,args))+')'
def u(n):
    assert 0<=n<=MAX
    return a('cf_u',int(n))
def ident(n):return a('cf_id',n)
def b(x):return Y if x else N
def eq(x,y):return f'{x}={y}'
def no(e):return '¬('+e+')'
def expr(k,n,valid=True):
    return a('TDExpression',k,u(n&MAX),b(valid))
def f(k='TDUInt',o=0,s=0,w=4,q=0,n=True):
    return a('BFField',k,u(o),u(s),u(w),u(q),b(n))
def word(x,i=MAX):return a('BFWord',u(x),u(i))
def ctx(id=1,g=2,scope=3,extent=32,pos=0,hi=32,rights=3,current=True,auth=True,typed=True,plain=True,active=True,common=False,ro=False,ptrid=1,ptrg=2,ptrscope=3,base=None):
    base=base or a('SGAddress',a('CPPointer',ident(ptrid),u(ptrg),u(0),u(hi),u(pos),u(rights)),u(ptrscope))
    return a('BFContext',base,ident(id),u(g),u(scope),u(extent),*(b(x) for x in (current,auth,typed,plain,active,common,ro)))
def app(s,k='TDUInt',w=1,n=True,q=0,unique=True,bytes=128,fields=128):
    return a('bf_append',s,k,u(w),u(q),b(n),b(unique),u(bytes),u(fields))
def layout(s):return a('bf_layout',s)
def mask(w):return (1<<w)-1
def narrow(k,w,x):return int(x!=0) if k=='TDBool' else x&mask(w)
def extend(k,w,x):
    x&=mask(w)
    return (x-(1<<w))&MAX if k in SIGNED and x&(1<<(w-1)) else x
SIGNED={'TDSChar','TDShort','TDInt','TDLong','TDLongLong'}
KINDS={'TDBool':(1,1,0),'TDChar':(8,1,1),'TDSChar':(8,1,1),'TDUChar':(8,1,1),'TDShort':(16,2,2),'TDUShort':(16,2,2),'TDInt':(64,8,3),'TDUInt':(64,8,3),'TDLong':(64,8,4),'TDULong':(64,8,4),'TDLongLong':(64,8,5),'TDULongLong':(64,8,5)}
def promotion(k,w):return 'TDInt' if KINDS[k][2]<3 or k=='TDUInt' and w<64 else k
def layout_oracle(seq):
    end,align,used,old,start=0,1,0,None,0
    positions=[]
    for k,w in seq:
        _,size,rank=KINDS[k]
        align=max(align,size)
        if w==0:
            end=(end+size-1)//size*size;used=0;old=None;positions.append(None);continue
        if old is None or KINDS[old][1:]!=(size,rank) or used+w>size*8:
            start=(end+size-1)//size*size;end=start+size;used=0
        positions.append((start,used));used+=w;old=k
    return end,align,positions
def all_rows():
    rows={x:[] for x in FAMILIES}
    def p(name,e):rows[family].append((name,e))
    def check(name,func,result):p(name,eq(func,result))
    family='types'
    for k,(width,size,rank) in KINDS.items():
        t=a('TDInteger',k)
        for w,n in dict.fromkeys([(0,False),(0,True),(1,True),(width,True),(width+1,True)]):
            check(f'{k} width {w} named {n}',a('bf_width_ok',t,expr('TDInt',w),Y,b(n)),b(w<=width and (w>0 or not n)))
        check(k+' promotion',a('bf_promotion',k,u(width)),promotion(k,width))
    check('narrow unsigned int promotes to signed int',a('bf_promotion','TDUInt',u(63)),'TDInt')
    for t in ('TDVoid',a('TDPointer',a('TDInteger','TDInt')),a('TDEnum',ident(2)),a('TDArray',a('TDInteger','TDInt'),u(4)),a('TDStruct',ident(1))):
        p('unsupported '+t,no(a('bf_width_ok',t,expr('TDInt',1),Y,Y)))
    for x,ice in [(expr('TDInt',-1),True),(expr('TDUInt',MAX),True),(expr('TDInt',1,False),True),(expr('TDInt',1),False)]:
        p('invalid width '+x+str(ice),no(a('bf_width_ok','TDInteger(TDInt)',x,b(ice),Y)))
    for use in ('BFRead','BFAssign','BFUpdate','BFInit','BFAddress','BFSizeof','BFOffsetof','BFTypeof'):
        check(use,a('bf_use',use,Y),b(use in ('BFRead','BFAssign','BFUpdate','BFInit')))
        p(use+' unnamed',no(a('bf_use',use,N)))
    family='layout'
    for idx,seq in enumerate([
        [('TDUInt',1),('TDUInt',2),('TDUInt',1),('TDUInt',1),('TDUInt',1),('TDUInt',1),('TDUInt',1)],
        [('TDUInt',1),('TDUInt',10),('TDInt',8),('TDUInt',4)],
        [('TDUInt',63),('TDInt',2),('TDUInt',62),('TDInt',1)],
        [('TDUShort',12),('TDShort',4),('TDUShort',1),('TDUInt',1),('TDLong',1)],
        [('TDUInt',1),('TDUInt',0),('TDUInt',1)],
        [('TDBool',1)]*9,
        [('TDSChar',7),('TDUChar',1),('TDChar',1)],
        [('TDUChar',1),('TDUInt',0),('TDUChar',1)],
    ]):
        end,align,places=layout_oracle(seq);state='bf_empty(cf_u(5))'
        for i,((k,w),place) in enumerate(zip(seq,places)):
            if place is not None:
                check(f'case {idx} position {i}',a('bf_place',state,k,u(w),u(0),Y),f(k,*place,w))
            e,al,ps=layout_oracle(seq[:i+1])
            last=ps[-1]
            expected=a('BFLayout',a('SGLayout',u(e),u(al),u(i+1),u(5),Y),b(w!=0),k,u(last[0] if last else 0),u(last[1]+w if last else 0),b(any(ww for _,ww in seq[:i+1])))
            check(f'case {idx} transition {i}',app(state,k,w,w!=0),expected)
            state=expected
        check(f'case {idx} end',a('sg_end',layout(state)),u(end))
        check(f'case {idx} alignment',a('sg_align',layout(state)),u(align))
        check(f'case {idx} final size',a('sg_size',layout(state)),u((end+align-1)//align*align))
        p(f'case {idx} complete',a('bf_finish',state,u(128)))
    start='bf_empty(cf_u(5))';s=app(start,w=1)
    ordinary=a('bf_ordinary',s,u(16),u(8),Y,N,u(0),u(128),u(128),Y)
    check('pointer closes pack',a('bf_place',ordinary,'TDUInt',u(1),u(0),Y),f(w=1,o=24))
    for name,state in [('named zero',app(start,w=0)),('too wide',app(start,w=65)),('duplicate name',app(s,unique=False)),('byte limit',app(start,bytes=7)),('field limit shares unit',app(s,fields=1)),('zero field limit',app(start,fields=0)),('sticky refusal',app(app(start,w=65))),('huge invalid width',app(start,w=MAX))]:
        p(name,no(a('sg_valid',layout(state))))
    p('only unnamed fields not complete',no(a('bf_finish',app(start,n=False),u(128))))
    p('exact unit budget',a('bf_finish',app(start,bytes=8),u(8)))
    p('finish tail budget refused',no(a('bf_finish',app(ordinary,k='TDUChar',bytes=25),u(25))))
    for name,t,x,ice,n,expected in [
        ('valid ICE',a('TDInteger','TDInt'),expr('TDInt',4),True,True,True),
        ('negative ICE',a('TDInteger','TDInt'),expr('TDInt',-1),True,True,False),
        ('runtime width',a('TDInteger','TDInt'),expr('TDInt',4),False,True,False),
        ('noninteger field',a('TDPointer',a('TDInteger','TDInt')),expr('TDInt',4),True,True,False),
        ('unnamed barrier',a('TDInteger','TDInt'),expr('TDInt',0),True,False,True)]:
        check(name,a('sg_valid',layout(a('bf_declare',start,t,x,b(ice),b(n),Y,u(128),u(128)))),b(expected))
    family='values'
    for k,w,s,x,old in [('TDUInt',1,0,3,MAX),('TDUInt',10,1,1025,0xdeadbeef),('TDInt',4,12,-3,0x12345678),('TDInt',4,60,8,0x12345678),('TDInt',1,63,1,0),('TDUInt',64,0,MAX,0),('TDInt',64,0,1<<63,0),('TDBool',1,7,256,0),('TDBool',1,0,0,255),('TDSChar',8,0,-128,0),('TDUShort',12,4,65535,0x7777),('TDShort',4,12,-9,0),('TDLong',3,4,7,0)]:
        ff=f(k,s=s,w=w);m=mask(w)<<s;v=narrow(k,w,x);dest=(old&~m)|(v<<s)
        out=a('bf_put',ff,word(old,0),expr('TDInt',x))
        check(f'{k} {w} shift {s} store {x}',out,word(dest,m))
        check(f'{k} {w} shift {s} read {x}',a('bf_read',ff,out),expr(promotion(k,w),extend(k,w,v)))
    ff=f(w=4,s=8)
    check('uninitialized not a value',a('td_expr_ok',a('bf_read',ff,word(0,0))),N)
    check('invalid arithmetic not stored',a('bf_put',ff,word(0),expr('TDInt',1,False)),word(0))
    for w in (0,1,4,8,16,32,63,64):check('width mask '+str(w),a('bf_mask',u(w)),u(mask(w)))
    for m in (1,0xf0,0xff00,MAX):
        mm=u(m)
        p('symbolic neighbor preservation '+str(m),f'∀ old : BitVec64 . ∀ new : BitVec64 . bvand(bf_merge(old,new,{mm}),bvnot({mm}))=bvand(old,bvnot({mm}))')
        p('symbolic selected replacement '+str(m),f'∀ old : BitVec64 . ∀ new : BitVec64 . bvand(bf_merge(old,new,{mm}),{mm})=bvand(new,{mm})')
    family='access'
    for name,kwargs,read,write in [
        ('current',{},True,True),('read only rights',{'rights':1},True,False),('write only rights',{'rights':2},False,False),
        ('no rights',{'rights':0},False,False),('revoked',{'current':False},False,False),('forged',{'auth':False},False,False),
        ('foreign identity',{'id':2},False,False),('generation',{'g':3},False,False),('scope',{'scope':4},False,False),
        ('bad type',{'typed':False},False,False),('protected overlap',{'plain':False},False,False),('inactive',{'active':False},False,False),
        ('common prefix',{'active':False,'common':True},True,False),('readonly container',{'ro':True},True,False),
        ('short parent',{'hi':7},False,False),('one past',{'pos':32},False,False),('misaligned',{'pos':1},False,False),
        ('extent mismatch',{'extent':31},False,False),('byte forgery',{'base':a('SGAddress',a('CPBytes',ident(1)),u(3))},False,False),
        ('reference not pointer',{'base':a('SGAddress',a('CPReference',ident(1),u(2)),u(3))},False,False),
    ]:
        for wr,result in [(False,read),(True,write)]:check(name+' write '+str(wr),a('bf_admit',f(),ctx(**kwargs),b(wr),N),b(result))
    p('high identity bits cannot alias',no(a('bf_admit',f(),ctx(id=1+(1<<200)),N,N)))
    p('unnamed positive cannot be accessed',no(a('bf_admit',f(n=False),ctx(),N,N)))
    p('field width cannot cross unit',no(a('bf_admit',f(s=63,w=2),ctx(),N,N)))
    p('offset wrap refused',no(a('bf_admit',f(o=MAX-7),ctx(),N,N)))
    p('const refused',no(a('bf_admit',f(q=1),ctx(),Y,N)))
    p('const initialization selected',a('bf_admit',f(q=1),ctx(),Y,Y))
    p('volatile read allowed',a('bf_admit',f(q=2),ctx(),N,N))
    for name,c,own,result in [('same',ctx(),True,True),('lost custody',ctx(),False,False),('generation changed',ctx(g=3,ptrg=3),True,False),('revoked',ctx(current=False),True,False),('tag appeared',ctx(plain=False),True,False),('remapped',ctx(id=2,ptrid=2),True,False)]:
        check('commit '+name,a('bf_commit',f(),ctx(),c,N,b(own)),b(result))
    family='effects'
    # Full result comparisons check no duplicate base/RHS evaluations, all
    # completed unit accesses and retained preceding expression effects.
    for name,op,ff,v,x,arith,c,now,own,out,res,l,st,bad in [
        ('simple','BFStore',f(),word(0,0),expr('TDInt',17),'TDAdd',ctx(),ctx(),True,word(1,15),expr('TDInt',1),1,1,False),
        ('volatile load','BFLoad',f(q=2),word(3),expr('TDInt',0),'TDAdd',ctx(),ctx(),True,word(3),expr('TDInt',3),1,0,False),
        ('compound wraps narrow','BFCompound',f(),word(15),expr('TDInt',1),'TDAdd',ctx(),ctx(),True,word(0),expr('TDInt',0),1,1,False),
        ('post returns old','BFPost',f(),word(15),expr('TDInt',1),'TDAdd',ctx(),ctx(),True,word(0),expr('TDInt',15),1,1,False),
        ('divide by zero','BFCompound',f(),word(7),expr('TDInt',0),'TDDivide',ctx(),ctx(),True,word(7),expr('TDInt',0,False),1,0,True),
        ('signed arithmetic overflow','BFCompound',f('TDInt',w=64),word((1<<63)-1),expr('TDInt',1),'TDAdd',ctx(),ctx(),True,word((1<<63)-1),expr('TDInt',0,False),1,0,True),
        ('uninitialized update','BFCompound',f(),word(0,0),expr('TDInt',1),'TDAdd',ctx(),ctx(),True,word(0,0),expr('TDInt',0,False),1,0,True),
        ('revoke before access','BFStore',f(),word(7),expr('TDInt',2),'TDAdd',ctx(current=False),ctx(),True,word(7),expr('TDInt',0,False),0,0,True),
        ('revoke before commit','BFStore',f(),word(7),expr('TDInt',2),'TDAdd',ctx(),ctx(current=False),True,word(7),expr('TDInt',0,False),1,0,True),
        ('const init','BFInitialize',f(q=1),word(0,0),expr('TDInt',4),'TDAdd',ctx(),ctx(),True,word(4,15),expr('TDInt',4),1,1,False),
    ]:
        check(name,a('bf_effect',op,ff,v,x,arith,c,now,b(own),u(5)),a('BFResult',out,res,u(1),u(op!='BFLoad'),u(l),u(st),u(5),b(bad)))
    family='aggregates'
    for name,one,two,result in [('adjacent',f(w=1),f(s=1,w=2),True),('overlap',f(w=4),f(s=3,w=1),False),('separate',f(),f(o=8),True),('different kind same unit',f(),f('TDInt',s=4),True),('overlap unit',f(),f('TDUChar',o=1),False)]:
        check(name,a('bf_disjoint',one,two),b(result))
    for ok in ((True,True,True,True),(False,True,True,True),(True,False,True,True),(True,True,False,True),(True,True,True,False)):
        check('copy '+str(ok),a('bf_copy_unit',word(0xab,15),word(0x1234,MAX),u(15),*(b(x) for x in ok)),word(0x123b,MAX) if all(ok) else word(0x1234))
    check('indeterminate source not typed copy',a('bf_copy_unit',word(0xab,3),word(0x1234),u(15),Y,Y,Y,Y),word(0x1234))
    check('omitted named leaf zero',a('bf_initial_field',f(),word(255,0),N,expr('TDInt',3),N),word(240,15))
    check('explicit narrow initializer',a('bf_initial_field',f(),word(240,0),Y,expr('TDInt',17),N),word(241,15))
    check('automatic uninitialized unchanged',a('bf_initial_field',f(),word(255,0),N,expr('TDInt',3),Y),word(255,0))
    # Protected pointer leaf uses the exact original TC135 typed copy.
    ptr=a('SGPointer',a('CPPointer',ident(3),u(8),u(0),u(16),u(0),u(3)),u(5))
    src=a('SGTwo',a('SGScalar',ident(7)),ptr)
    dst=a('SGCopy',a('SGTwo',a('SGScalar',ident(0)),'SGNull'),u(10))
    kinds=a('SGTwoKinds','SGPlain','SGProtected')
    for i in range(6):
        flags=[j!=i for j in range(5)]
        check('typed aggregate copy '+str(i),a('bf_assign_aggregate',src,dst,kinds,u(2),u(3),*(b(x) for x in flags),Y),a('SGCopy',src,u(7)) if all(flags) else dst)
    check('typed aggregate requires validated units',a('bf_assign_aggregate',src,dst,kinds,u(2),u(3),Y,Y,Y,Y,Y,N),dst)
    for other in (f(),f(w=5),f(s=1),f('TDInt'),f(q=1)):
        check('common '+other,a('bf_common',f(),other),b(other==f()))
    for i in range(6):
        flags=[j!=i for j in range(5)]
        check('aggregate route '+str(i),a('bf_aggregate_route',*(b(x) for x in flags)),b(all(flags)))
    family='metadata'
    d=lambda tag=1,member=2,ff=f(),order=0:a('BFDescriptor',ident(tag),ident(member),ff,u(order))
    for other in (d(),d(tag=3),d(member=4),d(ff=f(w=5)),d(ff=f(s=1)),d(ff=f('TDInt')),d(order=1),d(tag=0),d(ff=f(n=False))):
        check('module '+other,a('bf_module',d(),other,Y,Y,Y),b(other==d()))
    for i in range(7):
        flags=[j!=i for j in range(6)]
        check('publication '+str(i),a('bf_publish',*(b(x) for x in flags)),b(all(flags)))
    for version,complete,reloc,grant,fields in [(True,True,True,False,True),(False,True,True,False,True),(True,False,True,False,True),(True,True,False,False,True),(True,True,True,True,True),(True,True,True,False,False)]:
        check('artifact '+str((version,complete,reloc,grant,fields)),a('bf_artifact',ident(1),ident(1),ident(2),ident(2),*(b(x) for x in (version,complete,reloc,grant,fields))),b(version and complete and reloc and not grant and fields))
    family='resources'
    for n,poli,wire,rec,meta in [(1,1,1,16,16),(2,1,2,16,32),(2,2,1,16,32),(2,2,2,16,31),(0,10,10,16,160),(1,1,1,0,0),(MAX,MAX,MAX,2,MAX),(MAX,MAX,MAX,1,MAX)]:
        check(f'capacity {n} {poli} {wire} {rec} {meta}',a('bf_capacity',*(u(x) for x in (n,poli,wire,rec,meta))),b(n>0 and n<=min(poli,wire) and rec>0 and n*rec<=meta))
    for used,req,lim in [(0,0,0),(0,8,8),(8,1,8),(MAX-1,1,MAX),(MAX-1,2,MAX),(MAX,0,MAX),(MAX,1,MAX)]:
        check(f'reserve {used} {req} {lim}',a('bf_reserve',u(used),u(req),u(lim)),b(used+req<=lim))
    for unit,stage,other,jobs,lim in [(8,8,16,2,64),(8,8,16,2,63),(MAX,1,0,1,MAX),(8,0,0,0,8),(8,8,0,MAX,MAX)]:
        check(f'peak {unit} {stage} {other} {jobs} {lim}',a('bf_peak',*(u(x) for x in (unit,stage,other,jobs,lim))),b(jobs>0 and 0<(unit+stage+other)*jobs<=lim))
    for rem,completed,cost in [(10,0,4),(3,0,4),(10,0,0),(MAX,MAX,1)]:
        check(f'work {rem} {completed} {cost}',a('sg_tick',a('SGBudget',u(rem),u(completed)),u(cost)),
              a('SGBudget',u(rem-cost),u(completed+1)) if 0<cost<=rem and completed<MAX else a('SGBudget',u(rem),u(completed)))
    for live,owned,exact in [(8,8,True),(8,9,True),(8,8,False),(MAX,8,True)]:
        check(f'release {live} {owned} {exact}',a('bf_release',u(live),u(owned),b(exact)),u(live-owned if exact and owned<=live else live))
    return rows

def render(family,rows,hostile):
    return '// Generated by scripts/generate-anka110-bit-fields.py; do not edit.\nimport "'+PREFIX+family+'_core.kleis"\n\n'+''.join(
        'example "'+name+'" {\n    assert('+(no(expr) if hostile else expr)+')\n}\n' for name,expr in rows)
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true');args=p.parse_args()
    for f,rows in all_rows().items():
        assert rows and len({n for n,e in rows})==len(rows)
        for bad in (False,True):
            path=ROOT/'theories'/(PREFIX+f+('_false_witnesses' if bad else '')+'.kleis')
            raw=render(f,rows,bad)
            if args.check:
                if path.read_text()!=raw:raise SystemExit('stale generated witness '+str(path))
            else:path.write_text(raw)
        print(f'{f}: {len(rows)} positive / {len(rows)} hostile',flush=True)
if __name__=='__main__':main()
