#!/usr/bin/env bash
# Protected atomics R4.1. Standalone Kleis checks only.
set -euo pipefail
cd "$(dirname "$0")/.."
unset PYTHONOPTIMIZE
export PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 PYTHONUTF8=1
python3 - "$@" <<'PY'
import os, re, shutil, subprocess, sys, tempfile
from pathlib import Path

def stop(msg):
    raise SystemExit('Atomics R4.1 failed. '+msg)

home = Path.home()
default = home/'.cargo/bin/kleis'
binary = os.environ.get('KLEIS_BIN') or (str(default) if default.is_file() else 'kleis')
exe = shutil.which(os.path.expanduser(binary))
if not exe:
    stop('Set KLEIS_BIN to the installed Kleis executable.')
exe = str(Path(exe).absolute())
cwd = Path.cwd()
kroot = os.getenv('KLEIS_ROOT')
if not kroot and (home/'git/cee/kleis/stdlib/prelude.kleis').is_file():
    kroot = str(home/'git/cee/kleis')
if kroot:
    cwd = Path(kroot).expanduser().resolve()
    if not (cwd/'stdlib/prelude.kleis').is_file():
        stop('KLEIS_ROOT must contain stdlib/prelude.kleis.')
    os.environ['KLEIS_ROOT'] = str(cwd)
timeout = os.environ.get('KLEIS_TIMEOUT_SECS','900')
if not timeout.isdecimal() or int(timeout)<1:
    stop('KLEIS_TIMEOUT_SECS must be a positive integer.')
root = Path('theories').resolve()
import hashlib, json, time
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

if not kroot and not (cwd/'stdlib/prelude.kleis').is_file():
    stop('Set KLEIS_ROOT to the Kleis checkout with stdlib/prelude.kleis.')
if not timeout.isascii() or int(timeout)>2147483647:
    stop('KLEIS_TIMEOUT_SECS exceeds the supported timer range.')
timeout = int(timeout)
groups = {
 'authority': ('at01_checks','at01_authority',37),
 'fabric': ('at01_fabric','at01_fabric_core',35),
 'heap': ('at01_heap','at01_heap_core',47),
 'order': ('at05_sc','at05_sc_core',13),
 'net': ('at07_net','at07_net_core',15),
 'trace': ('at05_execution','at05_execution_core',43),
 'load': ('at02_scalar','at02_vectors_core',52),
 'cas': ('at03_compare','at02_vectors_core',45),
 'rmw': ('at04_rmw','at02_vectors_core',90),
 'values': ('at06_values','at06_vectors_core',31),
 'pointer': ('at06_pointer','at06_vectors_core',70),
 'address': ('at06_address','at06_vectors_core',22),
}
requested=os.getenv('ATOMICS_SUITE','all')
if len(sys.argv)>1:
    if len(sys.argv)!=3 or sys.argv[1]!='--suite':
        stop('Usage: bash scripts/check-atomics.sh [--suite NAME]')
    requested=sys.argv[2]
scalar=['load','cas','rmw']
typed=['values','pointer','address']
profiles={'all':list(groups),'new':scalar+typed,'scalar':scalar,'typed':typed}
if requested not in profiles and requested not in groups:
    stop('Choose '+', '.join(list(profiles)+list(groups)))
selected=profiles.get(requested,[requested])
if os.getenv('ATOMICS_LOG_DIR'):
    logdir=Path(os.environ['ATOMICS_LOG_DIR']).expanduser().resolve()
    logdir.mkdir(parents=True,exist_ok=True)
else:
    base=Path('target/atomics-kleis-acceptance').resolve()
    base.mkdir(parents=True,exist_ok=True)
    logdir=Path(tempfile.mkdtemp(prefix=time.strftime('%Y%m%d-%H%M%S-'),dir=base))
print('Logs',logdir)
if (logdir/'inputs.json').exists():
    stop('Use a fresh ATOMICS_LOG_DIR.')
manifest=Path('scripts/atomics-r2-cases.json')
inventory=json.loads(manifest.read_text(encoding='utf-8'))
net_manifest=Path('scripts/atomics-at07-cases.json')
inventory['net']=json.loads(net_manifest.read_text(encoding='utf-8'))
r4_manifest=Path('scripts/atomics-r4-cases.json')
additions=json.loads(r4_manifest.read_text(encoding='utf-8'))
if set(additions)!=set(scalar+typed):
    stop('Unexpected R4 inventory.')
