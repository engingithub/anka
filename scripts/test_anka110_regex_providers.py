"""TC182. Audit real AOM providers, including imports beyond the first linker error."""
from collections import defaultdict
import argparse
import ctypes
import json
import os
from pathlib import Path

from anka_dependency_headers import generate_dependency_headers, package_members
from anka_preprocessing_native import Engine
from anka_regex_audit import ROOT, Compilers, limits, make_bundle, read_archive, sha
from anka_regex_case_folding import MEMBER, case_folding_sources
from test_anka110_goto_runtime import reject
from anka_regex_index import protected_index_sources
from anka_uchar_native import pp_run
from test_anka110_c32_runtime import compile_pair, require
from test_anka110_c32case_runtime import pinned
from test_anka110_main_entry import EntryChecks, symbols, word

OPEN = {'case_folded_counterparts', 'libintl_gettext', 'libintl_dcgettext', 'libintl_dcngettext'}
PRE = b'#define ANKA_REGEX_CONFIGURATION_AUDIT 1\n#define HAVE_CONFIG_H 1\n'


def gettext_probes(pp):
    paths = {k: os.getenv('ANKA_'+k.upper()+'_ARCHIVE') for k in ('gettext', 'libiconv')}
    if not any(paths.values()):
        print('Skipped GNU gettext source probes. Set ANKA_GETTEXT_ARCHIVE and ANKA_LIBICONV_ARCHIVE.')
        return None
    require(all(paths.values()), 'both gettext and libiconv archive pins are required')
    paths = {k: Path(v).expanduser() for k, v in paths.items()}
    lock = json.loads((ROOT/'third_party/dependencies.lock.json').read_bytes())
    spec = lock['packages']['gnu-gettext']
    raw = (ROOT/spec['build_recipe']).read_bytes()
    require(sha(raw) == spec['build_recipe_sha256'], 'gettext recipe')
    recipe = json.loads(raw)
    generated, receipt = generate_dependency_headers(paths)
    headers = package_members(generated, receipt, recipe['package'])
    files = read_archive(paths['gettext'], lock['archives']['gettext'], limits())
    rows = {}
    for name in ('gettext', 'dcgettext', 'dcngettext', 'dcigettext'):
        path = 'gettext-runtime/intl/'+name+'.c'
        members, edges, _ = make_bundle(files, path, recipe, generated_headers=headers,
                                        generation=receipt)
        r = pp.run(members.pop(path), members.items(), root=path, bindings=edges, predefines=PRE)
        require((r.status, r.member, r.offset) == (2, 'gettext-runtime/intl/libgnuintl.h', 18141)
                and not r.output, (path, r.status, r.member, r.offset))
        rows[path] = dict(pp_status=r.status, member=r.member, offset=r.offset,
                          header_sha256=sha(members[r.member]), source_sha256=sha(files[path]))
        print(path, 'PP refusal', r.status, r.member, r.offset)
    return rows


