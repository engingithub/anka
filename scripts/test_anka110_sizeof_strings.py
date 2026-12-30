"""TC174 native compiler and linker checks. Guest execution is a separate gate."""
import ast
import re
from test_anka110_static_storage import static_manifest
from test_anka110_strings_compiler import sections, manifest

from anka_regex_audit import Compilers, ROOT, limits
from test_anka110_c32_runtime import compile_pair, link, require
from test_anka110_goto_runtime import reject
import test_anka110_main_entry as entry


def cases():
    src = (ROOT/'src/anka64/userspace_rebuild/sizeof_string_tests.rs').read_text()
    rows = re.findall(r'\("([^"]+)", (\w+(?:\(\d+\))?), &\[(.*?)\]\),', src)
    require(len(rows) == len(set(r[0] for r in rows)) == src.count('    ("') == 49, 'inventory')
    for label, outcome, data in rows:
        sources = ast.literal_eval('['+data+']')
        require(sources and all(isinstance(s, bytes) and s.endswith(b'\n') for s in sources), label)
        yield label, outcome, sources


def payload(image, expected, label):
    objects, _ = static_manifest(sections(image)[1])
    obj, = objects
    require(obj['data'] == expected and not obj['cells'] and not obj['relocations'], label)


def boundaries(cc, data, image, rows):
    controls = cc.controls[:]
    shapes = cc.structures
    try:
        for index, key in [(1, 'expression_depth_peak'), (4, 'control_work_steps')]:
            exact = rows['stage3']['resources'][key]
            require(exact == rows['abi2']['resources'][key] and exact > 1, key)
            for n in (exact-1, exact):
                cc.controls = controls[:]
                cc.controls[index] = n
                cc.abi.lib.set_controls(*cc.controls)
                if n < exact:
                    reject(cc, data, key+' short', {34})
                else:
                    require(compile_pair(cc, data, key+' exact')[0] == image, key)
        cc.controls = controls[:]
        cc.abi.lib.set_controls(*controls)
        for field, name in [(0, 'object_bytes'), (2, 'array_elements')]:
            for n in (7, 8):
                policy = list(shapes)
                policy[field] = n
                cc.structures = tuple(policy)
                cc.abi.lib.set_structures(*policy)
                if n == 7:
                    reject(cc, data, name+' short', {13})
                else:
                    require(compile_pair(cc, data, name+' exact')[0] == image, name)
        # Cross the packed 16-bit expression extent without materializing
        # a runtime literal. Use an independent fixture for these limits.
        for extent in (65536, 65537):
            policy = list(shapes)
            policy[0] = policy[2] = extent
            cc.structures = tuple(policy)
            cc.abi.lib.set_structures(*policy)
            large = b'unsigned long n=sizeof "'+b'a'*65536+b'";int main(){return 42;}\n'
            if extent == 65536:
                reject(cc, large, 'inferred terminator short', {13})
            else:
                actual, _ = compile_pair(cc, large, 'large sizeof')
                expected, _ = compile_pair(cc, b'unsigned long n=65537UL;int main(){return 42;}\n', 'large numeric')
                require(actual == expected, 'large operand escaped into emitted object')
                payload(actual, (65537).to_bytes(8, 'little'), 'large sizeof')
    finally:
        cc.controls, cc.structures = controls, shapes
        cc.abi.lib.set_controls(*controls)
        cc.abi.lib.set_structures(*shapes)


def run(cc, ld):
    expected = {'bare': 8, 'parentheses': 8, 'grouped': 8, 'adjacent': 8, 'comment': 8,
                'empty': 1, 'two empty': 1, 'embedded': 4, 'octal': 3, 'hex boundary': 3,
                'unicode': 3, 'escaped quote': 4, 'trailing null': 3, 'grouped addition': 10,
                'precedence': 11, 'unsigned': 1, 'ternary': 3, 'short circuit': 0,
                'nested': 8, 'unary nested': 8, 'type fallback': 8, 'integer fallback': 8}
    for label, outcome, sources in cases():
        if outcome.startswith('PreprocessReject('):
            from anka_preprocessing_native import Engine
            pp = Engine()
            try:
                status = pp.run(sources[0], bindings=[]).status
                require(outcome == f'PreprocessReject({status})' and status != 0, label)
            finally:
                pp.close()
            # Direct compiler input bypasses preprocessing and must still fail.
            reject(cc, sources[0], label, {30})
            continue
        if outcome == 'CompileReject':
            status = {'extra close': 10, 'bad escape': 30, 'bad hex': 30,
                      'duplicate case': 36}.get(label, 33)
            reject(cc, sources[0], label, {status})
            continue
        require(outcome in ('Exit', 'Fault', 'LinkReject'), label)
        pairs = [compile_pair(cc, data, label) for data in sources]
        link(ld, [m for m, _ in pairs], label, outcome == 'LinkReject')
        image, rows = pairs[0]
        if label in expected:
            n = expected[label]
            payload(image, n.to_bytes(8, 'little'), label)
            literal = b'unsigned long n=%dUL;'%n + sources[0].split(b';', 1)[1]
            require(compile_pair(cc, literal, 'numeric '+label)[0] == image, label)
        if label == 'gnu offsets':
            payload(image, b''.join(n.to_bytes(8, 'little') for n in (0, 8, 17)), label)
        if label == 'ordinary':
            require(not manifest(*sections(image))[1], 'runtime literal emitted')
        if label == 'grouped':
            boundaries(cc, sources[0], image, rows)
    print('TC174 native inventory complete')


if __name__ == '__main__':
    cc = Compilers(limits())
    try:
        entry.EntryChecks.setUpClass()
        run(cc, entry.EntryChecks('test_output_capacity_and_unresolved_import_fail_before_output'))
    finally:
        entry.EntryChecks.doClassCleanups()
        cc.close()
