"""TC197 nano sizeof array bound inventory under the pinned target profile."""
import json
import os
from pathlib import Path
import re
import sys
from anka_nano_curses import project, ROOT, read_archive, limits, sha, require, uncomment

FIXTURE = ROOT/'scripts/fixtures/array-bounds/nano.json'


def inventory():
    lock = json.loads((ROOT/'third_party/dependencies.lock.json').read_bytes())
    package = lock['packages']['gnu-regex']
    raw = (ROOT/package['build_recipe']).read_bytes()
    require(sha(raw)==package['build_recipe_sha256'], 'recipe')
    pin = lock['archives']['nano']
    archive = ROOT/'third_party/distfiles'/pin['archive']
    if not archive.exists():
        archive = Path.home()/'Downloads'/pin['archive']
    files = read_archive(Path(os.environ.get('ANKA_NANO_ARCHIVE',archive)),pin,limits())
    recipe = json.loads(raw)
    from anka_nano_curses import LITERAL
    switches = {}
    for name in ('fcntl','signal'):
        switches.update(re.findall(r'^#define (F_GETFL|F_SETFL|SIG\w+|SA_\w+) (\d+)$',
                                   (ROOT/f'userspace/include/{name}.h').read_text(),re.M))
    sites = project(recipe,files,set(),{'flags'},set(),(),r'FORK|NANO_TINY',switches)
    selected = {}
    for path in sites['members']:
        lines = uncomment(files[path]).decode().splitlines()
        for n,line in enumerate(lines,1):
            clean = LITERAL.sub(' ',line)
            if not re.search(r'\[\s*sizeof\b|unsigned\s+flags\[',clean):
                continue
            ref = f'{path}:{n}'
            selected[ref] = dict(source=line.strip(),active=ref in sites['data']['flags'])
    return dict(archive=sites['archive'],config=sites['config'],members=sites['members'],
                switches=sites['switches'],selected=selected)


if __name__=='__main__':
    result = inventory()
    require(result==json.loads(FIXTURE.read_text()),'review bounds expressions')
    Path(sys.argv[1]).write_bytes(FIXTURE.read_bytes())
    print('TC197 array sites',result['selected'])
