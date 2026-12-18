#!/usr/bin/env python3
"""Deterministic TC142 witness rendering. --check never writes files."""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def render(family, cases, hostile=False):
    lines = ['// TC142 generated from docs/UNIONS_LOCALE_CASES.json.',
             '// Hostile assertions must be explicitly disproved.' if hostile else
             '// Formal semantic witnesses; compiler/runtime conformance is separate.',
             'import "anka110_' + family + '_core.kleis"', '']
    names = set()
    if not cases:
        raise ValueError('empty witness family')
    for case in cases:
        name, expression = case['name'], case['assert']
        if name in names or not name or not expression:
            raise ValueError('duplicate/empty witness')
        names.add(name)
        lines.extend(['example ' + json.dumps(name) + ' {',
                      '    assert(' + ('¬(' + expression + ')' if hostile else expression) + ')',
                      '}', ''])
    return '\n'.join(lines).rstrip() + '\n'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    document = json.loads((ROOT / 'docs/UNIONS_LOCALE_CASES.json').read_text())
    for family, cases in document['families'].items():
        for hostile in (False, True):
            path = ROOT / 'theories' / ('anka110_' + family +
                    ('_false_witnesses' if hostile else '') + '.kleis')
            expected = render(family, cases, hostile)
            if args.check:
                if not path.exists() or path.read_text() != expected:
                    raise SystemExit('Stale generated witnesses: ' + str(path))
            else:
                path.write_text(expected)


if __name__ == '__main__':
    main()
