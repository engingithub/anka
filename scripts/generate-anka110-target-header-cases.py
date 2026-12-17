#!/usr/bin/env python3
"""Materialize exact positive/hostile TH141 pairs. This does not prove them."""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / 'docs/TARGET_HEADERS_CASES.json'


def render(group, hostile=False):
    kind = 'hostile negations' if hostile else 'positive witnesses'
    lines = [f'// TH141: {len(group["cases"])} {kind}. No axioms.',
             f'import "{group["import"]}"', '']
    for case in group['cases']:
        expression = case['assertion']
        if hostile:
            expression = '¬(' + expression + ')'
        lines.extend(['// ' + case['purpose'], 'example "' + case['id'] + '" {',
                      '    assert(' + expression + ')', '}', ''])
    return '\n'.join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    data = json.loads(MANIFEST.read_text())
    errors = []
    for group in data['groups']:
        for hostile in (False, True):
            suffix = '_false_witnesses' if hostile else ''
            path = ROOT / 'theories' / (group['stem'] + suffix + '.kleis')
            expected = render(group, hostile)
            if args.check:
                if not path.exists() or path.read_text() != expected:
                    errors.append(str(path.relative_to(ROOT)))
            else:
                path.write_text(expected)
    if errors:
        parser.exit(1, 'Generated witness mismatch: ' + ', '.join(errors) + '\n')
    print('TH141 witness files match the case manifest.' if args.check else 'TH141 witness files generated.')


if __name__ == '__main__':
    main()
