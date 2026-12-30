"""TC193 nano signal inventory under the pinned target profile."""
import json
import os
from pathlib import Path
import re
import sys
from anka_nano_curses import project, ROOT, read_archive, limits, sha, require, uncomment

FIXTURE = ROOT/'scripts/fixtures/signals/nano.json'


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
    api = set('signal sigaction sigemptyset sigfillset sigaddset sigdelset sigismember sigprocmask sigpending sigsuspend sigwait sigwaitinfo sigtimedwait sigqueue sigaltstack siginterrupt kill killpg raise pthread_kill pthread_sigmask alarm pause'.split())
    data = set('sig_atomic_t sigset_t siginfo_t sa_handler sa_mask sa_flags sa_sigaction'.split())
    switches = {}
    for name in ('fcntl','signal'):
        switches.update(re.findall(r'^#define (F_GETFL|F_SETFL|SIG\w+|SA_\w+) (\d+)$',
                                   (ROOT/f'userspace/include/{name}.h').read_text(),re.M))
    sites = project(recipe,files,api,data,set(),('SIG','SA_'),
                    r'SIG|SA_',switches)
    # Distinguish struct tags from calls and "int signal" parameters.
    local = set('control_C_was_pressed the_window_resized resized_for_browser make_a_note install_handler_for_Ctrl_C restore_handler_for_Ctrl_C set_up_sigwinch_handler set_up_signal_handlers handle_sigwinch handle_hupterm handle_crash block_sigwinch enable_kb_interrupt disable_kb_interrupt suspend_nano continue_nano cancel_the_command'.split())
    tags = project(recipe,files,set(),local|{'sigaction'},set(),(),r'SIG',switches)
    sites['editor'] = {g:{k:v for k,v in tags[g].items() if k in local}
                       for g in ('data','inactive')}
    sites['includes'] = [f'{p}:{i}' for p in sites['members']
        for i,line in enumerate(uncomment(files[p]).decode().splitlines(),1)
        if re.match(r'\s*#\s*include\s*<signal.h>',line)]
    for group in ('data','inactive'):
        for ref in tags[group].get('sigaction',[]):
            if ref not in sites['calls']['sigaction']+sites['inactive'].get('sigaction',[]):
                sites[group]['struct sigaction'].append(ref)
    lines = {p:uncomment(files[p]).decode().splitlines() for p in sites['members']}
    for group in ('calls','data','inactive'):
        for refs in sites[group].values():
            for ref in refs:
                path, line = ref.split(':')
                sites.setdefault('references',{})[ref] = lines[path][int(line)-1].strip()
    sites['checked'] = sorted(api|data)
    return sites


if __name__ == '__main__':
    result = inventory()
    require(result == json.loads(FIXTURE.read_text()), 'review signal sites')
    Path(sys.argv[1]).write_bytes(FIXTURE.read_bytes())
    print('TC193 selected signal calls', result['calls'])
