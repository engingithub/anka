"""Inventory direct source references, retaining file, line and multiplicity.

Project only preprocessor directives and line markers through PP136. This
isolates feature selection from unrelated missing headers. Never compile the
projection. Actual translation units use the separate unmodified source audit.
"""
import json
import os
import subprocess
import sys
import tempfile
import re
from collections import defaultdict
from pathlib import Path
from anka_nano_target import ROOT, header, load_profile
from anka_preprocessing_native import Engine
from anka_regex_audit import sha, uncomment, limits, read_archive, Compilers, make_bundle
from test_anka110_c32_runtime import require

FUNCTIONS = set("""beep curs_set define_key delwin doupdate endwin getmouse
halfdelay has_colors init_pair initscr isendwin key_defined keypad mouseinterval
mousemask mvwaddch mvwaddnstr mvwaddstr mvwprintw napms newwin nodelay noecho
nonl raw refresh scrollok set_escdelay start_color tgetstr tigetstr typeahead
ungetch use_default_colors waddch waddnstr waddstr wattroff wattron wclrtoeol
wenclose wgetch wmouse_trafo wmove wnoutrefresh wprintw wredrawln wrefresh wscrl""".split())
DATA = set("""WINDOW MEVENT TRUE FALSE ERR OK LINES COLS COLORS ALL_MOUSE_EVENTS
A_BOLD A_NORMAL A_REVERSE A_ITALIC KEY_F COLOR_PAIR""".split())
LOCAL = {'KEY_COMBO', 'KEY_FRESH', 'KEY_CENTER'}
OPTIONAL = 'KEY_SR KEY_SUP KEY_SF KEY_SDOWN KEY_SHOME KEY_SEND KEY_EOL KEY_SPREVIOUS KEY_SNEXT KEY_RESIZE A_ITALIC'.split()
TOKEN = re.compile(r"\b[A-Za-z_]\w*\b")
LITERAL = re.compile(r"""'(?:\\.|[^'\\])*'|"(?:\\.|[^"\\])*" """ .strip())


