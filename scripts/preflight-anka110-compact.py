#!/usr/bin/env python3
"""Measure complete tool artifacts and selected capacity before guest bootstrap."""
from __future__ import annotations
import argparse, hashlib, importlib.util, json, os
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def measure():
    spec=importlib.util.spec_from_file_location('static_preflight',ROOT/'scripts/preflight-anka110-static-storage.py')
    support=importlib.util.module_from_spec(spec);spec.loader.exec_module(support)
    report=support.measure();report['task']='TC143'
    report['evidence']='actual native C producers/linker; Rust execution and exact guest fixed point pending'
    report['wire']={'instruction_bytes':4,'aom_version':4,'manifest_version':6,'metadata_alignment':8,
        'off22_words':[-(1<<21),(1<<21)-1],'pframe_ordinal_bits':26}
    report['fixed_point_comparator_sha256']=hashlib.sha256((ROOT/'src/anka64/cc2_fixed_point.rs').read_bytes()).hexdigest()
    report['selected_files']={}
    for variable,relative in [('ANKA_COMPILER_RUN_CONFIG','compiler-run.conf'),('ANKA_STRUCTURES_CONFIG','structures.conf'),
        ('ANKA_PREPROCESSING_CONFIG','preprocessing.conf'),('ANKA_LINKER_MEMORY_CONFIG','linker-memory.conf'),
        ('ANKA_COMPILER_SERVICE_MEMORY_CONFIG','compiler-service-memory.conf'),
        ('ANKA_COMPILER_STORAGE_CONFIG','compiler-storage-large.conf')]:
        path=Path(os.environ.get(variable,ROOT/'config'/relative))
        report['selected_files'][variable]={'path':str(path),'sha256':hashlib.sha256(path.read_bytes()).hexdigest()}
    for name,artifact in report['artifacts'].items():
        if 'instructions' in artifact and artifact['instructions']['nops']:
            raise ValueError(name+': generated tool still contains NOP instructions; inspect before guest tests')
    # These are encoded instruction limits, not operator budgets. Each actual
    # tool must fit; changing a policy cannot enlarge the instruction encoding.
    report['passed']=True
    return report
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,default=ROOT/'target/compact-acceptance/preflight.json')
    args=parser.parse_args();args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps({'task':'TC143','passed':False,'state':'running'})+'\n')
    try:report=measure()
    except Exception as error:
        args.output.write_text(json.dumps({'task':'TC143','passed':False,'error':str(error)},indent=2)+'\n')
        raise
    args.output.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report['artifacts'],indent=2));print('TC143 native resource preflight passed: '+str(args.output))
if __name__=='__main__':main()
