"""TC169 native AOM equality and rejection checks on the guest inventory."""
import ast
import re
import struct
from anka_regex_audit import Compilers, ROOT, limits
from test_anka110_c32_runtime import compile_pair, require
from test_anka110_goto_runtime import reject


def run(cc):
    src = (ROOT/'src/anka64/userspace_rebuild/pointer_difference_tests.rs').read_text()
    cases = re.findall(r'\("([^"]+)", (\w+), &\[(b".*?")\]\),', src)
    require(len(cases) == src.count('    ("') == 29, 'TC169 inventory')
    for label, outcome, data in cases:
        source = ast.literal_eval(data)
        print(label, flush=True)
        if outcome == 'CompileReject':
            reject(cc, source, label, {9})
        else:
            require(outcome in ('Exit', 'Fault'), label)
            compile_pair(cc, source, label)


def lowering(cc):
    from test_anka110_pointer_order import boundary
    for stride in (1, 8, 24, 131071, 131072, 131073):
        fields = ''.join(f'char a{i}[{min(stride-i, 65536)}];' for i in range(0, stride, 65536))
        data = (f'struct S{{{fields}}};long diff(struct S *p,struct S *q)'
                '{return p-q;}int main(){return 42;}\n').encode()
        image, rows = compile_pair(cc, data, str(stride))
        off, length = struct.unpack_from('<QQ', image, 32)
        require(off == 112 and length % 4 == 0, stride)
        words = struct.unpack_from('<%dI' % (length // 4), image, off)
        movi = 22 << 26
        expected = [38<<26 | 2<<22 | 6<<18, 38<<26 | 6<<22 | 4<<18]
        if stride <= 131071:
            expected.append(movi | 4<<22 | stride)
        else:
            expected.extend([movi | 4<<22, movi | 5<<22 | 4])
            for shift in range(60, -1, -4):
                expected.extend([6<<26 | 4<<22 | 4<<18 | 5<<14,
                                 movi | ((stride >> shift) & 15), 4<<26 | 4<<22 | 4<<18])
        expected.extend([movi | 5<<22, movi | 1<<22 | 14, movi | 33, 57<<26, 10<<26 | 4<<22])
        require(sum(words[i:i+len(expected)] == tuple(expected) for i in range(len(words))) == 1,
                ('difference lowering', stride))
        if stride == 8:
            boundary(cc, data, image, rows)


if __name__ == '__main__':
    cc = Compilers(limits())
    try:
        run(cc)
        lowering(cc)
    finally:
        cc.close()