def project(recipe, files, functions, data, local, prefixes, guard, extra, erased=()):
    profile = load_profile(ROOT/'config/nano-target.json')
    units = [u['file'] for u in recipe['nano_header_probe_units']]
    require(len(units) == len(set(units)) == 16, 'nano unit selection')
    for u in recipe['nano_header_probe_units']:
        require(sha(files[u['file']]) == u['sha256'], u['file'])
    # Include the two shared headers once. Track disabled references separately.
    names = ['src/definitions.h', 'src/prototypes.h'] + units
    guards = {}
    markers = {}
    projected = {}
    for path in names:
        lines = []
        continued = False
        for line, raw in enumerate(uncomment(files[path]).decode().splitlines(), 1):
            directive = raw.lstrip().startswith('#') or continued
            continued = directive and raw.rstrip().endswith('\\')
            if re.match(r'\s*#\s*include\b', raw):
                lines.append(raw if re.search(r'"(prototypes|definitions)\.h"', raw) else '')
                continue
            if directive:
                if re.match(r'\s*#\s*(if|elif)', raw) and re.search(
                        guard, raw):
                    guards[f'{path}:{line}'] = raw.strip()
                lines.append(raw)
                if not re.match(r'\s*#\s*define\b', raw):
                    continue
            if erased and directive:
                continue
            clean = LITERAL.sub(' ', raw)
            for t in TOKEN.finditer(clean):
                k = t.group()
                if k in local:
                    continue
                if k in functions and not clean[t.end():].lstrip().startswith('('):
                    continue
                if k in functions or k in data or k.startswith(prefixes):
                    if continued:
                        raise ValueError((path, line, 'review continued definition'))
                    marker = 'tc186site%d' % len(markers)
                    markers[marker] = (k, path, line)
                    # Keep earlier calls on the same line (e.g. fflush
                    # before fsync) when a local macro erases its arguments.
                    suppress = None
                    for function in erased:
                        for call in re.finditer(r'\b'+function+r'\s*\(',clean):
                            if call.start()>t.start():
                                break
                            depth=0
                            for pos in range(call.end()-1,len(clean)):
                                depth+=(clean[pos]=='(')-(clean[pos]==')')
                                if depth==0:
                                    break
                            if depth:
                                raise ValueError((path,line,'review multiline macro'))
                            if t.start()<=pos:
                                suppress=erased[function]
                    if suppress:
                        lines.extend(['#ifndef '+suppress, marker, '#endif'])
                    else:
                        lines.append(marker)
        projected[path] = ('\n'.join(lines)+'\n').encode()
    active = set()
    engine = Engine()
    try:
        switches = dict(profile['predefines'])
        for file in ('curses.h', 'signal.h'):
            definitions = (ROOT/'userspace/include'/file).read_text()
            for key, value in re.findall(r'^#define (\w+) (\d+)$', definitions, re.M):
                if key in OPTIONAL + ['NCURSES_MOUSE_VERSION', 'SIGWINCH']:
                    switches[key] = value
        require(switches.get('NCURSES_MOUSE_VERSION') == '2', 'mouse support disabled')
        switches.update(extra)
        facts = ''.join('#define %s %s\n' % item for item in switches.items()).encode()
        for path in units:
            r = engine.run(header(profile)+projected[path], [(p, projected[p]) for p in names[:2]], root=path,
                bindings=[(path, 34, 'prototypes.h', names[1]), (names[1], 34, 'definitions.h', names[0])],
                predefines=facts)
            if r.status:
                raise ValueError((path, r.member, r.offset, r.status))
            active.update(re.findall(r'tc186site\d+', r.output.decode()))
    finally:
        engine.close()
    sites = {k: defaultdict(list) for k in ('calls', 'data', 'inactive')}
    for m, (k, path, line) in markers.items():
        group = 'inactive' if m not in active else ('calls' if k in functions else 'data')
        sites[group][k].append('%s:%d' % (path, line))
    return dict(sites, guards=guards, archive=profile['archive_sha256'], config=sha(header(profile)),
                members={p:sha(files[p]) for p in names}, switches=switches)


def inventory(recipe, files):
    sites = project(recipe, files, FUNCTIONS, DATA, LOCAL, ('COLOR_', 'KEY_', 'BUTTON', 'ACS_', 'A_'),
                    r'CURSES|KEY_|A_ITALIC|HAVE_(TERM_H|USE_DEFAULT_COLORS|DEFINE_KEY|SET_ESCDELAY)', {})
    require(len(sites['calls']) == 44 and sum(map(len, sites['calls'].values())) == 276,
            'review nano curses calls')
    require(len(sites['data']) == 67 and sum(map(len, sites['data'].values())) == 1025,
            'review nano curses constants and types')
    return sites


def function_boundary(files, recipe, selected, result):
    """Exercise the Stage3 function count guard independently of call fixups."""
    profile = load_profile(ROOT/'config/nano-target.json')
    pre = ''.join('#define '+k+' '+v+'\n' for k,v in sorted(profile['predefines'].items())).encode()
    checks = {}
    engine = Engine()
    try:
        cc = Compilers(selected)
        try:
            chosen = cc.policy['bootstrap_functions']
            for row in result['rows']:
                path = row['file']
                if path not in ('src/chars.c','src/winio.c'):
                    continue
                members, edges, _ = make_bundle({**files, 'src/revision.h':b''}, path, recipe, header(profile))
                r = engine.run(members.pop(path), members.items(), root=path, bindings=edges, predefines=pre)
                require(not r.status and sha(r.output)==row['preprocessed_sha256'], path)
                expected = row['compiler']['abi2']
                cases = []
                def check(cap, small):
                    cc.policy['bootstrap_functions'] = cap
                    try:
                        trial = cc.compile(r.output)
                        used = cc.stage.lib.tc_get(49240)
                    finally:
                        cc.policy['bootstrap_functions'] = chosen
                    for tag, observed in trial.items():
                        if tag=='stage3' and small:
                            require(observed['status']==28 and used==cap and not observed['emitted']
                                    and observed['cursor']<expected['cursor'], observed)
                        else:
                            require(all(observed[k]==expected[k] for k in ('status','cursor','artifact_sha256')), observed)
                    cases.append(dict(capacity=cap, used=used, status=trial['stage3']['status']))
                    return used
                used = check(chosen, False)
                require(512 < used <= chosen, (path,used,chosen))
                check(512, True)
                check(used, False)
                check(used-1, True)
                checks[path] = cases
                print(path, 'Stage3 function records', cases)
        finally:
            cc.close()
    finally:
        engine.close()
    return checks


