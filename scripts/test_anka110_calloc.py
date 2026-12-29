"""TC171 native compiler and linker checks. Guest execution is a separate gate."""
import ast
import re
import struct
from anka_preprocessing_native import Engine
from test_anka110_short_circuit import execute

from anka_regex_audit import Compilers, ROOT, limits
from test_anka110_c32_runtime import compile_pair, link, require
from test_anka110_goto_runtime import frames, reject
import test_anka110_main_entry as entry


def cases():
    src = (ROOT/'src/anka64/userspace_rebuild/calloc_tests.rs').read_text()
    rows = re.findall(r'\("([^"]+)", (\w+), &\[(.*?)\]\),', src)
    require(len(rows) == len(set(r[0] for r in rows)) == src.count('    ("') == 34, 'inventory')
    for label, outcome, data in rows:
        sources = ast.literal_eval('['+data+']')
        require(sources and all(isinstance(s, bytes) and s.endswith(b'\n') for s in sources), label)
        yield label, outcome, sources


def product(image):
    # Run the actual guarded product through TRAP in the integer diagnostic.
    # Supply synthetic unsigned operands in the compiler's scratch registers.
    (_, words, _), = frames(image)
    i = words.index(14<<26 | 10<<22 | 10<<18 | 4<<14)
    require(words[i+7:i+11] == [22<<26 | 4<<22, 22<<26 | 5<<22,
                                57<<26, 38<<26 | 4<<22], 'trap and result pair')
    def load(rd, x):
        result = [22<<26 | rd<<22 | (x >> 48)]
        for shift in (32, 16, 0):
            result.extend([6<<26 | rd<<22 | rd<<18 | 12<<14,
                           16<<26 | rd<<22 | rd<<18 | ((x>>shift)&65535)])
        return result
    maximum = (1<<63)-1
    values = [0, 1, 2, 3, 15, 4097, 1<<32, maximum, maximum+1, maximum+2, (1<<64)-1]
    for size in values:
        threshold = maximum // max(size, 1)
        for count in values + [threshold, threshold+1]:
            probe = [22<<26 | 12<<22 | 16] + load(6,count) + load(4,size)
            probe += words[i-7:i+10] + [56<<26]
            calls = []
            execute(struct.pack('<%dI'%len(probe), *probe),
                    syscall_handler=lambda args, mem: calls.append(args) or 0)
            n = count * size
            require(calls == [(21, n if n <= maximum else 0, 0, 0)], (count, size, calls))
    print('TC171 arithmetic and syscall arguments passed', len(values)*(len(values)+2))


def boundary(cc, data, image, rows):
    # The two front ends charge different amounts for header processing.
    original = cc.controls[:]
    stage, abi = (rows[k]['resources']['control_work_steps'] for k in ('stage3', 'abi2'))
    require(min(stage, abi) > 1, 'control work accounting')
    try:
        for short in (1, 0):
            cc.controls[4] = stage - short
            other = original[:]
            other[4] = abi - short
            cc.abi.lib.set_controls(*other)
            if short:
                reject(cc, data, 'one step short', {34})
            else:
                require(compile_pair(cc, data, 'exact work')[0] == image, 'budget changed object')
    finally:
        cc.controls = original
        cc.abi.lib.set_controls(*original)


def run(cc, ld):
    pp = Engine()
    try:
        header = (ROOT/'userspace/include/stdlib.h').read_bytes()
        for label, outcome, sources in cases():
            result = pp.run(sources[0], [('/include/stdlib.h', header)], root='/bin/calloc.c')
            require(result.status == 0, label)
            data = result.output
            if outcome == 'CompileReject':
                expected = 37 if label == 'conflict' else 9 if label in (
                    'count pointer', 'size pointer', 'return type') else 12
                reject(cc, data, label, {expected})
                continue
            require(outcome in ('Exit', 'Fault'), label)
            image, rows = compile_pair(cc, data, label)
            link(ld, [image], label, False)
            if label == 'odd product':
                product(image)
            if label == "once":
                boundary(cc, data, image, rows)
    finally:
        pp.close()
    print('TC171 native inventory complete')


if __name__ == '__main__':
    cc = Compilers(limits())
    try:
        entry.EntryChecks.setUpClass()
        run(cc, entry.EntryChecks('test_output_capacity_and_unresolved_import_fail_before_output'))
    finally:
        entry.EntryChecks.doClassCleanups()
        cc.close()