def build(pp, cc, report, folding, native_gettext=False, *, regex_sources=protected_index_sources):
    recipe, files = pinned(cc.selected)
    variant, receipt = regex_sources(files, recipe)
    report['variant'] = receipt
    images = {}

    def add(name, path, raw, result):
        require(not result.status and result.output, (path, result.status))
        data = result.output
        record = dict(source=path, source_sha256=sha(raw), effective_sha256=sha(data))
        report['modules'][name] = record
        if name == 'localeinfo':
            image, rows = compile_pair(cc, data, path, regex=True)
            require(image is None and all((r['status'], r['cursor']) == (7, 18462)
                    for r in rows.values()), rows)
            require(b'mbszero' in data[18462-16:18462], 'full localeinfo frontier')
            print('Full localeinfo reached mbszero, status 7 cursor 18462')
            record.update(status=7, cursor=18462)
            return
        image, _ = compile_pair(cc, data, path)
        record.update(aom_sha256=sha(image), size=len(image))
        require(name not in images, path)
        images[name] = image

    units = {u['file']: u['sha256'] for u in recipe['translation_units']}
    # localeinfo is a candidate in the locked archive, outside the recipe.
    for path in ['lib/regex.c', 'lib/localeinfo.c', 'lib/c32_get_type_test.c',
                 'lib/c32_apply_type_test.c'] + sorted(u for u in units if 'dynarray' in u):
        if path in units:
            require(sha(files[path]) == units[path], path)
        source = variant if path == 'lib/regex.c' else files
        members, bindings, _ = make_bundle(source, path, recipe)
        result = pp.run(members.pop(path), members.items(), root=path,
                        bindings=bindings, predefines=PRE)
        add(Path(path).stem, path, source[path], result)
    if folding:
        for bad in ({**files, MEMBER: files[MEMBER]+b' '}, {**files, MEMBER: b''}):
            try:
                case_folding_sources(bad, recipe)
            except ValueError:
                continue
            raise AssertionError('unlocked localeinfo accepted')
        selected, spec = case_folding_sources(files, recipe)
        report['folding_variant'] = spec
        raw = selected[MEMBER]
        require(sha(files[MEMBER]) == spec['upstream_sha256'], 'stock source changed')

        def preprocess(data):
            members, edges, _ = make_bundle({**files, MEMBER: data}, MEMBER, recipe)
            result = pp.run(members.pop(MEMBER), members.items(), root=MEMBER,
                            bindings=edges, predefines=PRE)
            require(not result.status and result.output.count(b'_gl_verify_function') == 2,
                    ('GNU verify expansions', result.status))
            return result

        add('folding', MEMBER, raw, preprocess(raw))
        # Negative controls change one comparison only, never the selected unit.
        for old, new in [(b'MB_LEN_MAX <=', b'MB_LEN_MAX >'),
                         (b'<= CASE_FOLDED_BUFSIZE', b'> CASE_FOLDED_BUFSIZE')]:
            require(raw.count(old) == 1, old)
            reject(cc, preprocess(raw.replace(old, new)).output, old.decode(), {13})
    if native_gettext:
        from anka_gettext_catalog import generate
        from test_anka110_gettext import preprocess as gettext_preprocess
        require(folding, 'native gettext audit requires the folding selection')
        path = 'po/tr.gmo'
        data = files[path]
        source, report['linked_catalogs'] = generate([('nano', data)])
        add('catalogs', path, data, pp.run(source))
        require(data in images['catalogs'], 'MO bytes changed during compilation')
        path = 'userspace/lib/gettext.c'
        raw = (ROOT/path).read_bytes()
        add('gettext', path, raw, gettext_preprocess(pp, raw))
    expected_regex = {
        'protected-index': '14cc620d2fc5c299724324b18beaf10df5bde96d36853054756664d457243eac',
        'protected-index-initialized-token': 'b151e4dfd88c76ff7605b60fba75aea427372bc48c104b81cbf268b2d752c0d0',
    }
    require(sha(images['regex']) == expected_regex.get(receipt['variant']),
            ('review regex import contract', receipt['variant']))
    libs = ('errno ctype string locale multibyte uchar btowc c32_class c32_lookup '
            'c32_apply c32_name c32_case wctype').split()
    paths = [ROOT/'userspace/lib'/(k+'.c') for k in libs]
    for path in paths + sorted((ROOT/'userspace/lib/unicode').glob('*.c')):
        raw = path.read_bytes()
        add(path.stem, str(path.relative_to(ROOT)), raw, pp_run(pp, raw))
    return images


