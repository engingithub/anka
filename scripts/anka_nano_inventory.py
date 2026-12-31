"""TC199. Native paired editor census. Diagnostic objects stay in memory."""
import ctypes
import csv
import json
import os
from pathlib import Path
import re
import sys
from collections import Counter, defaultdict
from contextlib import closing

from anka_nano_catalog import sources, pack
from anka_nano_command_port import port, main_port
from anka_nano_target import header, load_profile
from anka_preprocessing_native import Engine
from anka_regex_audit import Compilers, ROOT, dump, limits, make_bundle, sha
from anka_regex_case_folding import MEMBER, case_folding_sources
from anka_regex_token import initialized_token_sources
from test_anka110_c32_runtime import compile_pair, require
from test_anka110_main_entry import EntryChecks, symbols, word
from test_anka110_regex_providers import PRE

FIX = ROOT/'scripts/fixtures/nano-inventory'
GAPS = {
    'files': ['libgen.h', 'sys/wait.h'],
    'rcfile': ['glob.h'],
    'search': ['time.h'],
    'text': ['time.h', 'sys/wait.h'],
}
LOOPS = {'chars': b'pointer = head + step_left(head, pointer - head);',
         'text': b'text++;', 'winio': b'current_chunk++;'}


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


def diagnostic(key, data):
    # Only used after recording an actual failure. Never linked for execution.
    changes = []
    def edit(old, new, count=1):
        nonlocal data
        require(data.count(old)==count, (key, old, data.count(old)))
        changes.append([old.decode(), new.decode(), count])
        data = data.replace(old,new)
    if key in LOOPS:
        old = LOOPS[key]+b'\n\t}\n}'
        edit(old, old[:-1]+(b'return ((void *)0);' if key=='chars' else b'return 0;')+b'\n}')
    if key=='files':
        edit(b'( char * ) - 1', b'&tc199_lock', 2)
        edit(b'P_tmpdir', b'"DIAGNOSTIC_TMP"')
        edit(b'char buf[ ( __anka_stdio_bufsiz ( ) ) ];', b'char buf[4096];')
    if key=='rcfile':
        edit(b'SYSCONFDIR', b'"DIAGNOSTIC_CFG"')
    if key=='winio':
        edit(b'char multibyte[ ( __anka_mb_cur_max ( ) ) ];',
             b'int tc199_bound = __anka_mb_cur_max(); char multibyte[16];')
    at = data.index(b'int diralphasort(')
    decl = (FIX/'diagnostic.h').read_bytes()
    if key=='files':
        decl += b'static char tc199_lock;\n'
    return data[:at]+decl+data[at:], dict(edits=changes, declarations=sha(decl))


def attempt(cc, data, name, row):
    image, runs = compile_pair(cc, data, name, regex=True)
    row['input_sha256'] = sha(data)
    row['input_bytes'] = len(data)
    row['runs'] = {k:{f:r[f] for f in ('status','cursor','artifact_bytes','artifact_sha256')}
                   for k,r in runs.items()}
    i = runs['stage3']['cursor']
    if image is None:
        row['context'] = data[max(0,i-44):i+30].decode().strip()
    else:
        require(i==len(data), name)
    return image


def editor(pp, cc, files, images, records):
    profile = load_profile(ROOT/'config/nano-target.json')
    cfg = header(profile)
    pre = ''.join('#define '+k+' '+v+'\n' for k,v in sorted(profile['predefines'].items())).encode()
    path = Path(os.getenv('ANKA_NANO_SIGNALS_CONFIG', ROOT/'config/nano-signals.conf'))
    policy = [s for s in path.read_text().splitlines() if s and not s.startswith('#')]
    require(len(policy)==1 and re.fullmatch('work_attempts=[1-9][0-9]*',policy[0]), policy)
    current = main_port(port(files,int(policy[0].split('=')[1])))
    recipe = dict(include_directories=['src','lib'])
    for name in units(files):
        key = Path(name).stem
        row = records[name] = dict(source=sha(current[name]), kind='editor')
        variant = dict(current)
        for h in GAPS.get(key, []):
            r = expand(pp,variant,name,recipe,cfg,pre)
            line = current[name][:r.offset].count(b'\n')+1
            require(r.status==2 and r.member==name and
                    h.encode() in current[name].splitlines()[line-1], (name,h,line,r.status,r.offset))
            row.setdefault('headers',[]).append(dict(header=h,line=line,offset=r.offset,status=r.status))
            require('lib/'+h not in variant, h)
            variant['lib/'+h] = b'\n'
        r = expand(pp,variant,name,recipe,cfg,pre)
        require(not r.status, (name,r.status,r.offset))
        row['mode'] = 'diagnostic' if key in GAPS else 'target'
        image = attempt(cc,r.output,name,row)
        if image is None or key in GAPS:
            row['mode'] = 'diagnostic'
            data, row['overlay'] = diagnostic(key,r.output)
            image = attempt(cc,data,name+' diagnostic',row['overlay'])
        require(image, (name,row))
        images[name] = image


