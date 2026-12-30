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
from anka_uchar_header import BTOWC_PROVIDER, select_btowc_sources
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


def check_wide_progress(rows, result, members, defs, sites, call, jump, label):
    # The old cursor was a diagnostic cursor, not a trusted token boundary.
    token = bytes((76, 39, 92, 48, 39))
    forms = re.compile(rb"\bwc\s*=\s*(" + re.escape(token) + rb")\s*;")
    candidates = []
    inputs = {**members, '@predefines': defs}
    for match in forms.finditer(result.output, label.end()):
        start, end = match.span(1)
        probe = {i: {'cursor': i} for i in range(start, end)}
        sites(probe, result, inputs)
        origin = probe[start]['origin']
        if not origin or (origin['member'], origin['physical_line']) != ('lib/regex_internal.c', 510):
            continue
        off = origin['physical_offset']
        require(inputs[origin['member']][off:off+len(token)] == token and
                all(p['origin'] == origin for p in probe.values()), 'unmapped or split wide token')
        candidates.append(dict(span=[start,end], origin=origin))
    require(len(candidates) == 1, ('TC166 stock assignment', candidates))
    end = candidates[0]['span'][1]
    record('stock-regex.json', dict(effective=sha(result.output), length=len(result.output),
           call=call.span(), jump=jump.span(), label=label.span(), wide=candidates[0],
           paths=rows, selected=WRAPPER, excluded=GNU_CASE,
           work=result.work, previous_cursor=356392))
    for name, row in rows.items():
        print(name, row.get('status'), row.get('cursor'), row.get('origin'), row.get('resources'))
    a, b = rows['stage3'], rows['abi2']
    require(all(row['category'] != 'resource' for row in rows.values()), rows)
    require(all(a[k] == b[k] for k in ('status','cursor','emitted','artifact_bytes',
                                      'artifact_sha256','origin')), rows)
    require(end <= a['cursor'] <= len(result.output) and a['cursor'] > 356392, rows)
    if a['status']:
        # TC169 reaches the by-value re_token_t parameter on this pinned input.
        origin = a['origin'] or {}
        token_parameter = (a['status'] == 12 and a['cursor'] == 380313
                           and origin.get('member') == 'lib/regex_internal.c'
                           and origin.get('physical_line') == 1385
                           and 're_token_t token' in (origin.get('physical_site') or {}).get('text', ''))
        require((a['status'] in (4,7,9,10,30,33) or token_parameter) and not a['emitted'] and
                not a['artifact_bytes'], rows)
    else:
        require(a['emitted'] and a['artifact_bytes'] and a['cursor'] == len(result.output), rows)
    print('TC166 both compilers consumed the pinned GNU wide null assignment', candidates[0])


