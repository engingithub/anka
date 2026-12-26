#!/usr/bin/env python3
"""Render TC160 examples and their mechanical negations. No solver invocation."""
import argparse
from pathlib import Path

BASE = Path(__file__).resolve().parents[1] / "theories"
FAMILIES = ("types", "values", "access", "gnu", "calls", "reuse", "resources")
Y, N = "cf_yes()", "cf_no()"
C, V, K, I = "oc_char()", "oc_void()", "oc_const_char()", "OCData(TDInteger(TDInt))"
S = "OCData(TDStruct(cf_id(1)))"
D = "OCDenied"
MAX = 2**64-1

def term(n):
    if type(n) is bool:
        return Y if n else N
    return f"cf_u({n})" if isinstance(n,int) else n

def app(f,*args):
    return f+"("+",".join(map(term,args))+")"

def mutate(xs,i,y):
    return (*xs[:i],y,*xs[i+1:])

def identity(o=1,g=2,m=3,t=4):
    return app("STIdentity",o,g,m,t)

def view(p=0,ro=False,lo=0,hi=16,obj=identity()):
    return app("STView",obj,lo,hi,p,ro)

def pair(p=0,slot=7,g=2,lo=0,hi=16,guard=3):
    return app("CADataValue",slot,f"bvconst({g},32)",p,lo,hi,guard)

def ref(t=C,p=0,ro=False,slot=7,hi=16):
    return app("OCView",t,pair(p,slot,hi=hi),view(p,ro,hi=hi))

def obs(p=0,ro=False,obj=identity(),extent=16,flags=(Y,)*5):
    return app("SMAccess",view(p,ro),obj,extent,*flags)

def use(p=0,ro=False,s=7,g=2,union=True,auth=True,a=None):
    return app("OCUse",s,f"bvconst({g},32)",union,auth,a or obs(p,ro))

