"""Opt-in TC179 source variant for the locked GNU regex build.

Use the selected files with make_bundle and keep the receipt with its
outputs. Stock selection and user translation units never use this adapter.
"""
import json
from anka_regex_audit import ROOT, sha

MEMBER = 'lib/regcomp.c'
SENDER = b'''      Idx subidx = elem->token.opr.idx;
      postorder (elem, mark_opt_subexp, &subidx);'''
RECEIVER = b'  Idx idx = *(Idx *) extra;'


def protected_index_sources(files, recipe):
    directory = ROOT / 'third_party/gnu-regex'
    spec = json.loads((directory/'index-port.json').read_bytes())
    stock = (directory/'build.json').read_bytes()
    lock = json.loads((ROOT/'third_party/dependencies.lock.json').read_bytes())
    if (spec['package'], spec['variant'], spec['revision'], spec['member']) != (
            'gnu-regex', 'protected-index', 1, MEMBER):
        raise ValueError('unknown regex variant')
    if (recipe != json.loads(stock) or sha(stock) != spec['stock_recipe_sha256']
            or sha(stock) != lock['packages']['gnu-regex']['build_recipe_sha256']
            or spec['archive_sha256'] != lock['archives'][recipe['archive']]['sha256']):
        raise ValueError('regex build identity changed')
    expected = [row['sha256'] for row in recipe['included_implementation_files']
                if row['file'] == MEMBER]
    raw = files.get(MEMBER, b'')
    if expected != [sha(raw)] or sha(raw) != spec['upstream_sha256']:
        raise ValueError('expected the locked unmodified regcomp.c')
    # postorder calls fn synchronously. Snapshot once, so mutation of the
    # node during traversal cannot change the requested subexpression.
    for old, new in ((b'''      uintptr_t subidx = elem->token.opr.idx;
      postorder (elem, mark_opt_subexp, (void *) subidx);''', SENDER),
                     (b'  Idx idx = (uintptr_t) extra;', RECEIVER)):
        if raw.count(old) != 1:
            raise ValueError('unexpected callback source')
        raw = raw.replace(old, new)
    if sha(raw) != spec['ported_sha256']:
        raise ValueError('unexpected port result')
    return {**files, MEMBER: raw}, spec
