#!/usr/bin/env python3
"""Generate TC154 paired, deterministic assertions using Python codec oracles."""
import argparse
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
PREFIX='anka110_uchar_'
FAMILIES=('types','decode','encode','effects','configuration','resources')
MAX=(1<<64)-1
Y,N='cf_yes()','cf_no()'
def a(f,*args):return f+'('+','.join(map(str,args))+')'
def u(n):
    assert 0<=n<=MAX
    return a('cf_u',n)
def ident(n):return a('cf_id',n)
def b(x):return Y if x else N
def eq(x,y):return f'{x}={y}'
def no(e):return '¬('+e+')'
def val(n):return a('UCValue',u(n))
def begin(s='mx_initial()',saved=1,current=1,utf8=True,ok=True):
    return a('uc_begin',s,ident(saved),ident(current),b(utf8),b(ok))
def step(d,byte,n,utf8=True,read=True):
    return a('uc_step',d,u(byte),u(n),b(utf8),b(read))
def decode(raw,n=None,utf8=True,d=None):
    d=begin(utf8=utf8) if d is None else d
    for x in raw:d=step(d,x,len(raw) if n is None else n,utf8)
    return d
def partial(raw):
    return a('uc_d_state',decode(raw))
def oracle(raw,utf8=True):
    """One scalar, stop at completion or first invalid input; incremental oracle."""
    for i in range(1,len(raw)+1):
        try:out=raw[:i].decode('utf-8' if utf8 else 'ascii','strict')
        except UnicodeDecodeError as error:
            if error.reason=='unexpected end of data':continue
            return 'UCBad',MAX,None,i
        if out:return ('UCZero',0,0,i) if out=='\0' else ('UCComplete',i,ord(out),i)
    return 'UCMore',MAX-1,None,len(raw)
def enc(c,utf8=True,initial=True,null=False):return a('uc_encode',u(c),b(utf8),b(initial),b(null))
def enc_oracle(c,utf8=True,initial=True,null=False):
    if not initial:return 'UCBad',0,0
    if null:return 'UCComplete',1,0
    try:raw=chr(c).encode('utf-8' if utf8 else 'ascii')
    except (UnicodeError,ValueError,OverflowError):return 'UCBad',0,0
    return 'UCComplete',len(raw),int.from_bytes(raw,'little')
def effect(ret,w,old,reset,retain=False,err=False):
    return a('UCEffect',ret,u(w),u(old),b(reset),b(retain),b(err))
def commit(s=True,o=True,d=True,c=True):return a('UCCommit',b(s),b(o),b(d),b(c))
def access(extent=64,pos=0,end=None,auth=True,live=True,r=True,w=True,plain=True,ro=False):
    i=a('STIdentity',u(1),u(2),u(3),u(4))
    v=a('STView',i,u(0),u(extent if end is None else end),u(pos),b(ro))
    return a('SMAccess',v,i,u(extent),b(auth),b(live),b(r),b(w),b(plain))
