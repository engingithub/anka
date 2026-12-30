"""TC187 direct source inventory. Shared PP136 selection with TC186."""
import json
import os
from pathlib import Path
import re
import sys
from anka_nano_curses import project, ROOT, read_archive, limits, sha, require

FD = set("""open close read write fcntl fstat lseek dup dup2 pipe fpathconf fdopen
fileno fsync isatty mkstemp mkstemps futimens fchmod fchown tcgetattr tcsetattr
ioctl ftruncate pread pwrite select poll creat ttyname""".split())
RELATED = set("""access unlink rename stat lstat chmod chdir getcwd mkdir rmdir
opendir closedir readdir rewinddir fopen fclose fflush fread fwrite fork wait
waitpid execl execlp execvp""".split())
DATA = set("""STDIN_FILENO STDOUT_FILENO STDERR_FILENO _PC_PIPE_BUF ssize_t off_t
mode_t X_OK W_OK R_OK RW_FOR_ALL S_IRUSR S_IWUSR S_IRGRP S_IWGRP S_IROTH S_IWOTH""".split())
# In files.c both fileno sites are arguments to the empty fsync macro.
ERASED = dict(fsync='fsync', fileno='fsync',tcgetattr='tcgetattr',tcsetattr='tcsetattr')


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
    args = (recipe,files,FD|RELATED,DATA,set(),('O_','F_'),r'F_GETFL|F_SETFL|HAVE_(FORK|PIPE|WAITPID|PWD_H|GETEUID|FSYNC|FCHMOD|FCHOWN|TERMIOS_H)|__linux__')
    definitions=(ROOT/'userspace/include/fcntl.h').read_text()
    switches=dict(re.findall(r'^#define (F_GETFL|F_SETFL) (\d+)$',definitions,re.M))
    require(switches=={'F_GETFL':'1','F_SETFL':'2'}, 'descriptor commands')
    baseline = project(*args, {}, ERASED)
    result = project(*args, switches, ERASED)
    result['related'] = {k:result['calls'].pop(k) for k in sorted(RELATED & result['calls'].keys())}
    result['before_fcntl'] = {k:v for k,v in baseline['calls'].items() if k in FD}
    counts = dict(close=5,dup2=1,fcntl=2,fdopen=5,futimens=1,isatty=4,
                  mkstemp=1,mkstemps=1,open=5,read=1)
    require({k:len(v) for k,v in result['calls'].items()}==counts, 'review active descriptor calls')
    require(result['before_fcntl']=={k:v for k,v in result['calls'].items() if k!='fcntl'},
            'review baseline')
    require('src/files.c:1904' in result['related']['fflush'], 'keep outer-line flush')
    require(result['inactive']['fileno']==result['inactive']['fsync'], 'nested fsync arguments')
    result['headers'] = {name:[f'{p}:{i}' for p in result['members']
        for i,line in enumerate(files[p].decode().splitlines(),1)
        if re.match(r'\s*#\s*include\s*<'+re.escape(name)+'>',line)]
        for name in ('fcntl.h','unistd.h')}
    for key in ('before_fcntl','calls','data','related','inactive'):
        print(key, sum(map(len,result[key].values())), {k:len(v) for k,v in sorted(result[key].items())})
    return result


if __name__=='__main__':
    Path(sys.argv[1]).write_text(json.dumps(inventory(),indent=2,sort_keys=True)+'\n')
