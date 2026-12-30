"""TC189 nano termination inventory under the pinned target profile."""
import json
import os
from pathlib import Path
import re
import sys
from anka_nano_curses import project, ROOT, read_archive, limits, sha, require, uncomment

FIXTURE = ROOT/'scripts/fixtures/exit/nano.json'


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
    api = set('exit _exit _Exit quick_exit abort atexit at_quick_exit on_exit longjmp siglongjmp'.split())
    helpers = set('finish die do_exit emergency_save send_data'.split())
    switches = dict(re.findall(r'^#define (F_GETFL|F_SETFL) (\d+)$',
                               (ROOT/'userspace/include/fcntl.h').read_text(),re.M))
    sites = project(recipe, files, api|helpers, {'final_status','EXIT_SUCCESS','EXIT_FAILURE'},
                    set(), (), r'FORK|PIPE|WAITPID|SPELLER|FORMATTER|NANO_TINY|F_GETFL', switches)
    lines = {p:uncomment(files[p]).decode().splitlines() for p in sites['members']}
    def statement(site):
        path, number = site.split(':')
        return lines[path][int(number)-1].strip()
    sites['local'] = {}
    for name in sorted(helpers):
        refs = sites['calls'].pop(name, [])
        sites['local'][name] = {s:statement(s) for s in refs}
    for group in ('calls','inactive'):
        sites[group+'_status'] = {s:re.search(r'\bexit\(([^)]+)\)',statement(s))[1]
                                 for s in sites[group].get('exit',[])}
    sites['status_refs'] = {s:statement(s) for s in sites['data']['final_status']}
    sites['checked'] = sorted(api)
    return sites


if __name__ == '__main__':
    result = inventory()
    require(result == json.loads(FIXTURE.read_text()), 'review termination sites')
    Path(sys.argv[1]).write_bytes(FIXTURE.read_bytes())
    print('TC189 active exit sites', result['calls_status'])
