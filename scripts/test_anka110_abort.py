"""TC175 native compiler and linker checks. Guest execution is a separate gate."""
import ast
import re
import struct
from anka_preprocessing_native import Engine
from test_anka110_short_circuit import execute

from anka_regex_audit import Compilers, ROOT, limits
from test_anka110_c32_runtime import compile_pair, link, require
from test_anka110_goto_runtime import reject
from test_anka110_calloc import boundary
import test_anka110_main_entry as entry


def cases():
    src = (ROOT/'src/anka64/userspace_rebuild/abort_tests.rs').read_text()
    rows = re.findall(r'\("([^"]+)", (\w+), &\[(.*?)\]\),', src)
    require(len(rows) == len(set(r[0] for r in rows)) == src.count('    ("') == 43, 'inventory')
    for label, outcome, data in rows:
        sources = ast.literal_eval('['+data+']')
        require(sources and all(isinstance(s, bytes) and s.endswith(b'\n') for s in sources), label)
        yield label, outcome, sources


def check_trap(image, label):
    # Inspect only executable bytes. The selector and argument register count
    # are the protected syscall ABI, independent of operator capacity.
    off, size = struct.unpack_from('<QQ', image, 32)
    words = list(struct.unpack_from(f'<{size//4}I', image, off))
    packet = [22<<26 | 41] + [22<<26 | i<<22 for i in range(1, 6)] + [57<<26]
    sites = [i for i,w in enumerate(words) if w == packet[0]]
    require(len(sites) == 1 and words[sites[0]:sites[0]+7] == packet, label)
    # Start with nonzero arguments and stop the diagnostic at the real trap.
    setup = [22<<26 | i<<22 | 1 for i in range(6)]
    code = setup + words[sites[0]:sites[0]+7]
    class Stopped(Exception):
        pass
    def trap(args, mem):
        require(args == (41, 0, 0, 0), (label, args))
        raise Stopped()
    try:
        execute(struct.pack(f'<{len(code)}I', *code), limit=len(code), syscall_handler=trap)
    except Stopped:
        return
    raise AssertionError(label)


def output_boundary(cc):
    counts = tuple(cc.policy[key] for key in
                   ('bootstrap_aliases', 'bootstrap_locals', 'bootstrap_enums'))
    cap = cc.policy['application_output_bytes']
    status, raw = cc.stage.compile(b'int main(){abort();}\n', cap, False, cc.structures, counts)
    require(status == 9 and not raw, 'raw Stage3 must reject abort')
    # One ABI output page cannot hold this many seven-word sequences.
    page = 4096
    source = b'int main(){' + b'abort();' * (page // 28 + 1) + b'}\n'
    for size in (page, cap):
        for status, image in (cc.stage.compile(source, size, True, cc.structures, counts),
                              cc.abi.compile(source, size)):
            if size == page:
                require(status != 0 and not image, 'partial output on exhaustion')
            else:
                require(status == 0 and len(image) > page, 'selected application output')
    print('Raw refusal and protected output boundaries passed')


def run(cc, ld):
    pp = Engine()
    try:
        header = (ROOT/'userspace/include/stdlib.h').read_bytes()
        errors = {'argument':12, 'two arguments':12, 'dead argument':12,
                  'parameter':12, 'address':4, 'bare':4, 'body':10,
                  'constant':33, 'fallthrough':4}
        for label, outcome, sources in cases():
            images = []
            for source in sources:
                result = pp.run(source, [('/include/stdlib.h', header)], root='/bin/abort.c')
                require(result.status == 0, label)
                data = result.output
                if outcome == 'CompileReject':
                    reject(cc, data, label, {errors.get(label, 9)})
                    continue
                require(outcome in ('Exit', 'Fault', 'Abort'), label)
                image, rows = compile_pair(cc, data, label)
                if outcome == 'Abort' and not images:
                    check_trap(image, label)
                if label == 'header':
                    boundary(cc, data, image, rows)
                images.append(image)
            if images:
                link(ld, images, label)
    finally:
        pp.close()
    output_boundary(cc)
    print('TC175 native inventory complete')


if __name__ == '__main__':
    cc = Compilers(limits())
    try:
        entry.EntryChecks.setUpClass()
        run(cc, entry.EntryChecks('test_output_capacity_and_unresolved_import_fail_before_output'))
    finally:
        entry.EntryChecks.doClassCleanups()
        cc.close()