def run(out):
    lock = json.loads((ROOT/'third_party/dependencies.lock.json').read_bytes())
    package = lock['packages']['gnu-regex']
    raw = (ROOT/package['build_recipe']).read_bytes()
    require(sha(raw) == package['build_recipe_sha256'], 'recipe digest')
    recipe = json.loads(raw)
    pin = lock['archives']['nano']
    if 'ANKA_NANO_ARCHIVE' in os.environ:
        archive = Path(os.environ['ANKA_NANO_ARCHIVE']).expanduser()
    else:
        name = pin['archive']
        archive = ROOT/'third_party/distfiles'/name
        if not archive.exists():
            archive = Path.home()/'Downloads'/name
    selected = limits()
    files = read_archive(archive, pin, selected)
    data = inventory(recipe, files)
    (out/'inventory.json').write_text(json.dumps(data, indent=2, sort_keys=True)+'\n')
    for group in ('calls', 'data', 'inactive'):
        print(group, len(data[group]), sum(map(len,data[group].values())), *sorted(data[group]))

    # Use the same unmodified nano-header route as the dependency sweep.
    recipe.update(include_directories=['src','lib'], translation_units=recipe['nano_header_probe_units'])
    job = dict(kind='nano-headers', package='nano-with-regex-header', limits=selected,
               recipe=recipe, pin=pin, archive_path=str(archive.resolve()))
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)/'request.json'
        path.write_text(json.dumps(job))
        result = json.loads(subprocess.check_output(
            [sys.executable, '-B', str(ROOT/'scripts/audit-anka110-regex.py'), '--worker', str(path)],
            timeout=selected['worker_timeout_seconds']))
    result['archive_sha256'] = pin['sha256']
    (out/'nano.json').write_text(json.dumps(result, indent=2, sort_keys=True)+'\n')
    accepted = []
    for row in result['rows']:
        name = row['file']
        pp = row['preprocessing']
        require('@anka/curses.h' in row['member_sha256'] and 'lib/regex.h' in row['member_sha256'], name)
        if pp['status']:
            require(pp['status'] == 2 and pp['member'] == name and
                    pp['site']['text'] != '#include <curses.h>', (name, pp))
            print(name, pp['site'])
            continue
        a, b = (row['compiler'][key] for key in ('stage3','abi2'))
        require(a['category'] != 'resource' and b['category'] != 'resource', (name, a, b))
        for field in ('status', 'cursor', 'artifact_bytes', 'artifact_sha256'):
            require(a[field] == b[field], (name, field, a[field], b[field]))
        if a['status'] == 0:
            require(a['artifact_bytes'] > 0 and a['artifact_sha256'], name)
            accepted.append(name)
        print(name, a['status'], a['site'])
    require(len(result['rows']) == 16 and {'src/color.c','src/cut.c','src/move.c'} <= set(accepted), accepted)
    checks = function_boundary(files, recipe, selected, result)
    (out/'functions.json').write_text(json.dumps(checks, indent=2, sort_keys=True)+'\n')
    print('TC186 matching AOMs', accepted)


if __name__ == '__main__':
    run(Path(sys.argv[1]))
