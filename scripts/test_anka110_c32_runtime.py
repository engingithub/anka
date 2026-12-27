#!/usr/bin/env python3
"""TC163 native diagnostics. Real guest execution is a separate gate."""
import ast
import ctypes
import json
import os
from pathlib import Path
import re
import runpy
import sys

import test_anka110_main_entry as entry
from anka_preprocessing_native import Engine
from anka_regex_audit import Compilers, ROOT, limits, make_bundle, read_archive, sha
from anka_uchar_header import C32_CLASSES, verify
from anka_uchar_native import pp_run
from test_anka110_static_storage import static_manifest
from test_anka110_strings_compiler import sections


def require(condition, detail):
    if not condition:
        raise AssertionError(detail)


def cases():
    # Use the byte literals and files compiled into the guest test.
    src = (ROOT/'src/anka64/userspace_rebuild/c32_tests.rs').read_text()
    body = src.split('const CASES:', 1)[1].split('\n];', 1)[0]
    rows = re.findall(r'\("([^"]+)", (\w+), &\[\s*(.*?)\s*\]\),', body, re.S)
    require(len(rows) == 19, 'TC163 guest inventory changed')
    for label, outcome, text in rows:
        sources = []
        for line in text.splitlines():
            line = line.strip().rstrip(',')
            path = re.fullmatch(r'include_bytes!\("\.\./\.\./\.\./(userspace/[\w/]+\.c)"\)', line)
            data = (ROOT/path[1]).read_bytes() if path else ast.literal_eval(line)
            require(isinstance(data, bytes) and data.endswith(b'\n'), label)
            sources.append(data)
        yield label, outcome, sources


def compile_pair(cc, data, label, reject=False, regex=False):
    rows = cc.compile(data)
    a, b = rows['stage3'], rows['abi2']
    require(all(r['category'] != 'resource' for r in rows.values()), (label, rows))
    require(a['status'] == b['status'] and a['cursor'] == b['cursor'], (label, rows))
    if reject or (regex and a['status']):
        require(all(not r['emitted'] and r['artifact_bytes'] == 0 for r in rows.values()), rows)
        require(a['status'] in ((4, 7, 9, 10, 33) if regex else (9,)), (label, rows))
        return None, rows
    require(a['status'] == 0 and a['artifact_bytes'] > 0, (label, rows))
    buf = ctypes.create_string_buffer(a['artifact_bytes'])
    cc.stage.lib.tc_copy(buf, len(buf))
    status, image = cc.abi.compile(data, cc.selected['compiler_output_bytes'])
    require(not status and image == buf.raw and sha(image) == b['artifact_sha256'], (label, rows))
    print(label, 'matching AOM', len(image), sha(image))
    return image, rows


def module(pp, cc, data, label, reject=False):
    if data.startswith(b'#include <anka/gnulib-string.h>'):
        names = ('anka/gnulib-string.h', 'string.h', 'stddef.h')
        members = [(name, (ROOT/'userspace/include'/name).read_bytes()) for name in names]
        edges = [(req, 60, name, name) for req, name in zip(('/main.c', *names), names)]
        denied = pp.run(data, members, bindings=edges[:1])
        require(denied.status == 2 and not denied.output, 'unauthorized streq dependency')
        r = pp.run(data, members, bindings=edges)
    else:
        r = pp_run(pp, data)
    require(not r.status, (label, 'ankapp', r.status, r.offset))
    return compile_pair(cc, r.output, label, reject)[0]


def link(ld, modules, label, reject=False):
    for order in ([modules, modules[::-1]] if len(modules) > 1 else [modules]):
        status, pc, size, image = ld.link(order, 3)
        require((status != 0 and not image) if reject else
                (status == 0 and size > 0 and image), (label, status, pc, size))
        print(label, 'ankald', status, len(image))


def native(pp, cc, ld):
    lookup = (ROOT/'userspace/lib/c32_lookup.c').read_text()
    for name in C32_CLASSES:
        key = int.from_bytes(name.encode('ascii'), 'little')
        require(f'if((n=={len(name)})&&(word=={key})){{return c32is{name};}}' in lookup, name)
    header = b'#include <uchar.h>\n'
    src = header + b'int main(void){return mbsinit(0);}\n'
    r = pp_run(pp, src)
    require(not r.status and b'mbsinit' in r.output and b'streq' not in r.output, 'header surface')
    for name in ('uchar.h', 'wchar.h', 'anka/locale_types.h'):
        denied = pp_run(pp, src, deny=name)
        require(denied.status == 2 and not denied.output, ('missing binding', name))
    small = pp_run(pp, src, selected={'work_steps': r.work - 1})
    require(small.status and not small.output, 'PP136 work ceiling')
    module(pp, cc, b'#include <wchar.h>\n' + src, 'reverse header order')
    for operand in (b"'\\0'", b'(0+0)', b'false', b'1'):
        module(pp, cc, header + b'c32_type_test_t f(void){return (c32_type_test_t)' +
               operand + b';}\n', 'literal controls ' + repr(operand), True)
    for label, outcome, sources in cases():
        print('Case', label, outcome)
        modules = [module(pp, cc, data, f'{label}/{i}', outcome == 'CompileReject')
                   for i, data in enumerate(sources)]
        if outcome == 'CompileReject':
            continue
        if label == 'active state member':
            link(ld, modules[:1] + modules[2:], 'missing mbsinit provider', True)
        if label == 'null automatic and static':
            objects, _ = static_manifest(sections(modules[0])[1])
            require(len(objects) == 1 and objects[0]['data'] == bytes(16)
                    and not objects[0]['relocations'], 'null must not import a target')
        link(ld, modules, label, outcome == 'LinkReject')
        if label == 'all classifiers and live locale':
            link(ld, modules + [modules[4]], 'duplicate classifiers', True)
            link(ld, modules[:4] + modules[5:], 'missing classifiers', True)


