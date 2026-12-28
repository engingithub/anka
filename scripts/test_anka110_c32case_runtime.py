#!/usr/bin/env python3
"""TC164. Native diagnostic adapters, with a separate hosted guest gate."""
import ast
import json
import os
from pathlib import Path
import re
import runpy
import sys

import test_anka110_main_entry as entry
from anka_preprocessing_native import Engine
from anka_regex_audit import Compilers, ROOT, limits, make_bundle, read_archive, sha
from anka_target_headers import generate
from anka_uchar_header import C32_CASE, select_case_sources, verify
from anka_uchar_native import pp_run
from anka_unicode_identity import render as unicode_identity
from test_anka110_c32_runtime import compile_pair, module, require

WRAPPER = 'userspace/lib/c32_case.c'
GNU_CASE = ['lib/'+name+'.c' for name in C32_CASE]
LINK_ERRORS = {'missing upper': 4, 'missing lower': 4, 'duplicate upper': 3,
               'wrong signedness': 5, 'wrong result': 5}


def record(name, value):
    if os.environ.get('TC164_OUTPUT_DIR'):
        (Path(os.environ['TC164_OUTPUT_DIR'])/name).write_text(
            json.dumps(value, indent=2, sort_keys=True)+'\n')


def cases():
    # Read exactly the LF-terminated bytes used by compiler_cases::run_cases.
    src = (ROOT/'src/anka64/userspace_rebuild/c32case_tests.rs').read_text()
    body = src.split('const CASES:', 1)[1].split('\n];', 1)[0]
    rows = re.findall(r'\("([^"]+)", (\w+), &\[\s*(.*?)\s*\]\),', body, re.S)
    expected = {name: 'LinkReject' for name in LINK_ERRORS}
    expected.update({'incompatible callback': 'CompileReject', 'forged conversion': 'CompileReject',
                     'null conversion': 'Fault', 'live case mappings': 'Exit'})
    require(len(rows) == len(expected) and {k: v for k, v, _ in rows} == expected, 'case inventory')
    for label, outcome, text in rows:
        sources = []
        for line in text.splitlines():
            token = line.strip().rstrip(',')
            path = re.fullmatch(r'include_bytes!\("\.\./\.\./\.\./(userspace/[\w/]+\.c)"\)', token)
            data = (ROOT/path[1]).read_bytes() if path else ast.literal_eval(token)
            require(isinstance(data, bytes) and data.endswith(b'\n'), label)
            sources.append(data)
        yield label, outcome, sources


def providers():
    verify()
    facts, receipt = generate()
    require(b'#define HAVE_UCHAR_H 1' in facts, 'uchar.h not selected')
    require(not re.search(rb'#define\s+HAVE_(WORKING_)?C32TO(UPPER|LOWER)\b', facts),
            'unexpected general gnulib configuration claim')
    require(select_case_sources(GNU_CASE) == [WRAPPER], 'profile selection')
    for conflict in ([WRAPPER, WRAPPER], [WRAPPER, GNU_CASE[0]], GNU_CASE*2):
        try:
            select_case_sources(conflict)
        except ValueError:
            continue
        raise AssertionError(('provider conflict accepted', conflict))
    spec = json.loads((ROOT/'config/c32case-providers.json').read_bytes())
    for path, digest in spec['sha256'].items():
        require(receipt['providers'][path] == digest, path)
    profile, identity = unicode_identity()
    require(profile == (ROOT/'userspace/lib/unicode/profile.json').read_text(), 'Unicode profile')
    require(identity == (ROOT/'src/anka64/os/locales/identity.rs').read_text(), 'locale identity')
    live = next(data for _, kind, data in cases() if kind == 'Exit')
    require(len(live) == 22 and live[1] == (ROOT/WRAPPER).read_bytes(), 'live module set')
    for name, digest in spec['sha256'].items():
        require(sum(sha(data) == digest for data in live) == 1, ('guest provider count', name))
    record('case-providers.json', dict(profile=spec, header=receipt['identity_sha256'],
                                       guest_sources=[sha(s) for s in live]))
    print('TC164 reviewed provider, Unicode identities and guest input inventory passed')
    return live


