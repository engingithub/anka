"""TC195 nano command identity inventory under the pinned target profile."""
import json
import os
from pathlib import Path
import re
import sys
from anka_nano_curses import project, ROOT, read_archive, limits, sha, require, uncomment

FIXTURE = ROOT/'scripts/fixtures/command-identity/nano.json'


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
    tokens = set('function func f func_from_key implant functionptrtype NULL'.split())
    sites = project(recipe,files,set(),tokens,set(),(),r'NANORC|HELP|BROWSER',switches)
    active = {ref for refs in sites['data'].values() for ref in refs}
    # f is a command only inside changes_something. Other f variables
    # include FILE pointers and pointers to command metadata.
    comparison = re.compile(r'\b((?:\w+->)?func|function|f|func_from_key\(\w+\))\s*'
                            r'(==|!=)\s*((?:\(functionptrtype\))?\w+(?:->func|\[v\])?)')
    groups = dict(casts=[],comparisons=[],direct_calls=[],indirect_calls=[],truth_tests=[],null_commands=[])
    for path in sites['members']:
        for n,line in enumerate(uncomment(files[path]).decode().splitlines(),1):
            clean = LITERAL.sub(' ',line)
            ref = f'{path}:{n}'
            def add(group,match):
                groups[group].append(dict(site=ref,active=ref in active,expression=match.group()))
            for match in comparison.finditer(clean):
                if match[1]=='f' and not (path=='src/nano.c' and 1396<=n<=1421):
                    continue
                add('comparisons',match)
            for match in re.finditer(r'\(\s*functionptrtype\s*\)\s*\w+',clean):
                add('casts',match)
            require(not re.search(r'\(\s*\w+\s*\(\s*\*\s*\)\s*\(',clean),ref)
            if path.endswith('.c') and not clean.startswith('void implant'):
                for match in re.finditer(r'\bimplant\(.*?\);',clean):
                    add('direct_calls',match)
            for match in re.finditer(r'\bfunction\(\);',clean):
                add('indirect_calls',match)
            for match in re.finditer(r'!function\b|\bfunction(?=\s*(?:&&|\|\|))',clean):
                if not re.search(r'(==|!=)\s*$',clean[:match.start()]):
                    add('truth_tests',match)
            if path=='src/prompt.c' and n in (449,468,594):
                require('NULL' in clean,ref)
                groups['null_commands'].append(dict(site=ref,active=ref in active,expression=clean.strip()))
    require(len(groups['casts'])==6 and all(x['active'] and
            x['expression']=='(functionptrtype)implant' for x in groups['casts']), 'cast inventory')
    return dict(archive=sites['archive'],config=sites['config'],members=sites['members'],
                switches=sites['switches'],**groups)


if __name__=='__main__':
    result=inventory()
    require(result==json.loads(FIXTURE.read_text()),'review command identity sites')
    Path(sys.argv[1]).write_bytes(FIXTURE.read_bytes())
    for k,v in result.items():
        if isinstance(v,list):
            print('TC195',k,sum(x['active'] for x in v),'selected of',len(v))
