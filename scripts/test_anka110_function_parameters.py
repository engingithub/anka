"""TC172 native compiler and linker checks. Guest execution is a separate gate."""
import ast
import re
import struct

from anka_regex_audit import Compilers, ROOT, limits
from test_anka110_c32_runtime import compile_pair, link, require
from test_anka110_goto_runtime import reject
import test_anka110_main_entry as entry


def cases():
    src = (ROOT/'src/anka64/userspace_rebuild/function_parameter_tests.rs').read_text()
    rows = re.findall(r'\("([^"]+)", (\w+), &\[(.*?)\]\),', src)
    require(len(rows) == len(set(r[0] for r in rows)) == src.count('    ("') == 45, 'inventory')
    for label, outcome, data in rows:
        sources = ast.literal_eval('['+data+']')
        require(sources and all(isinstance(s, bytes) and s.endswith(b'\n') for s in sources), label)
        yield label, outcome, sources


def budget(cc, data, image, key, exact, step=1):
    keys = ['call_arguments', 'call_packet_bytes', 'call_signature_bytes', 'call_validation_steps']
    defaults = [cc.policy[k] for k in keys]
    original, controls = cc.stage.reset, cc.controls[:]
    require(exact > step, (key, exact))
    try:
        for amount in [exact - step, exact]:
            selected = defaults[:]
            if key == 'expression_depth':
                cc.controls[1] = amount
                cc.abi.lib.set_controls(*cc.controls)
            else:
                selected[keys.index(key)] = amount

            def reset():
                original()
                for i, value in enumerate(selected):
                    cc.stage.lib.tc_put(69800 + 8*i, value)

            cc.stage.reset = reset
            cc.abi.lib.set_calls(*selected)
            label = f'{key}={amount}'
            if amount < exact:
                reject(cc, data, label, {34 if key == 'expression_depth' else 36})
            else:
                require(compile_pair(cc, data, label)[0] == image, label)
    finally:
        cc.stage.reset = original
        cc.controls = controls
        cc.abi.lib.set_controls(*controls)
        cc.abi.lib.set_calls(*defaults)


def run(cc, ld):
    forms = {}
    for label, outcome, sources in cases():
        if outcome == 'CompileReject':
            expected = 9
            if label in ('trailing comma', 'void object', 'ellipsis', 'function result',
                         'array result', 'malformed group'):
                expected = 12
            if label == 'array of functions':
                expected = 13
            if label == 'redeclared':
                expected = 11
            reject(cc, sources[0], label, {expected})
            continue
        require(outcome in ('Exit', 'Fault', 'LinkReject'), label)
        pairs = [compile_pair(cc, data, label) for data in sources]
        link(ld, [image for image, _ in pairs], label, outcome == 'LinkReject')
        image, rows = pairs[0]
        if label in ('direct', 'explicit', 'grouped', 'grouped name', 'nested groups',
                     'named inner', 'abstract', 'abstract pointer', 'prototype group', 'redundant'):
            forms[label] = image
        if label == 'spill':
            budget(cc, sources[0], image, 'call_arguments', 9)
            budget(cc, sources[0], image, 'call_packet_bytes', 32, 16)
        if label == 'nested groups':
            for counter, key in [('expression_depth_peak', 'expression_depth'),
                                 ('call_validation_steps', 'call_validation_steps')]:
                exact = rows['stage3']['resources'][counter]
                require(exact == rows['abi2']['resources'][counter], counter)
                budget(cc, sources[0], image, key, exact)
    require(len(forms) == 10 and len(set(forms.values())) == 1, 'callback AOM equivalence')
    probe = b'int f(int g(int,int));int main(){return 42;}\n'
    image, _ = compile_pair(cc, probe, 'nested signature')
    budget(cc, probe, image, 'call_arguments', 2)
    # TC144 header word 8 covers the entire serialized type table.
    # The parameter-list check is a separate lower bound on the same budget.
    marker = struct.pack('<QQ', 144, 1)
    require(image.count(marker) == 1, 'call metadata')
    serialized, = struct.unpack_from('<Q', image, image.index(marker) + 64)
    budget(cc, probe, image, 'call_signature_bytes', max(serialized, 176 + 2*96), 8)
    print('TC172 native inventory complete')


if __name__ == '__main__':
    cc = Compilers(limits())
    try:
        entry.EntryChecks.setUpClass()
        run(cc, entry.EntryChecks('test_output_capacity_and_unresolved_import_fail_before_output'))
    finally:
        entry.EntryChecks.doClassCleanups()
        cc.close()
