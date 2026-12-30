"""TC177 native compiler and linker checks. Guest execution is a separate gate."""
import ast
import re

from anka_regex_audit import Compilers, ROOT, limits
from test_anka110_c32_runtime import compile_pair, link, require
from test_anka110_goto_runtime import frames, reject
from anka_preprocessing_native import Engine
from test_anka110_control_flow import check_protected_control
import test_anka110_main_entry as entry


def cases():
    src = (ROOT/'src/anka64/userspace_rebuild/loop_termination_tests.rs').read_text()
    rows = re.findall(r'\("([^"]+)", (\w+(?:\(\d+\))?), &\[(.*?)\]\),', src)
    require(len(rows) == len(set(r[0] for r in rows)) == src.count('    ("') == 51, 'inventory')
    for label, outcome, data in rows:
        sources = ast.literal_eval('['+data+']')
        require(sources and all(isinstance(s, bytes) and s.endswith(b'\n') for s in sources), label)
        yield label, outcome, sources


def endless(cc):
    # These main functions are never run. Follow the actual unconditional
    # branches until a repeated PC proves that RET cannot be reached.
    for body in ('for(;;){}', 'for(;;)continue;', 'for(;;)for(;;)break;'):
        data = ('int main(){'+body+'}\n').encode()
        image, _ = compile_pair(cc, data, body)
        (_, words, edges), = list(frames(image))
        seen = set()
        pc = 0
        while pc not in seen:
            require(0 <= pc < len(words) and words[pc] >> 26 not in (46, 56), (body, pc))
            seen.add(pc)
            if pc in edges:
                require((words[pc] >> 22) & 15 == 15, (body, 'unexpected conditional branch'))
                pc = edges[pc]
            else:
                pc += 1
        print('Closed back edge', body, pc, 'reachable instructions', len(seen))


def boundaries(cc):
    src = (b'int main(){for(int i=0;;i++){switch(i){case 0:continue;'
           b'case 1:break;default:return 1;}if(i==1)return i+41;}}\n')
    image, _ = compile_pair(cc, src, 'budget baseline')
    original = cc.controls[:]
    keys = ('control_depth','expression_depth','case_labels','control_fixups','control_work')
    slots = (69736,69744,69680,69688,69696)
    stage = [cc.stage.lib.tc_get(a) for a in slots]
    abi = [cc.abi.lib.diagnostic((a-49152)//8) for a in slots]
    try:
        for i, key in enumerate(keys):
            require(stage[i] > 1 and abi[i] > 1, (key, stage, abi))
            print(key, 'exact Stage3 / ABI2', stage[i], abi[i])
            for short in (1, 0):
                cc.controls = original[:]
                other = original[:]
                cc.controls[i] = stage[i] - short
                other[i] = abi[i] - short
                cc.abi.lib.set_controls(*other)
                if short:
                    reject(cc, src, key+' short', {34})
                else:
                    require(compile_pair(cc, src, key+' exact')[0] == image, key)
    finally:
        cc.controls = original
        cc.abi.lib.set_controls(*original)


def native(pp, cc, ld):
    for label, outcome, sources in cases():
        images = []
        for data in sources:
            r = pp.run(data)
            require(not r.status and r.output, (label, r.status))
            if outcome == 'CompileReject':
                status = {'missing label':9, 'bad dead code':36}.get(label, 4)
                reject(cc, r.output, label, {status})
                break
            require(outcome in ('Exit', 'Abort', 'Fault'), outcome)
            image, _ = compile_pair(cc, r.output, label)
            check_protected_control(image)
            images.append(image)
        else:
            link(ld, images, label)
    endless(cc)
    boundaries(cc)
    print('TC177 native inventory complete')


if __name__ == '__main__':
    pp = Engine()
    try:
        cc = Compilers(limits())
        try:
            entry.EntryChecks.setUpClass()
            ld = entry.EntryChecks('test_output_capacity_and_unresolved_import_fail_before_output')
            native(pp, cc, ld)
        finally:
            entry.EntryChecks.doClassCleanups()
            cc.close()
    finally:
        pp.close()