def cases():
    rows={f:[] for f in FAMILIES}
    def add(label,expr,yes=True):
        rows[family].append((label,expr if yes else "¬("+expr+")"))
    def eq(label,expr,result):
        add(label,expr+"="+result)
    family="types"
    pp="OCData(TDPointer(TDInteger(TDChar)))"
    kp="OCData(TDPointer(TDQualified(TDInteger(TDChar),cf_u(1))))"
    for a,s in enumerate([V,C,K,I,S,pp,kp,"OCNumber","OCCode","OCInvalid"]):
        for b,t in enumerate([V,C,K,I,S,pp,kp,"OCNumber","OCCode","OCInvalid"]):
            add(f"explicit-{a}-{b}",app("oc_convertible",s,t,"OCExplicit"),a<7 and b<7)
    for i,(s,t,ok) in enumerate([(C,K,True),(K,C,False),(K,V,False),(C,I,False),
            (V,C,True),(C,V,True),(V,K,True),(pp,kp,False),(kp,pp,False),(pp,pp,True)]):
        add(f"implicit-{i}",app("oc_convertible",s,t,"OCImplicit"),ok)
    for q in (0,1,2,3,4,8):
        t=app("OCData",app("TDQualified","TDInteger(TDChar)",q))
        add(f"qualifier-{q}",app("oc_convertible",V,t,"OCExplicit"),0<q<4)
    add("nested-cv",app("oc_convertible",C,"OCData(TDQualified(TDQualified(TDVoid,cf_u(1)),cf_u(2)))","OCExplicit"),False)
    parser=(V,C,Y,Y,Y,N,1,N)
    add("evaluated",app("oc_cast_parse",*parser))
    add("sizeof",app("oc_cast_parse",V,C,Y,Y,Y,Y,0,N))
    for i,y in [(0,"OCNumber"),(1,"OCCode"),(2,N),(3,N),(4,N),(5,Y),(6,0),(6,2),(7,Y)]:
        add(f"syntax-{i}-{y}".replace("()",""),app("oc_cast_parse",*mutate(parser,i,y)),False)

    family="values"
    code=app("CACodeValue",9,1,4,2,11,12)
    null=app("OCNull",C)
    nv=app("OCNull",V)
    def form(p,v=view(),auth=True):
        return app("oc_form",V,C,"OCExplicit",p,v,auth)
    eq("null",form(app("CANull",1)),null)
    eq("null-cast",app("oc_cast",nv,C),null)
    for i,(t,n,proof) in enumerate([(V,0,Y),(V,0,N),(V,1,Y),(C,0,Y),(V,MAX,N)]):
        eq(f"zero-proof-{i}",app("oc_from_literal",t,"TDInt",n,proof),nv if i==0 else D)
    for i,p in enumerate([code,app("CAPlain",0),app("CAPlain",42),app("CANull",2),app("CANull",0),
                          pair(g=0),pair(slot=4294967295),pair(slot=MAX),pair(1),pair(hi=17),pair(lo=1)]):
        eq(f"malformed-{i}",form(p),D)
    eq("outside",form(pair(17),view(17)),D)
    eq("unbound",form(pair(),auth=False),D)
    add("no-integer-recovery","∀ x : BitVec64 . "+form(app("CAPlain","x"))+"="+D)
    for i,t in enumerate([C,I,K,S,V]):
        for p in (0,1,7,15,16):
            eq(f"roundtrip-{i}-{p}",app("oc_roundtrip",t,pair(p),view(p),Y),ref(t,p))
    add("all-cursors","∀ x : BitVec64 . bvule(x,cf_u(16)) → "+
        app("oc_roundtrip",C,pair("x"),view("x"),Y)+"="+ref(C,"x"))
    eq("subobject",form(pair(6,lo=4,hi=9),view(6,lo=4,hi=9)),
       app("OCView",C,pair(6,lo=4,hi=9),view(6,lo=4,hi=9)))
    trace=(ref(V),C,ref(),0,0,N,N)
    add("no-effects",app("oc_trace",*trace))
    changed=[pair(slot=8),pair(g=3),pair(guard=0),pair(hi=17),pair(1)]
    for i,z in enumerate(changed):
        add(f"pair-change-{i}",app("oc_trace",*mutate(trace,2,app("OCView",C,z,view()))),False)
    for i,z in enumerate([identity(9),identity(g=3),identity(m=4),identity(t=5)]):
        add(f"scope-change-{i}",app("oc_trace",*mutate(trace,2,app("OCView",C,pair(),view(obj=z)))),False)
    for i,y in [(3,1),(4,1),(5,Y),(6,Y)]:
        add(f"side-effect-{i}",app("oc_trace",*mutate(trace,i,y)),False)
    add("thaw",app("oc_trace",ref(K,ro=True),C,ref(),0,0,N,N),False)
    eq("keep-readonly",app("oc_cast",ref(K,ro=True),C),ref(ro=True))
    eq("no-implicit-strip",app("oc_form",K,C,"OCImplicit",pair(),view(),Y),D)

    family="access"
    def access(x=ref(),h=use(),n=1,align=1,w=True,layout=True,effective=True):
        return app("oc_use",x,h,n,align,w,layout,effective)
    for p in (0,1,7,8,9,15,16):
        for t,n,ok in [(C,1,p<16),(I,8,p in (0,8))]:
            add(f"position-{n}-{p}",access(app("oc_cast",ref(V,p),t),use(p),n,n),ok)
    for ro in (False,True):
        for write in (False,True):
            add(f"strip-{int(ro)}-{int(write)}",access(app("oc_cast",ref(K,ro=ro),C),use(ro=ro),w=write),not(ro and write))
            add(f"retain-{int(ro)}-{int(write)}",access(ref(K,ro=ro),use(ro=ro),w=write),not write)
    for i,h in enumerate([use(1),use(s=8),use(g=3),use(union=False),use(auth=False),
            use(a=obs(extent=15)),use(a=obs(obj=identity(m=8))),use(a=obs(obj=identity(t=8))),
            use(a=obs(obj=identity(g=3))),use(a=obs(obj=identity(9)))]):
        add(f"stale-{i}",access(h=h),False)
    for i in range(5):
        add(f"rights-{i}",access(h=use(a=obs(flags=mutate((Y,)*5,i,N))),w=i!=2),False)
    for i,x in enumerate([null,D,ref(V)]):
        add(f"no-object-{i}",access(x),False)
    for i,expr in enumerate([access(n=0),access(n=2),access(align=3),access(layout=False),
                             access(effective=False),access(ref(I),n=MAX,align=8)]):
        add(f"layout-{i}",expr,False)
    add("no-plain-pointer",access(ref(pp),n=16,align=16),False)
    add("int-width",access(ref(I),n=1,align=1),False)
    anchor=app("BAAnchor",1,2,3,4,0,16)
    proof=app("BAProof","BAEnforcedBytes",view(),anchor)
    for i in range(8):
        bits=mutate((Y,)*7,i,N) if i<7 else (Y,)*7
        add(f"byte-{i}",app("oc_byte",ref(),use(),proof,app("BAAccess",obs(),anchor,*bits),Y),i==7)
    def store(p,q):
        # Check the exact cast value and the store on that same value.
        # Kleis does not normalize a conditional constructor inside the store match.
        result=ref(S,p)
        return "("+app("oc_cast",ref(V,p),S)+"="+result+") ∧ "+app(
            "oc_store",result,use(p),16,8,Y,Y,q,"st_b(1)","st_b(5)")
    for q in (0,7,8,15,16):
        eq(f"full-{q}",store(0,q),"st_b(5)" if q<16 else "st_b(1)")
    add("short-unchanged","∀ q : BitVec64 . "+store(8,"q")+"=st_b(1)")

    family="gnu"
    heap=ref(V,slot=11,hi=1025)
    local=ref(C,hi=1024)
    out=ref(C,slot=11,hi=1025)
    for explicit in (True,False):
        for a,b in [(1,1),(1023,1),(1024,1),(512,513)]:
            small=a+b<=1024
            eq(f"choose-{int(explicit)}-{a}-{b}",app("oc_choose",a,b,1024,local if small else D,
               D if small else heap,explicit,Y,1,int(small),int(not small)),local if small else out)
        eq(f"failed-allocation-{int(explicit)}",app("oc_choose",1024,1,1024,D,nv,explicit,Y,1,0,1),null)
    add("enter-local",app("oc_enter",local))
    add("enter-heap",app("oc_enter",out))
    add("skip-null",app("oc_enter",null),False)
    good=(1024,1,1024,local,heap,Y,Y,1,0,1)
    for i,v in [(0,MAX),(1,0),(4,D),(4,local),(6,N),(7,0),(7,2),(8,1),(9,0),(9,2)]:
        eq(f"reject-{i}-{str(v)[:4]}",app("oc_choose",*mutate(good,i,v)),D)
    for i,(a,b,ok) in enumerate([(2**63-2,1,True),(2**63-1,1,False),(MAX,1,False),(0,1,False)]):
        add(f"count-{i}",app("oc_size_domain",a,b,1024),ok)
    add("sum-all","∀ x : BitVec64 . oc_sum_ok(x,cf_u(1))=bvult(x,cf_max())")

    family="calls"
    keys=app("CSIKeys",1,2,3,4,5)
    params=app("CAFill","CAInteger(TDInt)",1,"CAVoid")
    badparams=app("CAFill","CAInteger(TDULong)",1,"CAVoid")
    sig=app("oc_malloc",keys)
    link=(keys,sig,sig,params,1,8)
    add("provider",app("oc_link",*link))
    wrong=[app("CASignature",ty,1,N,params) for ty in ["CAData(cf_u(1))","CACode(cf_u(3))","CAInteger(TDInt)"]]
    wrong.extend([app("CASignature","CAData(cf_u(3))",1,Y,params),
                  app("CASignature","CAData(cf_u(3))",1,N,badparams)])
    for i,s in enumerate(wrong):
        for j in (1,2):
            add(f"bad-signature-{i}-{j}",app("oc_link",*mutate(link,j,s)),False)
    for i,y in [(0,app("CSIKeys",1,2,3,4,3)),(3,badparams),(4,2),(5,0)]:
        add(f"bad-argument-{i}",app("oc_link",*mutate(link,i,y)),False)
    old=app("CAControl",40,99,1)
    new=app("CAControl",4,44,2)
    key=app("IFGlobal",7)
    binding=app("IFBinding",key,1)
    target=app("IFTarget",binding,9,1,4,2,16,11,12)
    for route in ["oc_call","oc_direct"]:
        prefix=(*link,old,code,target,binding)
        args=(*prefix,*((2,key) if route=="oc_direct" else ()),*([Y]*6),4)
        eq(route+"-transfer",app(route,*args),new)
        changes=[(2,wrong[0]),(7,pair()),(7,app("CACodeValue",9,1,4,3,11,12)),
                 (7,app("CACodeValue",9,2,4,2,11,12)),(9,"IFNoBinding"),(-1,1)]
        changes.extend([(-j,N) for j in range(2,8)])
        if route=="oc_direct":
            changes.append((11,app("IFGlobal",8)))
        for j,(i,y) in enumerate(changes):
            eq(f"{route}-reject-{j}",app(route,*mutate(args,i%len(args),y)),old)
    ret=(ref(V),new,44,9,9,1,1,Y,Y,Y,0)
    eq("return",app("oc_after_return",*ret),ref())
    eq("return-null",app("oc_after_return",*mutate(ret,0,nv)),null)
    for i,y in [(0,ref()),(1,old),(2,43),(4,8),(6,2),(7,N),(8,N),(9,N),(10,1)]:
        eq(f"return-denied-{i}",app("oc_after_return",*mutate(ret,i,y)),D)
    for r in range(9):
        for var in (True,False):
            start=app("CALayout",r,8,1,N)
            spill=var or r>6
            end=app("CALayout",r if spill else r+r%2+2,32 if spill else 8,2,spill)
            add(f"layout-{r}-{int(var)}",app("oc_argument",ref(),start,var,2,32,end))
    for i,args in enumerate([(2,31,end),(1,32,end),(2,32,start)]):
        add(f"reject-spill-{i}",app("oc_argument",ref(),start,N,*args),False)

    packet=app("CAPacket",1,2,3,32,Y)
    packed=(ref(),packet,1,2,3,16,Y,pair())
    add("leased-pair",app("oc_packet",*packed))
    add("leased-null",app("oc_packet",null,packet,1,2,3,16,Y,app("CANull",1)))
    for i,(j,z) in enumerate([(1,app("CAPacket",1,2,3,24,Y)),(2,2),(3,5),(4,4),(5,8),
                               (6,N),(7,app("CAPlain",7)),(7,pair(g=3)),(7,code)]):
        add(f"packet-{i}",app("oc_packet",*mutate(packed,j,z)),False)

    family="reuse"
    for p in (0,1,7,15,16):
        back=app("oc_erased",ref(C,p),C)
        eq(f"restore-{p}",back,ref(C,p))
        add(f"read-{p}",access(back,use(p),w=False),p<16)
    for b in ["CSIShared","CSIExclusive","CSIRawConst","CSIRawMut"]:
        for w in (False,True):
            add(f"borrow-{b}-{int(w)}",app("oc_reborrow",ref(),use(),b,8,8,w,Y),
                not w or b in ("CSIExclusive","CSIRawMut"))
    for i,(logical,n,lease) in enumerate([(7,8,Y),(17,8,Y),(16,1,N)]):
        add(f"span-{i}",app("oc_reborrow",ref(),use(),"CSIRawMut",logical,n,Y,lease),False)
    add("immutable-root",app("oc_reborrow",ref(ro=True),use(ro=True),"CSIRawMut",8,1,Y,Y),False)
    alias=(ref(),ref(slot=10),3,3,4,4,Y,Y)
    add("new-slot",app("oc_copy_alias",*alias))
    add("same-slot",app("oc_copy_alias",*mutate(alias,1,ref())))
    for i,x in [(1,ref(p=1,slot=10)),(1,ref(hi=17)),(1,app("OCView",C,pair(g=3),view())),
                (3,9),(5,8),(6,N),(7,N)]:
        add(f"alias-{i}-{len(rows[family])}",app("oc_copy_alias",*mutate(alias,i,x)),False)
    for i,n in [(0,16),(1,32),(1,31),(0,8),(2,64),(2**60,32),(MAX,MAX)]:
        expected=ref(slot=7+i) if (i,n) in [(0,16),(1,32)] else D
        eq(f"element-{i}-{n}",app("oc_pair_at",ref(),ref(slot=8),i,n),expected)

    family="resources"
    def budget(xs):
        return app("OCBudget",app("BKCounts",*xs[:4]),*xs[4:])
    old=budget((1,)*6)
    cost=budget((2,)*6)
    cap=budget((3,)*6)
    eq("exact",app("oc_reserve",old,cost,cap,Y),cap)
    eq("larger",app("oc_reserve",old,cost,budget((50000,)*6),Y),cap)
    for i in range(6):
        for j,n in enumerate([2,2**63,MAX]):
            policy=budget(mutate((3,)*6,i,n))
            eq(f"reject-limit-{i}-{j}",app("oc_reserve",old,cost,policy,Y),old)
        eq(f"reject-wrap-{i}",app("oc_reserve",old,budget(mutate((2,)*6,i,MAX)),cap,Y),old)
    eq("unowned",app("oc_reserve",old,cost,cap,N),old)
    eq("free-work",app("oc_reserve",old,budget((2,2,2,0,2,2)),cap,Y),old)
    commit=(null,ref(),old,cost,cap,Y,ref(),ref(),Y)
    eq("publish",app("oc_commit",*commit),ref())
    for i,x in [(1,D),(4,old),(5,N),(6,null),(7,D),(8,N)]:
        eq(f"keep-old-{i}",app("oc_commit",*mutate(commit,i,x)),null)
    f=app("CEFixture",7,23,9)
    changed=app("CEFixture",7,23,8)
    geometry=(f,24,12,16,4,143)
    image=app("CEArtifact",*geometry)
    env=(app("CEFixture",3,15,6),16,"cf_id(1)","cf_id(2)",143)
    inputs=app("CEInputs",*env)
    replay=(f,f,24,24,image,image,inputs,inputs,*([Y]*7))
    add("fixed-point",app("oc_exact",*replay))
    for i,x in [(1,changed),(3,23)]+[(j,N) for j in range(8,15)]:
        add(f"replay-{i}",app("oc_exact",*mutate(replay,i,x)),False)
    for i,x in enumerate([changed,25,8,12,8,144]):
        art=app("CEArtifact",*mutate(geometry,i,x))
        add(f"image-{i}",app("oc_exact",*mutate(replay,5,art)),False)
    for i,x in enumerate([app("CEFixture",3,15,7),15,"cf_id(3)","cf_id(4)",144]):
        alt=app("CEInputs",*mutate(env,i,x))
        add(f"inputs-{i}",app("oc_exact",*mutate(replay,7,alt)),False)
    return rows

def render():
    for family,items in cases().items():
        stem="anka110_object_casts_"+family
        for hostile in (False,True):
            suffix="_false_witnesses" if hostile else ""
            lines=['// Generated TC160 witnesses. Edit the generator.',f'import "{stem}_core.kleis"']
            for name,expr in items:
                body="¬("+expr+")" if hostile else expr
                lines.extend(["",f'example "TC160-{family}-{name}" {{',f'    assert({body})',"}"])
            yield BASE/(stem+suffix+".kleis"), ("\n".join(lines)+"\n").encode()

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--check",action="store_true")
    args=parser.parse_args()
    for path,data in render():
        if args.check:
            if path.read_bytes()!=data:
                raise SystemExit("Witness drift in "+str(path))
        else:
            path.write_bytes(data)
    if args.check:
        print("TC160 witness files match generator.")

if __name__=="__main__":
    main()