def link(ld, modules, label, expected=0):
    for ordered in ([modules, modules[::-1]] if len(modules)>1 else [modules]):
        status, pc, code, image = ld.link(ordered, 3)
        require(status == expected, (label, 'ankald', status, expected))
        if status:
            require(not image, (label, 'partial image'))
        else:
            require(image and 0 <= pc < code <= len(image), (label, pc, code))
        print(label, 'ankald', status, 'entry', pc, 'code', code, 'bytes', len(image), sha(image))


def signature(image, name, role):
    at = entry.symbols(image)[name]
    fields = tuple(entry.word(image, at+off) for off in (72, 80, 104, 112, 120, 128))
    require(fields == (role, 1, 0, 1, 1, 1), ('signed scalar signature', name, fields))


def native(pp, cc, ld, live):
    probe = live[0]
    r = pp_run(pp, probe)
    require(not r.status and r.output and r.work > 1, 'ankapp probe')
    for name in C32_CASE:
        decl = rb'\bwint_t\s+'+name.encode()+rb'\s*\(\s*wint_t\s+wc\s*\)\s*;'
        require(len(re.findall(decl, r.output)) == 1, (name, 'declaration count'))
    for name in ('uchar.h', 'wchar.h', 'anka/locale_types.h', 'wctype.h'):
        result = pp_run(pp, live[1], deny=name)
        require(result.status == 2 and not result.output, ('unauthorized binding', name))
    short = pp_run(pp, probe, selected={'work_steps': r.work-1})
    require(short.status and not short.output, 'ankapp partial output on work denial')
    module(pp, cc, b'#include <wctype.h>\n#include <wchar.h>\n'+probe, 'reverse include order')
    for label, outcome, sources in cases():
        print('Case', label, outcome)
        modules = [module(pp, cc, data, f'{label}/{i}', outcome == 'CompileReject')
                   for i, data in enumerate(sources)]
        if outcome == 'CompileReject':
            continue
        link(ld, modules, label, LINK_ERRORS.get(label, 0))
        if outcome != 'Exit':
            continue
        for name in C32_CASE:
            signature(modules[0], name, 2)
            signature(modules[1], name, 1)
        for name in ('towupper', 'towlower'):
            signature(modules[1], name, 2)
            signature(modules[5], name, 1)
        link(ld, modules[:1]+modules[2:], 'absent real converters', 4)
        link(ld, modules+[modules[1]], 'duplicate real converters', 3)
        status, _, _, image = ld.link(modules, 3, capacity=1)
        require(status == 7 and not image, ('ankald capacity', status))
    print('TC164 native cases passed')


def pinned(selected):
    lock = json.loads((ROOT/'third_party/dependencies.lock.json').read_bytes())
    spec = lock['packages']['gnu-regex']
    raw = (ROOT/spec['build_recipe']).read_bytes()
    require(sha(raw) == spec['build_recipe_sha256'], 'GNU recipe changed')
    recipe = json.loads(raw)
    pin = lock['archives'][spec['archive']]
    name = pin['archive']
    explicit = os.environ.get('ANKA_NANO_ARCHIVE')
    search = [Path(explicit).expanduser()] if explicit else [
        ROOT/'third_party/distfiles'/name, Path.home()/'Downloads'/name,
        *sorted((ROOT/'target').glob('post-tc*-audit/distfiles/'+name), reverse=True),
        *sorted((ROOT/'target').glob('post-tc*-audit/*/inputs/'+name), reverse=True)]
    path = next((p for p in search if p.is_file()), None)
    require(path, 'Set ANKA_NANO_ARCHIVE to the pinned '+name)
    require(path.stat().st_size == pin['bytes'], 'archive size')
    files = read_archive(path, pin, selected)
    print('Pinned archive', path, pin['sha256'])
    return recipe, files


