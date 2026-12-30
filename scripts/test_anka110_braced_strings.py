"""TC173 native compiler and linker checks. Guest execution is a separate gate."""
import ast
import re
from test_anka110_static_storage import static_manifest
from test_anka110_strings_compiler import sections

from anka_regex_audit import Compilers, ROOT, limits
from test_anka110_c32_runtime import compile_pair, link, require
from test_anka110_goto_runtime import reject
import test_anka110_main_entry as entry


def cases():
    src = (ROOT/'src/anka64/userspace_rebuild/braced_string_tests.rs').read_text()
    rows = re.findall(r'\("([^"]+)", (\w+), &\[(.*?)\]\),', src)
    require(len(rows) == len(set(r[0] for r in rows)) == src.count('    ("') == 46, 'inventory')
    for label, outcome, data in rows:
        sources = ast.literal_eval('['+data+']')
        require(sources and all(isinstance(s, bytes) and s.endswith(b'\n') for s in sources), label)
        yield label, outcome, sources


def payload(image, expected, label):
    objects, _ = static_manifest(sections(image)[1])
    obj, = objects
    require(obj['data'] == expected and not obj['cells'] and not obj['relocations'], label)


def limits_probe(cc, ld):
    original = cc.structures

    def select(field, value):
        policy = list(original)
        policy[field] = value
        cc.structures = tuple(policy)
        cc.abi.lib.set_structures(*policy)

    try:
        for field, key in [(0, 'object_bytes'), (2, 'array_elements')]:
            data = b'char a[]={"' + b'a'*31 + b'"};int main(){return 42;}\n'
            select(field, 31)
            reject(cc, data, key+' short', {13})
            select(field, 32)
            image, _ = compile_pair(cc, data, key+' exact')
            payload(image, b'a'*31+b'\0', key)
        data = b'char a[1][3]={{"ab"}};int main(){return 42;}\n'
        select(4, 1)
        reject(cc, data, 'nesting short', {13})
        select(4, 2)
        image, _ = compile_pair(cc, data, 'nesting exact')
        payload(image, b'ab\0', 'nesting')
        # An initializer does not encode an expression type. Cross the old
        # decoder boundary, including a token spanning the full 16-bit range.
        body = b'a'*65536
        data = b'char a[]={"'+body+b'"};int main(){return 42;}\n'
        select(2, 65536)
        reject(cc, data, 'inferred terminator over budget', {13})
        select(2, 65537)
        image, _ = compile_pair(cc, data, 'large array')
        payload(image, body+b'\0', 'large bytes')
        link(ld, [image], 'large array')
        reject(cc, b'char *p(){return "'+body[:-1]+b'";}\n', 'expression encoding', {30})
    finally:
        cc.structures = original
        cc.abi.lib.set_structures(*original)


def run(cc, ld):
    expected = {'global inferred': b'*\0', 'global empty': b'\0', 'global exact': b'(*',
                'global padding': b'*'+bytes(8), 'global joined': b'A\0*\0',
                'global qualified': b'*\0', 'global signed': b'!*\0',
                'global unsigned': b'\xff\0', 'global rows': b'!\0\0*\0\0',
                'global designated': b'\0\0\0*\0\0', 'global numeric': bytes([40, 2, 0]),
                'gnu message': b'Success\0No match\0*\0', 'static local': b'!\0'}
    for label, outcome, sources in cases():
        if outcome == 'CompileReject':
            status = 9
            if label.endswith(('extra', 'scalar tail')) or label == 'global missing close':
                status = 10
            if label == 'global wrong type':
                status = 33
            reject(cc, sources[0], label, {status})
            continue
        require(outcome in ('Exit', 'Fault', 'LinkReject'), label)
        images = [compile_pair(cc, data, label)[0] for data in sources]
        link(ld, images, label, outcome == 'LinkReject')
        if label in expected:
            payload(images[0], expected[label], label)
        if label.endswith((' inferred', ' exact', ' padding', ' joined', ' unsigned', ' qualified')):
            plain = sources[0].replace(b'={"', b'="').replace(b'",}', b'"').replace(b'"}', b'"')
            require(plain != sources[0] and compile_pair(cc, plain, 'unbraced '+label)[0] == images[0], label)
    limits_probe(cc, ld)
    print('TC173 native inventory complete')


if __name__ == '__main__':
    cc = Compilers(limits())
    try:
        entry.EntryChecks.setUpClass()
        run(cc, entry.EntryChecks('test_output_capacity_and_unresolved_import_fail_before_output'))
    finally:
        entry.EntryChecks.doClassCleanups()
        cc.close()