def audit(ld, images, profile, excluded):
    definitions = defaultdict(list)
    imports = defaultdict(dict)
    for key, image in images.items():
        if key in excluded:
            continue
        for name, at in symbols(image).items():
            binding = word(image, at+72)
            if binding == 1:
                definitions[name].append(key)
            elif binding == 2 and word(image, at+80) != 3:
                imports[key][name] = at
    queue = ['regex']
    edges = []
    missing = set()
    for owner in queue:
        for name, at in imports[owner].items():
            providers = definitions[name]
            require(len(providers) <= 1, (name, providers))
            dest = providers[0] if providers else None
            if not dest:
                missing.add((owner, name))
            elif dest not in queue:
                queue.append(dest)
            edges.append(dict(owner=owner, symbol=name, provider=dest,
                              offset=at, group_status=0 if dest else 4))
    folded = 'folding' in images
    expected = OPEN - {'case_folded_counterparts'} if folded else OPEN
    native = 'gettext' in images
    if native:
        require(all(definitions[name] == ['gettext'] for name in expected), 'gettext ABI')
        expected = set()
    if folded:
        require(definitions['case_folded_counterparts'] == ['folding'] and
                set(imports['folding']) == {'btoc32', 'c32toupper', 'c32tolower', '__anka_mb_cur_max'},
                'review folding ABI and dependencies')
    require(len(imports['regex']) == 37 and missing == {('regex', n) for n in expected}, missing)
    main = ld.compile('int main(){return 42;}')
    providers = [images[k] for k in queue[1:]] + [main]
    status, _, _, linked = ld.link(providers, 3)
    require(status == 0 and linked, (profile, status))
    lib = ld.linker
    # ankald's own group check includes structural type comparisons and
    # conflicting declarations. Use its loaded directory and remaining work.
    group = lib.anka_link_checkgroup
    group.argtypes = [ctypes.c_int64, ctypes.c_int64]
    group.restype = ctypes.c_int64
    links = []
    for order in (queue, queue[::-1]):
        status, _, _, output = ld.link([images[k] for k in order]+[main], 3)
        if native:
            require(status == 0 and output, (profile, status, len(output)))
            links.append(dict(bytes=len(output), sha256=sha(output)))
            print(profile, 'regex linked with native gettext', len(output), sha(output))
        else:
            require(status == 4 and not output, (profile, status))
        directory = lib.get(131080)
        for edge in edges:
            i = order.index(edge['owner'])
            actual = group(i, lib.get(directory+16*i)+edge['offset'])
            require(actual == edge['group_status'] and lib.get(131200) > 0, (edge, actual))
    require(len(edges)-len(missing) == (118 if native else 108 if folded else 103), 'review provider closure')
    print(profile, len(queue)-1, f'provider modules, {37-len(expected)}/37 imports,',
          len(edges)-len(missing), 'compatible edges in both orders, open', sorted(expected))
    return dict(regex_links=links, providers=queue[1:], linked_provider_sha256=sha(linked), edges=edges)


def run(output, folding=False, native_gettext=False):
    pp = Engine()
    report = dict(modules={}, profiles={})
    try:
        cc = Compilers(limits())
        try:
            images = build(pp, cc, report, folding, native_gettext)
            report['gettext'] = gettext_probes(pp)
            EntryChecks.setUpClass()
            ld = EntryChecks('test_output_capacity_and_unresolved_import_fail_before_output')
            for profile, excluded in [('target', {'c32_get_type_test', 'c32_apply_type_test'}),
                                      ('gnu-c32', {'c32_lookup', 'c32_apply', 'c32_name'})]:
                report['profiles'][profile] = audit(ld, images, profile, excluded)
            caller = ld.compile('int f(int n);int main(){return f(42);}')
            good = ld.compile('int f(int n){return n;}')
            bad = ld.compile('int f(int *p){return *p;}')
            for peers, expected in [([], 4), ([good], 0), ([bad], 5), ([good, good], 3)]:
                status, _, _, data = ld.link([caller]+peers, 3)
                require(status == expected and bool(data) == (expected == 0), (status, expected))
                print('link control', expected, 'bytes', len(data))
            output.write_text(json.dumps(report, indent=2, sort_keys=True)+'\n')
        finally:
            EntryChecks.doClassCleanups()
            cc.close()
    finally:
        pp.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('output', type=Path)
    parser.add_argument('--case-folding', action='store_true')
    parser.add_argument('--native-gettext', action='store_true')
    args = parser.parse_args()
    run(args.output, args.case_folding, args.native_gettext)