def providers(pp, cc, recipe, files, images, records):
    def add(name, result):
        require(not result.status and name not in images, (name,result.status))
        row = records[name] = dict(kind='provider',mode='target')
        images[name] = attempt(cc,result.output,name,row)
        require(images[name], (name,row))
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
    row = records[MEMBER] = dict(kind='provider',mode='diagnostic')
    raw = expand(pp,folding,MEMBER,recipe,pre=PRE)
    require(not raw.status and attempt(cc,raw.output,MEMBER,row) is None and
            row['runs']['stage3']['status']==10, row)
    # Preserve both compile-time predicates for the diagnostic projection.
    changed = re.sub(rb'^verify \((.*)\);$',
        lambda m: b'struct tc199_check_'+str(m.start()).encode()+
        b' { unsigned int valid : ('+m[1]+b') ? 1 : -1; };',folding[MEMBER],flags=re.M)
    require(changed.count(b'struct tc199_check_')==2,MEMBER)
    def check(data):
        r = expand(pp,{**folding,MEMBER:data},MEMBER,recipe,pre=PRE)
        require(not r.status,MEMBER)
        return r.output
    row['overlay'] = {}
    images[MEMBER] = attempt(cc,check(changed),MEMBER+' diagnostic',row['overlay'])
    require(images[MEMBER],row)
    for predicate in (b'MB_LEN_MAX <=',b'<= CASE_FOLDED_BUFSIZE'):
        bad = check(changed.replace(predicate,predicate.replace(b'<=',b'>')))
        require(all(r['status']==13 and not r['emitted'] for r in cc.compile(bad).values()),predicate)
    add('po/tr.gmo',pp.run(pack(['tr'])[0]))


def build():
    recipe, files = sources()
    images, records = {}, {}
    with closing(Engine()) as pp, closing(Compilers(limits())) as cc:
        editor(pp,cc,files,images,records)
        providers(pp,cc,recipe,files,images,records)
    return images,records


def graph(images,records,expected):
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
        status,_,_,binary = ld.link([images[k] for k in order],3)
        lib = ld.linker
        require(lib.anka_link_pprofile()>0, 'protected profile refused')
        print('link status',status,'remaining work',lib.get(131200),'imports',len(imports))
        require(status==expected and not binary, ('review link result', status))
        if status==9:
            require(lib.anka_link_tpairs()==0 and lib.get(131200)>0, 'expected type-pair refusal')
        check = lib.anka_link_checkgroup
        check.argtypes = [ctypes.c_int64,ctypes.c_int64]
        check.restype = ctypes.c_int64
        edges = []
        for owner,symbol,offset in imports:
            i = order.index(owner)
            code = check(i,lib.get(lib.get(131080)+16*i)+offset)
            provider = definitions.get(symbol,[None])[0]
            require(code in ((0,5) if provider else (4,5)) and lib.get(131200)>0,
                    (owner,symbol,provider,code))
            provisional = any(records[n]['mode']=='diagnostic' for n in (owner,provider) if n)
            edges.append(dict(owner=owner,symbol=symbol,provider=provider,
                              diagnostic=provisional,group_status=code))
        print('remaining after groups',lib.get(131200))
    finally:
        EntryChecks.doClassCleanups()
    return edges


def inventory(out):
    images, records = build()
    editors = {k:v for k,v in records.items() if v['kind']=='editor'}
    ready = sorted(Path(k).stem for k,v in editors.items() if v['mode']=='target')
    require(ready=='color cut help move nano prompt'.split(),ready)
    require(editors['src/nano.c']['runs']['stage3']['artifact_sha256']==
            '8cce8922c65e08c668e4142bd9199c5e2048daca26cd04780915a556d63fd330','TC198 changed')
    strict = graph({k:v for k,v in images.items() if records[k]['mode']=='target'},records,9)
    edges = graph(images,records,9)
    dump(out/'inventory.json',dict(modules=records,edges=edges,target_only=strict))
    # Repeat with exactly the two ABI selections used by the regex provider.
    # Only modify the in-memory header used for this counterfactual run.
    other = {k:v for k,v in records.items() if k not in editors}
    _, files = sources()
    prefix = b'#define _GNU_SOURCE 1\n#define _REGEX_LARGE_OFFSETS 1\n'
    files['lib/regex.h'] = prefix+files['lib/regex.h']
    with closing(Engine()) as pp, closing(Compilers(limits())) as cc:
        editor(pp,cc,files,images,other)
    aligned = graph(images,other,4)
    require([dict(e,group_status=0) if e['group_status']==5 else e for e in edges]==aligned,
            'regex experiment changed the dependency graph')
    dump(out/'regex-experiment.json',dict(prefix=prefix.decode(),link_status=4,
         modules={k:other[k] for k in editors},edges=aligned))
    with (out/'imports.csv').open('w',newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['owner','symbol','provider','owner_mode','provider_mode','ankald_group','aligned_group'])
        for e,a in zip(edges,aligned):
            owner,dest = e['owner'],e['provider']
            writer.writerow([owner,e['symbol'],dest,records[owner]['mode'],
                             records[dest]['mode'] if dest else 'absent',e['group_status'],a['group_status']])
    summary = dict(target_editors=ready, modules=len(records), target_only_edges=len(strict),
                   target_only_groups=dict(Counter(e['group_status'] for e in strict)),
                   edges=len(edges), groups=dict(Counter(e['group_status'] for e in edges)),
                   missing=sorted({e['symbol'] for e in edges if not e['provider']}),
                   digest=sha(json.dumps(edges,sort_keys=True).encode()))
    dump(out/'summary.json',summary)
    print(summary)
    require(summary['digest']=='e6b5115a4911edf4c128a43c6eb757cb1adc24616b01cf07ef75b62a218f7881',
            'review changed TC199 edges in inventory.json')
    results = ['inventory.json','regex-experiment.json','imports.csv','summary.json']
    (out/'results.sha256').write_text(''.join(sha((out/p).read_bytes())+'  '+p+'\n' for p in results))


if __name__=='__main__':
    inventory(Path(sys.argv[1]))