def gnu(pp, cc, ld, live):
    recipe, files = pinned(cc.selected)
    units = [u['file'] for u in recipe['translation_units']]
    require(all(units.count(k) == 1 for k in GNU_CASE), 'GNU conversion inputs')
    plan = select_case_sources(name for name in units if name in GNU_CASE)
    require(plan == [WRAPPER], 'selection')
    defs = b'#define ANKA_REGEX_CONFIGURATION_AUDIT 1\n#define HAVE_CONFIG_H 1\n'
    helpers = []
    for unit in ('lib/c32_get_type_test.c', 'lib/c32_apply_type_test.c', 'lib/regex.c'):
        members, edges, _ = make_bundle(files, unit, recipe)
        inputs = members.copy()
        source = inputs.pop(unit)
        require(source == files[unit] and inputs['@anka/uchar.h'] ==
                (ROOT/'userspace/include/uchar.h').read_bytes(), 'stock sources')
        r = pp.run(source, inputs.items(), root=unit, bindings=edges, predefines=defs)
        require(not r.status and r.output, (unit, r.status, r.offset))
        print(unit, 'effective', sha(r.output))
        if unit != 'lib/regex.c':
            helpers.append(compile_pair(cc, r.output, unit)[0])
            continue
        _, rows = compile_pair(cc, r.output, unit, regex=True)
        sites = runpy.run_path(str(ROOT/'scripts/audit-anka110-regex.py'))['compiler_sites']
        sites(rows, r, {**members, '@predefines': defs})
        call = re.search(rb'\bc32toupper\s*\(\s*ch\s*\)', r.output)
        require(call, 'TC163 stock uppercase call missing')
        for name in C32_CASE:
            require(re.search(rb'\bwint_t\s+'+name.encode()+rb'\s*\(', r.output[:call.start()]),
                    (name, 'missing before first call'))
        record('stock-regex.json', dict(effective=sha(r.output), call=call.span(), paths=rows,
                                      selected=WRAPPER, excluded=GNU_CASE))
        for path, row in rows.items():
            print(path, row['status'], row['cursor'], row['origin'])
            if row['status']:
                origin = row['origin'] or {}
                require(row['status'] == 9 and row['cursor'] > call.end()
                        and origin.get('member') == 'lib/regex_internal.c'
                        and origin.get('physical_line') == 328
                        and re.search(rb'\bgoto\s+offsets_needed\s*;', r.output[
                            max(0,row['cursor']-48):row['cursor']+48]), (path, 'unexpected stop', row))
    # The real GNU get/apply helpers and Anka conversions coexist. This
    # consumer has no dependency on the standalone TC163 dispatch helpers.
    consumer = (b'#include <uchar.h>\nint main(void){c32_type_test_t f=c32_get_type_test("alpha");'
                b'if(!c32_apply_type_test(c32toupper(97),f))return 1;'
                b'if(c32tolower(65)!=97)return 2;return 42;}\n')
    provider = (ROOT/plan[0]).read_bytes()
    require(provider == live[1], 'GNU and guest case provider mismatch')
    support = [consumer, (ROOT/'userspace/lib/string.c').read_bytes(),
               (ROOT/'userspace/lib/c32_class.c').read_bytes(), provider, *live[2:]]
    objects = [module(pp, cc, src, f'GNU support {i}') for i, src in enumerate(support)]
    link(ld, objects+helpers, 'GNU helpers with Anka converters')
    print('TC164 pinned GNU progress and helper link passed')


if __name__ == '__main__':
    require(sys.argv[1:] in ([], ['--gnu'], ['--providers']), 'expected --gnu or --providers')
    live = providers()
    if sys.argv[1:] != ['--providers']:
        budget = limits()
        print('Native policy', budget)
        pp = Engine()
        try:
            cc = Compilers(budget)
            try:
                entry.EntryChecks.setUpClass()
                ld = entry.EntryChecks('test_output_capacity_and_unresolved_import_fail_before_output')
                (gnu if sys.argv[1:] else native)(pp, cc, ld, live)
            finally:
                entry.EntryChecks.doClassCleanups()
                cc.close()
        finally:
            pp.close()
