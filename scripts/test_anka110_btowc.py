"""TC176. Shared input, native PP136, both compilers and protected linker."""
import ast
import re

import test_anka110_main_entry as entry
from anka_preprocessing_native import Engine
from anka_regex_audit import Compilers, ROOT, limits, sha
from anka_target_headers import generate
from anka_uchar_header import BTOWC_PROVIDER, BTOWC_UPSTREAM, select_btowc_sources, verify
from anka_uchar_native import pp_run
from test_anka110_c32_runtime import compile_pair, require
from test_anka110_c32case_runtime import link, signature
from test_anka110_calloc import boundary
from test_anka110_goto_runtime import reject


def cases():
    # Use the byte literals and files compiled into the guest test.
    src = (ROOT/'src/anka64/userspace_rebuild/btowc_tests.rs').read_text()
    body = src.split('const CASES:', 1)[1].split('\n];', 1)[0]
    rows = re.findall(r'\("([^"]+)", (\w+), &\[\s*(.*?)\s*\]\),', body, re.S)
    require(len(rows) == 36, 'TC176 guest inventory changed')
    for label, outcome, text in rows:
        sources = []
        for line in text.splitlines():
            line = line.strip().rstrip(',')
            path = re.fullmatch(r'include_bytes!\("\.\./\.\./\.\./(userspace/[\w/]+\.c)"\)', line)
            data = (ROOT/path[1]).read_bytes() if path else ast.literal_eval(line)
            require(isinstance(data, bytes) and data.endswith(b'\n'), label)
            sources.append(data)
        yield label, outcome, sources


def scalar_oracle(source):
    # Match the target's int width and avoid resolving host libc functions.
    import ctypes
    import os
    import shlex
    import subprocess
    import tempfile
    from pathlib import Path
    code = re.sub(r'\bint\b', 'long long', source.decode())
    code = re.sub(r'\b(btowc|btoc32)\b', r'anka_\1', code)
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)/'provider.c'
        path.write_text(code)
        so = path.with_suffix('.so')
        subprocess.run(shlex.split(os.environ.get('CC','cc')) +
                       ['-std=c99','-fno-builtin','-shared','-fPIC',str(path),'-o',str(so)], check=True)
        lib = ctypes.CDLL(str(so))
        values = [*range(256), -1, -2, -256, 256, 321, (1<<32)+65, -(1<<63), (1<<63)-1]
        for name in ('btowc', 'btoc32'):
            fn = getattr(lib, 'anka_'+name)
            fn.argtypes = [ctypes.c_int64]
            fn.restype = ctypes.c_int64
            for c in values:
                require(fn(c) == (c if 0 <= c < 128 else -1), (name, c))
            print(name, len(values), 'host scalar checks passed')


def run(pp, cc, ld):
    verify()
    _, receipt = generate()
    provider = (ROOT/BTOWC_PROVIDER).read_bytes()
    require(receipt['providers'][BTOWC_PROVIDER] == sha(provider), 'provider identity')
    require(select_btowc_sources(['other', *BTOWC_UPSTREAM]) == ['other', BTOWC_PROVIDER],
            'provider selection')
    for bad in [[BTOWC_PROVIDER]*2, *[[BTOWC_PROVIDER, u] for u in BTOWC_UPSTREAM]]:
        try:
            select_btowc_sources(bad)
        except ValueError:
            continue
        raise AssertionError(bad)
    expected = {'missing provider':4, 'missing c32':4, 'wrong result':5,
                'wrong parameter':5, 'duplicate':3}
    checked = False
    for label, kind, sources in cases():
        if kind in ('Exit', 'Fault'):
            require(sources.count(provider) == 1, label)
        modules = []
        for source in sources:
            r = pp_run(pp, source)
            require(not r.status and r.output, (label, r.status))
            if kind == 'CompileReject':
                reject(cc, r.output, label, {12 if label in ('missing argument','extra argument') else 9})
                break
            image, rows = compile_pair(cc, r.output, label)
            if source == provider and not checked:
                scalar_oracle(r.output)
                for symbol in ('btowc','btoc32'):
                    signature(image, symbol, 1)
                boundary(cc, r.output, image, rows)
                checked = True
            modules.append(image)
        else:
            if label == 'all bytes':
                for symbol in ('btowc','btoc32'):
                    signature(modules[0], symbol, 2)
            require((kind == 'LinkReject') == (label in expected), label)
            link(ld, modules, label, expected.get(label, 0))
    require(checked, 'missing real provider')
    print('TC176 native inventory complete')


if __name__ == '__main__':
    pp = Engine()
    try:
        cc = Compilers(limits())
        try:
            entry.EntryChecks.setUpClass()
            run(pp, cc, entry.EntryChecks('test_output_capacity_and_unresolved_import_fail_before_output'))
        finally:
            entry.EntryChecks.doClassCleanups()
            cc.close()
    finally:
        pp.close()
