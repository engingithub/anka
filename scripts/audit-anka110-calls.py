#!/usr/bin/env python3
"""Current multi-module call diagnostics through both native C producers."""
from __future__ import annotations
import argparse,hashlib,json
from pathlib import Path
from test_anka110_calls_runtime import Calls,CASES,ROOT

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,default=ROOT/'target/calls-audit/native.json')
    args=parser.parse_args();Calls.setUpClass();compiler=Calls();rows=[]
    try:
        for case in CASES:
            row={'name':case['name'],'expected':case['expect'],
                 'source_sha256':[hashlib.sha256(s.encode()).hexdigest() for s in case['modules']],'results':{}}
            for profile in ('stage3','abi2'):
                results=[compiler.compile(s,profile) for s in case['modules']]
                modules=[b for e,b in results if e==0]
                link=compiler.compiler.c.entry.link(modules,3)[0] if all(e==0 for e,b in results) else None
                row['results'][profile]={'compiler_status':[e for e,b in results],'aom_bytes':[len(b) for e,b in results],'linker_status':link}
            rows.append(row);print(case['name']+': '+json.dumps(row['results']),flush=True)
    finally:Calls.doClassCleanups()
    inputs=['docs/CALLS_SOURCE_CASES.json','config/compiler-run.conf','config/structures.conf','userspace/include/stdarg.h']
    inputs+=['userspace/system/compiler/'+n for n in ('ankacc2_stage3.c','ankacc2_abi2.c','ankald.c')]
    result={'task':'TC144','evidence':'native preprocessing/compilation/linking only; no Rust or guest execution',
            'source_sha256':{n:hashlib.sha256((ROOT/n).read_bytes()).hexdigest() for n in inputs},'cases':rows}
    args.output.parent.mkdir(parents=True,exist_ok=True);args.output.write_text(json.dumps(result,indent=2)+'\n')
if __name__=='__main__':main()
