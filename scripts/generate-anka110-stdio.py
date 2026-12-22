#!/usr/bin/env python3
"""Render TC145 paired witnesses; --check is read-only and fails on stale output."""
import argparse
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
FAMILIES = ('stdio_resources', 'stdio_streams', 'stdio_transfers', 'stdio_buffers',
            'format_syntax', 'format_arguments', 'format_output', 'format_unicode', 'format_plans',
            'stdio_publication')


def validate(document):
    if document.get('schema_version') != 1 or document.get('task') != 'TC145':
        raise ValueError('unsupported TC145 witness schema')
    families = document.get('families')
    if not isinstance(families, dict) or set(families) != set(FAMILIES):
        raise ValueError('missing or unknown witness family')
    names = set()
    for family in FAMILIES:
        rows = families[family]
        if not isinstance(rows, list) or not rows:
            raise ValueError('empty family: ' + family)
        for row in rows:
            if not isinstance(row, dict) or set(row) != {'name', 'assert'}:
                raise ValueError('invalid witness fields')
            name, expression = row['name'], row['assert']
            if not isinstance(name, str) or not re.fullmatch(r'IO145-[A-Za-z0-9_-]+', name):
                raise ValueError('invalid witness name')
            if name in names or not isinstance(expression, str) or not expression.strip():
                raise ValueError('duplicate or empty witness')
            names.add(name)
    return families


def render(family, rows, hostile=False):
    lines = ['// TC145 generated from docs/STDIO_FORMATTING_CASES.json.',
             '// Hostile assertions require explicit Z3 disproof; unknown is failure.' if hostile else
             '// Formal contracts; implementation, linking and guest acceptance are separate.',
             'import "anka110_' + family + '_core.kleis"', '']
    for row in rows:
        expr = row['assert']
        lines.extend(['example ' + json.dumps(row['name']) + ' {',
                      '    assert(' + ('¬(' + expr + ')' if hostile else expr) + ')', '}', ''])
    return '\n'.join(lines).rstrip() + '\n'


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--check', action='store_true')
    args = p.parse_args()
    families = validate(json.loads((ROOT / 'docs/STDIO_FORMATTING_CASES.json').read_text()))
    for family in FAMILIES:
        for hostile in (False, True):
            path = ROOT / 'theories' / ('anka110_' + family + ('_false_witnesses' if hostile else '') + '.kleis')
            content = render(family, families[family], hostile)
            if args.check:
                if not path.is_file() or path.read_text() != content:
                    raise SystemExit('Stale witnesses: ' + str(path))
            else:
                path.write_text(content)


if __name__ == '__main__':
    main()
