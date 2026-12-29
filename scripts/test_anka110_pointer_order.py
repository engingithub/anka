"""TC168 native AOM equality and rejection checks on the guest inventory."""
import ast
import re
import struct
from anka_regex_audit import Compilers, ROOT, limits
from test_anka110_c32_runtime import compile_pair, require
from test_anka110_goto_runtime import reject


def run(cc):
    src = (ROOT/'src/anka64/userspace_rebuild/pointer_order_tests.rs').read_text()
    cases = re.findall(r'\("([^"]+)", (\w+), &\[(b".*?")\]\),', src)
    require(len(cases) == src.count('    ("') == 27, 'TC168 inventory')
    for label, outcome, data in cases:
        source = ast.literal_eval(data)
        print(label, flush=True)
        if outcome == 'CompileReject':
            reject(cc, source, label, {9})
        else:
            require(outcome in ('Exit', 'Fault'), label)
            compile_pair(cc, source, label)


def lowering(cc):
    for op, selector in zip(('<', '<=', '>', '>=', '==', '!='), (10, 11, 12, 13, None, None)):
        data = ('int main(){int a[2];int *p=a;int *q=a+1;return p'+op+'q;}\n').encode()
        image, rows = compile_pair(cc, data, op)
        off, length = struct.unpack_from('<QQ', image, 32)
        require(off == 112 and length % 4 == 0, op)
        words = struct.unpack_from('<%dI' % (length // 4), image, off)
        # PMOV R2:R3,R6:R7 / MOVI R1,op / MOVI R0,33 / trap / MOV R4,R0
        matches = []
        for i in range(len(words)-4):
            if (words[i] == (38<<26 | 2<<22 | 6<<18)
                    and words[i+2:i+5] == (22<<26 | 33, 57<<26, 10<<26 | 4<<22)):
                matches.append(words[i+1] - (22<<26 | 1<<22))
        require(matches == ([] if selector is None else [selector]), (op, matches))
        if op == '<':
            boundary(cc, data, image, rows)


def boundary(cc, data, image, rows):
    work = rows['stage3']['resources']['control_work_steps']
    require(work == rows['abi2']['resources']['control_work_steps'] and work > 1, rows)
    original = cc.controls[:]
    try:
        for budget in (work - 1, work):
            cc.controls[4] = budget
            cc.abi.lib.set_controls(*cc.controls)
            if budget < work:
                reject(cc, data, 'one step short', {34})
            else:
                require(compile_pair(cc, data, 'exact work')[0] == image, 'budget changed object')
    finally:
        cc.controls = original
        cc.abi.lib.set_controls(*original)


if __name__ == '__main__':
    cc = Compilers(limits())
    try:
        run(cc)
        lowering(cc)
    finally:
        cc.close()
