#!/usr/bin/env python3
"""Measure exact native compiler artifacts before expensive laptop guest runs.

This exercises real C emitters, not the Rust CPU or protection implementation.
The selected compiler, structure and linker-memory policies form the measurement
profile. Laptop guest runs print and enforce their effective selection.
"""
import argparse
import ctypes
import hashlib
import json
import os
from pathlib import Path
import test_anka110_strings_compiler as support
from test_anka110_bootstrap_source import BootstrapSource, OUT, constant
from test_anka110_main_entry import word
from test_anka110_bootstrap_tables import BASE, header
from anka_linker_memory import selected as selected_linker_memory, geometry as linker_geometry

ROOT=Path(__file__).resolve().parents[1]
def policy(name):
    variable={'compiler-run.conf':'ANKA_COMPILER_RUN_CONFIG','structures.conf':'ANKA_STRUCTURES_CONFIG'}[name]
    path=Path(os.environ.get(variable,ROOT/'config'/name))
    return {k:int(v) for k,v in (line.split('=',1) for line in path.read_text().splitlines() if line and not line.startswith('#'))}
def aligned(n):return (n+4095)&~4095
def instruction_metrics(code):
    if len(code)%4:raise ValueError('nonintegral instruction output')
    words=[int.from_bytes(code[i:i+4],'little') for i in range(0,len(code),4)]
    displacements=[]
    for w in words:
        if w>>26 in (48,50):
            n=w&0x3fffff
            displacements.append(n-(1<<22) if n&(1<<21) else n)
    return {'count':len(words),'nops':sum(w>>26==63 for w in words),
        'off22_min_words':min(displacements,default=0),'off22_max_words':max(displacements,default=0),
        'maximum_pframe_ordinal':max((w&0x3ffffff for w in words if w>>26==44),default=0)}

