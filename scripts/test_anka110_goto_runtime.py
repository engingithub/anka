"""TC165 native diagnostics on the laptop, using the actual guest tool sources."""
import ast
import json
import os
from pathlib import Path
import re
import struct

from anka_preprocessing_native import Engine
from anka_regex_audit import Compilers, ROOT, limits, sha
from test_anka110_c32_runtime import require, compile_pair
from test_anka110_c32case_runtime import link
import test_anka110_main_entry as entry


def cases():
    src = (ROOT/'src/anka64/userspace_rebuild/goto_tests.rs').read_text()
    body = src.split('const CASES:', 1)[1].split('\n];', 1)[0]
    rows = re.findall(r'\("([^"]+)", (\w+), &\[\s*(.*?)\s*\]\),', body, re.S)
    require(len(rows) == len(set(r[0] for r in rows)) == 20, 'guest inventory')
    for label, outcome, text in rows:
        sources = ast.literal_eval('['+text+']')
        require(sources and all(isinstance(s, bytes) and s.endswith(b'\n') for s in sources), label)
        yield label, outcome, sources


def reject(cc, data, label, errors):
    rows = cc.compile(data)
    a, b = rows['stage3'], rows['abi2']
    require(a['status'] == b['status'] and a['status'] in errors and
            a['cursor'] == b['cursor'] and
            all(not r['emitted'] and not r['artifact_bytes'] for r in rows.values())
            and not cc.stage.lib.tc_sealed(), (label, rows))
    print('Rejected', label, a['status'], a['cursor'])


