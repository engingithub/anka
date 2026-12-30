"""Explicit TC185 parser-token variant layered on the TC179 index port."""
import json

from anka_regex_audit import ROOT, sha
from anka_regex_index import MEMBER, protected_index_sources

DECL = b'  re_token_t current_token;'
INIT = b'  re_token_t current_token = { .type = END_OF_RE };'


def initialized_token_sources(files, recipe):
    indexed, parent = protected_index_sources(files, recipe)
    spec = json.loads((ROOT/'third_party/gnu-regex/token-port.json').read_bytes())
    source = indexed[MEMBER]
    if source.count(DECL) != 1:
        raise ValueError('unexpected parser token declaration')
    # As in create_tree, use a typed initializer. This initializes the
    # selected union alternative and every flag before the first scan.
    result = source.replace(DECL, INIT)
    expected = dict(package='gnu-regex', variant='protected-index-initialized-token',
                    revision=1, member=MEMBER, archive_sha256=parent['archive_sha256'],
                    parent_variant=parent['variant'], parent_sha256=sha(source),
                    ported_sha256=sha(result))
    if spec != expected:
        raise ValueError('unexpected parser-token port identity')
    return {**indexed, MEMBER: result}, spec
