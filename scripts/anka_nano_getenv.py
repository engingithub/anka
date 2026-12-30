"""TC192 nano environment inventory under the pinned target profile."""
import json
import os
from pathlib import Path
import re
import sys
from anka_nano_curses import project, ROOT, read_archive, limits, sha, require, uncomment

FIXTURE = ROOT/'scripts/fixtures/getenv/nano.json'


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
    api = set('getenv secure_getenv __secure_getenv putenv setenv unsetenv clearenv getenv_s'.split())
    data = {'environ','__environ','envp'}
    switches = {}
    for name in ('fcntl','signal'):
        switches.update(re.findall(r'^#define (F_GETFL|F_SETFL|SIGSTOP|SIGKILL) (\d+)$',
                                  (ROOT/f'userspace/include/{name}.h').read_text(),re.M))
    sites = project(recipe,files,api,data,set(),(),
                    r'FORK|PIPE|WAIT|PWD_H|GETEUID|NANO_TINY|DEBUG|COLOR|SPELLER|HISTORIES|NANORC',switches)
    lines = {p:uncomment(files[p]).decode().splitlines() for p in sites['members']}
    for group in ('calls','inactive'):
        entries = {}
        for function,refs in sites[group].items():
            for ref in refs:
                path, line = ref.split(':')
                raw = lines[path][int(line)-1].strip()
                arg = re.search(r'\b'+function+r'\s*\("([^"]*)"\)',raw)
                require(arg is not None, 'review dynamic environment use '+ref)
                entries[ref] = dict(function=function,argument=arg[1],source=raw)
        sites[group+'_arguments'] = entries
    sites['checked'] = sorted(api|data)
    return sites


if __name__ == '__main__':
    result = inventory()
    require(result == json.loads(FIXTURE.read_text()), 'review environment sites')
    Path(sys.argv[1]).write_bytes(FIXTURE.read_bytes())
    print('TC192 selected environment calls', result['calls_arguments'])