inventory.update(additions)
if set(inventory)!=set(groups):
    stop('Unexpected suite inventory.')
def identity():
    hashes={}
    def observe(path):
        if path.name in hashes: return
        if path.is_symlink() or not path.is_file() or path.resolve().parent!=root:
            stop('Missing or nonlocal Anka import '+str(path))
        hashes[path.name]=digest(path)
        for name in re.findall(r'^\s*import\s+"([^"]+)"',path.read_text(encoding='utf-8'),re.M):
            if '/' in name or not name.endswith('.kleis'):
                stop('Unexpected import '+name)
            observe(root/name)
    for tag in selected:
        for source in groups[tag][:2]:
            observe(root/(source+'.kleis'))
    if 'net' in selected:
        for path in [net_manifest,Path('scripts/explore-atomics.py'),
                     *(root/'graph-editor'/('at07_'+name+'.kleis')
                       for name in ('irq','dma','arbitration','credit'))]:
            hashes[str(path)]=digest(path)
    git=subprocess.run(['git','rev-parse','HEAD'],capture_output=True,text=True)
    return dict(head=git.stdout.strip() if git.returncode==0 else 'unknown',
                kleis=exe,executable_sha256=digest(Path(exe)),stdlib=str(cwd/'stdlib'),
                prelude_sha256=digest(cwd/'stdlib/prelude.kleis'),sources=hashes,
                runner_sha256=digest(Path('scripts/check-atomics.sh')),
                inventory_sha256=digest(manifest),r4_sha256=digest(r4_manifest),timeout_seconds=timeout,selection=selected)
inputs=identity()
(logdir/'inputs.json').write_text(json.dumps(inputs,indent=2,sort_keys=True)+'\n')
print('Kleis',exe,'SHA-256',inputs['executable_sha256'])
print('Working directory',cwd,'timeout',timeout,'seconds per invocation')
print('Selected suites',', '.join(selected))
def run(mode,path,negative=False):
    label = tag+'-negations' if negative else path.name
    then = time.monotonic()
    print(f'Running kleis {mode} on {label}')
    try:
        p = subprocess.run([exe,mode,str(path)],cwd=cwd,timeout=int(timeout),
                           stdout=subprocess.PIPE,stderr=subprocess.STDOUT,encoding='utf-8',errors='replace')
    except subprocess.TimeoutExpired as exc:
        partial=(exc.stdout or b'')
        partial=partial.decode('utf-8','replace') if isinstance(partial,bytes) else partial
        with (logdir/'commands.jsonl').open('a',encoding='utf-8') as log:
            print(json.dumps(dict(mode=mode,label=label,timeout_seconds=timeout,accepted=False)),file=log)
        if logdir: (logdir/(mode+'-'+label+'.log')).write_text(partial,encoding='utf-8')
        print(partial[-2500:])
        stop(f'{label} exceeded {timeout}s.')
    raw = p.stdout
    out = re.sub(r'\x1b\[[0-9;]*m','',raw)
    ok = p.returncode == (1 if negative else 0)
    ok &= not re.search(r'\bunknown\b|Assertion (?:failed|inconclusive)|solver returned unknown|unknown result|Z3 returned unknown|solver timeout|verification inconclusive|timed out|parse error|import error|type error|panicked at',re.sub(r'^\s*[✅❌]\s+AT[^\n]*','',out,flags=re.M),re.I)
    if mode == 'check':
        ok &= 'Assertion disproved by Z3.' not in out and (path.name+': OK') in out
    if mode == 'test':
        summaries=re.findall(r'^\s*(?:✅|❌)\s+([^\n]*examples passed[^\n]*)$',out,re.M)
        expected_summary=f'0/{count} examples passed ({count} failed)' if negative else f'{count} examples passed'
        ok &= [x.strip() for x in summaries]==[expected_summary]
        rows = re.findall(r'^\s*([✅❌])\s+(AT0[1-7](?:\.[12])? [^\n]+?)\s*$',out,re.M)
        wanted = '❌' if negative else '✅'
        ok &= sorted(rows)==sorted((wanted,name) for name in names)
        if negative:
            disproved = re.findall(r'^\s*❌\s+(AT0[1-7](?:\.[12])? [^\n]+?)\s*\n\s*Assertion disproved by Z3\.',out,re.M)
            ok &= sorted(disproved)==sorted(names) and out.count('Assertion disproved by Z3.')==count
            ok &= f'0/{count} examples passed ({count} failed)' in out
        else:
            ok &= f'✅ {count} examples passed' in out and 'Assertion disproved by Z3.' not in out
    record=dict(mode=mode,label=label,negative=negative,exit=p.returncode,
                elapsed_seconds=round(time.monotonic()-then,3),accepted=bool(ok))
    with (logdir/'commands.jsonl').open('a',encoding='utf-8') as log:
        print(json.dumps(record),file=log)
    if logdir:
        (Path(logdir)/(mode+'-'+label+'.log')).write_text(raw,encoding='utf-8')
    if not ok:
        print(raw[-3500:])
        stop(f'{mode} {label} returned {p.returncode} or unexpected evidence.')
    print(f'PASS {mode} {label} in {time.monotonic()-then:.2f}s')


