"""TC191 nano error reporting inventory under the pinned target profile."""
import json
import os
from pathlib import Path
import re
import sys
from anka_nano_curses import project, ROOT, read_archive, limits, sha, require, uncomment

FIXTURE = ROOT/'scripts/fixtures/strerror/nano.json'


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
    api = set("""strerror strerror_r strerror_l strerrorname_np strerrordesc_np
                 perror error error_at_line warn warnx err errx regerror
                 ferror clearerr feof fprintf vfprintf snprintf vsnprintf
                 sprintf vsprintf printf vprintf fputs puts putc fputc""".split())
    data = set("""errno errnumber errornumber stderr EINTR EIO ENAMETOOLONG
                  ENOENT ENOSPC EPERM ERANGE""".split())
    data.update(re.findall(r'^#define (E[A-Z0-9]+) ',(ROOT/'userspace/include/errno.h').read_text(),re.M))
    switches = {}
    for name in ('fcntl','signal'):
        switches.update(re.findall(r'^#define (F_GETFL|F_SETFL|SIGSTOP|SIGKILL) (\d+)$',
                                  (ROOT/f'userspace/include/{name}.h').read_text(),re.M))
    sites = project(recipe,files,api,data,set(),(),
                    r'FORK|WAIT|PIPE|PWD_H|GETEUID|FCHMOD|FCHOWN|LIBMAGIC|HISTORIES|NANO_TINY|SPELLER|LINTER|FORMATTER',switches)
    lines = {p:uncomment(files[p]).decode().splitlines() for p in sites['members']}
    sites['references'] = {}
    for group in ('calls','data','inactive'):
        for refs in sites[group].values():
            for ref in refs:
                path, line = ref.split(':')
                sites['references'][ref] = lines[path][int(line)-1].strip()
    for group in ('calls','inactive'):
        sites[group+'_arguments'] = {
            ref:re.search(r'\bstrerror\s*\((\w+)\)',sites['references'][ref])[1]
            for ref in sites[group].get('strerror',[])}
    sites['consumers'] = {}
    for ref in sites['calls_arguments']:
        path, line = ref.split(':')
        for raw in reversed(lines[path][:int(line)]):
            match = re.search(r'\b(statusline|jot_error|warn_and_briefly_pause)\s*\(',raw)
            if match:
                sites['consumers'][ref] = match[1]
                break
            require(';' not in raw.split('strerror')[0], 'review consumer '+ref)
        require(ref in sites['consumers'], ref)
    sites['checked'] = sorted(api|data)
    return sites


if __name__ == '__main__':
    result = inventory()
    require(result == json.loads(FIXTURE.read_text()), 'review error reporting sites')
    Path(sys.argv[1]).write_bytes(FIXTURE.read_bytes())
    print('TC191 selected calls', {k:len(v) for k,v in result['calls'].items()})
