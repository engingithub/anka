#!/usr/bin/env python3
"""Independent PAT1 word producer and mathematical trace oracle."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess

NULL=(1<<64)-1
SCALAR="load store exchange cas weak add sub and or xor nand smin smax umin umax".split()
POINTER=SCALAR[:5]+["forward","backward","addr_and","addr_or","addr_xor"]
CAS={"cas","weak"}

def word(n,k):
    typed=n==16
    op=POINTER.index(k) if typed else 4*SCALAR.index(k)+{1:0,2:1,4:2,8:3}[n]
    rd=15 if k=="store" else 4
    src=15 if k=="load" else 6
    extra=8 if k in CAS or k in ("forward","backward") else 15
    flag=12 if k in CAS else 15
    return (54<<26)|(rd<<22)|(int(typed)<<18)|(src<<14)|(extra<<10)|(flag<<6)|op

def vectors():
    for n in [1,2,4,8]:
        sign=1<<(8*n-1)
        for k in SCALAR:
            for old,y,x in [(0,NULL,0),(NULL,1,NULL),(sign,sign-1,0),
                            (sign-1,sign,sign-1),(0xa5,0xa5,0xa5),(0,7,256)]:
                yield n,k,old,y,x
    for k in POINTER[:5]:
        for a,y,x in [(NULL,8,NULL),(12,NULL,12),(16,32,0),(0,0,0),(32,8,NULL)]:
            yield 16,k,a,y,x
    for k in POINTER[5:7]:
        for a,y,x in [(16,2,8),(16,3,8),(0,1<<60,16),(0,0,0),(NULL,1,1),(32,32,1)]:
            yield 16,k,a,y,x
    for k in POINTER[7:]:
        for a,y in [(8,15),(7,NULL-3),(4,8),(0,64),(NULL,1),(32,0)]:
            yield 16,k,a,y,0

def oracle(n,k,a,y,x):
    typed=n==16
    status="ok"
    hit=False
    if typed:
        if k in POINTER[5:]:
            if a==NULL:
                status="ArithmeticOperandKind"
            elif k in ("forward","backward"):
                y=a+y*x*(1 if k=="forward" else -1)
                if x==0 or not 0<=y<=32:
                    status="InvalidSpan"
            else:
                addr=0x8fd0+a
                y={"addr_or":addr|y,"addr_and":addr&y,"addr_xor":addr^y}[k]-0x8fd0
                if not 0<=y<=32:
                    status="InvalidSpan"
    else:
        mod=1<<(n*8)
        a,y,x=a%mod,y%mod,x%mod
        def signed(b):
            return int.from_bytes(b.to_bytes(n,'little'),'little',signed=True)
        y={"add":a+y,"sub":a-y,"and":a&y,"or":a|y,"xor":a^y,"nand":~(a&y),
           "smin":min(signed(a),signed(y)),"smax":max(signed(a),signed(y)),
           "umin":min(a,y),"umax":max(a,y)}.get(k,y)%mod
    success=status=="ok"
    hit=k in CAS and x==a
    publish=success and k!="load" and (k not in CAS or hit)
    def show(v):
        return "null" if typed and v==NULL else str(v)
    return [status,show(a) if success and k!="store" else "-",
            str(int(hit)) if success and k in CAS else "-",show(y if publish else a),
            str(1+int(success)),str(1+int(publish)),str(1+int(publish))]

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def compare(trace,expected):
    lines=trace.read_text().splitlines()
    if len(lines)!=len(expected):
        raise SystemExit(f"{trace} expected {len(expected)} rows, received {len(lines)}")
    for actual,want in zip(lines,expected):
        if actual!=want:
            raise SystemExit(f"{trace} mismatch\nexpected {want}\nreceived {actual}")

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("stage",choices=["prepare","reference","profiles"])
    parser.add_argument("directory",type=Path)
    args=parser.parse_args()
    out=args.directory.resolve()
    inputs=out/"vectors.tsv"
    expected=[]
    corpus=[]
    for i,(n,k,a,y,x) in enumerate(vectors()):
        name=f"{i:04}-{k}-{n}"
        corpus.append(f"{name}\t{word(n,k):08x}\t{a}\t{y}\t{x}")
        expected.append("\t".join([name]+oracle(n,k,a,y,x)))
    content=("\n".join(corpus)+"\n").encode()
    if args.stage=="prepare":
        inputs.write_bytes(content)
        print(f"Prepared {len(expected)} independent scalar and typed PAT1 vectors")
        return
    if inputs.read_bytes()!=content:
        raise SystemExit("The input corpus has changed")
    reports={}
    profiles=["mcpur"]
    if args.stage=="profiles":
        profiles+=["mcpur2","qemu"]
    for profile in profiles:
        trace=out/(profile+".tsv")
        if profile!="mcpur":
            key=f"AT08_{profile.upper()}_RUNNER"
            if not os.getenv(key):
                raise SystemExit(f"Cross-profile comparison pending. Set {key} to the native profile adapter.")
            runner=Path(os.environ[key]).expanduser().resolve(strict=True)
            if trace.exists():
                raise SystemExit(f"Refusing a pre-existing trace {trace}")
            subprocess.run([str(runner),str(inputs),str(trace)],check=True,
                           timeout=int(os.getenv("AT08_PROFILE_TIMEOUT_SECS","900")))
            if inputs.read_bytes()!=content:
                raise SystemExit("Adapter modified corpus")
            reports[profile]={"runner_sha256":sha(runner)}
        compare(trace,expected)
        reports.setdefault(profile,{}).update({"trace_sha256":sha(trace),"rows":len(expected)})
        print(f"PASS {profile} {len(expected)} normalized outcomes")
    report={"profiles":reports,"corpus_sha256":sha(inputs),
            "scope":"instruction outcomes only","at08_progress_accepted":False}
    (out/"differential.json").write_text(json.dumps(report,indent=2)+"\n")

if __name__=="__main__":
    main()
