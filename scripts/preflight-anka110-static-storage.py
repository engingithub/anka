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
from anka_compiler_policy import bootstrap_capacity
import test_anka110_strings_compiler as support
from test_anka110_bootstrap_source import BootstrapSource, OUT, constant
from test_anka110_main_entry import word
from test_anka110_bootstrap_tables import BASE, header
from anka_linker_memory import selected as selected_linker_memory, geometry as linker_geometry
from anka_compiler_memory import selected as selected_compiler_memory, geometry as compiler_geometry

ROOT=Path(__file__).resolve().parents[1]
def policy(name):
    variable={'compiler-run.conf':'ANKA_COMPILER_RUN_CONFIG','structures.conf':'ANKA_STRUCTURES_CONFIG','compiler-service-memory.conf':'ANKA_COMPILER_SERVICE_MEMORY_CONFIG'}[name]
    path=Path(os.environ.get(variable,ROOT/'config'/name))
    values={}
    for line in path.read_text().splitlines():
        line=line.split('#',1)[0].strip()
        if not line:continue
        key,sep,value=line.partition('=')
        if not sep or key in values or not value.isascii() or not value.isdecimal():
            raise ValueError('invalid or duplicate selected policy entry: '+line)
        values[key]=int(value)
    return values
def aligned(n):return (n+4095)&~4095

def static_backing(meta,at):
    """Measure the already native-linked manifest; Rust validation is separate."""
    # at names the literal count following the complete frame list.
    literals=word(meta,at);at+=8
    for _ in range(literals):
        length=word(meta,at+8);at+=16+((length+7)&~7)
    count=word(meta,at);at+=16;total=0
    for _ in range(count):
        length=word(meta,at+8);cells=word(meta,at+32)
        relocations=word(meta,at+40);recipe=word(meta,at+48)
        total+=(length+15)&~15;at+=56+((length+7)&~7)+cells*8
        for _ in range(relocations):at+=48+word(meta,at+40)
        at+=(recipe+7)&~7
        if at>len(meta):raise ValueError('static backing outside native manifest')
    return total

