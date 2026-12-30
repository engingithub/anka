"""Check the opt-in GNU port independently of the unmodified stock gate."""
import json
from pathlib import Path
import runpy
import sys
from anka_preprocessing_native import Engine
from anka_regex_audit import ROOT, Compilers, limits, make_bundle, sha
from anka_regex_index import MEMBER, SENDER, RECEIVER, protected_index_sources
from test_anka110_c32_runtime import compile_pair, require
from test_anka110_c32case_runtime import pinned


def callback_fixture(raw):
    # Keep the actual functions. The full unit currently stops between
    # sender and receiver. Only surrounding declarations are reduced.
    def function(name):
        start = raw.index(b'static reg_errcode_t\n'+name+b' (')
        return raw[start:raw.index(b'\n}', start)+2]+b'\n'
    require(raw.count(SENDER) == raw.count(RECEIVER) == 1, 'port sites')
    return (b'''#define __glibc_unlikely(x) (x)
#define REG_NOERROR 0
#define NULL 0
#define SUBEXP 1
typedef long Idx;
typedef int reg_errcode_t;
typedef struct bin_tree_t bin_tree_t;
struct bin_tree_t {
  bin_tree_t *left, *right, *parent;
  struct { int type; union { Idx idx; int ch; } opr; int opt_subexp; } token;
};
''' + function(b'postorder') + function(b'mark_opt_subexp') +
            b'int visit(bin_tree_t *elem){\n'+SENDER+b'\nreturn elem->token.opt_subexp;}\n')


def check(pp, cc, out):
    recipe, files = pinned(cc.selected)
    port, receipt = protected_index_sources(files, recipe)
    require([k for k in files if port[k] != files[k]] == [MEMBER], 'unexpected edits')
    for bad in (port, {**files, MEMBER: files[MEMBER]+b' '}, {}):
        try:
            protected_index_sources(bad, recipe)
        except ValueError:
            continue
        raise AssertionError('unexpected source accepted')
    r = pp.run(callback_fixture(port[MEMBER]))
    require(not r.status, r.status)
    image, _ = compile_pair(cc, r.output, 'GNU postorder and mark_opt_subexp')
    unit = 'lib/regex.c'
    members, edges, _ = make_bundle(port, unit, recipe)
    inputs = members.copy()
    pre = b'#define ANKA_REGEX_CONFIGURATION_AUDIT 1\n#define HAVE_CONFIG_H 1\n'
    r = pp.run(inputs.pop(unit), inputs.items(), root=unit, bindings=edges, predefines=pre)
    require(not r.status and sha(r.output) == 'e4c4e9e87c86f024f48be53ee660b42f0437dad9efde4372b8ec4579750f5881'
            and b'uintptr_t' not in r.output, ('ported input', r.status, sha(r.output)))
    _, rows = compile_pair(cc, r.output, 'ported regex', regex=True)
    runpy.run_path(str(ROOT/'scripts/audit-anka110-regex.py'))['compiler_sites'](
        rows, r, {**members, '@predefines': pre})
    result = dict(source=receipt, effective=sha(r.output), callback_aom=sha(image), paths=rows)
    (out/'protected-index.json').write_text(json.dumps(result, indent=2)+'\n')
    for path, row in rows.items():
        origin = row['origin'] or {}
        print(path, row['status'], row['cursor'], origin)
        if row['status']:
            require((row['status'], row['cursor'], origin.get('member'), origin.get('physical_line'))
                    == (9, 745012, MEMBER, 3510), row)


if __name__ == '__main__':
    engine = Engine()
    try:
        compilers = Compilers(limits())
        try:
            check(engine, compilers, Path(sys.argv[1]))
        finally:
            compilers.close()
    finally:
        engine.close()
