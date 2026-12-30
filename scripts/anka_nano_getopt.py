"""Select GNU nano's actual option rows and parser sites with PP136."""
import json
import os
from pathlib import Path
import re
import sys
from anka_nano_curses import project, ROOT, read_archive, limits, sha, require, uncomment, Engine
from anka_nano_target import header, load_profile

FIXTURE = ROOT/'scripts/fixtures/getopt/nano.json'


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
    sites = project(recipe,files,{'getopt','getopt_long','getopt_long_only'},
                    set('optind optarg opterr optopt optreset argc argv long_options'.split()),
                    set(),(),r'GETOPT|ENABLE(D)?_WRAP|LIBMAGIC',{})
    source = uncomment(files['src/nano.c']).decode()
    require(sites['calls']=={'getopt_long':['src/nano.c:1881']}, 'review parser sites')
    call = re.search(r'getopt_long\(argc, argv, (.*?)\s*, long_options, NULL\)',source,re.S)
    short = ''.join(re.findall(r'"([^"]*)"',call[1]))
    codes = {c:bool(arg) for c,arg in re.findall(r'([^:])(:?)',short)}
    require(''.join(c+':'*v for c,v in codes.items())==short,'short syntax')
    rows = {}
    cases = {}
    # Keep feature directives and shared definitions. Select identity
    # markers for each candidate in the original table and switch.
    def markers(path):
        result=[]
        continuation=False
        for n,line in enumerate(uncomment(files[path]).decode().splitlines(),1):
            if re.match(r'\s*#\s*include',line):
                if re.search(r'"(definitions|prototypes)\.h"',line):
                    result.append(line)
            elif continuation or line.lstrip().startswith('#'):
                result.append(line)
                continuation=line.rstrip().endswith('\\')
            elif path=='src/nano.c':
                if 1744<n<1841:
                    m=re.search(r'''\{"([^"]+)", ([01]), NULL, ('[^']'|0xCC)\}''',line)
                    if m:
                        val=m[3][1] if m[3][0]=="'" else 204
                        rows[n]=dict(name=m[1],required=m[2]=='1',value=val,line=n)
                        result.append(f'row{n}')
                    elif line.strip():
                        require(line.strip()=='{NULL, 0, NULL, 0}',line)
                elif 1882<n<2151:
                    m=re.search(r"case ('[^']'|0xCC):",line)
                    if m:
                        cases[n]=m[1][1] if m[1][0]=="'" else 204
                        result.append(f'case{n}')
        return ('\n'.join(result)+'\n').encode()
    profile=load_profile(ROOT/'config/nano-target.json')
    facts=''.join('#define %s %s\n'%x for x in sites['switches'].items()).encode()
    pp=Engine()
    try:
        r=pp.run(header(profile)+markers('src/nano.c'),
                 [(p,markers(p)) for p in ['src/definitions.h','src/prototypes.h']],
                 root='src/nano.c',bindings=[('src/nano.c',34,'prototypes.h','src/prototypes.h'),
                 ('src/prototypes.h',34,'definitions.h','src/definitions.h')],predefines=facts)
        require(not r.status,(r.status,r.member))
        active=set(r.output.decode().split())
    finally:
        pp.close()
    selected=[row for n,row in rows.items() if f'row{n}' in active]
    handlers=[dict(line=n,value=v) for n,v in cases.items() if f'case{n}' in active]
    handled={x['value'] for x in handlers}
    require(all(x['value'] in handled and x['required']==codes.get(x['value'],False)
                for x in selected), 'long/short mismatch')
    sites.update(short=short,required=[k for k,v in codes.items() if v],long=selected,
                 disabled=[row for row in rows.values() if row not in selected],
                 handlers=handlers,unhandled_short=sorted(set(codes)-handled),
                 header_sites=[f'{p}:{n}' for p in sites['members']
                    for n,line in enumerate(files[p].decode().splitlines(),1)
                    if re.match(r'\s*#\s*include\s*<getopt.h>',line)])
    print('TC188 short',len(codes),'required',sites['required'],'long',len(selected),
          'handlers',len(handlers),'unhandled',sites['unhandled_short'],'disabled',sites['disabled'])
    print({k:len(v) for k,v in sites['data'].items()})
    return sites


if __name__=='__main__':
    out=Path(sys.argv[1])
    out.write_text(json.dumps(inventory(),indent=2,sort_keys=True)+'\n')
    if out.resolve()!=FIXTURE.resolve():
        require(out.read_bytes()==FIXTURE.read_bytes(),'review pinned option inventory')
