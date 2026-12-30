"""TC183. Explicitly select only GNU localeinfo's folding provider."""
import json
from anka_regex_audit import ROOT, sha

MEMBER = 'lib/localeinfo.c'


def case_folding_sources(files, recipe):
    directory = ROOT/'third_party/gnu-regex'
    spec = json.loads((directory/'case-folding-port.json').read_bytes())
    stock = (directory/'build.json').read_bytes()
    lock = json.loads((ROOT/'third_party/dependencies.lock.json').read_bytes())
    if (spec['package'], spec['variant'], spec['revision'], spec['member']) != (
            'gnu-regex', 'case-folding-only', 1, MEMBER):
        raise ValueError('unknown folding variant')
    if (recipe != json.loads(stock) or sha(stock) != spec['stock_recipe_sha256']
            or sha(stock) != lock['packages']['gnu-regex']['build_recipe_sha256']
            or spec['archive_sha256'] != lock['archives'][recipe['archive']]['sha256']):
        raise ValueError('folding build identity changed')
    raw = files.get(MEMBER, b'')
    if sha(raw) != spec['upstream_sha256']:
        raise ValueError('expected the locked unmodified localeinfo.c')
    # Keep the license, includes, both verify calls, conditional table and
    # implementation byte-for-byte. Omit init_localeinfo and its two helpers.
    start = b'/* Return true if the locale uses UTF-8'
    end = b'/* The set of char32_t'
    if raw.count(start) != 1 or raw.count(end) != 1 or raw.index(start) >= raw.index(end):
        raise ValueError('unexpected localeinfo layout')
    unit = raw[:raw.index(start)] + raw[raw.index(end):]
    if sha(unit) != spec['ported_sha256'] or unit.count(b'\nverify (') != 2:
        raise ValueError('unexpected folding source')
    return {**files, MEMBER: unit}, spec