def frames(image):
    off, n, meta = struct.unpack_from('<QQ8xQ', image, 32)
    require(off == 112 and n % 4 == 0, 'code span')
    count = entry.word(image, meta+24)
    cursor = meta+32
    for _ in range(count):
        start, end, _, slots = struct.unpack_from('<4Q', image, cursor)
        cursor += 32 + slots*32
        require(0 <= start < end <= n and start%4 == end%4 == 0, 'frame bounds')
        words = list(struct.unpack_from('<%dI' % ((end-start)//4), image, off+start))
        require(words[0] >> 26 == 44 and [w >> 26 for w in words[-2:]] == [46, 56], 'structural exit')
        edges = {}
        for pc, w in enumerate(words):
            if w >> 26 != 48:
                continue
            delta = w & ((1<<22)-1)
            if delta >= 1<<21:
                delta -= 1<<22
            dest = pc+delta
            require(0 < dest < len(words) and words[dest] >> 26 != 56, (pc, dest))
            edges[pc] = dest
        yield off+start, words, edges


def check_layout(pp, cc, ld):
    # No expressions that could allocate temporaries between these slots.
    raw = b'int main(){{int a;{int b;goto jump;int c;}}{int d;int e;{int f;jump:return 42;}}return 0;}\n'
    result = pp.run(raw)
    require(not result.status, 'layout preprocessing')
    image, _ = compile_pair(cc, result.output, 'ordered transfer')
    link(ld, [image], 'ordered transfer')
    require(set(entry.symbols(image)) == {'main'} and entry.word(image, 104) == 0,
            'a label must not create a symbol or relocation')
    (off, w, edges), = list(frames(image))
    # Final out-of-line transfer has six five-word transitions and one B.
    end = len(w)-2
    stub = end-31
    require(stub > 1 and edges.get(stub-1) == end and
            0 < edges.get(end-1, -1) < stub-1, 'fallthrough skip or target')
    sites = [p for p, t in edges.items() if t == stub]
    require(len(sites) == 1 and sites[0] < stub-1, 'unique source')
    for p in [sites[0], stub-1, end-1]:
        require((w[p] >> 22) == (48 << 4 | 15), 'unconditional B')
    for i, slot in enumerate([2, 1, 0, 3, 4, 5]):
        values = (33, 5 if i < 3 else 4, slot, 0)
        expected = [(22<<26) | (reg<<22) | value for reg, value in enumerate(values)] + [57<<26]
        require(w[stub+i*5:stub+i*5+5] == expected, ('scope order', i, slot))
    # Change only a branch displacement. Frame entry, RET and one past
    # the end are never ordinary label continuations.
    for dest in (0, len(w)-1, len(w)):
        p = sites[0]
        bad = bytearray(image)
        struct.pack_into('<I', bad, off+4*p, (48<<26)|(15<<22)|((dest-p)&((1<<22)-1)))
        link(ld, [bytes(bad)], 'invalid landing '+str(dest), 9)


def boundaries(pp, cc):
    original = cc.controls[:]
    data = b'int main(){goto one;goto two;one:two:return 42;}\n'
    result = pp.run(data)
    require(not result.status and result.work > 1, 'ankapp budget')
    short = pp.run(data, selected={'work_steps':result.work-1})
    require(short.status and not short.output, 'ankapp denial')
    data = result.output
    expected, rows = compile_pair(cc, data, 'budget baseline')
    work = rows['stage3']['resources']['control_work_steps']
    require(work == rows['abi2']['resources']['control_work_steps'] and work > 1, rows)
    try:
        for index, name, exact in ((2,'case_labels',2),(3,'control_fixups',2),(4,'control_work',work)):
            for value in (exact-1, exact):
                cc.controls = original[:]
                cc.controls[index] = value
                cc.abi.lib.set_controls(*cc.controls)
                if value < exact:
                    reject(cc, data, name+' short', {34})
                else:
                    obj, _ = compile_pair(cc, data, name+' exact')
                    require(obj == expected, name+' changed output')
    finally:
        cc.controls = original
        cc.abi.lib.set_controls(*original)
    # Deliberately small page tests status 8 against the ABI-2 growth reply.
    full = b'int main(){'+b'goto x;'*160+b'x:return 42;}\n'
    result = pp.run(full)
    require(not result.status, 'many jumps')
    compile_pair(cc, result.output, 'many jumps')
    cap = cc.selected['compiler_output_bytes']
    try:
        cc.selected['compiler_output_bytes'] = 4096
        rows = cc.compile(result.output)
        a,b = rows['stage3'],rows['abi2']
        require(a['status']==8 and not a['emitted'] and not b['emitted'] and
                b['reply'][4:6]==[1,3] and b['reply'][6]>4096, rows)
    finally:
        cc.selected['compiler_output_bytes'] = cap


def native(pp, cc, ld):
    evidence = []
    for label, outcome, sources in cases():
        objects = []
        for data in sources:
            r = pp.run(data)
            require(not r.status and r.output and r.locations, (label,'ankapp',r.status))
            if outcome == 'CompileReject':
                reject(cc, r.output, label, {9})
                continue
            image, rows = compile_pair(cc, r.output, label)
            require(list(frames(image)), label)
            objects.append(image)
            evidence.append(dict(label=label, input=sha(data), effective=sha(r.output), paths=rows))
        if objects:
            link(ld, objects, label, {'wrong protected signature':5,
                                    'label cannot satisfy import':4}.get(label,0))
    if os.getenv('TC165_OUTPUT_DIR'):
        (Path(os.environ['TC165_OUTPUT_DIR'])/'modules.json').write_text(json.dumps(evidence,indent=2))
    for body in ('int goto=7;return 42;', 'goto ;return 42;', 'goto L L:return 42;',
                 'goto goto;return 42;', 'if(1) L:int a=42;return 0;',
                 'if(1) L:', 'return &&L;L:return 0;', 'goto x;int n=2;int a[n];x:return 42;'):
        r = pp.run(('int main(){'+body+'}\n').encode())
        require(not r.status, body)
        reject(cc, r.output, body, {4,7,9,10,12,33})
    # Token paste forms the keyword only after preprocessing. Both tokens
    # retain a physical origin at the macro invocation.
    raw = b'#define JUMP(d) go ## to d\nint main(){JUMP(ok);return 0;ok:return 42;}\n'
    r = pp.run(raw)
    hit = re.search(rb'\bgoto\s+ok\s*;',r.output)
    require(not r.status and hit, 'pasted goto')
    for at in (hit.start(),r.output.index(b'ok',hit.start())):
        require(any(a<=at<b and offset==raw.index(b'JUMP(ok)') and line==2
                    for a,b,_,offset,line,*_ in r.locations), 'macro location')
    link(ld,[compile_pair(cc,r.output,'pasted goto')[0]],'pasted goto')
    # Only the final byte distinguishes these two maximal identifiers.
    stem = b'x'*62
    left, right = stem+b'a', stem+b'b'
    source = b'int main(){goto '+right+b';'+left+b':return 0;'+right+b':return 42;}\n'
    r = pp.run(source)
    require(not r.status, 'full label spelling')
    obj, _ = compile_pair(cc, r.output, 'full label spelling')
    (_, words, edges), = list(frames(obj))
    require(edges.get(1, 0) > 2 and words[edges[1]-1] >> 26 == 56, 'target second label')
    link(ld, [obj], 'full label spelling')
    reject(cc, r.output.replace(right, right+b'c'), 'overlong label', {2})
    check_layout(pp, cc, ld)
    boundaries(pp, cc)
    print('TC165 native checks passed')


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
