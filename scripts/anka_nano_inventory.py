"""TC214. Direct paired compilation and native profile-3 reference link."""
import ctypes
import csv
import json
import os
from pathlib import Path
import re
import sys
from collections import Counter, defaultdict
from contextlib import closing

from anka_arguments import PREDEFINE, STARTUP, startup_source
from anka_nano_catalog import sources, pack
from anka_nano_editor import editor_sources
from anka_nano_target import header, load_profile
from anka_preprocessing_native import Engine
from anka_regex_audit import Compilers, ROOT, dump, limits, make_bundle, sha
from anka_regex_case_folding import MEMBER, case_folding_sources
from anka_regex_token import initialized_token_sources
from test_anka110_c32_runtime import compile_pair, require
from test_anka110_main_entry import EntryChecks, symbols, word
from test_anka110_regex_providers import PRE

def units(files):
    rule = files['src/Makefile.am'].replace(b'\\\n', b' ').decode()
    names = re.search(r'^nano_SOURCES\s*=([^\n]+)', rule, re.M)[1].split()
    paths = ['src/'+n for n in names if n.endswith('.c')]
    require(len(paths)==len(set(paths)) and set(paths)==
            {p for p in files if re.fullmatch(r'src/[^/]+\.c', p)}, paths)
    return paths


def expand(pp, files, name, recipe, config=None, pre=b''):
    members, edges, _ = make_bundle(files, name, recipe, config)
    return pp.run(members.pop(name), members.items(), root=name, bindings=edges, predefines=pre)


def attempt(cc, data, name, row):
    image, runs = compile_pair(cc, data, name)
    row['input_sha256'] = sha(data)
    row['input_bytes'] = len(data)
    row['runs'] = {k:{f:r[f] for f in ('status','cursor','artifact_bytes','artifact_sha256')}
                   for k,r in runs.items()}
    require(all(r['status']==0 and r['cursor']==len(data) and
                r['artifact_sha256']==sha(image) for r in row['runs'].values()), name)
    return image


def editor(pp, cc, files, images, records, selection=None):
    profile = load_profile(ROOT/'config/nano-target.json')
    cfg = header(profile)
    pre = ''.join('#define '+k+' '+v+'\n' for k,v in sorted(profile['predefines'].items())).encode()
    pre += PREDEFINE
    path = Path(os.getenv('ANKA_NANO_SIGNALS_CONFIG', ROOT/'config/nano-signals.conf'))
    policy = [s for s in path.read_text().splitlines() if s and not s.startswith('#')]
    require(len(policy)==1 and re.fullmatch('work_attempts=[1-9][0-9]*',policy[0]), policy)
    current = editor_sources(files,int(policy[0].split('=')[1]))
    recipe = dict(include_directories=['src','lib'])
    for name in units(files):
        if selection is not None and name not in selection:
            continue
        row = records[name] = dict(source=sha(current[name]), upstream=sha(files[name]),
                                   kind='editor', mode='target')
        r = expand(pp,current,name,recipe,cfg,pre)
        require(not r.status, (name,r.member,r.status,r.offset))
        image = attempt(cc,r.output,name,row)
        require(image, (name,row))
        images[name] = image


def providers(pp, cc, recipe, files, images, records):
    def add(name, result):
        require(not result.status and name not in images, (name,result.status))
        row = records[name] = dict(kind='provider',mode='target')
        images[name] = attempt(cc,result.output,name,row)
        require(images[name], (name,row))
    add(STARTUP,expand(pp,{STARTUP:startup_source()},STARTUP,dict(include_directories=[]),b''))
    for path in sorted((ROOT/'userspace/lib').rglob('*.c')):
        name = path.relative_to(ROOT).as_posix()
        add(name,expand(pp,{name:path.read_bytes()},name,dict(include_directories=[]),b''))
    regex,_ = initialized_token_sources(files,recipe)
    folding,_ = case_folding_sources(files,recipe)
    for item in recipe['translation_units']:
        name = item['file']
        if name!='lib/regex.c' and not name.startswith('lib/malloc/dynarray_'):
            continue
        require(sha(files[name])==item['sha256'],name)
        add(name,expand(pp,regex if name=='lib/regex.c' else files,name,recipe,pre=PRE))
    # TC200. Keep GNU's two original verify expressions in the TC183 selection.
    raw = expand(pp,folding,MEMBER,recipe,pre=PRE)
    require(raw.output.count(b'_gl_verify_function')==2,MEMBER)
    add(MEMBER,raw)
    for predicate in (b'MB_LEN_MAX <=',b'<= CASE_FOLDED_BUFSIZE'):
        bad = folding[MEMBER].replace(predicate,predicate.replace(b'<=',b'>'))
        r = expand(pp,{**folding,MEMBER:bad},MEMBER,recipe,pre=PRE)
        require(not r.status and all(v['status']==13 and not v['emitted']
                                    for v in cc.compile(r.output).values()),predicate)
    add('po/tr.gmo',pp.run(pack(['tr'])[0]))


