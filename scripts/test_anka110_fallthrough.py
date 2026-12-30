"""TC178 native compiler and linker checks. Guest execution is a separate gate."""
import ast
import re

from anka_regex_audit import Compilers, ROOT, limits
from test_anka110_c32_runtime import compile_pair, link, require
from test_anka110_goto_runtime import reject
from anka_preprocessing_native import Engine
from test_anka110_control_flow import check_protected_control
import test_anka110_main_entry as entry


def cases():
    src = (ROOT/'src/anka64/userspace_rebuild/fallthrough_tests.rs').read_text().split('const CASES:')[1]
    rows = re.findall(r'\("([^"]+)", (\w+(?:\(\d+\))?), &\[(.*?)\]\),', src)
    require(len(rows) == len(set(r[0] for r in rows)) == src.count('    ("') == 35, 'inventory')
    for label, outcome, data in rows:
        sources = ast.literal_eval('['+data+']')
        require(sources and all(isinstance(s, bytes) and s.endswith(b'\n') for s in sources), label)
        yield label, outcome, sources


def preprocess(pp, data, **kwargs):
    header = (ROOT/'config/gnulib-fallthrough.h').read_bytes()
    bindings = [('/main.c', 60, 'config.h', 'config.h')] if b'#include <config.h>' in data else []
    return pp.run(data, [('config.h', header)], bindings=bindings, **kwargs)


def boundaries(pp, cc, data, output, image):
    size = len(output)
    exact = preprocess(pp, data, capacity=size)
    short = preprocess(pp, data, capacity=size-1)
    require(not exact.status and exact.output == output and short.status == 7 and not short.output,
            ('PP output capacity', size, short.status, len(short.output)))
    print('PP output exact', size, 'one short refused', short.status)
    original = cc.controls[:]
    try:
        for index, key, slot in [(1, 'expression_depth', 69744), (4, 'control_work', 69696)]:
            compile_pair(cc, output, 'measure '+key)
            value = cc.stage.lib.tc_get(slot)
            require(value == cc.abi.lib.diagnostic((slot-49152)//8) and value > 1, (key, value))
            for selected in (value-1, value):
                cc.controls[index] = selected
                cc.abi.lib.set_controls(*cc.controls)
                if selected < value:
                    reject(cc, output, key+' short', {34})
                else:
                    require(compile_pair(cc, output, key+' exact')[0] == image, key)
            print(key, 'exact', value)
            cc.controls[:] = original
            cc.abi.lib.set_controls(*original)
    finally:
        cc.controls[:] = original
        cc.abi.lib.set_controls(*original)


def native(pp, cc, ld):
    for label, outcome, sources in cases():
        images = []
        for data in sources:
            r = preprocess(pp, data)
            require(not r.status and r.output, (label, r.status))
            if outcome == 'CompileReject':
                reject(cc, r.output, label, {4 if label == 'missing return' else 9})
                break
            require(outcome in ('Exit','Abort','Fault'), outcome)
            image, _ = compile_pair(cc, r.output, label)
            check_protected_control(image)
            images.append(image)
            if label == 'case':
                require(r.output.count(b'( ( void ) 0 )') == 1, r.output)
                explicit = preprocess(pp, data.split(b'\n', 2)[2].replace(b'FALLTHROUGH', b'((void)0)'))
                require(not explicit.status and compile_pair(cc, explicit.output, 'explicit fallback')[0] == image,
                        'macro and explicit fallback differ')
                boundaries(pp, cc, data, r.output, image)
        else:
            link(ld, images, label)
    print('TC178 native inventory complete')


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
