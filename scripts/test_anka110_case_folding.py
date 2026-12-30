"""TC183 native compiler and linker checks. Guest execution is a separate gate."""
from test_anka110_regex_index import boundaries
import ast
import re

from anka_regex_audit import Compilers, ROOT, limits
from test_anka110_c32_runtime import compile_pair, link, require
from test_anka110_goto_runtime import frames, reject
from anka_preprocessing_native import Engine
import test_anka110_main_entry as entry


ERRORS = {
    'false width': 13, 'table overflow': 13, 'negative extent': 13, 'zero extent': 13,
    'incomplete': 13, 'missing close': 10, 'bad parameter': 12, 'nonconstant': 33,
    'different width': 11, 'different argument': 11, 'wrong return': 9, 'wrong pointer': 9,
}


def cases():
    src = (ROOT/'src/anka64/userspace_rebuild/case_folding_tests.rs').read_text().split('const CASES:')[1]
    rows = re.findall(r'\("([^"]+)", (\w+(?:\(\d+\))?), &\[(.*?)\]\),', src)
    require(len(rows) == len(set(r[0] for r in rows)) == src.count('    ("') == 29, 'inventory')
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
                reject(cc, r.output, label, {ERRORS[label]})
                break
            require(outcome in ('Exit', 'Fault', 'LinkReject'), outcome)
            image, _ = compile_pair(cc, r.output, label)
            require(list(frames(image)), label)
            images.append(image)
            if label == 'verify':
                boundaries(pp, cc, data, r.output, image)
        else:
            if outcome == 'LinkReject':
                for order in (images, images[::-1]):
                    status, _, _, result = ld.link(order, 3)
                    require(status == (5 if label == 'wrong link width' else 4)
                            and not result, (label, status))
                    print(label, 'refused', status)
            else:
                link(ld, images, label)
    print('TC183 native inventory complete')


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