failed=[]
skipped=[]
checked=set()
completed=[]
total=0
seen=set()
pattern=re.compile(r'(^example\s+"[^"]+"\s*\{\s*assert\()([^{}]+)(\)\s*\})',re.M)
for tag in selected:
    if tag in typed and any(x in failed for x in scalar):
        skipped.append(tag)
        print('SKIP',tag,'until the scalar stage passes')
        continue
    try:
        base,helper,count=groups[tag]
        suite=root/(base+'.kleis')
        src=suite.read_text(encoding='utf-8')
        names=re.findall(r'^example\s+"([^"]+)"',src,re.M)
        if names!=inventory[tag] or len(names)!=count or len(set(names))!=count or seen.intersection(names):
            stop('Missing, duplicate, reordered or unexpected case in '+tag)
        seen.update(names)
        bad,n=pattern.subn(lambda m:m[1]+'¬('+m[2]+')'+m[3],src)
        if n!=count or src.count('assert(')!=count or src.count('example "')!=count:
            stop('Unexpected assertion shape in '+tag)
        (logdir/(tag+'-negations.txt')).write_text(bad,encoding='utf-8')
        prerequisites=[]
        if tag in scalar or tag in typed:
            prerequisites.append('at02_commit_core')
        if tag in scalar:
            prerequisites.append('at02_scalar_core')
        if tag in typed:
            prerequisites.extend(['at06_value_core','at06_pointer_core'])
        for name in prerequisites+[helper]:
            if name not in checked:
                run('check',root/(name+'.kleis'))
                checked.add(name)
        run('check',suite)
        run('test',suite)
        with tempfile.NamedTemporaryFile(mode='w',encoding='utf-8',dir=root,prefix='atoms_'+tag+'_negative_',suffix='.kleis') as f:
            f.write(bad)
            f.flush()
            run('check',Path(f.name))
            run('test',Path(f.name),True)
        if tag=='net':
            try:
                result=subprocess.run([sys.executable,'scripts/explore-atomics.py'],
                                      capture_output=True,text=True,timeout=timeout)
            except subprocess.TimeoutExpired:
                stop('AT07 explorer exceeded configured timeout.')
            (logdir/'reachability.log').write_text(result.stderr)
            if result.returncode:
                stop(result.stderr)
            evidence=json.loads(result.stdout)
            (logdir/'reachability.json').write_text(result.stdout)
            print('Complete net search',evidence['states'],'states',evidence['edges'],'edges')
        completed.append(tag)
        total+=count
        print('PASS',tag,count,'assertions and',count,'disproved negations')
    except SystemExit as exc:
        print(str(exc))
        failed.append(tag)
if identity()!=inputs:
    failed.append('changed inputs')
(logdir/'summary.json').write_text(json.dumps(dict(revision="R4.1",selection=requested,
    expected=sum(groups[k][2] for k in selected),failed=failed,completed=completed,skipped=skipped,
    passed_in_complete_suites=total,disproved_in_complete_suites=total),indent=2)+'\n')
if failed:
    stop('Review '+', '.join(failed)+' in the saved logs.')
print('Protected atomics R4.1',requested,'passed',total,'assertions and disproved',total,'negations.')
PY