def gnu(pp, cc, ld, live, *, tc165=False, tc166=False):
    recipe, files = pinned(cc.selected)
    units = [u['file'] for u in recipe['translation_units']]
    require(all(units.count(k) == 1 for k in GNU_CASE), 'GNU conversion inputs')
    plan = select_case_sources(name for name in units if name in GNU_CASE)
    require(plan == [WRAPPER], 'selection')
    require(units.count('lib/btoc32.c') == 1, 'expected upstream btoc32')
    byte_plan = select_btowc_sources(units)
    require(byte_plan.count(BTOWC_PROVIDER) == 1 and 'lib/btoc32.c' not in byte_plan
            and 'lib/btowc.c' not in byte_plan, 'TC176 conversion selection')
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
        if tc166:
            rows = cc.compile(r.output)
            if all(row['status'] == 0 for row in rows.values()):
                _, rows = compile_pair(cc, r.output, unit)
        else:
            _, rows = compile_pair(cc, r.output, unit, regex=True)
        sites = runpy.run_path(str(ROOT/'scripts/audit-anka110-regex.py'))['compiler_sites']
        sites(rows, r, {**members, '@predefines': defs})
        call = re.search(rb'\bc32toupper\s*\(\s*ch\s*\)', r.output)
        require(call, 'TC163 stock uppercase call missing')
        for name in C32_CASE:
            require(re.search(rb'\bwint_t\s+'+name.encode()+rb'\s*\(', r.output[:call.start()]),
                    (name, 'missing before first call'))
        record('stock-regex.json', dict(effective=sha(r.output), call=call.span(), paths=rows,
                                      selected=WRAPPER, excluded=GNU_CASE,
                                      byte_provider=BTOWC_PROVIDER))
        if tc165 or tc166:
            # Same pinned translation unit. No edits to skip the GNU jump.
            # TC171 adds one declaration in each of three stdlib.h expansions.
            # Keep the original GNU pin as a second check. Compile the full input.
            decl = b'void *calloc(unsigned long count, unsigned long size);\n'
            # TC175 extends the same header. Compare historical bytes only
            # after compilation, preserving every original input pin.
            abort_decl = b'void abort(void);\n'
            # TC176. Only normalize a copy for historical hashes after compiling.
            wide = b'wint_t btowc(int c);\n'
            c32 = b'wint_t btoc32(int c);\n'
            use = re.search(rb'\bbtoc32\s*\(\s*ch\s*\)', r.output)
            require(use and r.output.count(wide) == r.output.count(c32) == 1
                    and r.output.index(c32) < use.start()
                    and all(row['cursor'] >= use.end() for row in rows.values()),
                    'TC176 stock byte conversion call did not compile')
            # TC178. Independently preprocess the historical configuration
            # after compiling the real input. Keep every earlier source pin.
            fragment = (ROOT/'config/gnulib-fallthrough.h').read_bytes()
            cfg = members['@anka/config.h']
            require(fragment and cfg.endswith(fragment), 'TC178 configuration fragment')
            old, bindings, _ = make_bundle(files, unit, recipe, config=cfg[:-len(fragment)])
            baseline = pp.run(old.pop(unit), old.items(), root=unit, bindings=bindings, predefines=defs)
            marker = b'_GL_ATTRIBUTE_FALLTHROUGH'
            expected = baseline.output.replace(marker, b'( ( void ) 0 )')
            def lines(data):
                return [line for line in data.splitlines() if line.strip()]
            require(not baseline.status and baseline.output.count(marker) == 6
                    and marker not in r.output and lines(expected) == lines(r.output)
                    and sha(r.output) == '5141f834a43cc106561112f117c43a180f161606cb40dee1df05203820df138a',
                    'TC178 unexpected change to stock GNU input')
            prior = baseline.output.replace(wide, b'').replace(c32, b'')
            previous = prior.replace(abort_decl, b'')
            require(sha(baseline.output) == '3d53d8139cc7da3ee3641b191786d4e8bde2b7b4df84c77d4b6b623197f590e7'
                    and sha(prior) == 'b45708eb2eeafa80ba030aef66509a91be11e3b6ce4a92a82130913b5ce9f7e3'
                    and r.output.count(decl + abort_decl) == 3
                    and sha(previous) == 'f2d7185f25c56fa328cc20d7155d94ca10d7d1690a1b0e2e9b8c4367fde3d5d1'
                    and r.output.count(decl) == 3
                    and sha(previous.replace(decl, b'')) == '52396358322971102a34699ceb0c7e4cf6f01943dc790fca8c497c93379ef707',
                    'TC176 input drift, review stock-regex.json')
            jump = re.search(rb'\bgoto\s+offsets_needed\s*;', r.output)
            label = re.search(rb'\boffsets_needed\s*:', r.output)
            require(jump and label and call.end() < jump.start() < jump.end() <= label.start(),
                    'TC165 stock jump or destination missing')
            if tc166:
                check_wide_progress(rows, r, members, defs, sites, call, jump, label)
                continue
            for path, row in rows.items():
                print(path, row['status'], row['cursor'], row['origin'])
                if row['status']:
                    origin = row['origin'] or {}
                    require(row['cursor'] > label.end() and row['status'] == 9
                            and origin.get('member') == 'lib/regex_internal.c'
                            and origin.get('physical_line') == 510
                            and "L'\\0'" in (origin.get('physical_site') or {}).get('text',''),
                            (path, 'review new stock diagnostic', row))
            print('TC165 passed the stock jump and destination on both paths')
        else:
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
                b'if(btoc32(65)!=btowc(65)||btoc32(128)!=WEOF)return 3;'
                b'if(c32tolower(65)!=97)return 2;return 42;}\n')
    provider = (ROOT/plan[0]).read_bytes()
    require(provider == live[1], 'GNU and guest case provider mismatch')
    support = [consumer, (ROOT/BTOWC_PROVIDER).read_bytes(), (ROOT/'userspace/lib/string.c').read_bytes(),
               (ROOT/'userspace/lib/c32_class.c').read_bytes(), provider, *live[2:]]
    objects = [module(pp, cc, src, f'GNU support {i}') for i, src in enumerate(support)]
    link(ld, objects+helpers, 'GNU helpers with Anka converters')
    print('TC164 pinned GNU progress and helper link passed')


if __name__ == '__main__':
    require(sys.argv[1:] in ([], ['--gnu'], ['--tc165-gnu'], ['--tc166-gnu'], ['--providers']), 'expected --gnu, --tc165-gnu, --tc166-gnu or --providers')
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
                if sys.argv[1:]:
                    gnu(pp, cc, ld, live, tc165=sys.argv[1:] == ['--tc165-gnu'],
                        tc166=sys.argv[1:] == ['--tc166-gnu'])
                else:
                    native(pp, cc, ld, live)
            finally:
                entry.EntryChecks.doClassCleanups()
                cc.close()
        finally:
            pp.close()
