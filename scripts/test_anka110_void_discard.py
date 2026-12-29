"""TC167 native AOM equality and rejection checks on the guest inventory."""
import ast
import re
from anka_regex_audit import Compilers, ROOT, limits
from test_anka110_c32_runtime import compile_pair, require
from test_anka110_goto_runtime import reject


def run(cc):
    src = (ROOT/'src/anka64/userspace_rebuild/void_discard_tests.rs').read_text()
    cases = re.findall(r'\("([^"]+)", (\w+), &\[(b".*?")\]\),', src)
    require(len(cases) == src.count('    ("') == 20, 'TC167 inventory')
    for label, outcome, data in cases:
        source = ast.literal_eval(data)
        print(label, flush=True)
        if outcome == 'CompileReject':
            reject(cc, source, label, {9})
        else:
            require(outcome in ('Exit', 'Fault'), label)
            compile_pair(cc, source, label)


def boundary(cc):
    data = b"int main(){int x=41;(void)(void)x++;return x;}\n"
    image, rows = compile_pair(cc, data, 'nested')
    plain, _ = compile_pair(cc, data.replace(b'(void)', b''), 'plain')
    require(image == plain, 'discard changed postfix code or metadata')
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
        boundary(cc)
    finally:
        cc.close()
