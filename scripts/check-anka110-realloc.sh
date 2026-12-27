#!/usr/bin/env bash
# TC162 R2.1. Standalone Kleis checks only.
set -euo pipefail
cd "$(dirname "$0")/.."
export PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
python3 - <<'PY'
import os, re, shutil, subprocess, sys, tempfile
from pathlib import Path

def stop(msg):
    raise SystemExit('TC162 failed. '+msg)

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
suite = root/'anka110_realloc.kleis'
core = root/'anka110_realloc_core.kleis'
src = suite.read_text(encoding='utf-8')
names = re.findall(r'^example\s+"(TC162 [^"]+)"',src,re.M)
count = len(names)
if count != 111 or len(set(names)) != count:
    stop('Expected 111 distinct R2.1 examples.')
required = {
    'TC162 release either preserves state or consumes job',
    'TC162 idle state is fixed under every release',
    'TC162 consumed job cannot refund twice',
}
if not required.issubset(names):
    stop('Missing a release law or the concrete duplicate-refund regression.')
# Each example consists of exactly one assertion. Negate the entire body,
# including any leading universal quantifiers. Keep the same import directory.
pattern = re.compile(r'(^example\s+"TC162 [^"]+"\s*\{\s*assert\()([^{}]+)(\)\s*\})',re.M)
bad, n = pattern.subn(lambda m: m[1]+'¬('+m[2]+')'+m[3],src)
if n!=count or src.count('assert(')!=count or src.count('example "')!=count:
    stop('Witness inventory or assertion shape changed.')
print(f'Kleis {exe}   working directory {cwd}   timeout {timeout}s per invocation')
def run(mode,path,negative=False):
    label = 'negations' if negative else path.name
    print(f'Running kleis {mode} on {label}')
    try:
        p = subprocess.run([exe,mode,str(path)],cwd=cwd,timeout=int(timeout),
                           stdout=subprocess.PIPE,stderr=subprocess.STDOUT,encoding='utf-8',errors='replace')
    except subprocess.TimeoutExpired as exc:
        print((exc.stdout or b'').decode('utf-8','replace'))
        stop(f'{label} exceeded {timeout}s.')
    raw = p.stdout
    out = re.sub(r'\x1b\[[0-9;]*m','',raw)
    ok = p.returncode == (1 if negative else 0)
    ok &= not re.search(r'Assertion (?:unknown|failed)|parse error|import error|type error|panicked at',out,re.I)
    if mode == 'test':
        rows = re.findall(r'^\s*([✅❌])\s+(TC162 [^\n]+?)\s*$',out,re.M)
        wanted = '❌' if negative else '✅'
        ok &= sorted(rows)==sorted((wanted,name) for name in names)
        if negative:
            disproved = re.findall(r'^\s*❌\s+(TC162 [^\n]+?)\s*\n\s*Assertion disproved by Z3\.',out,re.M)
            ok &= sorted(disproved)==sorted(names) and out.count('Assertion disproved by Z3.')==count
            ok &= f'0/{count} examples passed ({count} failed)' in out
        else:
            ok &= f'✅ {count} examples passed' in out and 'Assertion disproved by Z3.' not in out
    logdir = os.getenv('TC162_LOG_DIR')
    if logdir:
        (Path(logdir)/(mode+'-'+label+'.log')).write_text(raw,encoding='utf-8')
    if not ok:
        print(raw)
        stop(f'{mode} {label} returned {p.returncode} or unexpected evidence.')
    print(f'PASS {mode} {label}')

run('check',core)
run('check',suite)
run('test',suite)
with tempfile.NamedTemporaryFile(mode='w',encoding='utf-8',dir=root,prefix='tc162_negative_',suffix='.kleis') as f:
    f.write(bad)
    f.flush()
    run('check',Path(f.name))
    run('test',Path(f.name),True)
print(f'TC162 R2.1 passed {count} assertions and disproved {count} negations.')
PY
