"""Check the opt-in GNU port independently of the unmodified stock gate."""
import json
from pathlib import Path
from test_anka110_goto_runtime import frames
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


def type_record_boundary(cc, data, rows):
    # Stage3 qsdir(17) shares bootstrap_aliases with its type directory.
    # ABI2 has an independent workspace. Only shrink the selected profile.
    selected = cc.policy['bootstrap_aliases']
    used = cc.stage.lib.tc_get(49272)
    require(1 < used <= selected, ('type records', used, selected))
    probes = []
    try:
        for capacity in (used, used - 1):
            cc.policy['bootstrap_aliases'] = capacity
            trial = cc.compile(data)
            stage = trial['stage3']
            count = cc.stage.lib.tc_get(49272)
            for path, row in trial.items():
                reference = rows[path]
                if path == 'stage3' and capacity < used:
                    require(row['status'] == 8 and count == capacity
                            and row['cursor'] < reference['cursor']
                            and not row['emitted'] and not row['artifact_bytes'], row)
                else:
                    for key in ('status', 'cursor', 'artifact_bytes', 'artifact_sha256'):
                        require(row[key] == reference[key], (path, key, row))
            probes.append(dict(capacity=capacity, used=count, status=stage['status'],
                               cursor=stage['cursor']))
    finally:
        cc.policy['bootstrap_aliases'] = selected
    print('Stage3 bootstrap_aliases selected', selected, 'boundary', probes)
    return dict(selected=selected, probes=probes)


def output_boundary(cc, data, rows):
    # Full emission grows from the front while retained scratch grows
    # from the tail. The native wrapper selects page-aligned capacities.
    selected = cc.selected['compiler_output_bytes']
    probes = []
    try:
        for path, ref in rows.items():
            r = ref['resources']
            occupied = selected - r['scratch_tail_final_offset'] + r['output_front_final_bytes']
            exact = (occupied + 4095) & ~4095
            require(4096 < exact <= selected, (path, occupied, selected))
            for capacity in (exact, exact - 4096):
                cc.selected['compiler_output_bytes'] = capacity
                row = cc.compile(data)[path]
                require(row['cursor'] == len(data), (path, capacity, row))
                if capacity == exact:
                    require(row['status'] == 0 and row['artifact_sha256'] == ref['artifact_sha256'],
                            (path, capacity, row))
                else:
                    require(not row['emitted'] and not row['artifact_bytes'], row)
                    if path == 'stage3':
                        counters = row['resources']
                        require(row['status'] == 8 and counters['output_front_final_bytes'] ==
                                counters['scratch_tail_final_offset'], row)
                    else:
                        require(row['category'] == 'resource' and row['capacity_request_role'] == 3
                                and row['requested_capacity'] > capacity, row)
                probes.append(dict(path=path, capacity=capacity, status=row['status'],
                                   requested=row.get('requested_capacity')))
    finally:
        cc.selected['compiler_output_bytes'] = selected
    print('GNU output capacity in bytes', selected, probes)
    return dict(selected=selected, probes=probes)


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
    module, rows = compile_pair(cc, r.output, 'protected-index regex')
    require(all(row['cursor'] == len(r.output) for row in rows.values()), rows)
    count = sum(1 for _ in frames(module))
    require(count > 0, 'empty protected frame directory')
    print('Full protected-index unit', len(r.output), 'bytes, frames', count)
    result = dict(source=receipt, effective=sha(r.output), callback_aom=sha(image), paths=rows,
                  frames=count, regex_aom=sha(module), source_bytes=len(r.output))
    result['type_records'] = type_record_boundary(cc, r.output, rows)
    result['output_bytes'] = output_boundary(cc, r.output, rows)
    (out/'protected-index.json').write_text(json.dumps(result, indent=2)+'\n')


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
