#!/usr/bin/env bash
# TC164 R1. Standalone Kleis checks only.
set -euo pipefail
cd "$(dirname "$0")/.."
unset PYTHONOPTIMIZE
export PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
python3 - <<'PY'
import os, re, shutil, subprocess, sys, tempfile
from pathlib import Path

def stop(msg):
    raise SystemExit('TC164 failed. '+msg)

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
logdir = Path(os.environ['TC164_LOG_DIR']) if os.environ.get('TC164_LOG_DIR') else None
if logdir:
    logdir.mkdir(parents=True,exist_ok=True)
groups={'values':81,'tables':78,'calls':55,'limits':56}
requested=os.environ.get('TC164_SUITE','all')
if requested!='all' and requested not in groups:
    stop('TC164_SUITE must be all, values, tables, calls or limits.')
selected=groups if requested=='all' else {requested:groups[requested]}
# Read only pinned decimal C initializers. No compiler, host Unicode mapping
# or execution of C expressions is used to check the Kleis observations.
def map_inputs():
    paths=['third_party/gnu-unicode/build.json','userspace/lib/unicode/toupper.c','userspace/lib/unicode/tolower.c']
    hashes={name:digest(Path(name)) for name in paths}
    if hashes[paths[0]]!='a23e9531bdfe5363838674fb761b34b3744bb4c743778e46a486ff51830bc47d':
        stop('Unicode recipe differs from the TC164 R1 reference.')
    meta=json.loads(Path(paths[0]).read_bytes())
    want={s['file']:s['sha256'] for s in meta['translation_units']}
    if meta['unicode_version']!='17.0.0' or any(hashes[k]!=want[k] for k in paths[1:]):
        stop('Pinned Unicode 17 table identity mismatch.')
    return hashes

def data_check():
    tables={}
    for lower,op,blocks in [(0,'toupper',44),(1,'tolower',37)]:
        source=Path('userspace/lib/unicode/'+op+'.c').read_text(encoding='utf-8')
        init=source.split('anka_'+op+' =',1)[1].split('};',1)[0]
        groups=re.findall(r'\{([\s,\d-]+)\}',init)
        rows=[[int(n) for n in re.findall(r'-?\d+',part)] for part in groups]
        if [len(row) for row in rows]!=[2,1024,blocks*128]:
            stop('Unexpected component lengths for '+op)
        one,two,three=rows
        for offsets,width,total in ((one,512,len(two)),(two,128,len(three))):
            if any(b!=-1 and (b<0 or b%width or b+width>total) for b in offsets):
                stop('Out-of-range component in '+op)
        tables[lower]=rows
    def simple(lower,c):
        if c<0 or c>0x10ffff or 0xd800<=c<=0xdfff or c>>16>=2:
            return c
        one,two,three=tables[lower]
        first=one[c>>16]
        if first<0: return c
        second=two[first+((c>>7)&511)]
        return c if second<0 else c+three[second+(c&127)]
    source=(root/'anka110_c32case_values.kleis').read_text(encoding='utf-8')
    fixtures=[[0,233,201],[1,201,233],[0,223,223],[1,304,105],[0,305,73],[1,7838,223],[0,962,931],[0,963,931],[1,931,963],[0,1072,1040],[1,1040,1072],[0,64259,64259],[0,66600,66560],[1,66560,66600],[0,128512,128512],[1,1114111,1114111],[0,55295,55295],[1,57344,57344]]
    observations=[]
    for lower,c,m in fixtures:
        step='cf_u(%d)'%(m-c) if m>=c else 'bvsub(cf_u(0),cf_u(%d))'%(c-m)
        assertion='assert(cv_pinned(%s,cf_u(%d),%s,cf_u(%d)))'%('cf_yes()' if lower else 'cf_no()',c,step,m)
        if source.count(assertion)!=1 or simple(lower,c)!=m:
            stop('Table or Kleis observation mismatch at U+%04X for %s'%(c,'lower' if lower else 'upper'))
        observations.append(dict(lower=bool(lower),input=c,output=m))
    if source.count('assert(cv_pinned(')!=len(fixtures):
        stop('Unaccounted table witness.')
    for lower in (0,1):
        for c in range(128):
            expected=c+32 if lower and 65<=c<=90 else c-32 if not lower and 97<=c<=122 else c
            if simple(lower,c)!=expected: stop('ASCII disagreement at '+str(c))
        for c in range(0x20000):
            if 0xd800<=c<=0xdfff: continue
            v=simple(lower,c)
            if not (0<=v<=0x10ffff) or 0xd800<=v<=0xdfff:
                stop('Invalid scalar output at '+str(c))
    if logdir:
        (logdir/'unicode.json').write_text(json.dumps(dict(hashes=map_inputs(),vectors=observations,
           ascii_observations=256,represented_scalars_per_direction=129024),indent=2)+'\n')
    print('PASS pinned table shape, scalar closure, ASCII agreement and',len(fixtures),'Kleis mapping vectors')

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
    observe(root/'anka110_c32case_values.kleis')
    for tag in selected:
        observe(root/('anka110_c32case_'+tag+'.kleis'))
    return dict(kleis=exe,executable_sha256=digest(Path(exe)),stdlib=str(cwd/'stdlib'),
                prelude_sha256=digest(cwd/'stdlib/prelude.kleis'),sources=hashes,
                timeout_seconds=timeout,selection=selected,unicode=map_inputs())
inputs=identity()
data_check()
if logdir:
    (logdir/'inputs.json').write_text(json.dumps(inputs,indent=2,sort_keys=True)+'\n')
print('Kleis',exe,'SHA-256',inputs['executable_sha256'])
print('Working directory',cwd,'timeout',timeout,'seconds per invocation')
print('Selected suites',selected)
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
        rows = re.findall(r'^\s*([✅❌])\s+(TC164 [^\n]+?)\s*$',out,re.M)
        wanted = '❌' if negative else '✅'
        ok &= sorted(rows)==sorted((wanted,name) for name in names)
        if negative:
            disproved = re.findall(r'^\s*❌\s+(TC164 [^\n]+?)\s*\n\s*Assertion disproved by Z3\.',out,re.M)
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
pattern=re.compile(r'(^example\s+"TC164 [^"]+"\s*\{\s*assert\()([^{}]+)(\)\s*\})',re.M)
for tag,count in selected.items():
    try:
        suite=root/('anka110_c32case_'+tag+'.kleis')
        core=root/('anka110_c32case_'+tag+'_core.kleis')
        src=suite.read_text(encoding='utf-8')
        names=re.findall(r'^example\s+"(TC164 [^"]+)"',src,re.M)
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
        with tempfile.NamedTemporaryFile(mode='w',encoding='utf-8',dir=root,prefix='tc164_'+tag+'_negative_',suffix='.kleis') as f:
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
print('TC164 R1',requested,'passed',total,'assertions and disproved',total,'negations.')
PY
