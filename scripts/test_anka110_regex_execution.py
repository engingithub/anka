"""TC185. Emit native differential fixtures for a real protected guest link."""
import argparse
import json
import struct
from pathlib import Path

from anka_regex_audit import selected_policy
from anka_regex_token import initialized_token_sources
from anka_linker_memory import geometry, selected as linker_memory
from test_anka110_main_entry import RUN_POLICY
from test_anka110_regex_providers import (
    ROOT, PRE, Compilers, Engine, EntryChecks, audit, build, compile_pair,
    limits, make_bundle, pinned, require, sha, symbols, word,
)

APP = ROOT/'scripts/fixtures/regex-execution/consumer.c'
PROFILES = {'target': {'c32_get_type_test', 'c32_apply_type_test'},
            'gnu-c32': {'c32_lookup', 'c32_apply', 'c32_name'}}


def consumer(pp, cc):
    recipe, files = pinned(cc.selected)
    path = 'lib/consumer.c'
    require(path not in files, 'unexpected upstream consumer')
    members, edges, _ = make_bundle({**files, path: APP.read_bytes()}, path, recipe)
    r = pp.run(members.pop(path), members.items(), root=path,
               bindings=edges, predefines=PRE)
    require(not r.status and r.output, (r.status, r.member, r.offset))
    # The laptop submits this authorized expansion as a standalone unit.
    again = pp.run(r.output)
    require(not again.status and again.output == r.output, 'non-idempotent expansion')
    app = compile_pair(cc, r.output, path)[0]
    imports = {k for k, at in symbols(app).items() if word(app, at+72) == 2
               and word(app, at+80) != 3}
    require(imports == {'regcomp', 'regexec', 'regfree'}, imports)
    return r.output, app


def frame_budget(modules, app):
    # AOM frame records carry byte sizes and local counts independently.
    # Read every module for the per-frame guard. The nested path is a
    # workload check, not a bound on recursion or on non-frame identities.
    def records(image):
        meta = word(image, 56)
        cursor = meta + 32
        result = {}
        for _ in range(word(image, meta + 24)):
            entry, _, size, count = struct.unpack_from('<4Q', image, cursor)
            require(entry not in result, ('duplicate frame', entry))
            result[entry] = (size, count)
            cursor += 32 + 32 * count
        require(cursor <= len(image), 'frame directory overrun')
        return result

    def named(image, frames, name):
        at = symbols(image)[name]
        require(word(image, at+80) == word(image, at+88) == 1, name)
        return frames[word(image, at+96)]

    regex = records(modules[0])
    main = records(app)
    peak = max(count for image in [*modules, app] for _, count in records(image).values())
    path = {'main': named(app, main, 'main')}
    # Include the conditional OP_PERIOD helper even for the literal probe.
    for name in ('regexec', 're_search_internal', 'check_matching', 'transit_state',
                 'build_trtable', 'group_nodes_into_DFAstates', 'bitset_set_all'):
        path[name] = named(modules[0], regex, name)
    live = sum(count for _, count in path.values())
    stack = sum(size for size, _ in path.values())
    policy = selected_policy('ANKA_STRUCTURES_CONFIG', 'structures.conf')
    needs = {'tracked_objects': peak, 'application_live_locals': live}

    def fits(selected):
        return all(selected[key] >= need for key, need in needs.items())

    require(fits(needs), 'exact frame budget')
    for key, need in needs.items():
        require(not fits({**needs, key: need-1}), ('one short', key))
    print('TC185 frame path (bytes, locals)', path, 'stack bytes', stack)
    for key, need in needs.items():
        print('TC185', key, 'required', need, 'selected', policy[key])
    require(fits(policy), 'ANKA_STRUCTURES_CONFIG too small for regex frames')
    return dict(path=path, stack_bytes=stack, required=needs,
                selected={k: policy[k] for k in needs})


def check_link(ld, modules, name):
    status, entry, code, data = ld.link(modules, 3)
    require(status == 0 and 0 < entry < code < len(data), (name, status, entry, code))
    require(ld.link(modules, 3, capacity=len(data)) == (status, entry, code, data),
            'exact capacity failed')
    status, _, _, refused = ld.link(modules, 3, capacity=len(data)-1)
    require(status == 7 and not refused, ('one short', status))
    print(name, 'exact bytes', len(data), 'one short refused', status,
          'entry', entry, 'code', code, sha(data))
    return data, dict(entry=entry, code=code, size=len(data), sha256=sha(data))


def emit(out, keys, images, source, linked):
    # Only the target C32 choice is staged for guest execution. Keep the
    # complete linked reference separate from the relocatable inputs.
    out.mkdir()
    (out/'consumer.i').write_bytes(source)
    (out/'reference.bin').write_bytes(linked)
    base = 0
    rows = []
    for i, key in enumerate(keys):
        data = images[key]
        (out/f'{i}.aom').write_bytes(data)
        for symbol, at in symbols(data).items():
            if word(data, at+80) == 1 and word(data, at+88) == 1:
                rows.append((base + word(data, at+96), key, symbol))
        base += word(data, 40)
    (out/'symbols.tsv').write_text(''.join(f'{pc:#x}\t{k}\t{s}\n' for pc,k,s in sorted(rows)))
    (out/'order.txt').write_text(''.join(k+'\n' for k in keys))
    (out/'inputs.sha256').write_text(''.join(
        f'{sha(p.read_bytes())}  {p.name}\n' for p in sorted(out.iterdir())))


def run(out):
    report = dict(modules={}, profiles={})
    pp = Engine()
    try:
        cc = Compilers(limits())
        try:
            source, app = consumer(pp, cc)
            images = build(pp, cc, report, True, True, regex_sources=initialized_token_sources)
            print('TC185 explicit regex variant', report['variant'])
            report['consumer'] = dict(source=sha(APP.read_bytes()), effective=sha(source),
                                      aom=sha(app))
            EntryChecks.setUpClass()
            ld = EntryChecks('test_output_capacity_and_unresolved_import_fail_before_output')
            for name, excluded in PROFILES.items():
                row = audit(ld, images, name, excluded)
                keys = ['regex', *row['providers']]
                modules = [images[k] for k in keys]
                if name == 'target':
                    row['frames'] = frame_budget(modules, app)
                data, row['forward'] = check_link(ld, modules+[app], name)
                _, row['reverse'] = check_link(ld, modules[::-1]+[app], name+' reversed')
                status, _, _, denied = ld.link(modules[1:]+[app], 3)
                require(status == 4 and not denied, ('missing regex', status))
                report['profiles'][name] = row
                if name == 'target':
                    staged = keys+['consumer']
                    reference = data
                    total = sum(map(len, modules))+len(app)
                    memory = linker_memory(large=True)['application']
                    pool = memory['placement_bytes']
                    row['geometry'] = geometry(memory, RUN_POLICY['bootstrap_output_bytes'],
                        [len(m) for m in modules+[app]], label='large application',
                        publication_limit=RUN_POLICY['large_application_output_bytes'])
                    print('guest input bytes', total, 'scratch', 3*total,
                          'placement pool', pool, 'image limit', RUN_POLICY['large_application_output_bytes'])
            emit(out, staged, dict(images, consumer=app), source, reference)
            (out.parent/'providers.json').write_text(json.dumps(report, indent=2, sort_keys=True)+'\n')
            print('TC185 native consumer passed')
        finally:
            EntryChecks.doClassCleanups()
            cc.close()
    finally:
        pp.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('out', type=Path)
    run(parser.parse_args().out)
