#!/usr/bin/env python3
"""Render TC158 ground observations and symbolic laws, paired with exact negations."""
import argparse
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PREFIX = 'anka110_bool_'
FAMILIES = ('tokens','preprocessing','surface','values','storage','calls','resources')
MAX = 2**64-1

def call(name,*args):
    return name+'('+','.join(map(str,args))+')'

def u(x): return 'cf_u(%s)' % x
def b(x): return 'cf_yes()' if x else 'cf_no()'
def p(x): return 'pp_yes()' if x else 'pp_no()'
def pu(x): return 'pp_u(%s)' % x
def neg(x): return '¬('+x+')'
def expr(v,k='TDBool',valid=True): return call('TDExpression',k,u(v),b(valid))
def lit(t): return call('bk_literal','BK'+t)
def vec(name,*v): return call(name,*map(u,v))

def cases():
    rows = {f:[] for f in FAMILIES}
    def add(key,x,y=True):
        claim = (x if y else neg(x)) if isinstance(y,bool) else x+'='+y
        rows[f].append(('TC158-'+f+'-'+key,claim))

    f='tokens'
    def token(word,ident=True,complete=True,n=None):
        packed=int.from_bytes(word[:8].encode('ascii'),'little')
        return call('bk_token',call('PPWord',pu(packed)),pu(len(word) if n is None else n),p(ident),p(complete))
    words={'bool':'Bool','_Bool':'Legacy','true':'True','false':'False'}
    for word,tag in words.items():
        add(word,token(word),'BK'+tag)
        add(word+'-nonidentifier',token(word,False),'BKOther')
        add(word+'-partial',token(word,True,False),'BKInvalid')
        add(word+'-identifier-prefix',token(word+'2'),'BKOther')
        add(word+'-identifier-suffix',token('x'+word),'BKOther')
        add(word+'-short',token(word[:-1]),'BKOther')
        add(word+'-case',token(word.swapcase()),'BKOther')
        for i in range(len(word)):
            add(word+'-mutate-'+str(i),token(word[:i]+'z'+word[i+1:]),'BKOther')
        add(word+'-reserved',call('bk_name','BK'+tag,p(True)),False)
    add('zero-length',token(''),'BKInvalid')
    add('fixture-overrun',token('true',n=9),'BKInvalid')
    add('long-identifier','bk_token(PPSnapshot(pp_u(17)),pp_u(256),pp_yes(),pp_yes())','BKOther')
    add('ordinary','bk_name(BKOther,pp_yes())')
    add('other-reserved','bk_name(BKOther,pp_no())',False)
    add('invalid-name','bk_name(BKInvalid,pp_yes())',False)

    f='preprocessing'
    def pp(v,ok=True): return call('PPInt',pu(v),p(False),p(ok))
    def remaining(t): return call('BKRemaining','BK'+t)
    def value(t): return call('bk_pp_value',remaining(t))
    for t in ('True','False','Bool','Legacy','Other','Invalid'):
        add('remaining-'+t,value(t),pp(int(t=='True'),t!='Invalid'))
    for bound in (False,True):
        add('defined-'+str(bound),call('bk_pp_value',call('BKDefined',p(bound))),pp(int(bound)))
    for t in ('True','False'):
        for repl in ('False','True','Other','Invalid'):
            for expand in (False,True):
                add('rescan-%s-%s-%s'%(t,repl,expand),call('bk_rescan','BK'+t,'BK'+repl,p(expand),p(True)),
                    'BK'+(repl if expand else t))
    add('bad-paste','bk_rescan(BKOther,BKTrue,pp_yes(),pp_no())','BKInvalid')
    add('expanded-zero',call('bk_pp_value',call('BKReplacement',pp(0))),pp(0))
    add('expanded-numeric',call('bk_pp_value',call('BKReplacement',pp(42))),pp(42))
    add('expanded-true',call('bk_pp_value',call('BKRemaining','bk_rescan(BKOther,BKTrue,pp_yes(),pp_yes())')),pp(1))
    for t,parent,syntax,allowed,generated in product(('True','False'),(0,1),(0,1),(0,1),(0,1)):
        truth=t=='True'
        err=parent and (not syntax or not allowed or generated)
        add('branch-%s-%s%s%s%s'%(t,parent,syntax,allowed,generated),
            call('bk_if',p(parent),remaining(t),p(syntax),p(allowed),p(generated)),
            call('PPBranch',p(parent),p(parent and truth and not err),p(parent and truth and not err),p(False),p(err)))
    for word in ('true','false','bool','_Bool','true2'):
        add('bytes-'+word,call('bk_pp_value',call('BKRemaining',token(word))),pp(int(word=='true')))
    invalid=call('pp_divide',pp(1),pp(0),p(False))
    add('true-or-fault',call('pp_or',value('True'),invalid),pp(1))
    add('false-and-fault',call('pp_and',value('False'),invalid),pp(0))
    add('true-and-fault',call('pp_ok',call('pp_and',value('True'),invalid)),False)
    add('false-or-fault',call('pp_ok',call('pp_or',value('False'),invalid)),False)
    for bits in product((0,1),repeat=4):
        add('header-' + ''.join(map(str,bits)),call('bk_header',*map(p,bits)),bits==(1,0,0,0))

    f='surface'
    for word in ('true','false'):
        add('bytes-'+word,call('bk_literal',token(word)),expr(int(word=='true')))
    for word in ('bool','_Bool'):
        add('bytes-'+word,call('bk_decl',token(word),u(1),b(0),u(0),b(1)),'BKType(TDInteger(TDBool))')
    for t in ('Bool','Legacy','True','False','Other','Invalid'):
        for use in ('Value','Ice','Size','Address','Assign','Increment','TypeUse','DeclareName'):
            allowed = ((t in ('Bool','Legacy') and use=='TypeUse') or
                       (t in ('True','False') and use in ('Value','Ice','Size')))
            add(t+'-'+use,call('bk_use','BK'+t,'BK'+use),allowed)
        add(t+'-typed',lit(t),expr(int(t=='True'),valid=t in ('True','False')))
        add(t+'-null',call('bk_literal_null','BK'+t),t=='False')
        for cv in range(5):
            typ='TDInteger(TDBool)' if cv==0 else call('TDQualified','TDInteger(TDBool)',u(cv))
            add(t+'-cv-'+str(cv),call('bk_decl','BK'+t,u(1),b(False),u(cv),b(True)),
                call('BKType',typ) if t in ('Bool','Legacy') and cv<=3 else 'BKNoType')
    for t in ('Bool','Legacy'):
        for n,other,valid in [(0,0,1),(2,0,1),(1,1,1),(1,0,0)]:
            add(t+'-specifiers-%d%d%d'%(n,other,valid),call('bk_decl','BK'+t,u(n),b(other),u(0),b(valid)),'BKNoType')
    add('width','td_width(TDBool)',u(1))
    add('bytes','td_bytes(TDBool)',u(1))
    add('rank','td_rank(TDBool)',u(0))
    add('alias','td_alias(TDInteger(TDBool))','TDInteger(TDBool)')
    add('runtime-zero-not-ice','td_null_constant(TDBool,cf_u(0),cf_no())',False)

    f='values'
    bad=expr(0,valid=False)
    for n in (0,1,2,3,128,256,65536,2**32,2**63,MAX-1,MAX):
        for k in ('TDInt','TDUInt'):
            add(k+'-'+str(n),call('bk_int',expr(n,k)),expr(int(n!=0)))
    add('noncanonical-input',call('bk_int',expr(2)),bad)
    add('invalid-source',call('bk_int',expr(1,'TDInt',False)),bad)
    add('full-width','∀ x : BitVec64 . td_repr(TDBool,x)=(if x=cf_u(0) then cf_u(0) else cf_u(1))')
    add('idempotent','∀ x : BitVec64 . td_repr(TDBool,td_repr(TDBool,x))=td_repr(TDBool,x)')
    add('promotion','td_promote(TDBool)','TDInt')
    for x in (0,1):
        a=lit(str(bool(x)))
        add('not-'+str(x),call('td_unary','TDNot',a),expr(1-x,'TDInt'))
        add('plus-'+str(x),call('td_unary','TDPlus',a),expr(x,'TDInt'))
        for y in (0,1):
            c=lit(str(bool(y)))
            for op,z in [('TDAdd',x+y),('TDEqual',int(x==y)),('TDLess',int(x<y)),('TDXor',x^y)]:
                add(op+'-%d%d'%(x,y),call('td_binary',op,a,c),expr(z,'TDInt'))
            for mode in (0,1):
                add('logical-%d%d%d'%(mode,x,y),call('bk_logic',a,c,b(mode),b(True)),
                    expr((x and y) if mode else (x or y),'TDInt'))
    for x,mode in product((0,1),repeat=2):
        selected=x==mode
        add('rhs-fault-%d%d'%(x,mode),call('td_expr_ok',call('bk_logic',expr(x),bad,b(mode),b(True))),not selected)
    add('untyped-skipped-operand',call('td_expr_ok',call('bk_logic',expr(0),expr(1),b(True),b(False))),False)
    code=vec('CACodeValue',9,1,4,2,11,12)
    plain=vec('CAPlain',1)
    def data(pos,generation=1):
        return call('CADataValue',u(7),call('bvconst',generation,32),u(pos),u(0),u(8),u(0))
    for key,v,result in [('data',data(0),expr(1)),('one-past',data(8),expr(1)),('outside',data(9),bad),
                         ('zero-generation',data(0,0),bad),('code',code,expr(1)),('plain',plain,bad),
                         ('raw-zero',vec('CAPlain',0),bad),('null-data',vec('CANull',1),expr(0)),
                         ('null-code',vec('CANull',2),expr(0)),('bad-kind',vec('CANull',3),bad)]:
        for valid in (0,1):
            add('pointer-%s-%d'%(key,valid),call('bk_pointer',v,b(valid)),result if valid else bad)

    f='storage'
    def cell(v,i=True): return call('BKCell',u(v),b(i))
    old=cell(7,False)
    for v,init in product((0,1,2,255),(0,1)):
        add('read-%d-%d'%(v,init),call('bk_read',cell(v,init),b(1),b(1),b(1)),
            expr(v) if init and v<=1 else bad)
    for read,current,plain_ok in product((0,1),repeat=3):
        args=[b(read),b(current),b(plain_ok)]
        allow=all((read,current,plain_ok))
        add('guard-read-%d%d%d'%(read,current,plain_ok),call('bk_read',cell(1),*args),expr(1) if allow else bad)
        for cv in range(5):
            add('guard-store-%d%d%d-%d'%(read,current,plain_ok,cv),
                call('bk_store',old,expr(256,'TDInt'),*args,u(cv)),cell(1) if allow and cv in (0,2) else old)
    add('failed-rhs',call('bk_store',old,bad,b(1),b(1),b(1),u(0)),old)
    add('assign-false',call('bk_store',cell(1),lit('False'),b(1),b(1),b(1),u(0)),cell(0))
    for width in (0,1,2,8):
        for named in (0,1):
            add('width-%d-%d'%(width,named),
                call('bf_width_ok','TDInteger(TDBool)',expr(width,'TDInt'),b(1),b(named)),
                width==1 or (width==0 and not named))
    for bit,n in product((0,3,7),(0,1,2,256)):
        field=call('BFField','TDBool',u(0),u(bit),u(1),u(0),b(1))
        word=vec('BFWord',170,0)
        changed=(170 & ~(1<<bit)) | (int(n!=0)<<bit)
        put=call('bk_field_put',field,word,expr(n,'TDInt'),b(1),b(1),b(1))
        add('field-store-%d-%d'%(bit,n),put,vec('BFWord',changed,1<<bit))
        add('field-promote-%d-%d'%(bit,n),call('bf_read',field,put),expr(int(n!=0),'TDInt'))
    for k,shift,width,cv,named,auth in [('TDBool',8,1,0,1,1),('TDBool',0,2,0,1,1),
        ('TDBool',0,1,1,1,1),('TDBool',0,1,0,0,1),('TDInt',0,1,0,1,1),('TDBool',0,1,0,1,0)]:
        field=call('BFField',k,u(0),u(shift),u(width),u(cv),b(named))
        add('field-denied-%s-%d%d%d%d%d'%(k,shift,width,cv,named,auth),
            call('bk_field_put',field,word,expr(1),b(auth),b(1),b(1)),word)

    f='calls'
    boolean='CAInteger(TDBool)'
    integer='CAInteger(TDInt)'
    def types(one,two='CAVoid'): return call('CAFill',one,u(1),two)
    def sig(ret=boolean,param=boolean,variadic=False):
        return call('CASignature',ret,u(1),b(variadic),types(param))
    # Source-derived declaration shape. The pointer key is fixture evidence
    # from structural admission. The GNU function body is outside this model.
    for word in ('bool','_Bool'):
        s=sig(param='CAData(cf_u(5))')
        specs='inl_step(inl_step(inl_empty_specs(),IFSpStatic),IFSpInline)'
        decl=call('IFDecl',u(1),u(7),s,specs,b(1),b(1),b(0),b(1),b(0),b(0),'IFUnbound')
        helper=call('inl_declare',call('inl_tu',u(1),u(7),s),decl,u(8))
        add('dynarray-header-'+word,call('bk_body',token(word),helper),'IFInternalBody')
    for spelling in ('Bool','Legacy','True','False','Other'):
        for storage,body in [('IFStatic','IFInternalBody'),('IFNone','IFInlineOnly'),('IFExtern','IFExternalBody')]:
            spec=call('IFSpecs',storage,b(1),b(1))
            decl=call('IFDecl',u(1),u(7),sig(),spec,b(1),b(1),b(0),b(1),b(0),b(0),'IFUnbound')
            tu=call('inl_declare',call('inl_tu',u(1),u(7),sig()),decl,u(8))
            add('inline-'+spelling+'-'+storage,call('bk_body','BK'+spelling,tu),
                body if spelling in ('Bool','Legacy') else 'IFRejected')
    for k,other,ok in [('same',sig(),True),('return',sig(integer),False),
        ('parameter',sig(param=integer),False),('varargs',sig(variadic=True),False)]:
        add('signature-'+k,call('ca_compatible',sig(),other),ok)
    for v,tail,k in product((0,1),(0,1),(boolean,integer,'CAVoid')):
        add('argument-%d%d-%s'%(v,tail,k[2:5]+str(int(k==integer))),
            call('bk_argument',expr(v),b(tail),k),k==(integer if tail else boolean))
    add('invalid-argument',call('bk_argument',expr(2),b(0),boolean),False)
    for k,first in enumerate((integer,boolean)):
        for j,last in enumerate((integer,boolean)):
            add('packet-%d%d'%(k,j),call('ca_arguments',sig(variadic=True),types(first,last),u(2),u(2)),
                first==boolean and last==integer)
    cursor=call('ca_va_start',u(4),u(6),u(1))
    for idx,(stored,want,lease) in enumerate([(integer,integer,1),(integer,boolean,1),(boolean,boolean,1),(integer,integer,0)]):
        add('va-'+str(idx),call('ca_va_ok',cursor,u(4),u(6),stored,want,b(lease)),idx==0)
    control=vec('CAControl',40,99,1)
    binding=call('IFBinding',vec('IFLocal',1,7),u(1))
    target=call('IFTarget',binding,*map(u,(9,1,4,2,16,11,12)))
    def transfer(v=code,actual=sig(),bound=binding,flags=(1,)*6,limit=4):
        return call('bk_call',control,v,target,bound,sig(),actual,*map(b,flags),u(limit))
    add('invoke',transfer(),vec('CAControl',4,44,2))
    for i,label in enumerate(('metadata','current','execute','entry','packet','reserved')):
        add('deny-'+label,transfer(flags=[int(j!=i) for j in range(6)]),control)
    for label,v in [('true-scalar',plain),('false-scalar',vec('CAPlain',0)),('data',data(0)),
                    ('null',vec('CANull',2)),('stale',vec('CACodeValue',9,2,4,2,11,12)),
                    ('domain',vec('CACodeValue',9,1,4,2,11,3))]:
        add('deny-'+label,transfer(v),control)
    add('wrong-return',transfer(actual=sig(integer)),control)
    add('wrong-binding',transfer(bound='IFNoBinding'),control)
    add('exclusive-depth',transfer(limit=2),control)

    f='resources'
    def counts(v): return vec('BKCounts',*v)
    old=counts((100,12,32,64))
    delta=counts((5,1,8,3))
    final=(105,13,40,67)
    for i,label in enumerate(('source','tokens','live','work')):
        for diff in (-1,0,1):
            cap=list(final)
            cap[i]+=diff
            args=(old,delta,counts(cap),b(1))
            add(label+'-fits-'+str(diff),call('bk_fits',*args),diff>=0)
            add(label+'-charge-'+str(diff),call('bk_charge',*args),counts(final) if diff>=0 else old)
        over=list(final)
        over[i]=MAX
        add(label+'-wrap',call('bk_charge',old,counts(over),counts(final),b(1)),old)
        add(label+'-host',call('bk_charge',old,delta,counts(over),b(1)),old)
    add('no-work',call('bk_charge',old,counts((1,1,1,0)),counts(final),b(1)),old)
    add('policy',call('bk_charge',old,delta,counts(final),b(0)),old)
    for n,auth in [(0,1),(8,1),(32,1),(33,1),(8,0)]:
        add('retire-%d-%d'%(n,auth),call('bk_release',old,u(n),b(auth)),
            counts((100,12,32-n,64)) if auth and n<=32 else old)
    def blob(last=9): return vec('CEFixture',7,23,last)
    def artifact(last=9,entry=4): return call('CEArtifact',blob(last),*map(u,(24,12,16,entry,143)))
    def inputs(policy=2): return call('CEInputs',vec('CEFixture',3,15,6),u(16),'cf_id(1)',call('cf_id',policy),u(143))
    good=[blob(),blob(),u(24),u(24),artifact(),artifact(),inputs(),inputs()]+[b(1)]*4
    add('convergence',call('bk_converged',*good))
    for key,i,x in [('object',1,blob(8)),('size',3,u(23)),('linked',5,artifact(8)),('entry',5,artifact(entry=0)),
                    ('policy-identity',7,inputs(3)),('first',8,b(0)),('second',9,b(0)),('lineage',10,b(0)),('abi',11,b(0))]:
        args=good.copy()
        args[i]=x
        add('deny-'+key,call('bk_converged',*args),False)
    publish=[blob(),blob(),u(24),u(24),u(2),u(2),u(144),u(144)]+[b(1)]*4
    add('publish',call('ca_publish',*publish))
    for key,i,x in [('byte',1,blob(8)),('epoch',5,u(3)),('format',7,u(143)),('policy',8,b(0)),
                    ('validation',9,b(0)),('authority',10,b(0)),('reservation',11,b(0))]:
        args=publish.copy()
        args[i]=x
        add('publish-deny-'+key,call('ca_publish',*args),False)
    return rows

def render(family,rows,hostile):
    lines=['// Generated TC158 witnesses. Edit the generator.','import "'+PREFIX+family+'_core.kleis"','']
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
                raise SystemExit('TC158 generated witness mismatch in '+file.name)
        total+=len(rows)
        print(f'{family}: {len(rows)} positive / {len(rows)} hostile')
    print(f'TC158 inventory: {total} positive / {total} hostile')
if __name__=='__main__':
    main()
