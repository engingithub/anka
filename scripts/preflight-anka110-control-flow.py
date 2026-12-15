#!/usr/bin/env python3
"""Record native bootstrap/producer measurements; does not run Rust or guest code."""
import argparse
import ctypes
import hashlib
import json
import re
import struct
from pathlib import Path
from test_anka110_short_circuit import NativeLogic, ROOT, BRANCH_BITS, signed
from test_anka110_bootstrap_source import BootstrapSource
from test_anka110_bootstrap_tables import BASE, header
from test_anka110_compiler_registry import CompilerRegistryChecks
from test_anka110_control_flow import check_protected_control


def producer_syscalls(image, source):
    """Inventory emitted lexical-lifetime calls separately from source exit calls."""
    from test_anka110_strings_compiler import sections
    code, metadata = sections(image)
    count = struct.unpack_from('<Q', metadata, 24)[0]
    frames = []
    cursor = 32
    for _ in range(count):
        start, end, _, locals_count = struct.unpack_from('<4Q', metadata, cursor)
        frames.append((start, end, locals_count))
        cursor += 32 + locals_count * 32
    words = struct.unpack('<%dI' % (len(code) // 4), code)
    sites = []
    traps = 0
    for i, word in enumerate(words):
        if word >> 26 != 57:
            continue
        traps += 1
        # qcfalive emits four MOVIs, each followed by NOP, then TRAP.
        sequence = words[max(0, i - 8):i]
        if len(sequence) != 8 or sequence[0] != ((22 << 26) | 33):
            continue
        for reg in range(4):
            instruction = sequence[reg * 2]
            if instruction >> 26 != 22 or (instruction >> 22) & 15 != reg or sequence[reg * 2 + 1] >> 26 != 63:
                raise AssertionError('unexpected lifetime-call encoding at %#x' % (i * 4))
        mode, local, high = (signed(sequence[j], 18) for j in (2, 4, 6))
        frame = next((f for f in frames if f[0] < i * 4 < f[1]), None)
        if mode not in (4, 5) or high != 0 or frame is None or not 0 <= local < frame[2]:
            raise AssertionError(('invalid emitted lifetime selector', i * 4, mode, local, high, frame))
        sites.append({'pc': i * 4, 'mode': mode, 'local': local, 'frame_entry': frame[0]})
    explicit = [int(n) for n in re.findall(rb'\bsyscall\((\d+),', source)]
    if not sites or set(explicit) != {0} or traps != len(explicit) + len(sites):
        raise AssertionError(('producer runtime-call inventory changed', traps, explicit, sites))
    return {'scope': 'Static emitted-code inventory, not protected runtime execution.',
            'source_exit_sites': len(explicit), 'total_trap_sites': traps,
            'activation_sites': sum(s['mode'] == 4 for s in sites),
            'retirement_sites': sum(s['mode'] == 5 for s in sites),
            'lifetime_sites': sites}


def check_branch_targets(compiler):
    """Inspect complete emitted code using the Rust ISA's displacement width."""
    length=compiler.lib.tc_get(49224)
    buffer=ctypes.create_string_buffer(length)
    compiler.lib.tc_copy(buffer,length)
    start,size=struct.unpack_from('<QQ',buffer.raw,32)
    backward=0;forward=0
    for pc in range(0,size,8):
        word=struct.unpack_from('<I',buffer.raw,start+pc)[0]
        if word>>26!=48:continue
        target=pc+signed(word,BRANCH_BITS)*4
        if not 0<=target<size:
            raise RuntimeError('branch outside emitted code: pc=%#x word=%#x target=%#x size=%d' % (pc,word,target,size))
        backward+=target<pc;forward+=target>pc
    if not backward or not forward:raise RuntimeError('expected both branch directions')
    return {'offset_bits':BRANCH_BITS,'backward':backward,'forward':forward,'outside_code':0}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,default=ROOT/'target/control-flow-acceptance/resource-preflight.json')
    args=parser.parse_args()
    policy=dict(line.split('=',1) for line in (ROOT/'config/compiler-run.conf').read_text().splitlines() if line and not line.startswith('#'))
    result={'scope':'Native execution of adapted actual compiler bodies; no Rust, protected guest or fixed-point acceptance.',
            'policy_source':'Checked-in compiler-run.conf; native adapters use their declared fixture geometry.',
            'selected_policy':{k:int(v) for k,v in policy.items()},'source_sha256':{}}
    for name in ('ankacc2_stage3.c','ankacc2_abi2.c'):
        data=(ROOT/'userspace/system/compiler'/name).read_bytes()
        result['source_sha256'][name]={'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
    BootstrapSource.setUpClass()
    try:
        c=BootstrapSource('test_complete_stage3_source_is_in_bootstrap_language')
        measured=c.compile((ROOT/'userspace/system/compiler/ankacc2_stage3.c').read_bytes())
        if measured[0]:raise RuntimeError('CC_B refused current Stage-3 source: '+str(measured))
        result['preceding_ccb_emits_stage3']=dict(zip(('status','source_cursor','emitted_bytes_counter'),measured))
    finally:BootstrapSource.doClassCleanups()
    NativeLogic.setUpClass()
    try:
        c=NativeLogic('test_recursive_parser_frame_stays_small');frames=c.producer_frames()
        result['stage3_emits_abi2']={'module_bytes':c.lib.tc_get(49224),'functions':len(frames),
            'largest_frame_locals':max(frames.values()),
            'largest_frames':dict(sorted(frames.items(),key=lambda p:p[1],reverse=True)[:8]),
            'control_depth_peak':c.lib.tc_get(69736),'expression_depth_peak':c.lib.tc_get(69744),
            'case_labels':c.lib.tc_get(69680),'branch_fixups':c.lib.tc_get(69688),'comparison_work':c.lib.tc_get(69696),
            'b_format_branches':check_branch_targets(c)}
        length=c.lib.tc_get(49224);buffer=ctypes.create_string_buffer(length)
        c.lib.tc_copy(buffer,length)
        result['stage3_emits_abi2']['protected_control']=check_protected_control(buffer.raw)
        result['stage3_emits_abi2']['runtime_calls']=producer_syscalls(buffer.raw,
            (ROOT/'userspace/system/compiler/ankacc2_abi2.c').read_bytes())
        c.reset();words=header(256,4096,structures=(1048576,131056,4095,2048,64))
        for i in (5,6,7):words[i]+=7*BASE
        c.lib.tc_put(73216,8*BASE)
        for i,v in enumerate(words):c.lib.tc_put(8*BASE+8*i,v)
        for at,v in [(68480,1),(68472,BASE),(68488,12*BASE),(68496,262144)]:c.lib.tc_put(at,v)
        source=(ROOT/'userspace/system/compiler/ankacc2_stage3.c').read_bytes()
        c.lib.tc_compile(source,len(source))
        measured={'status':c.lib.tc_get(49176),'source_cursor':c.lib.tc_get(49152),'module_bytes':c.lib.tc_get(49224)}
        if measured['status']:raise RuntimeError('Stage-3 refused its own source: '+str(measured))
        measured['b_format_branches']=check_branch_targets(c)
        result['stage3_emits_own_source_bootstrap_profile']=measured
    finally:NativeLogic.doClassCleanups()
    CompilerRegistryChecks.setUpClass()
    try:
        c=CompilerRegistryChecks('test_complete_control_flow_probe_fits_selected_live_local_policy')
        source=(ROOT/'userspace/bin/control_flow_probe.c').read_text()
        image,peak=c.traced_compile(source)
        result['native_call_trace_for_control_flow_probe']={
            'scope':'Native C call trace weighted by actual producer frame manifests; not protected guest execution.',
            'source_bytes':len(source.encode()),'module_bytes':len(image),
            'peak_frame_locals':peak,'additional_abi_identities':5,
            'frames_at_peak':c.compiler.lib.trace_value(3)}
        result['native_call_trace_for_control_flow_probe']['protected_control']=check_protected_control(image)
    finally:CompilerRegistryChecks.doClassCleanups()
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(result,indent=2)+'\n')
    print('Recorded native preflight:',args.output)

if __name__=='__main__':main()
