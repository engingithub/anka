#!/usr/bin/env python3
"""BA155 selected compiler resource geometry, native emitters and linker only."""
from __future__ import annotations
import argparse, hashlib, importlib.util, json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('native_preflight',ROOT/'scripts/preflight-anka110-static-storage.py')
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output',type=Path,default=ROOT/'target/byte-access-acceptance/preflight.json')
    args=p.parse_args();report=module.measure()
    report['task']='BA155'
    report['evidence']='Native CC_B, Stage-3 and linker geometry only; exact guest fixed point and protected execution remain separate.'
    for name in ('src/anka64/cc2_fixed_point.rs','src/anka64/calls.rs','userspace/bin/byte_access_probe.c'):
        report['sha256'][name]=hashlib.sha256((ROOT/name).read_bytes()).hexdigest()
    row=report['artifacts']['abi2_protected']
    for key in ('simultaneous_output_headroom','function_headroom','single_frame_live_local_headroom'):
        if row[key]<0:raise ValueError('selected policy refuses: '+key)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report['artifacts'],indent=2))
    print('BA155 native preflight:',args.output)
    return 0
if __name__=='__main__':raise SystemExit(main())
