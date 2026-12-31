"""TC205. Audit multibyte calls and the selected nano profile."""
import json
from pathlib import Path
import sys

from anka_nano_catalog import sources
from anka_nano_curses import ROOT, project, require, uncomment

FIXTURE = ROOT/'scripts/fixtures/mbconv/nano.json'


def inventory():
    recipe,files = sources()
    functions = {'mbstowcs','wctomb'}
    sites = project(recipe,files,functions,set(),set(),(),
                    r'ENABLE_UTF8',{})
    sites['checked'] = sorted(functions)
    sites['context'] = {}
    for unit, numbers in {
        'rcfile': (1379,1385,1406,1570,1571,1572,1573,1575,1577,1578,1579,1685),
        'winio': (1387,1411,1438,1455,1457,1459,1460,1461,1492,1494,1495,1498,1499,1501,1541,1579),
        'nano': (1863,1864)
    }.items():
        path = 'src/'+unit+'.c'
        lines = uncomment(files[path]).decode().splitlines()
        sites['context'][path] = {str(i):lines[i-1].strip() for i in numbers}
    sites['usage'] = {
        'mbstowcs': dict(guard='ENABLE_UTF8 and using_utf8',
            source='Borrowed NUL-terminated argument in the getline buffer',
            destination='NULL, count only, limit zero',
            failure='On (size_t)-1 report an invalid argument and continue'),
        'wctomb': dict(guard='ENABLE_UTF8 and using_utf8 and isxdigit(keycode)',
            source='Assembled long unicode, including INVALID_DIGIT (-77)',
            destination='Automatic char[MB_CUR_MAX], copied into six allocated ints',
            failure='-1 converts to size_t above MAXCHARLEN (4), clearing count before copy')
    }
    return sites


if __name__=='__main__':
    sites = inventory()
    require(sites==json.loads(FIXTURE.read_text()),'review nano mbconv sites')
    Path(sys.argv[1]).write_bytes(FIXTURE.read_bytes())
    print('TC205 active',dict(sites['calls']),'inactive',dict(sites['inactive']))
