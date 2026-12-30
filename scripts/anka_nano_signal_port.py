"""Explicit TC193 source variant. Preserve stock physical line numbers."""
import json
import os
from pathlib import Path
import re
import runpy
import sys

from anka_nano_curses import ROOT, header, load_profile, limits, make_bundle, read_archive, sha, require, Engine, Compilers
from anka_nano_signals import FIXTURE


def port(source, attempts):
    require(0 < attempts <= (1 << 63)-1, 'signal work policy')
    require(sha(source)==json.loads(FIXTURE.read_text())['members']['src/nano.c'], 'nano.c pin')
    lines = source.decode().splitlines(keepends=True)
    def replace(n, text):
        lines[n-1] = text+'\n'
    replace(63, '#include <anka/nano_signals.h>')
    replace(64, '')
    for n in (826,827,1026,1028,1029):
        replace(n, '')
    replace(828, '\tif (anka_nano_interrupt_begin(make_a_note) < 0) exit(1);')
    replace(834, '\tif (anka_nano_interrupt_end() < 0) exit(1);')
    replace(1030, '\tif (anka_nano_resize_block(blockit) < 0) exit(1);')
    # Crash handling cannot run after architectural failure. Remove both
    # registration and the private definition in this variant only.
    for n in (*range(938,949), *range(957,964)):
        replace(n, '')
    for n in (902,914,924):
        call = lines[n-1].strip()
        require(call.startswith('sig') and call.endswith(';'),call)
        replace(n, '\tif ('+call[:-1]+' != 0) exit(1);')
    replace(2155, f'\tif (anka_nano_terminal_start({attempts}UL) != 0) return 1;')
    replace(2682, '\tint anka_delivery;')
    replace(2683, '\twhile (TRUE) { '
                  'anka_delivery = anka_terminal_service(); '
                  'if (anka_delivery < 0 || anka_delivery == ANKA_SIGNAL_ORDERLY_EXIT) exit(1);')
    return ''.join(lines).encode()


def audit(out):
    lock = json.loads((ROOT/'third_party/dependencies.lock.json').read_bytes())
    package = lock['packages']['gnu-regex']
    raw = (ROOT/package['build_recipe']).read_bytes()
    require(sha(raw)==package['build_recipe_sha256'], 'recipe')
    recipe = json.loads(raw)
    recipe.update(include_directories=['src','lib'])
    pin = lock['archives']['nano']
    archive = ROOT/'third_party/distfiles'/pin['archive']
    if not archive.exists():
        archive = Path.home()/'Downloads'/pin['archive']
    selected = limits()
    files = read_archive(Path(os.environ.get('ANKA_NANO_ARCHIVE',archive)).expanduser(),pin,selected)
    name = 'src/nano.c'
    policy = Path(os.environ.get('ANKA_NANO_SIGNALS_CONFIG',ROOT/'config/nano-signals.conf'))
    settings = [s for s in policy.read_text().splitlines() if s and not s.startswith('#')]
    require(len(settings)==1 and re.fullmatch(r'work_attempts=[1-9][0-9]*',settings[0]),'signal policy')
    attempts = int(settings[0].split('=')[1])
    stock = files[name]
    files[name] = port(stock,attempts)
    files['src/revision.h'] = b''
    profile = load_profile(ROOT/'config/nano-target.json')
    pre = ''.join('#define '+k+' '+v+'\n' for k,v in sorted(profile['predefines'].items())).encode()
    members, edges, _ = make_bundle(files,name,recipe,header(profile))
    inputs = dict(members, **{'@predefines':pre})
    pp = Engine()
    try:
        r = pp.run(members.pop(name),members.items(),root=name,bindings=edges,predefines=pre)
        require(not r.status, (r.status,r.member,r.offset))
        require(all(x not in r.output for x in (b'SA_RESETHAND',b'SIGSEGV',b'SIGABRT',b'NANO_NOCATCH')), 'crash path')
        cc = Compilers(selected)
        try:
            rows = cc.compile(r.output)
        finally:
            cc.close()
        runpy.run_path(str(ROOT/'scripts/audit-anka110-regex.py'))['compiler_sites'](rows,r,inputs)
        report = dict(stock=sha(stock),variant=sha(files[name]),work_attempts=attempts,
                      preprocessed=sha(r.output),compiler=rows)
        out.write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
        for key,row in rows.items():
            print(key,row['status'],row['origin'])
            origin = row['origin'] or {}
            require(row['category']!='resource' and (not row['status'] or
                (origin.get('member')==name and origin['physical_line']>1030)), 'signal port blocked')
        for field in ('status','cursor','artifact_sha256'):
            require(rows['stage3'][field]==rows['abi2'][field],field)
    finally:
        pp.close()


if __name__=='__main__':
    audit(Path(sys.argv[1]))
