#!/usr/bin/env python3
"""Pin source evidence without extraction or compilation. Explicit local archives."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import tarfile

ROOT = Path(__file__).resolve().parents[1]
SELECTED = {
    'nano': ['src/chars.c', 'src/nano.c', 'src/winio.c', 'lib/regex_internal.h',
             'lib/regex_internal.c', 'lib/regcomp.c', 'lib/regexec.c',
             'lib/unictype/bitmap.h', 'lib/uniwidth/width.c', 'lib/uniwidth/width0.h',
             'lib/uniwidth/width2.h', 'lib/unicase/tolower.h', 'lib/unicase/toupper.h',
             'lib/unicase/simple-mapping.h', 'lib/locale.in.h', 'lib/nl_langinfo.c'],
    'gettext': ['gettext-runtime/intl/plural.c', 'gettext-runtime/intl/plural-exp.h',
                'gettext-runtime/intl/plural.y', 'gettext-runtime/intl/gnulib-lib/getlocalename_l-unsafe.c',
                'gettext-runtime/intl/gnulib-lib/localename-unsafe.c'],
    'libiconv': ['include/iconv.h.in', 'lib/loop_wchar.h', 'lib/iconv.c'],
}


def inventory(paths):
    lock = json.loads((ROOT / 'third_party/dependencies.lock.json').read_text())
    out = dict(schema=1, phase='TC142 formal-only source inventory',
               unicode_version='17.0.0', archives={}, files={}, occurrences={})
    for key, path in paths.items():
        spec = lock['archives'][key]
        if path.stat().st_size != spec['bytes']:
            raise ValueError('archive length mismatch: ' + key)
        raw = path.read_bytes()
        if hashlib.sha256(raw).hexdigest() != spec['sha256']:
            raise ValueError('archive SHA-256 mismatch: ' + key)
        out['archives'][key] = {k: spec[k] for k in ('archive', 'sha256', 'bytes', 'root')}
        with tarfile.open(path) as tar:
            selected = list(SELECTED[key])
            if key == 'nano':
                selected += ['lib/unictype/ctype_' + n + '.h' for n in
                             ('alnum', 'alpha', 'blank', 'cntrl', 'digit', 'graph',
                              'lower', 'print', 'punct', 'space', 'upper', 'xdigit')]
            for rel in selected:
                member = tar.getmember(spec['root'] + '/' + rel)
                if not member.isfile():
                    raise ValueError('source is not a regular member: ' + rel)
                data = tar.extractfile(member).read()
                source = data.decode('utf-8')
                versions = sorted(set(re.findall(r'for Unicode (\d+\.\d+\.\d+)', source)))
                if versions and versions != ['17.0.0']:
                    raise ValueError('Unicode table version mismatch: ' + rel)
                arrays = []
                for kind, name, size in re.findall(r'\b(int|short)\s+(level[123])\[(\d+(?:\s*<<\s*\d+)?)\]', source):
                    parts = size.split('<<')
                    count = int(parts[0]) << (int(parts[1]) if len(parts) == 2 else 0)
                    arrays.append(dict(field=name, type=kind, elements=count,
                                       target_storage_bytes=count * (2 if kind == 'short' else 8)))
                identity = key + '/' + rel
                out['files'][identity] = dict(sha256=hashlib.sha256(data).hexdigest(),
                    bytes=len(data), unicode_versions=versions, table_arrays=arrays)
                hits = []
                for line, text in enumerate(source.splitlines(), 1):
                    for token in re.findall(r'\b(union|isw\w+|tow\w+|is(?:alpha|alnum|blank|space|cntrl|graph|print|punct|digit|xdigit|lower|upper)|to(?:lower|upper)|setlocale|localeconv|nl_langinfo|mbrtowc|wcrtomb|mbsinit|wcwidth)\b', text):
                        hits.append(dict(line=line, token=token))
                if hits:
                    out['occurrences'][identity] = hits
    out['caveat'] = ('Lexical occurrences include comments/inactive branches; not an active dependency closure. '
                     'Array geometry uses the selected Anka integer model; not a successful AnkaCC build.')
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in SELECTED:
        parser.add_argument('--' + key + '-archive', type=Path, required=True)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    result = inventory({key: getattr(args, key + '_archive') for key in SELECTED})
    path = ROOT / 'docs/UNIONS_LOCALE_SOURCE_INVENTORY.json'
    text = json.dumps(result, indent=2, sort_keys=True) + '\n'
    if args.check:
        if path.read_text() != text:
            raise SystemExit('Source inventory differs: ' + str(path))
    else:
        path.write_text(text)
    print('Pinned %d source files; no compilation performed.' % len(result['files']))


if __name__ == '__main__':
    main()
