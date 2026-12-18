#!/usr/bin/env python3
"""Render TC143 paired witnesses. --check is read-only and rejects stale files."""
import argparse
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
FAMILIES = ('compact_layout', 'compact_patches', 'compact_relocations',
            'compact_metadata', 'compact_linking', 'compact_resources',
            'compact_fixed_point', 'compact_publication')


def validate(document):
    if document.get('schema_version') != 1 or document.get('task') != 'TC143':
        raise ValueError('unsupported TC143 case schema')
    families = document.get('families')
    if not isinstance(families, dict) or set(families) != set(FAMILIES):
        raise ValueError('missing or unknown TC143 witness family')
    names = set()
    for family in FAMILIES:
        cases = families[family]
        if not isinstance(cases, list) or not cases:
            raise ValueError('empty witness family: ' + family)
        for case in cases:
            if not isinstance(case, dict) or set(case) != {'name', 'assert'}:
                raise ValueError('invalid witness fields')
            name, expression = case['name'], case['assert']
            if not isinstance(name, str) or not re.fullmatch(r'CE143-[A-Za-z0-9_-]+', name):
                raise ValueError('invalid witness name')
            if name in names or not isinstance(expression, str) or not expression.strip():
                raise ValueError('duplicate or empty witness')
            names.add(name)
    return families


def render(family, cases, hostile=False):
    lines = ['// TC143 generated from docs/COMPACT_EMISSION_CASES.json.',
             '// Every hostile assertion must be explicitly disproved.' if hostile else
             '// Formal contracts; compiler conformance and fixed-point execution are separate.',
             'import "anka110_' + family + '_core.kleis"', '']
    for case in cases:
        expression = case['assert']
        lines.extend(['example ' + json.dumps(case['name']) + ' {',
                      '    assert(' + ('¬(' + expression + ')' if hostile else expression) + ')',
                      '}', ''])
    return '\n'.join(lines).rstrip() + '\n'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    document = json.loads((ROOT / 'docs/COMPACT_EMISSION_CASES.json').read_text())
    families = validate(document)
    for family in FAMILIES:
        for hostile in (False, True):
            path = ROOT / 'theories' / ('anka110_' + family +
                    ('_false_witnesses' if hostile else '') + '.kleis')
            expected = render(family, families[family], hostile)
            if args.check:
                if not path.exists() or path.read_text() != expected:
                    raise SystemExit('Stale generated witnesses: ' + str(path))
            else:
                path.write_text(expected)


if __name__ == '__main__':
    main()