def build():
    recipe, files = sources()
    images, records = {}, {}
    with closing(Engine()) as pp, closing(Compilers(limits())) as cc:
        editor(pp,cc,files,images,records)
        providers(pp,cc,recipe,files,images,records)
    return images,records


def graph(images,records):
    definitions = defaultdict(list)
    imports = []
    for name,image in sorted(images.items()):
        table = symbols(image)
        require(len(table)==word(image,88), ('duplicate symbol',name))
        for symbol,at in sorted(table.items()):
            binding,kind = word(image,at+72),word(image,at+80)
            if binding==1:
                definitions[symbol].append(name)
            elif binding==2 and kind!=3:
                imports.append((name,symbol,at))
        records[name]['exports'] = sorted(s for s,i in table.items() if word(image,i+72)==1)
    duplicates = {k:v for k,v in definitions.items() if len(v)>1}
    require(not duplicates, duplicates)
    order = sorted(images)
    EntryChecks.setUpClass()
    try:
        ld = EntryChecks('test_output_capacity_and_unresolved_import_fail_before_output')
        status,entry,code,binary = ld.link([images[k] for k in order],3)
        lib = ld.linker
        require(lib.anka_link_pprofile()>0, 'protected profile refused')
        print('link status',status,'remaining work',lib.get(131200),'imports',len(imports))
        require(status==0 and 0<=entry<code<len(binary), ('native link',status,entry,code))
        start = images[STARTUP]
        offset = word(start,symbols(start)['main']+96)
        require(entry==sum(word(images[k],40) for k in order[:order.index(STARTUP)])+offset
                and code==sum(word(images[k],40) for k in order),'startup entry or code size')
        link = dict(profile=3,status=status,entry=entry,code_bytes=code,
                    image_bytes=len(binary),sha256=sha(binary),remaining_work=lib.get(131200))
        print('TC214 native link',link)
        # Successful emission reuses type-comparison scratch. Reload the
        # same modules with an absent entry to audit groups before emission.
        stop,_,_,empty = ld.link([images[k] for k in order],3,entry=b'none')
        require(stop==8 and not empty,'negative entry control')
        check = lib.anka_link_checkgroup
        check.argtypes = [ctypes.c_int64,ctypes.c_int64]
        check.restype = ctypes.c_int64
        edges = []
        for owner,symbol,offset in imports:
            i = order.index(owner)
            code = check(i,lib.get(lib.get(131080)+16*i)+offset)
            provider = definitions.get(symbol,[None])[0]
            require(provider and code==0 and lib.get(131200)>0,(owner,symbol,provider,code))
            edges.append(dict(owner=owner,symbol=symbol,provider=provider,group_status=code))
        print('remaining after groups',lib.get(131200))
    finally:
        EntryChecks.doClassCleanups()
    return edges,link,binary


