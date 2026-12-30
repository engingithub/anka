"""TC182 native compiler and linker checks. Guest execution is a separate gate."""
from test_anka110_regex_index import boundaries
import ast
import re

from anka_regex_audit import Compilers, ROOT, limits
from test_anka110_c32_runtime import compile_pair, link, require
from test_anka110_goto_runtime import reject
from anka_preprocessing_native import Engine
from test_anka110_control_flow import check_protected_control
import test_anka110_main_entry as entry


def cases():
    src = (ROOT/'src/anka64/userspace_rebuild/struct_values_tests.rs').read_text().split('const CASES:')[1]
    rows = re.findall(r'\("([^"]+)", (\w+(?:\(\d+\))?), &\[(.*?)\]\),', src)
    require(len(rows) == len(set(r[0] for r in rows)) == src.count('    ("') == 28, 'inventory')
    for label, outcome, data in rows:
        sources = ast.literal_eval('['+data+']')
        require(sources and all(isinstance(s, bytes) and s.endswith(b'\n') for s in sources), label)
        yield label, outcome, sources


def native(pp, cc, ld):
    for label, outcome, sources in cases():
        images = []
        for data in sources:
            r = pp.run(data)
            require(not r.status and r.output, (label, r.status))
            if outcome == 'CompileReject':
                reject(cc, r.output, label, {13} if label == 'excess' else {9})
                break
            require(outcome in ('Exit', 'Fault'), outcome)
            image, _ = compile_pair(cc, r.output, label)
            check_protected_control(image)
            images.append(image)
            if label == 'snapshot':
                boundaries(pp, cc, data, r.output, image)
        else:
            link(ld, images, label)
    print('TC182 native inventory complete')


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
