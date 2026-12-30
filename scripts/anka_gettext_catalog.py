"""Admit UTF-8 GNU MO files into a sealed, explicitly selected application.

Usage: python3 scripts/anka_gettext_catalog.py -o pack.c nano=tr.mo nano=fr.mo
Link pack.c with userspace/lib/gettext.c and errno.c. First language is the
default for C.UTF-8 messages. No host environment or runtime path lookup.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import struct
import tempfile

ROOT = Path(__file__).resolve().parents[1]
FIELDS = {'catalogs', 'input_bytes', 'decoded_bytes', 'records', 'source_bytes'}
# Grammar allowlist, never eval or interpolate catalog text as C syntax.
RULES = {
    (1, '0'): 0,
    (2, 'n!=1'): 1,
    (2, 'n>1'): 2,
    (2, 'n>=2'): 2,
    (3, 'n%10==1&&n%100!=11?0:n%10>=2&&n%10<=4&&(n%100<12||n%100>14)?1:2'): 3,
    (3, 'n==1?0:n%10>=2&&n%10<=4&&(n%100<10||n%100>=20)?1:2'): 4,
}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def policy():
    path = Path(os.environ.get('ANKA_GETTEXT_CONFIG', ROOT/'config/gettext-catalogs.json'))
    p = json.loads(path.read_bytes())
    require(set(p) == FIELDS | {'version'} and p['version'] == 1 and
            all(type(v) is int and 0 < v <= (1 << 63)-1 for v in p.values()), 'catalog policy')
    return p


def metadata(raw):
    fields = {}
    for line in raw.decode('utf-8').splitlines():
        key, sep, value = line.partition(':')
        key = key.lower()
        if key in ('content-type', 'plural-forms', 'language'):
            require(sep and key not in fields, 'ambiguous metadata')
            fields[key] = value.strip()
    require(re.fullmatch(r'text/plain;\s*charset=UTF-8', fields.get('content-type', ''), re.I),
            'expected UTF-8 catalog')
    lang = fields.get('language', '')
    require(re.fullmatch(r'[A-Za-z][A-Za-z0-9_@.-]*', lang) and lang not in ('C', 'POSIX'),
            'explicit language required')
    match = re.fullmatch(r'nplurals\s*=\s*([123])\s*;\s*plural\s*=\s*([^;]+);?',
                         fields.get('plural-forms', ''))
    require(match, 'plural metadata')
    count = int(match[1])
    expr = match[2].strip()
    if expr.startswith('(') and expr.endswith(')'):
        expr = expr[1:-1]
    require(not re.search(r'\d\s+\d|[<>=!&|]\s+[=&|]', expr), 'split token')
    rule = RULES.get((count, re.sub(r'\s+', '', expr)))
    require(rule is not None, 'unsupported plural expression')
    return lang, count, rule


def admit(data, remaining):
    require(28 <= len(data) <= remaining['input_bytes'], 'input_bytes')
    remaining['input_bytes'] -= len(data)
    order = {bytes.fromhex('de120495'): '<', bytes.fromhex('950412de'): '>'}.get(data[:4])
    require(order, 'MO magic')
    _, rev, n, keys, values, hashes, table = struct.unpack_from(order+'7I', data)
    require(rev == 0 and 0 < n <= remaining['records'], 'revision or records')
    remaining['records'] -= n
    end = 28
    for offset, size in sorted([(keys, n*8), (values, n*8)] +
                               ([(table, hashes*4)] if hashes else [])):
        require(end <= offset <= len(data)-size, 'overlapping or truncated table')
        end = offset+size
    for i in range(hashes):
        require(struct.unpack_from(order+'I', data, table+4*i)[0] <= n, 'invalid hash index')

    def entry(base, index):
        size, at = struct.unpack_from(order+'II', data, base+8*index)
        require(end <= at < len(data)-size and data[at+size] == 0, 'descriptor or terminator')
        require(size+1 <= remaining['decoded_bytes'], 'decoded_bytes')
        remaining['decoded_bytes'] -= size+1
        raw = data[at:at+size]
        raw.decode('utf-8', 'strict')
        return raw

    require(entry(keys, 0) == b'', 'missing metadata')
    header = entry(values, 0)
    require(b'\0' not in header, 'metadata NUL')
    lang, forms, rule = metadata(header)
    previous = b''
    for i in range(1, n):
        original = entry(keys, i)
        key, sep, plural = original.partition(b'\0')
        require(key > previous and (not sep or (plural and b'\0' not in plural)),
                'duplicate, unordered or malformed key')
        previous = key
        translation = entry(values, i)
        require(translation.count(b'\0') == (forms-1 if sep else 0), 'wrong translation arity')
    return lang, rule, n


def generate(catalogs, selected=None):
    limits = policy() if selected is None else selected
    remaining = dict(limits)
    require(0 < len(catalogs) <= limits['catalogs'], 'catalogs')
    seen = set()
    rows = []
    receipt = []
    for domain, data in catalogs:
        require(re.fullmatch(r'[a-zA-Z0-9_][a-zA-Z0-9_.-]*', domain), 'domain')
        lang, rule, n = admit(data, remaining)
        require((domain, lang) not in seen, 'duplicate selection')
        seen.add((domain, lang))
        rows.append((data, domain.encode(), lang.encode(), len(data), rule))
        receipt.append(dict(domain=domain, language=lang, records=n, rule=rule, bytes=len(data),
                            sha256=hashlib.sha256(data).hexdigest()))
    out = bytearray()

    def put(text):
        require(len(text) <= remaining['source_bytes'], 'source_bytes')
        remaining['source_bytes'] -= len(text)
        out.extend(text.encode('ascii'))

    put('/* Generated from validated MO resources by anka_gettext_catalog.py. */\n')
    put('int __anka_mo_count(void){return %d;}\n' % len(rows))
    for field, name in enumerate(('data', 'domain', 'language', 'size', 'rule')):
        put(('char *' if field < 3 else 'int ')+'__anka_mo_'+name+'(int i){\n')
        for i, row in enumerate(rows):
            value = row[field]
            put('if(i==%d)return ' % i)
            if isinstance(value, bytes):
                require(4*len(value)+2 <= remaining['source_bytes'], 'source_bytes')
                put('"'+''.join('\\%03o' % b for b in value)+'"')
            else:
                put(str(value))
            put(';\n')
        put('return 0;}\n')
    return bytes(out), dict(catalogs=receipt, policy=limits,
                            source_sha256=hashlib.sha256(out).hexdigest())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('-o', '--output', required=True, type=Path)
    parser.add_argument('catalog', nargs='+', metavar='DOMAIN=FILE.mo')
    args = parser.parse_args()
    selected = policy()
    require(len(args.catalog) <= selected['catalogs'], 'catalogs')
    left = selected['input_bytes']
    catalogs = []
    for arg in args.catalog:
        domain, sep, path = arg.partition('=')
        require(sep and Path(path).is_file(), 'expected DOMAIN=FILE.mo')
        require(Path(path).resolve() != args.output.resolve(), 'output aliases input')
        with open(path, 'rb') as f:
            size = os.fstat(f.fileno()).st_size
            require(size <= left, 'input_bytes')
            data = f.read(size)
            require(len(data) == size and not f.read(1), 'catalog size changed')
        require(len(data) <= left, 'input_bytes')
        left -= len(data)
        catalogs.append((domain, data))
    source, receipt = generate(catalogs, selected)
    with tempfile.NamedTemporaryFile(dir=args.output.parent, delete=False) as tmp:
        try:
            tmp.write(source)
            tmp.close()
            os.replace(tmp.name, args.output)
        finally:
            Path(tmp.name).unlink(missing_ok=True)
    print(json.dumps(receipt, indent=2))


if __name__ == '__main__':
    main()