def inventory(out):
    images, records = build()
    editors = {k:v for k,v in records.items() if v['kind']=='editor'}
    ready = sorted(Path(k).stem for k,v in editors.items() if v['mode']=='target')
    require(ready=='browser chars color cut files global help history move nano prompt rcfile search text utils winio'.split(),ready)
    require(len(images)==len(records)==81 and all(row['mode']=='target' for row in records.values()),
            'expected only direct modules')
    require(editors['src/nano.c']['runs']['stage3']['artifact_sha256']==
            '70cdf547be79e8d23d79b576c1ebdf16916199b9543ef6183644e6d23a6599cc','TC213 nano main changed')
    edges,link,binary = graph(images,records)
    entry = images['src/nano.c']
    at = symbols(entry)['anka_application_main']
    require([word(entry,at+i) for i in (72,104,112,120,128,136)]==[1,0,1,2,1,2002], 'nano ABI')
    require([(e['owner'],e['provider'],e['group_status']) for e in edges
             if e['symbol']=='anka_application_main']==[(STARTUP,'src/nano.c',0)],'startup binding')
    screen = [(e['owner'],e['provider'],e['group_status'])
              for e in edges if e['symbol']=='curscr']
    require(screen==[('src/winio.c','userspace/lib/curses.c',0)],screen)
    require(all(e['group_status']==0 and e['provider'] for e in edges),'unresolved import')
    dump(out/'inventory.json',dict(modules=records,edges=edges))
    times = [(e['owner'],e['provider'],e['group_status'])
             for e in edges if e['symbol']=='time']
    require(times==[('src/search.c','userspace/lib/time.c',0)],times)
    scans = [(e["owner"],e["provider"],e["group_status"])
             for e in edges if e["symbol"]=="sscanf"]
    require(scans==[("src/rcfile.c","userspace/lib/sscanf.c",0)],scans)
    matches = sorted((e['owner'],e['symbol'],e['provider'],e['group_status'])
                     for e in edges if e['symbol'] in ('glob','globfree'))
    require(matches==[('src/rcfile.c',s,'userspace/lib/glob.c',0)
                      for s in ('glob','globfree')],matches)
    cwd = [(e['owner'],e['provider'],e['group_status'])
           for e in edges if e['symbol']=='chdir']
    require(cwd==[('src/files.c','userspace/lib/fd.c',0)],cwd)
    paths = sorted((e['owner'], e['provider'], e['group_status'])
                   for e in edges if e['symbol']=='realpath')
    require(paths==[('src/browser.c','userspace/lib/fd.c',0),
                    ('src/files.c','userspace/lib/fd.c',0)],paths)
    sorts = sorted((e['owner'], e['provider'], e['group_status'])
                   for e in edges if e['symbol']=='qsort')
    require(sorts==[(owner,'userspace/lib/qsort.c',0)
                    for owner in ('src/browser.c','src/files.c','userspace/lib/glob.c')],sorts)
    conversion = 'userspace/lib/mbconv.c'
    codec = 'userspace/lib/multibyte.c'
    related = sorted((e['owner'],e['symbol'],e['provider'],e['group_status'])
                     for e in edges if e['symbol'] in ('mbstowcs','wctomb')
                     or e['owner']==conversion)
    require(related==sorted([
        ('src/rcfile.c','mbstowcs',conversion,0),
        ('src/winio.c','wctomb',conversion,0),
        (conversion,'mbsrtowcs',codec,0),
        (conversion,'wcrtomb',codec,0),
    ]),related)
    parts = [e for e in edges if e['symbol'] in ('basename','dirname')]
    require(sorted(e['symbol'] for e in parts)==['basename','dirname'] and
            all(e['owner']=='src/files.c' and e['provider']=='userspace/lib/libgen.c'
                and e['group_status']==0 for e in parts),parts)
    access = [e for e in edges if e['symbol']=='access']
    require(sorted(e['owner'] for e in access)==['src/files.c','src/rcfile.c','userspace/lib/glob.c'] and
            all(e['provider']=='userspace/lib/fd.c' and e['group_status']==0
                for e in access),access)
    lines = {e['owner'] for e in edges if e['symbol']=='getline' and
             e['provider']=='userspace/lib/stdio.c' and e['group_status']==0}
    require(lines=={'src/history.c','src/rcfile.c'},lines)
    numeric = {(e['owner'],e['symbol']) for e in edges
               if e['provider']=='userspace/lib/strtol.c' and e['group_status']==0}
    require(numeric=={('src/global.c','atoi'),('src/history.c','atoi'),('src/utils.c','strtol')},numeric)
    regex = [e for e in edges if e['provider']=='lib/regex.c']
    require(len(regex)==12 and all(e['group_status']==0 for e in regex),regex)
    dump(out/'regex-abi.json',dict(edges=regex,folding=records[MEMBER],
         nano=editors['src/nano.c'],provider=records['lib/regex.c']))
    with (out/'imports.csv').open('w',newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['owner','symbol','provider','owner_mode','provider_mode','ankald_group'])
        for e in edges:
            owner,dest = e['owner'],e['provider']
            writer.writerow([owner,e['symbol'],dest,records[owner]['mode'],
                             records[dest]['mode'] if dest else 'absent',e['group_status']])
    summary = dict(target_editors=ready, modules=len(records), link=link,
                   edges=len(edges), groups=dict(Counter(e['group_status'] for e in edges)),
                   missing=sorted({e['symbol'] for e in edges if not e['provider']}),
                   digest=sha(json.dumps(edges,sort_keys=True).encode()))
    dump(out/'summary.json',summary)
    print(summary)
    require(summary['digest']=='c1373a645d28c05dc8042568d6d377f984a0bb05f54866d267bf94c0a3db55ae',
            'review changed TC199 edges in inventory.json')
    (out/'reference.bin').write_bytes(binary)
    order = sorted(images)
    (out/'order.txt').write_text(''.join(name+'\n' for name in order))
    objects = []
    for i,name in enumerate(order):
        filename = f'{i}.aom'
        (out/filename).write_bytes(images[name])
        objects.append(filename)
    results = objects + ['order.txt','reference.bin','inventory.json','regex-abi.json','imports.csv','summary.json']
    (out/'results.sha256').write_text(''.join(sha((out/p).read_bytes())+'  '+p+'\n' for p in results))


def probe(out):
    selection = {'src/'+n+'.c' for n in ('chars','files','text','winio','rcfile')}
    images,records = {},{}
    with closing(Engine()) as pp, closing(Compilers(limits())) as cc:
        editor(pp,cc,sources()[1],images,records,selection)
    require(set(images)==selection,sorted(images))
    dump(out/'probe.json',records)
    (out/'results.sha256').write_text(sha((out/'probe.json').read_bytes())+'  probe.json\n')


if __name__=='__main__':
    if sys.argv[2:]==['--probe']:
        probe(Path(sys.argv[1]))
    else:
        require(sys.argv[2:] in ([],['--all']), 'select --probe or --all')
        inventory(Path(sys.argv[1]))