def service_geometry(run,shapes,memory,image_bytes,static_bytes,retained_tools):
    # These are address-map origins used by RebuildService, not size ceilings.
    pool_start=0x400000;base=0x10000
    if set(memory)!={'version','provenance_bytes','heap_bytes','reserved_bytes'} or memory['version']!=1:
        raise ValueError('invalid selected service memory policy')
    if any(memory[k]<=0 or memory[k]%4096 for k in ('provenance_bytes','heap_bytes','reserved_bytes')):
        raise ValueError('service sizes must be positive page-aligned bytes')
    if run['service_jobs']<=0:raise ValueError('service_jobs must be positive')
    pool_end=pool_start+memory['provenance_bytes']
    ram=pool_end+memory['heap_bytes']+memory['reserved_bytes']
    stack=aligned(shapes['compiler_stack_bytes']+static_bytes)
    end=base+aligned(image_bytes+16)+run['service_jobs']*stack
    start=max(pool_start,end)
    if max(pool_end,ram,end,start+retained_tools)>(1<<63)-1:
        raise ValueError('service geometry exceeds signed address representation')
    if end>ram or start+retained_tools>=pool_end:
        raise ValueError('selected service provenance cannot hold producer, stacks and tools')
    return {'compiler_admission_end':end,'service_input_pool_start':start,
        'service_tools_backing_estimate':retained_tools,'service_provenance_end':pool_end,
        'service_provenance_headroom':pool_end-start-retained_tools,
        'service_ram_bytes':ram,'service_slots':run['service_jobs'],
        'per_slot_stack_bytes':stack,'producer_static_bytes':static_bytes}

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
    run=policy('compiler-run.conf');shapes=policy('structures.conf');memory=selected_linker_memory();service=policy('compiler-service-memory.conf')
    bootstrap_capacity(run)
    compiler_memory=selected_compiler_memory()
    bootstrap_memory=compiler_geometry(compiler_memory['application'],run['bootstrap_output_bytes'],
        run['bootstrap_source_bytes']-8,run['bootstrap_output_bytes'],run['bootstrap_table_bytes'],
        shapes['compiler_stack_bytes'],linked=False,label='application')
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
        # Measure the actual linked Stage-3 compiler independently. This is a
        # native diagnostic, not a replacement for guest fixed-point equality.
        native=c.entry.compiler;native.reset();boot_out=run['bootstrap_output_bytes']
        boot_source=(ROOT/'userspace/system/compiler/ankacc2_stage3.c').read_bytes()
        boot_table=aligned(73728+boot_out);boot_source_at=boot_table+run['bootstrap_table_bytes']
        assert boot_source_at+run['bootstrap_source_bytes']<=native.backing_bytes,'native bootstrap backing geometry'
        boot_words=header(run['bootstrap_functions'],run['bootstrap_fixups'],structures=tuple(shapes[k] for k in
            ('object_bytes','frame_bytes','array_elements','shape_records','nesting')),
            counts=tuple(run[k] for k in ('bootstrap_aliases','bootstrap_locals','bootstrap_enums')))
        assert boot_words[2]<=run['bootstrap_table_bytes'],'bootstrap_table_bytes'
        for i in (5,6,7):boot_words[i]+=boot_table-BASE
        native.lib.tc_put(73216,boot_table)
        for i,v in enumerate(boot_words):native.lib.tc_put(boot_table+8*i,v)
        for at,v in [(68480,1),(68472,boot_out),(68488,boot_source_at),(68496,run['bootstrap_source_bytes']-8)]:native.lib.tc_put(at,v)
        native.lib.tc_compile(boot_source,len(boot_source));status=native.lib.tc_get(49176)
        assert status==0,('Stage-3 native self-source',status,native.lib.tc_get(49152))
        boot_n=native.lib.tc_get(49224);boot_b=ctypes.create_string_buffer(boot_n);native.lib.tc_copy(boot_b,boot_n)
        status,boot_entry,boot_code,boot_image=c.entry.link([boot_b.raw],capacity=boot_out,type_work=run['control_work'])
        assert status==0,('Stage-3 native link',status)
        rows['stage3_linked_native']={'aom_bytes':boot_n,'code_bytes':boot_code,'image_bytes':len(boot_image),
            'entry':boot_entry,'image_sha256':hashlib.sha256(boot_image).hexdigest()}
        # Raw compiler coordinates, output, BT121 tables and source are disjoint.
        native=c.entry.compiler;native.reset();out=run['producer_output_bytes']
        table=aligned(73728+out);source_at=table+run['bootstrap_table_bytes']
        assert source_at+run['producer_source_bytes']<=native.backing_bytes,'native diagnostic backing geometry exceeds selected backing'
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
        compiler_layout=compiler_geometry(compiler_memory['producer'],len(boot_image),len(source),out,
            words[2],shapes['compiler_stack_bytes'],entry=boot_entry)
        compiler_ceiling=compiler_geometry(compiler_memory['producer'],run['bootstrap_output_bytes'],
            run['producer_source_bytes']-8,out,run['bootstrap_table_bytes'],shapes['compiler_stack_bytes'])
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
        assert maximum<=shapes['compiler_live_locals'],'compiler_live_locals (one frame minimum)'
        static_bytes=static_backing(meta,at)
        # Same geometry as configure_compiler_admission and RebuildService.
        retained_tools=sum(aligned(rows[name]['bootstrap_code_bytes']) for name in ('ankacc2_stage3.c','ankapp.c','ankald.c'))
        retained_tools+=aligned(len(source))+4096
        service_layout=service_geometry(run,shapes,service,len(image),static_bytes,retained_tools)
        rows['abi2_protected']={'aom_bytes':n,'code_bytes':code,'image_bytes':len(image),'entry':entry,
            'functions':functions,'maximum_function_locals':maximum,
            'lit_start':(code+7)&~7,'alignment_gap':(-code)%8,'instructions':instruction_metrics(image[:code]),
            'aom_sha256':hashlib.sha256(b.raw).hexdigest(),'image_sha256':hashlib.sha256(image).hexdigest(),
            'source_headroom':run['producer_source_bytes']-len(source)-8,'output_headroom':out-n,
            'scratch_bytes':out-native.lib.tc_get(68456),'peak_output_and_scratch_bytes':n+out-native.lib.tc_get(68456),
            'simultaneous_output_headroom':native.lib.tc_get(68456)-n,
            'bootstrap_table_bytes_required':words[2],'bootstrap_table_headroom':run['bootstrap_table_bytes']-words[2],
            'function_headroom':run['bootstrap_functions']-functions,'single_frame_live_local_headroom':shapes['compiler_live_locals']-maximum,
            **service_layout,
            'compiler_transport':compiler_layout,'compiler_at_selected_artifact_ceilings':compiler_ceiling,
            'linker_transport':actual_layout,'linker_at_selected_artifact_ceilings':ceiling_layout}
    finally:
        support.StringCompilerChecks.doClassCleanups();BootstrapSource.doClassCleanups()
    inputs=['config/compiler-run.conf','config/structures.conf','config/application-run.conf','config/linker-memory.conf','config/compiler-service-memory.conf',
        'config/compiler-memory.conf','scripts/anka_compiler_memory.py','src/anka64/dev_compiler.rs',
        'src/anka64/dev_compiler/memory.rs','src/anka64/dev_compiler/bootstrap_tables.rs',
        'scripts/preflight-anka110-static-storage.py','src/anka64/os/compiler_retry/admission.rs',
        'scripts/anka_linker_memory.py','src/anka64/os/compiler_retry/service.rs','src/anka64/ankald.rs',
        'src/anka64/ankald/memory.rs','src/anka64/ankald/storage.rs']
    result={'task':'TC140','evidence':'native diagnostics; no Rust/guest execution',
        'compiler_policy':run,'structure_policy':shapes,'compiler_memory_policy':compiler_memory,
        'bootstrap_machine_at_selected_artifact_ceilings':bootstrap_memory,
        'linker_memory_policy':memory,'service_memory_policy':service,'artifacts':rows,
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
