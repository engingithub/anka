#!/usr/bin/env python3
"""Reproducible lexical string-call inventory, not a preprocessed call graph.

All conditional branches in nano's src/*.c and src/*.h are included. Comments,
quoted data and preprocessing directives are masked without moving source lines.
Declarations/definitions are recorded separately. Bundled support code is not
silently counted as a direct nano call; its build selection needs a later audit.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re

CATALOG = {
    'byte_strings': 'strlen strnlen strcmp strncmp strcpy strncpy strcat strncat strchr strrchr strstr strspn strcspn strpbrk strtok strdup strndup',
    'byte_memory': 'memcpy memmove memset memcmp memchr memccpy memset_explicit',
    'extensions': 'strcasecmp strncasecmp strcasestr strtok_r strsep strlcpy strlcat stpcpy stpncpy mempcpy memrchr memmem explicit_bzero',
    'locale_errors': 'strcoll strxfrm strerror strerror_r strerror_l setlocale localeconv nl_langinfo gettext ngettext bindtextdomain textdomain',
    'multibyte_wide': 'mblen mbtowc wctomb mbrlen mbrtowc wcrtomb mbsinit mbstowcs wcstombs mbsrtowcs wcsrtombs wcslen wcsnlen wcscmp wcsncmp wcscpy wcsncpy wcscat wcsncat wcschr wcsrchr wcsstr wcspbrk wcsspn wcscspn wcstok wmemcpy wmemmove wmemset wmemcmp wmemchr wcwidth wcswidth iswalnum iswalpha iswblank iswcntrl iswdigit iswgraph iswlower iswprint iswpunct iswspace iswupper iswxdigit towlower towupper',
    'character_classification': 'isalnum isalpha isascii isblank iscntrl isdigit isgraph islower isprint ispunct isspace isupper isxdigit tolower toupper',
    'formatting_conversion': 'printf fprintf sprintf snprintf vprintf vfprintf vsprintf vsnprintf asprintf vasprintf scanf fscanf sscanf vscanf vfscanf vsscanf atoi atol atoll strtol strtoul strtoll strtoull strtoimax strtoumax strtof strtod strtold',
    'allocation_dependency': 'malloc calloc realloc free nmalloc nrealloc',
    'nano_helpers': 'copy_of measured_copy mallocstrcpy free_and_assign mbtowide char_length mbstrlen collect_char advance_over step_left step_right mbstrcasecmp mbstrncasecmp mbstrcasestr revstrstr revstrcasestr mbrevstrcasestr mbstrchr mbstrpbrk mbrevstrpbrk has_blank_char white_string strip_leading_blanks_from is_alpha_char is_alnum_char is_blank_char is_cntrl_char is_punct_char is_word_char is_doublewidth is_zerowidth',
}
FAMILIES = {name: family for family, names in CATALOG.items() for name in names.split()}


def mask_non_code(source):
    """Replace non-code with spaces, preserving every character position."""
    out = list(source)
    def blank(a, b):
        for n in range(a, b):
            if out[n] not in '\r\n':
                out[n] = ' '
    i = 0
    while i < len(source):
        start = i
        if source.startswith('//', i):
            i = source.find('\n', i)
            if i < 0:
                i = len(source)
            blank(start, i)
        elif source.startswith('/*', i):
            end = source.find('*/', i + 2)
            if end < 0:
                raise ValueError('unterminated C comment')
            i = end + 2
            blank(start, i)
        elif source[i] in '\"\'':
            quote = source[i]
            i += 1
            while i < len(source):
                if source[i] == '\\':
                    i += 2
                elif source[i] == quote:
                    i += 1
                    break
                else:
                    i += 1
            else:
                raise ValueError('unterminated C quotation')
            blank(start, min(i, len(source)))
        else:
            i += 1
    # Directive bodies and continuation lines are not ordinary call sites.
    position = 0
    continued = False
    for line in source.splitlines(keepends=True):
        masked = ''.join(out[position:position + len(line)])
        directive = continued or masked.lstrip().startswith('#')
        if directive:
            blank(position, position + len(line))
        continued = directive and line.rstrip('\r\n').endswith('\\')
        position += len(line)
    return ''.join(out)


def sites(source):
    code = mask_non_code(source)
    tokens = list(re.finditer(r'[A-Za-z_][A-Za-z_0-9]*|[^\s]', code))
    depth = 0
    statement_start = 0
    for i, token in enumerate(tokens):
        word = token.group()
        if word == '{':
            depth += 1
        elif word == '}':
            depth -= 1
            statement_start = token.end()
        elif word == ';':
            statement_start = token.end()
        if word not in FAMILIES or i + 1 == len(tokens) or tokens[i + 1].group() != '(':
            continue
        nesting = 1
        j = i + 2
        while j < len(tokens) and nesting:
            nesting += (tokens[j].group() == '(') - (tokens[j].group() == ')')
            j += 1
        if nesting:
            raise ValueError('unbalanced call/declaration parentheses')
        after = tokens[j].group() if j < len(tokens) else ''
        prefix = code[statement_start:token.start()]
        kind = ('definition' if depth == 0 and after == '{' else
                'declaration' if depth == 0 and after == ';' and '=' not in prefix else 'call')
        line = code.count('\n', 0, token.start()) + 1
        column = token.start() - code.rfind('\n', 0, token.start())
        yield word, kind, line, column


def inventory(root):
    files = sorted(list((root / 'src').glob('*.c')) + list((root / 'src').glob('*.h')))
    if not files:
        raise ValueError('expected nano src/*.c and src/*.h')
    found = {name: {'family': family, 'calls': [], 'declarations': [], 'definitions': []}
             for name, family in sorted(FAMILIES.items())}
    hashes = {}
    tree = hashlib.sha256()
    for path in files:
        rel = path.relative_to(root).as_posix()
        data = path.read_bytes()
        digest = hashlib.sha256(data).hexdigest()
        hashes[rel] = digest
        tree.update(rel.encode() + b'\0' + bytes.fromhex(digest))
        for name, kind, line, column in sites(data.decode('utf-8')):
            found[name][kind + 's'].append({'file': rel, 'line': line, 'column': column})
    return {'schema': 1, 'scope': 'unpreprocessed src/*.c and src/*.h; all conditional branches',
            'limitations': ['lexical inventory, not a configured build or call graph',
                            'macro bodies, macro expansion and indirect calls are not enumerated',
                            'bundled lib/ support and external dependencies need separate build selection'],
            'source_tree_sha256': tree.hexdigest(), 'source_files': hashes, 'functions': found}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--nano', type=Path, required=True)
    output = parser.add_mutually_exclusive_group()
    output.add_argument('--output', type=Path)
    output.add_argument('--check', type=Path)
    args = parser.parse_args()
    try:
        result = inventory(args.nano)
        if args.check:
            if result != json.loads(args.check.read_text()):
                raise ValueError('inventory differs from recorded source/functions/sites')
            print('PASS: exact nano source inventory matches')
        else:
            text = json.dumps(result, indent=2, sort_keys=True) + '\n'
            if args.output:
                args.output.write_text(text)
            else:
                print(text, end='')
    except (OSError, UnicodeError, ValueError) as error:
        parser.exit(1, f'Inventory refused: {error}\n')


if __name__ == '__main__':
    main()