def link_gnu(pp, cc, ld, helpers):
    probe = next(data for label, _, data in cases() if label == 'all classifiers and live locale')
    # The fallback get, scanner and apply must stay out of this link.
    program = [probe[0], (ROOT/'userspace/lib/string.c').read_bytes(), *probe[4:]]
    modules = [module(pp, cc, data, f'GNU support {i}') for i, data in enumerate(program)]
    link(ld, modules + helpers, 'unique GNU get/apply')
    for i in (1, 3):
        extra = module(pp, cc, probe[i], 'fallback')
        extras = [extra]
        if i == 1:
            extras.append(module(pp, cc, probe[2], 'fallback scanner'))
        link(ld, modules + helpers + extras, 'duplicate GNU provider', True)


def gnu(pp, cc, ld):
    lock = json.loads((ROOT/'third_party/dependencies.lock.json').read_bytes())
    spec = lock['packages']['gnu-regex']
    raw = (ROOT/spec['build_recipe']).read_bytes()
    require(sha(raw) == spec['build_recipe_sha256'], 'GNU recipe changed')
    recipe = json.loads(raw)
    pin = lock['archives'][spec['archive']]
    filename = pin['archive']
    explicit = os.environ.get('ANKA_NANO_ARCHIVE')
    choices = [Path(explicit).expanduser()] if explicit else [
        ROOT/'third_party/distfiles'/filename, Path.home()/'Downloads'/filename,
        *sorted((ROOT/'target').glob('post-tc*-audit/distfiles/'+filename), reverse=True),
        *sorted((ROOT/'target').glob('post-tc*-audit/*/inputs/'+filename), reverse=True)]
    archive = next((p for p in choices if p.is_file()), None)
    require(archive, 'Set ANKA_NANO_ARCHIVE to your pinned '+filename)
    require(archive.stat().st_size == pin['bytes'], 'archive size')
    files = read_archive(archive, pin, cc.selected)
    print('Pinned archive', archive, pin['sha256'])
    defs = b'#define ANKA_REGEX_CONFIGURATION_AUDIT 1\n#define HAVE_CONFIG_H 1\n'
    helpers = []
    for unit in ('lib/c32_get_type_test.c', 'lib/c32_apply_type_test.c', 'lib/regex.c'):
        members, edges, _ = make_bundle(files, unit, recipe)
        inputs = members.copy()
        source = inputs.pop(unit)
        require(source == files[unit], unit)
        r = pp.run(source, inputs.items(), root=unit, bindings=edges, predefines=defs)
        require(not r.status, (unit, 'ankapp', r.status, r.offset))
        print(unit, 'effective', sha(r.output))
        if unit != 'lib/regex.c':
            if unit.endswith('get_type_test.c'):
                require('@anka/anka/gnulib-string.h' in members and b'streq' in r.output, edges)
            image, _ = compile_pair(cc, r.output, unit)
            helpers.append(image)
            if len(helpers) == 2:
                link_gnu(pp, cc, ld, helpers)
            continue
        _, rows = compile_pair(cc, r.output, unit, regex=True)
        sites = runpy.run_path(str(ROOT/'scripts/audit-anka110-regex.py'))['compiler_sites']
        sites(rows, r, {**members, '@predefines': defs})
        decl = re.search(rb'\bint\s+mbsinit\s*\(\s*const\s+mbstate_t\s*\*', r.output)
        call = re.search(rb'\bmbsinit\s*\(\s*&\s*pstr\s*->\s*cur_state\s*\)', r.output)
        field = re.search(rb'\bc32_type_test_t\s*\*\s*char_classes\b', r.output)
        print('Effective regex offsets', {k: v.span() if v else None for k, v in
              [('class field', field), ('mbsinit declaration', decl), ('state call', call)]})
        for path, row in rows.items():
            pos = row['cursor']
            print(path, 'regex status', row['status'], pos, row.get('origin'))
            if row['status']:
                print((r.output[max(0,pos-100):pos]+b'<CURSOR>'+r.output[pos:pos+100]).decode('utf-8','replace'))
            require(decl and call and field and decl.end() < call.start() and
                    (not row['status'] or pos > max(call.end(), field.end())), 'regex progress')


if __name__ == '__main__':
    verify()
    require(sys.argv[1:] in ([], ['--gnu']), 'expected optional --gnu')
    budget = limits()
    print('Native policy', budget)
    pp = Engine()
    try:
        cc = Compilers(budget)
        try:
            entry.EntryChecks.setUpClass()
            ld = entry.EntryChecks('test_output_capacity_and_unresolved_import_fail_before_output')
            (gnu if sys.argv[1:] else native)(pp, cc, ld)
        finally:
            entry.EntryChecks.doClassCleanups()
            cc.close()
    finally:
        pp.close()
