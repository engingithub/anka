#!/usr/bin/env bash
# TC163 R1. Standalone Kleis checks only.
set -euo pipefail
cd "$(dirname "$0")/.."
export PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
python3 - <<'PY'
import os, re, shutil, subprocess, sys, tempfile
from pathlib import Path

def stop(msg):
    raise SystemExit('TC163 failed. '+msg)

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
logdir = Path(os.environ['TC163_LOG_DIR']) if os.environ.get('TC163_LOG_DIR') else None
if logdir:
    logdir.mkdir(parents=True,exist_ok=True)
groups={'classes':92,'calls':69,'dispatch':28,'limits':51}
requested=os.environ.get('TC163_SUITE','all')
if requested!='all' and requested not in groups:
    stop('TC163_SUITE must be all, classes, calls, dispatch or limits.')
selected=groups if requested=='all' else {requested:groups[requested]}
def identity():
    hashes={}
    def observe(path):
        if path.name in hashes: return
        if not path.is_file() or path.resolve().parent!=root:
            stop('Missing or nonlocal Anka import '+str(path))
        hashes[path.name]=digest(path)
        for name in re.findall(r'^\s*import\s+"([^"]+)"',path.read_text(encoding='utf-8'),re.M):
            if name.startswith('anka') and name.endswith('.kleis'):
                observe(root/name)
    for tag in selected:
        observe(root/('anka110_c32_'+tag+'.kleis'))
    return dict(kleis=exe,executable_sha256=digest(Path(exe)),stdlib=str(cwd/'stdlib'),
                prelude_sha256=digest(cwd/'stdlib/prelude.kleis'),sources=hashes,
                timeout_seconds=timeout,selection=selected)
inputs=identity()
if logdir:
    (logdir/'inputs.json').write_text(json.dumps(inputs,indent=2,sort_keys=True)+'\n')
print('Kleis',exe,'SHA-256',inputs['executable_sha256'])
print('Working directory',cwd,'timeout',timeout,'seconds per invocation')
print('Selected suites',selected)
# Derive spellings independently of the packed Kleis constants.
def check_names():
    src=(root/'anka110_c32_classes_core.kleis').read_text(encoding='utf-8')
    actual=re.findall(r'n=cf_u\((\d+)\) ∧ word=cf_u\((\d+)\) then CFound\((\w+)\)',src)
    expected=[]
    for word in 'alnum alpha blank cntrl digit graph lower print punct space upper xdigit'.split():
        k='CXControl' if word=='cntrl' else 'CX'+word.capitalize()
        expected.append((str(len(word)),str(int.from_bytes(word.encode('ascii'),'little')),k))
    if actual!=expected:
        stop('Class spelling, length or identity differs from the pinned twelve names.')
if 'classes' in selected or 'dispatch' in selected:
    check_names()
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
        if logdir: (logdir/(mode+'-'+label+'.log')).write_text(partial,encoding='utf-8')
        print(partial[-2500:])
        stop(f'{label} exceeded {timeout}s.')
    raw = p.stdout
    out = re.sub(r'\x1b\[[0-9;]*m','',raw)
    ok = p.returncode == (1 if negative else 0)
    ok &= not re.search(r'Assertion (?:unknown|failed|inconclusive)|solver returned unknown|timed out|parse error|import error|type error|panicked at',out,re.I)
    if mode == 'test':
        rows = re.findall(r'^\s*([✅❌])\s+(TC163 [^\n]+?)\s*$',out,re.M)
        wanted = '❌' if negative else '✅'
        ok &= sorted(rows)==sorted((wanted,name) for name in names)
        if negative:
            disproved = re.findall(r'^\s*❌\s+(TC163 [^\n]+?)\s*\n\s*Assertion disproved by Z3\.',out,re.M)
            ok &= sorted(disproved)==sorted(names) and out.count('Assertion disproved by Z3.')==count
            ok &= f'0/{count} examples passed ({count} failed)' in out
        else:
            ok &= f'✅ {count} examples passed' in out and 'Assertion disproved by Z3.' not in out
    if logdir:
        (Path(logdir)/(mode+'-'+label+'.log')).write_text(raw,encoding='utf-8')
    if not ok:
        print(raw[-3500:])
        stop(f'{mode} {label} returned {p.returncode} or unexpected evidence.')
    print(f'PASS {mode} {label} in {time.monotonic()-then:.2f}s')

failed=[]
seen=set()
total=0
pattern=re.compile(r'(^example\s+"TC163 [^"]+"\s*\{\s*assert\()([^{}]+)(\)\s*\})',re.M)
for tag,count in selected.items():
    try:
        suite=root/('anka110_c32_'+tag+'.kleis')
        core=root/('anka110_c32_'+tag+'_core.kleis')
        src=suite.read_text(encoding='utf-8')
        names=re.findall(r'^example\s+"(TC163 [^"]+)"',src,re.M)
        if len(names)!=count or len(set(names))!=count or seen.intersection(names):
            stop('Missing or duplicate case in '+tag)
        seen.update(names)
        bad,n=pattern.subn(lambda m:m[1]+'¬('+m[2]+')'+m[3],src)
        if n!=count or src.count('assert(')!=count or src.count('example "')!=count:
            stop('Unexpected assertion shape in '+tag)
        if logdir:
            (logdir/(tag+'-negations.txt')).write_text(bad,encoding='utf-8')
        run('check',core)
        run('check',suite)
        run('test',suite)
        with tempfile.NamedTemporaryFile(mode='w',encoding='utf-8',dir=root,prefix='tc163_'+tag+'_negative_',suffix='.kleis') as f:
            f.write(bad)
            f.flush()
            run('check',Path(f.name))
            run('test',Path(f.name),True)
        total+=count
    except SystemExit as exc:
        print(str(exc))
        failed.append(tag)
if identity()!=inputs:
    stop('Tool or source identity changed during the run.')
if failed:
    stop('Review '+', '.join(failed)+' in the saved logs.')
print('TC163 R1',requested,'passed',total,'assertions and disproved',total,'negations.')
PY