def all_rows():
    rows={f:[] for f in FAMILIES}
    def p(name,e):rows[f].append((name,e))
    def q(name,e):p(name,no(e))
    f='types'
    for name,kind,width in [('UC8','TDUChar',1),('UC16','TDUShort',2),('UC32','TDUInt',8)]:
        p(name+' canonical identity',eq(a('uc_type',name),a('IHKind',kind)))
        p(name+' object width',eq(a('uc_bytes',name),u(width)))
    for name in ('TDUChar','TDUShort','TDInt','TDLong','TDULong','TDUInt'):
        p('wide alias '+name,eq(a('uc_wide_alias',name),b(name=='TDUInt')))
    p('TC142 existing char32',eq(a('uc_type','UC32'),a('IHKind','wx_char32()')))
    p('mbstate bytes',eq('uc_state_bytes()',u(64)))
    p('mbstate alignment',eq('uc_state_align()',u(8)))
    for fn in ('UCDecode32','UCEncode32','UCDecode16','UCEncode16','UCDecode8','UCEncode8'):
        p('selected '+fn,eq(a('uc_selected',fn),b(fn.endswith('32'))))
    for c in (0,127,128,2047,2048,55295,55296,57343,57344,65535,65536,1114111,1114112,2**32,2**63,MAX):
        p('scalar '+str(c),eq(a('uc_scalar',u(c)),b(c<=0x10ffff and not 0xd800<=c<=0xdfff)))
    f='decode'
    cases=[b'',b'\0',b'A',b'A\xff',b'\xc2\x80',b'\xdf\xbf',b'\xe0\xa0\x80',b'\xed\x9f\xbf',b'\xee\x80\x80',b'\xef\xbf\xbf',b'\xf0\x90\x80\x80',b'\xf4\x8f\xbf\xbf',
           b'\xc0\x80',b'\xc1',b'\x80',b'\xbf',b'\xc2A',b'\xe0\x9f',b'\xed\xa0',b'\xf0\x8f',b'\xf4\x90',b'\xf5',b'\xff',b'\xe2',b'\xe2\x82',b'\xf0\x9f\x98',b'\xc2\0']
    for raw in cases:
        status,ret,cp,used=oracle(raw); d=decode(raw)
        # Keep expression size/solver cost bounded: one outcome per witness.
        p('status '+raw.hex(),eq(a('uc_status',d),status))
        p('return '+raw.hex(),eq(a('uc_return',d),val(ret)))
        if cp is not None:p('scalar '+raw.hex(),eq(a('uc_decoded',d),u(cp)))
        p('bytes actually examined '+raw.hex(),eq(a('uc_used',d),u(used)))
    for raw in (b'\0',b'Z',b'\x80',b'\xc2\x80'):
        p('C locale '+raw.hex(),eq(a('uc_return',decode(raw,utf8=False)),val(oracle(raw,False)[1])))
    for raw in ('é','€','😀','\U0010ffff'):
        octets=raw.encode()
        for i in range(1,len(octets)):
            d=decode(octets[i:],d=begin(partial(octets[:i])))
            p('restart '+octets.hex()+' '+str(i),eq(a('uc_return',d),val(len(octets)-i)))
            p('restart scalar '+octets.hex()+' '+str(i),eq(a('uc_decoded',d),u(ord(raw))))
    p('changed partial profile',eq(a('uc_status',begin(partial(b'\xc2'),current=2)),'UCBad'))
    p('zero profile refused',eq(a('uc_status',begin(current=0)),'UCBad'))
    p('partial in C locale',eq(a('uc_status',begin(partial(b'\xc2'),utf8=False)),'UCBad'))
    p('fake complete serialized state',eq(a('uc_status',begin(partial(b'A'))),'UCBad'))
    p('state access denied',eq(a('uc_return',begin(ok=False)),'UCNoReturn'))
    p('zero n no deref',eq(step(begin(),255,0,read=False),begin()))
    p('terminal no deref',eq(step(decode(b'A'),255,2,read=False),decode(b'A')))
    p('denied input not EILSEQ',eq(a('uc_return',step(begin(),65,1,read=False)),'UCNoReturn'))
    p('null source initial',eq(a('uc_return',a('uc_reset_decode',begin(),Y)),val(0)))
    p('null source partial invalid',eq(a('uc_return',a('uc_reset_decode',begin(partial(b'\xc2')),Y)),val(MAX)))
    p('partial commits current profile',eq(a('uc_retained_profile',decode(b'\xe2'),ident(42)),ident(42)))
    p('completed state clears profile',eq(a('uc_retained_profile',decode(b'A'),ident(42)),ident(0)))
    p('empty initial clears profile',eq(a('uc_retained_profile',decode(b''),ident(42)),ident(0)))
    p('retained prefix',eq(a('uc_retained',decode(b'\xe2')),partial(b'\xe2')))
    p('reset complete state',eq(a('uc_retained',decode(b'A')),'mx_initial()'))
    p('reset invalid state',eq(a('uc_retained',decode(b'\xff')),'mx_initial()'))
    p('zero n leaves any admitted decoder unchanged',
      '∀ d : UCD . ∀ c : BitVec64 . uc_step(d,c,cf_u(0),cf_yes(),cf_no())=d')
    p('terminal no further read universally',
      '∀ d : UCD . ∀ c : BitVec64 . ∀ n : BitVec64 . uc_status(d)≠UCMore → uc_step(d,c,n,cf_yes(),cf_no())=d')
    f='encode'
    for c in (0,1,127,128,2047,2048,55295,55296,57343,57344,65535,65536,0x1f600,1114111,1114112,2**32,2**32+65,2**63,MAX):
        for utf8 in (True,False):
            st,n,word=enc_oracle(c,utf8)
            p(f'{c} UTF8 {utf8}',eq(enc(c,utf8),a('UCE',st,u(n),u(word))))
    for c in (0,65,55296,MAX):
        p('null out ignores '+str(c),eq(enc(c,null=True),a('UCE','UCComplete',u(1),u(0))))
    p('invalid initial state',eq(enc(65,initial=False),a('UCE','UCBad',u(0),u(0))))
    p('invalid state null output',eq(enc(65,initial=False,null=True),a('UCE','UCBad',u(0),u(0))))
    p('all admitted C32 encodings are bounded',
      '∀ c : BitVec64 . uc_estatus(uc_encode(c,cf_yes(),cf_yes(),cf_no()))=UCComplete → (uc_scalar(c) ∧ bvule(uc_esize(uc_encode(c,cf_yes(),cf_yes(),cf_no())),cf_u(4)))')
    f='effects'
    for name,ac,expected in [
        ('state exact',access(),True),('state short',access(63),False),
        ('state readonly',access(ro=True),False),('state read denied',access(r=False),False),
        ('state stale',access(live=False),False),('state no auth',access(auth=False),False),
        ('state tagged',access(plain=False),False),('state one past',access(pos=64),False)]:
        p(name,eq(a('uc_state_access',ac),b(expected)))
    for n in (0,1,2,4,7,8,9):
        p('scalar span '+str(n),eq(a('uc_output_access',access(n),u(8)),b(n>=8)))
    for name,ac,result in [('read',access(1,w=False),True),('one past',access(1,pos=1),False),('tagged',access(1,plain=False),False),('stale',access(1,live=False),False)]:
        p('input '+name,eq(a('uc_input_access',ac),b(result)))
    def de(d,k=commit(),src=False,out=False):return a('uc_decode_effect',d,u(99),b(src),b(out),k)
    def ee(e,k=commit(),out=False):return a('uc_encode_effect',e,u(99),b(out),k)
    valid=decode(b'A')
    p('protected step derives input permission',eq(a('uc_protected_step',begin(),u(65),u(1),Y,access(1,live=False)),step(begin(),65,1,read=False)))
    p('protected step leaves terminal unchanged',eq(a('uc_protected_step',valid,u(255),u(2),Y,access(1,live=False)),valid))
    p('span derives full destination',eq(de(valid,a('uc_span_commit',access(),access(7),u(8),Y,Y)),a('uc_refusal',u(99))))
    p('span permits typed destination',eq(de(valid,a('uc_span_commit',access(),access(8),u(8),Y,Y)),effect(val(1),8,65,True)))
    p('complete typed write',eq(de(valid),effect(val(1),8,65,True)))
    p('NUL typed write',eq(de(decode(b'\0')),effect(val(0),8,0,True)))
    p('incomplete leaves output',eq(de(decode(b'\xc2')),effect(val(MAX-1),0,99,False,True)))
    p('invalid resets no output',eq(de(decode(b'\xff')),effect(val(MAX),0,99,True,False,True)))
    p('null decode output',eq(de(valid,out=True,k=commit(o=False,d=False)),effect(val(1),0,99,True)))
    p('null source no output',eq(de(a('uc_reset_decode',begin(),Y),src=True),effect(val(0),0,99,True)))
    for name,k in [('state',commit(s=False)),('dest',commit(o=False)),('overlap',commit(d=False)),('current',commit(c=False))]:
        p('decode refusal '+name,eq(de(valid,k),a('uc_refusal',u(99))))
        p('encode refusal '+name,eq(ee(enc(128),k),a('uc_refusal',u(99))))
    p('read fault no encoding errno',eq(de(step(begin(),65,1,read=False)),a('uc_refusal',u(99))))
    p('encode packed two',eq(ee(enc(128)),effect(val(2),2,0x80c2,True)))
    p('encode invalid no output',eq(ee(enc(MAX)),effect(val(MAX),0,99,True,False,True)))
    p('encode null no output',eq(ee(enc(MAX,null=True),out=True),effect(val(1),0,99,True)))
    for fn in ('UCDecode32','UCEncode32','UCDecode16','UCEncode8'):
        for explicit in (True,False):
            x='UCInvalidSlot' if not fn.endswith('32') else ('UCExplicit' if explicit else 'UCPrivate'+fn[2:])
            p('state slot '+fn+str(explicit),eq(a('uc_slot',fn,b(explicit)),x))
    for o,c,l in [(1,1,True),(1,2,True),(0,0,True),(1,1,False)]:
        p(f'private owner {o} {c} {l}',eq(a('uc_private_owner',ident(o),ident(c),b(l)),b(o==c and o!=0 and l)))
    f='configuration'
    t=ident(1); provider=ident(2)
    def header(*flags,t=t,p=provider):return a('UCHeader',t,p,*(flags or (Y,Y,Y,Y,Y,Y,N)))
    def obs(kind='THHeaderEvidence',fact='THPresent',checked=True,t=t):return a('THObservation',t,kind,fact,b(checked))
    def have(h=header(),o=obs()):return a('uc_have_uchar',h,t,provider,o)
    p('checked canonical header',eq(have(),'THDefineOne'))
    for i in range(7):
        flags=[Y]*6+[N]; flags[i]=N if i<6 else Y
        p('missing header evidence '+str(i),eq(have(header(*flags)),'THUnresolved'))
    for h in (header(t=ident(0)),header(p=ident(3))):
        p('mismatched header '+h,eq(have(h),'THUnresolved'))
    p('unchecked header',eq(have(o=obs(checked=False)),'THUnresolved'))
    p('absent header',eq(have(o=obs(fact='THAbsent')),'THUndefine'))
    p('runtime is not header fact',eq(have(o=obs(kind='THRuntimeEvidence')),'THUnresolved'))
    for fn in ('UCDecode32','UCEncode32','UCDecode16','UCEncode8'):
        for linked,run in [(True,True),(False,True),(True,False)]:
            p(f'runtime {fn} {linked} {run}',eq(a('uc_runtime_fact',fn,t,obs('THRuntimeEvidence'),b(linked),b(run)),
             'THPresent' if fn.endswith('32') and linked and run else 'THUnknown'))
    p('header cannot prove runtime',eq(a('uc_runtime_fact','UCDecode32',t,obs(),Y,Y),'THUnknown'))
    for allc,reviewed in [(True,True),(False,True),(True,False)]:
        p(f'header version {allc} {reviewed}',eq(a('uc_full_header_claim',b(allc),b(reviewed)),b(allc and reviewed)))
    for nls,utf8,host in [(True,True,False),(False,True,False),(True,False,False),(True,True,True)]:
        p(f'profile {nls} {utf8} {host}',eq(a('uc_profile_preserved',b(nls),b(utf8),b(host)),b(nls and utf8 and not host)))
    for c in (57215,57216,57343,57344,MAX):
        p('GNU C locale token '+str(c),eq(a('uc_gnu_byte_token',u(c)),b(57216<=c<=57343)))
    p('GNU tokens are not Unicode scalars',
      '∀ c : BitVec64 . uc_gnu_byte_token(c) → ¬uc_scalar(c)')
    for fact,wrapper,cl,utf8,unique in [('THPresent',True,True,True,True),('THUnknown',True,True,True,True),('THPresent',False,True,True,True),('THPresent',True,False,True,True),('THPresent',True,True,False,True),('THPresent',True,True,True,False)]:
        p(f'GNU route {fact} {wrapper} {cl} {utf8} {unique}',eq(a('uc_gnu_working',fact,b(wrapper),b(cl),b(utf8),b(unique)),b(fact=='THPresent' and wrapper and cl and utf8 and unique)))
    f='resources'
    for used,n,status in [(0,0,'UCMore'),(0,MAX,'UCMore'),(3,MAX,'UCMore'),(4,MAX,'UCMore'),(1,1,'UCMore'),(1,2,'UCComplete'),(1,2,'UCBad'),(1,2,'UCFault')]:
        p(f'read next {used} {n} {status}',eq(a('uc_read_next',u(used),u(n),status),b(used<n and used<4 and status=='UCMore')))
    for used,request,limit in [(0,0,0),(0,1,1),(1,0,1),(1,1,1),(2,0,1),(MAX-1,1,MAX),(MAX-1,2,MAX),(MAX,1,MAX),(MAX,0,MAX)]:
        p(f'charge {used} {request} {limit}',eq(a('uc_charge',u(used),u(request),u(limit)),b(used+request<=limit)))
    for w,s,wu,wr,su,sr in [(4,64,0,4,0,64),(3,64,0,4,0,64),(4,63,0,4,0,64),(20,4096,10,4,64,64),(1,1,0,1,0,1),(0,64,0,0,0,64),(4,0,0,4,0,0),(MAX,MAX,MAX-1,2,0,64)]:
        p(f'policy {w} {s} {wu} {wr} {su} {sr}',eq(a('uc_budget',a('UCPolicy',u(w),u(s)),u(wu),u(wr),u(su),u(sr)),b(w>0 and s>0 and wu+wr<=w and su+sr<=s)))
    for used,owned,exact in [(64,64,True),(64,64,False),(63,64,True),(MAX,64,True),(64,0,True)]:
        p(f'release {used} {owned} {exact}',eq(a('uc_release',u(used),u(owned),b(exact)),u(used-owned if exact and owned<=used else used)))
    return rows

def render(family,rows,hostile):
    return '// Generated by scripts/generate-anka110-uchar.py; do not edit.\nimport "'+PREFIX+family+'_core.kleis"\n\n'+''.join(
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