def measure():
    run=policy('compiler-run.conf');shapes=policy('structures.conf');memory=selected_linker_memory()
    support.StringCompilerChecks.setUpClass();BootstrapSource.setUpClass()
    c=support.StringCompilerChecks('test_decoding_exact_payload_and_one_terminator')
    seed=BootstrapSource('test_complete_stage3_source_is_in_bootstrap_language');rows={}
    try:
        for name in ('ankacc2_stage3.c','ankacc2_abi2.c','ankapp.c','ankald.c'):
            source=(ROOT/'userspace/system/compiler'/name).read_bytes()
            row={'source_bytes':len(source),'sha256':hashlib.sha256(source).hexdigest()}
            assert len(source)+8<=run['producer_source_bytes'],(name,'producer_source_bytes')
            if name!='ankacc2_abi2.c':
                status,position,size=seed.compile(source)
                assert status==0,(name,status,position)
                row['bootstrap_code_bytes']=size
                row['bootstrap_functions']=seed.lib.get(constant('WS_FUNC_COUNT'))
                emitted=b''.join((seed.lib.get(OUT+i)&((1<<64)-1)).to_bytes(8,'little') for i in range(0,(size+7)&~7,8))[:size]
                row['instructions']=instruction_metrics(emitted)
                row['bootstrap_source_headroom']=run['bootstrap_source_bytes']-len(source)-8
                row['bootstrap_output_headroom']=run['bootstrap_output_bytes']-size
                row['bootstrap_function_headroom']=run['bootstrap_functions']-row['bootstrap_functions']
                assert size<=run['bootstrap_output_bytes'],(name,'bootstrap_output_bytes')
            rows[name]=row
        # Raw compiler coordinates, output, BT121 tables and source are disjoint.
        native=c.entry.compiler;native.reset();out=run['producer_output_bytes']
        table=aligned(73728+out);source_at=table+run['bootstrap_table_bytes']
        assert source_at+run['producer_source_bytes']<=16*BASE,'native diagnostic backing geometry exceeds 16 MiB'
        words=header(run['bootstrap_functions'],run['bootstrap_fixups'],structures=tuple(shapes[k] for k in
            ('object_bytes','frame_bytes','array_elements','shape_records','nesting')),
            counts=tuple(run[k] for k in ('bootstrap_aliases','bootstrap_locals','bootstrap_enums')))
        assert words[2]<=run['bootstrap_table_bytes'],'bootstrap_table_bytes'
        for i in (5,6,7):words[i]+=table-BASE
        native.lib.tc_put(73216,table)
        for i,v in enumerate(words):native.lib.tc_put(table+8*i,v)
        for at,v in [(68480,3),(68472,out),(68488,source_at),(68496,run['producer_source_bytes']-8)]:native.lib.tc_put(at,v)
        source=(ROOT/'userspace/system/compiler/ankacc2_abi2.c').read_bytes()
        native.lib.tc_compile(source,len(source));status=native.lib.tc_get(49176)
        assert status==0,('ABI-2 producer',status,native.lib.tc_get(49152))
        n=native.lib.tc_get(49224);b=ctypes.create_string_buffer(n);native.lib.tc_copy(b,n)
        # The native C linker has host scratch. Check the separate Rust machine
        # geometry too: all inputs + 3*AOM scratch + code/control rounded by page.
        linker_size=rows['ankald.c']['bootstrap_code_bytes']
        actual_layout=linker_geometry(memory['producer'],linker_size,[n])
        # Record policy headroom at the configured artifact ceilings separately.
        ceiling_layout=linker_geometry(memory['producer'],run['bootstrap_output_bytes'],[run['producer_output_bytes']])
        status,entry,code,image=c.entry.link([b.raw],2,capacity=out,type_work=run['control_work'])
        assert status==0,('ABI-2 link',status)
        meta=image[(code+7)&~7:];at=32;functions=word(meta,24);maximum=0
        for _ in range(functions):
            count=word(meta,at+24);maximum=max(maximum,count);at+=32+count*32
        assert maximum<=run['bootstrap_locals'],'bootstrap_locals'
        # Same geometry as configure_compiler_admission and RebuildService.
        end=65536+aligned(len(image)+16)+2*shapes['compiler_stack_bytes']
        input_start=max(4194304,end)
        retained_tools=sum(aligned(rows[name]['bootstrap_code_bytes']) for name in ('ankacc2_stage3.c','ankapp.c','ankald.c'))
        retained_tools+=aligned(len(source))+4096
        assert input_start+retained_tools<16777216,'service backing exceeds actual machine geometry'
        rows['abi2_protected']={'aom_bytes':n,'code_bytes':code,'image_bytes':len(image),'entry':entry,
            'functions':functions,'maximum_function_locals':maximum,'compiler_admission_end':end,
            'lit_start':(code+7)&~7,'alignment_gap':(-code)%8,'instructions':instruction_metrics(image[:code]),
            'aom_sha256':hashlib.sha256(b.raw).hexdigest(),'image_sha256':hashlib.sha256(image).hexdigest(),
            'source_headroom':run['producer_source_bytes']-len(source)-8,'output_headroom':out-n,
            'bootstrap_table_bytes_required':words[2],'bootstrap_table_headroom':run['bootstrap_table_bytes']-words[2],
            'function_headroom':run['bootstrap_functions']-functions,'locals_headroom':run['bootstrap_locals']-maximum,
            'service_input_pool_start':input_start,'service_tools_backing_estimate':retained_tools,
            'linker_transport':actual_layout,'linker_at_selected_artifact_ceilings':ceiling_layout}
    finally:
        support.StringCompilerChecks.doClassCleanups();BootstrapSource.doClassCleanups()
    inputs=['config/compiler-run.conf','config/structures.conf','config/application-run.conf','config/linker-memory.conf',
        'scripts/preflight-anka110-static-storage.py','src/anka64/os/compiler_retry/admission.rs',
        'scripts/anka_linker_memory.py','src/anka64/os/compiler_retry/service.rs','src/anka64/ankald.rs',
        'src/anka64/ankald/memory.rs','src/anka64/ankald/storage.rs']
    result={'task':'TC140','evidence':'native diagnostics; no Rust/guest execution',
        'compiler_policy':run,'structure_policy':shapes,'linker_memory_policy':memory,'artifacts':rows,
        'sha256':{name:hashlib.sha256((ROOT/name).read_bytes()).hexdigest() for name in inputs}}
    return result

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,default=ROOT/'target/static-storage-acceptance/preflight.json')
    args=parser.parse_args();result=measure();rows=result['artifacts']
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(rows,indent=2));print('TC140 preflight passed:',args.output)
    return 0
if __name__=='__main__':raise SystemExit(main())
