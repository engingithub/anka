"""TC184 shared AnkaCC and linker cases, with ordinary authorized target headers."""
import json
import re
import struct
from types import SimpleNamespace

from anka_gettext_catalog import generate, policy
from anka_nls_header import API
from anka_preprocessing_native import Engine
from anka_regex_audit import Compilers, ROOT, limits
from test_anka110_c32_runtime import compile_pair, link, require
from test_anka110_main_entry import EntryChecks, symbols, word
from test_anka110_regex_index import boundaries

HEADERS = ('libintl.h', 'anka/messages.h', 'locale.h', 'anka/locale_types.h',
           'langinfo.h', 'errno.h', 'stddef.h')


def preprocess(pp, data, **kwargs):
    members = [(n, (ROOT/'userspace/include'/n).read_bytes()) for n in HEADERS]
    edges = []
    for req, raw in [('/main.c', data), *members]:
        for name in re.findall(rb'^\s*#include <([^>]+)>', raw, re.M):
            key = name.decode()
            edge = (req, 60, key, key)
            if key not in HEADERS:
                raise ValueError(key)
            if edge not in edges:
                edges.append(edge)
    return pp.run(data, members, bindings=edges, **kwargs)


FIX = ROOT/'scripts/fixtures/gettext'


def mo(lang, records, order='<', expression='n != 1', forms=2):
    meta = (f'Language: {lang}\nContent-Type: text/plain; charset=UTF-8\n'
            f'Plural-Forms: nplurals={forms}; plural=({expression});\n').encode()
    pairs = [(b'', meta)] + sorted(records.items())
    n = len(pairs)
    data = bytearray(struct.pack(order+'7I', 0x950412de, 0, n, 28, 28+8*n, 0, 0))
    data.extend(bytes(16*n))
    for col in (0, 1):
        for i, pair in enumerate(pairs):
            raw = pair[col]
            struct.pack_into(order+'II', data, 28+8*(i+col*n), len(raw), len(data))
            data.extend(raw+b'\0')
    return bytes(data)


def fixtures():
    return [
        ('messages', mo('tr', {b'Search': b'Ara', b'Exit': 'Çık'.encode(), b'Open': b'Basla',
                               b'menu\x04Open': b'Ac', b'file\0files': b'dosya\0dosyalar'})),
        ('messages', mo('fr', {b'Search': b'Chercher', b'file\0files': b'fichier\0fichiers'}, '>', 'n >= 2')),
        ('editor', mo('fr', {b'Search': b'Rechercher'}, expression='n > 1')),
    ]


def check_catalogs():
    catalogs = fixtures()
    source, receipt = generate(catalogs)
    require(source == (FIX/'catalogs.c').read_bytes(), 'fixture drift')
    print('Catalog receipt', json.dumps(receipt, sort_keys=True))
    raw = catalogs[0][1]

    def refused(label, items, selected=None):
        try:
            generate(items, selected)
        except ValueError as exc:
            print('refused', label, str(exc))
            return
        raise AssertionError(label)

    def edit(at, val):
        return raw[:at]+struct.pack('<I', val)+raw[at+4:]

    for name, bad in [('magic', edit(0, 0)), ('version', edit(4, 1)), ('short', raw[:27]),
                      ('key table', edit(12, 0xffffffff)), ('overlap', edit(16, 28)),
                      ('hash table', edit(20, 0xffffffff)), ('extent', edit(28, 0xffffffff)),
                      ('offset', edit(32, len(raw))), ('terminator', raw[:-1]+b'x'),
                      ('UTF-8', raw.replace(b'Ara', b'A\xffa')), ('encoding', raw.replace(b'UTF-8', b'ASCII')),
                      ('duplicate', raw.replace(b'Open\0Search', b'Exit\0Search')),
                      ('bad order', raw.replace(b'Search', b'AAAAAA')),
                      ('plural injection', mo('fr', {}, expression='n / 0')),
                      ('arity', mo('fr', {b'one\0many': b'un'}))]:
        refused(name, [('messages', bad)])
    refused('domain', [('../x', raw)])
    refused('selector', [catalogs[0], catalogs[0]])
    # Each input has one descriptor per key and translation. Charge bytes
    # on every visit, even when multiple descriptors share backing.
    n = sum(struct.unpack_from('<I' if b[0] == 222 else '>I', b, 8)[0] for _, b in catalogs)
    exact = dict(policy(), catalogs=len(catalogs), records=n, source_bytes=len(source),
                 input_bytes=sum(len(b) for _, b in catalogs),
                 decoded_bytes=sum(len(b)-28 for _, b in catalogs)-16*n)
    require(generate(catalogs, exact)[0] == source, 'exact limits')
    for key in exact.keys()-{'version'}:
        refused(key+' one short', catalogs, dict(exact, **{key: exact[key]-1}))
    print('exact budgets', exact)


def native(pp, cc, ld):
    check_catalogs()
    lib = {}
    for key, path in [('runtime', ROOT/'userspace/lib/gettext.c'), ('catalogs', FIX/'catalogs.c'),
                      ('locale', ROOT/'userspace/lib/locale.c'), ('errno', ROOT/'userspace/lib/errno.c')]:
        raw = path.read_bytes()
        r = preprocess(pp, raw)
        require(not r.status, (path, r.status))
        lib[key] = compile_pair(cc, r.output, key)[0]
        if key == 'runtime':
            selected = SimpleNamespace(run=lambda data, **kw: preprocess(pp, data, **kw))
            boundaries(selected, cc, raw, r.output, lib[key])
    image = lib['runtime']
    defs = {name for name, at in symbols(image).items() if word(image, at+72) == 1}
    require(defs == {'libintl_'+name for name, _ in API} | {'anka_message_language'}, defs)
    for _, raw in fixtures():
        require(raw in lib['catalogs'], 'lost catalog octets')
    cases = {'consumer': ['runtime','catalogs','locale','errno'],
             'selection': ['runtime','catalogs','locale','errno'],
             'readonly': ['runtime','catalogs','locale','errno'],
             'unterminated': ['runtime','catalogs','errno'],
             'expired': ['runtime','catalogs','errno']}
    for label, names in cases.items():
        r = preprocess(pp, (FIX/(label+'.c')).read_bytes())
        require(not r.status, (label, r.status))
        app = compile_pair(cc, r.output, label)[0]
        modules = [app]+[lib[n] for n in names]
        link(ld, modules, label)
        if label == 'consumer':
            for name in ('runtime', 'catalogs'):
                status, _, _, out = ld.link([app]+[lib[k] for k in names if k != name], 3)
                require(status == 4 and not out, (name, status))
    print('TC184 native checks passed')


if __name__ == '__main__':
    pp = Engine()
    try:
        cc = Compilers(limits())
        try:
            EntryChecks.setUpClass()
            native(pp, cc, EntryChecks('test_output_capacity_and_unresolved_import_fail_before_output'))
        finally:
            EntryChecks.doClassCleanups()
            cc.close()
    finally:
        pp.close()
