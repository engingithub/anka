"""TC170 native compiler and linker checks. Guest execution is a separate gate."""
import ast
import re
import struct

from anka_regex_audit import Compilers, ROOT, limits
from test_anka110_c32_runtime import compile_pair, link, require
from test_anka110_goto_runtime import frames, reject
from test_anka110_pointer_order import boundary
import test_anka110_main_entry as entry


def cases():
    src = (ROOT/'src/anka64/userspace_rebuild/aggregate_parameter_tests.rs').read_text()
    rows = re.findall(r'\("([^"]+)", (\w+), &\[(.*?)\]\),', src)
    require(len(rows) == len(set(r[0] for r in rows)) == src.count('    ("') == 34, 'inventory')
    for label, outcome, data in rows:
        sources = ast.literal_eval('['+data+']')
        require(sources and all(isinstance(s, bytes) and s.endswith(b'\n') for s in sources), label)
        yield label, outcome, sources


def transport(cc, ld, source, image, rows):
    # A record has symbol tag 4. Its value and a pointer to it must never
    # become interchangeable, even though they use the same pair layout.
    at = entry.symbols(image)['f'] + 128
    require(entry.word(image, at) == 4, 'record signature')
    for tag in (1, 1004):
        altered = bytearray(image)
        struct.pack_into('<Q', altered, at, tag)
        link(ld, [bytes(altered)], 'substituted parameter '+str(tag), True)
    (_, callee, _), (_, caller, _) = frames(image)
    copy = [22<<26 | 1<<22 | 3, 22<<26 | 33, 57<<26]
    def copies(words):
        return [i for i in range(len(words)) if words[i:i+3] == copy]
    first, = copies(caller)
    second, = copies(callee)
    require(first < caller.index(next(w for w in caller if w >> 26 == 50)), 'late snapshot')
    require(callee.index(51<<26 | 4<<22) < second, 'missing parameter copy')
    boundary(cc, source, image, rows)


def run(cc, ld):
    for label, outcome, sources in cases():
        if outcome == 'CompileReject':
            expected = 12 if label in ('incomplete', 'variadic tail', 'return record', 'callback return') else 9
            reject(cc, sources[0], label, {expected})
            continue
        require(outcome in ('Exit', 'Fault', 'LinkReject'), label)
        pairs = [compile_pair(cc, data, label) for data in sources]
        link(ld, [image for image, _ in pairs], label, outcome == 'LinkReject')
        if label == 'private member':
            transport(cc, ld, sources[0], *pairs[0])
    print('TC170 native inventory complete')


if __name__ == '__main__':
    cc = Compilers(limits())
    try:
        entry.EntryChecks.setUpClass()
        run(cc, entry.EntryChecks('test_output_capacity_and_unresolved_import_fail_before_output'))
    finally:
        entry.EntryChecks.doClassCleanups()
        cc.close()
