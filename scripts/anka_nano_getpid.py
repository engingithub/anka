"""TC190 nano process identity inventory under the pinned target profile."""
import json
import os
from pathlib import Path
import re
import sys
from anka_nano_curses import project, ROOT, read_archive, limits, sha, require, uncomment

FIXTURE = ROOT/'scripts/fixtures/getpid/nano.json'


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
    api = set("""getpid getppid gettid getpgid getpgrp getsid setsid setpgid
                 fork vfork wait waitpid kill killpg raise getuid geteuid getgid
                 getegid getgroups getlogin getpwuid gethostname getpwnam""".split())
    data = set("""pid_t uid_t gid_t pid_of_command pid_of_sender mypid thepid
                  pid_spell pid_sort pid_uniq lockpid pidstring SIGSTOP SIGKILL""".split())
    switches = {}
    for name in ('fcntl','signal'):
        switches.update(re.findall(r'^#define (F_GETFL|F_SETFL|SIGSTOP|SIGKILL) (\d+)$',
                                  (ROOT/f'userspace/include/{name}.h').read_text(),re.M))
    sites = project(recipe,files,api,data,set(),(),
                    r'FORK|WAIT|PIPE|PWD_H|GETEUID|SIGSTOP|SIGKILL|NANO_TINY',switches)
    lines = {p:uncomment(files[p]).decode().splitlines() for p in sites['members']}
    sites['references'] = {}
    for group in ('calls','data','inactive'):
        for refs in sites[group].values():
            for ref in refs:
                path, line = ref.split(':')
                sites['references'][ref] = lines[path][int(line)-1].strip()
    sites['checked'] = sorted(api|data)
    return sites


if __name__ == '__main__':
    result = inventory()
    require(result == json.loads(FIXTURE.read_text()), 'review process identity sites')
    Path(sys.argv[1]).write_bytes(FIXTURE.read_bytes())
    print('TC190 selected calls', result['calls'])
