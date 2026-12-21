#!/usr/bin/env python3
"""Native-produced fixtures for TC144 Rust admission and execution checks."""
from __future__ import annotations
import argparse,json,hashlib
from pathlib import Path
from test_anka110_calls_runtime import Calls,CASES,ROOT,preprocess
DEST=ROOT/'src/anka64/userspace_rebuild/calls_fixtures'
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--check',action='store_true');args=ap.parse_args()
    Calls.setUpClass();c=Calls();files={};records=[];rows=[]
    try:
        for profile in ('stage3','abi2'):
            for case in CASES:
                if case['expect'] not in ('exit','fault'):continue
                members=[]
                for i,s in enumerate(case['modules']):
                    error,b=c.compile(s,profile)
                    if error:raise ValueError((profile,case['name'],error))
                    name=profile+'-'+case['name']+'-'+str(i)+'.aom';files[name]=b;members.append(name)
                status,entry,code,image=c.compiler.c.entry.link([files[m] for m in members],3)
                if status:raise ValueError(('link',profile,case['name'],status))
                records.append(dict(name=profile+'/'+case['name'],members=members,fault=case['expect']=='fault'))
                rows.append(dict(name=profile+'/'+case['name'],modules=[hashlib.sha256(files[m]).hexdigest() for m in members],image_bytes=len(image),code_bytes=code,entry=entry))
        text='// Generated native C evidence; guest fixed-point acceptance remains separate.\n'
        text+='pub(crate) struct Case{pub name:&\'static str,pub modules:&\'static [&\'static [u8]],pub fault:bool}\n'
        text+='pub(crate) const CASES:&[Case]=&[\n'
        for row in records:
            text+='Case{name:'+json.dumps(row['name'])+',modules:&['+','.join('include_bytes!('+json.dumps(m)+')' for m in row['members'])+'],fault:'+str(row['fault']).lower()+'},\n'
        text+='];\n';files['mod.rs']=text.encode();files['manifest.json']=(json.dumps(rows,indent=2)+'\n').encode()
        for name,data in files.items():
            p=DEST/name
            if args.check:
                if not p.exists() or p.read_bytes()!=data:raise ValueError('stale TC144 fixture: '+name)
            else:p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data)
        print('TC144 native fixtures:',len(records),'cases;',len(files)-2,'modules; exact current compiler bytes')
    finally:Calls.doClassCleanups()
if __name__=='__main__':main()
