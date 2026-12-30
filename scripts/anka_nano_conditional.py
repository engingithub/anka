"""TC194 nano conditional callable inventory under the pinned target profile."""
import json
import os
from pathlib import Path
import re
import sys
from anka_nano_curses import project, ROOT, read_archive, limits, sha, require, uncomment

FIXTURE = ROOT/'scripts/fixtures/callable-conditional/nano.json'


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
    sites = project(recipe,files,set(),{'func','fclose','fflush'},set(),(),r'FORK|NANO_TINY',switches)
    # Keep every lexical conditional location for review, including nested
    # operators, macro definitions and inactive branches. Source hashes pin
    # the review of the remaining (non-callable) arms.
    operators = {}
    selected = {}
    for path in sites['members']:
        for n,line in enumerate(uncomment(files[path]).decode().splitlines(),1):
            clean = LITERAL.sub(' ',line)
            if '?' not in clean:
                continue
            ref = f'{path}:{n}'
            operators[ref] = clean.count('?')
            if re.search(r'\?\s*(sc|shortcut)->func\s*:\s*NULL',clean):
                token,signature = 'func','void (*)(void)'
            elif re.search(r'\?\s*fclose\s*:\s*fflush',clean):
                token,signature = 'fclose','int (*)(FILE *)'
                require(ref in sites['data']['fflush'],ref)
            else:
                continue
            require(ref in sites['data'][token],ref)
            selected[ref] = dict(source=line.strip(), signature=signature)
    require(len(selected)==5,'review nano callable arms')
    return dict(archive=sites['archive'],config=sites['config'],members=sites['members'],
                switches=sites['switches'],operators=operators,selected=selected)


if __name__=='__main__':
    result = inventory()
    require(result==json.loads(FIXTURE.read_text()),'review conditional expressions')
    Path(sys.argv[1]).write_bytes(FIXTURE.read_bytes())
    print('TC194 active callable sites',result['selected'])
