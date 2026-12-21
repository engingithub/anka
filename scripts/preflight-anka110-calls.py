#!/usr/bin/env python3
"""Measure complete TC144 compiler artifacts and selected overlapping arenas."""
from __future__ import annotations
import argparse,hashlib,importlib.util,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('native_preflight',ROOT/'scripts/preflight-anka110-static-storage.py')
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,default=ROOT/'target/calls-acceptance/preflight.json')
    args=parser.parse_args();report=module.measure();report['task']='TC144'
    report['evidence']='Native C emitters and linker only. Rust execution and complete-byte fixed point are not established by this preflight.'
    report['call_limits']={key:report['compiler_policy'][key] for key in ('call_arguments','call_packet_bytes','call_signature_bytes','call_validation_steps')}
    report['sha256']['src/anka64/cc2_fixed_point.rs']=hashlib.sha256((ROOT/'src/anka64/cc2_fixed_point.rs').read_bytes()).hexdigest()
    row=report['artifacts']['abi2_protected'];assert row['simultaneous_output_headroom']>=0
    args.output.parent.mkdir(parents=True,exist_ok=True);args.output.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report['artifacts'],indent=2));print('TC144 native preflight:',args.output)
    return 0
if __name__=='__main__':raise SystemExit(main())
