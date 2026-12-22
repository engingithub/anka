#!/usr/bin/env python3
"""NE147 source preflight and explicit laptop-only runtime acceptance."""
from __future__ import annotations
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[1]
MODULE='anka64::os::native_events::tests::'
STORAGE_TEST='anka64::userspace_rebuild::stdio_tests::tc145_stdio_storage_and_current_module_preflight'
STORAGE_ENV='ANKA_COMPILER_STORAGE_CONFIG'
STORAGE_DEFAULT='config/compiler-storage-large.conf'
MODES=('--native','--focused','--full-regression','--storage-preflight-only')
FILES=(
    'src/anka64/os.rs','src/anka64/dev_runner.rs','src/anka64/dev_monitor.rs',
    'src/anka64/os/native_events.rs','src/anka64/os/native_events/policy.rs',
    'src/anka64/os/native_events/operation.rs','src/anka64/os/native_events/session.rs',
    'src/anka64/os/native_events/syscall.rs','src/anka64/os/native_events/tests.rs',
    'config/native-events.conf','scripts/anka_native_events_runtime.py',
    'scripts/check-anka110-native-events-runtime.sh','src/anka64/core.rs',STORAGE_DEFAULT,
)
KEYS={'records','control_records','owner_records','owner_control_records','channel_records',
      'global_bytes','owner_bytes','channel_bytes','global_work','owner_work'}

def policy(path):
    # Cheap textual preflight only; actual Rust layout/reservation and cross
    # field validation take place in Policy::validate on the laptop.
    result={}
    for raw in path.read_text().splitlines():
        line=raw.split('#',1)[0].strip()
        if not line:continue
        key,sep,value=line.partition('=')
        key,value=key.strip(),value.strip()
        if not sep or key not in KEYS or key in result or not re.fullmatch('[0-9]+',value):
            raise ValueError(f'invalid/duplicate NE147 setting: {line}')
        amount=int(value)
        if not 0<amount<2**64:raise ValueError(f'NE147 setting outside representation: {key}')
        result[key]=amount
    if set(result)!=KEYS:raise ValueError(f'missing settings: {sorted(KEYS-result.keys())}')
    for child,parent in (('owner_records','records'),('owner_control_records','control_records'),
                         ('channel_records','owner_records'),('owner_bytes','global_bytes'),
                         ('channel_bytes','owner_bytes'),('owner_work','global_work')):
        if result[child]>result[parent]:raise ValueError(f'{child} exceeds {parent}')
    if min(result['records'],result['owner_records'])<2:raise ValueError('endpoint plus root grant require two records')
    return result

def selected_storage(root,env):
    # Match the established compiler acceptance profile; an explicit selection
    # (including an invalid/empty value) never falls back to another policy.
    env.setdefault(STORAGE_ENV, str(root/STORAGE_DEFAULT))
    value=env[STORAGE_ENV]
    if not value:raise ValueError(f'empty {STORAGE_ENV}')
    path=Path(value)
    if not path.is_absolute():path=root/path
    # The actual Rust CompilerStorageProfile parser and reservation preflight
    # remain authoritative. Check the bounded file before invoking Cargo.
    with path.open('rb') as stream:raw=stream.read(4097)
    if len(raw)>4096:raise ValueError('compiler storage profile exceeds 4096 bytes')
    keys={'version','compiler_owner_bytes','custodian_owner_bytes','retained_bytes',
          'transient_bytes','global_bytes'}
    result={}
    for line in raw.decode('utf-8').splitlines():
        if not line or line.startswith('#'):continue
        key,sep,value=line.partition('=')
        if not sep or key not in keys or key in result or not re.fullmatch('[0-9]+',value):
            raise ValueError(f'invalid/duplicate compiler storage setting: {line}')
        result[key]=int(value)
    if result.keys()!=keys or result['version']!=1:
        raise ValueError('compiler storage profile requires all six version-1 keys')
    # These are the existing page and representation bounds, not new quotas.
    if any(not 0<n<=2**32 or n%4096 for key,n in result.items() if key!='version'):
        raise ValueError('compiler storage ceiling outside page/representation bounds')
    for child,parent in (('compiler_owner_bytes','global_bytes'),
                         ('custodian_owner_bytes','global_bytes'),
                         ('retained_bytes','custodian_owner_bytes'),
                         ('transient_bytes','custodian_owner_bytes')):
        if result[child]>result[parent]:raise ValueError(f'{child} exceeds {parent}')
    env[STORAGE_ENV]=str(path)
    return path,result,hashlib.sha256(raw).hexdigest()

def tests(root):
    names=re.findall(r'^#\[test\]\s*\nfn (ne147_[a-z0-9_]+)\(', (root/FILES[8]).read_text(),re.M)
    if not names or len(names)!=len(set(names)):raise ValueError('empty or duplicate focused tests')
    return names

def preflight(root,selected):
    p=policy(selected)
    osrs=(root/FILES[0]).read_text()
    sysrs=(root/FILES[7]).read_text()
    reg=(root/FILES[3]).read_text()
    # Source consistency only. These checks cannot establish Rust type
    # correctness, actual transition behavior or guest acceptance.
    numbers=re.findall(r'pub const SYS_\w+\s*:\s*u64\s*=\s*(\d+)',osrs)
    if len(numbers)!=len(set(numbers)) or numbers.count('38')!=1:
        raise ValueError('duplicate or missing native syscall number')
    for fragment in ('&& !self.native_paused','&& self.native_wait.is_none()',
                     'self.native_on_death(key)','self.native_reap_ready(child_key)',
                     'ProcessResult::Forced => (3, 0)','SYS_NATIVE_EVENT => self.handle_native_event'):
        if fragment not in osrs:raise ValueError('native lifecycle/dispatch binding missing: '+fragment)
    for fragment in ('k[..3].iter().any(Option::is_some)','self.native_wait_install','self.native_control'):
        if fragment not in sysrs:raise ValueError('native syscall binding missing: '+fragment)
    for fragment in ('try_reserve_exact','self.next=id.checked_add(1)','session_cut','native_syscall_identity'):
        if fragment not in reg:raise ValueError('native registry binding missing: '+fragment)
    if '3 => ProcessResult::Forced' not in (root/FILES[1]).read_text() or 'ProcessResult::Forced =>' not in (root/FILES[2]).read_text():
        raise ValueError('forced outcome consumer missing')
    # The restricted application and compiler declarations must not acquire
    # ambient access merely because the ordinary kernel has a new syscall.
    if 'SYS_NATIVE_EVENT' in (root/'src/anka64/os/application_run.rs').read_text():
        raise ValueError('unexpected restricted application admission')
    return p,tests(root)

def selection(mode):
    if mode not in MODES:raise ValueError('select one NE147 mode')
    if mode=='--native':return []
    if mode=='--storage-preflight-only':
        return [('storage-preflight',['cargo','test','--release','--lib',STORAGE_TEST,
                                     '--','--exact','--nocapture','--test-threads=1'])]
    commands=[('build',['cargo','test','--release','--lib','--no-run']),
        ('focused',['cargo','test','--release','--lib',MODULE,'--','--nocapture','--test-threads=1'])]
    if mode=='--full-regression':
        commands.append(('regression',['cargo','test','--release','--lib','--','--nocapture','--test-threads=1']))
    return commands

def focused_pass(output,names):
    expected={MODULE+n for n in names}
    matches=re.findall(r'^test (anka64::os::native_events::tests::ne147_\w+) \.\.\.',output,re.M)
    # Each exact test must be reported once. A zero-test Cargo filter or
    # unrelated passing suite cannot establish focused acceptance.
    return set(matches)==expected and len(matches)==len(expected) and bool(re.search(
        rf'^test result: ok\. {len(expected)} passed; 0 failed; 0 ignored;',output,re.M))

def storage_pass(output):
    # Must run the one previously failing test, not a zero-test filter or a
    # different passing suite. Allow the existing debug logs after its name.
    matches=re.findall(r'^test (\S+) \.\.\.',output,re.M)
    summaries=re.findall(r'^test result: .*$',output,re.M)
    return matches==[STORAGE_TEST] and len(summaries)==1 and summaries[0].startswith(
        'test result: ok. 1 passed; 0 failed; 0 ignored;')

def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()

def run(mode,root=ROOT,environment=None,runner=subprocess.run):
    commands=selection(mode)
    env=dict(os.environ if environment is None else environment)
    env.setdefault('ANKA_NATIVE_EVENTS_CONFIG',str(root/'config/native-events.conf'))
    env.setdefault('CARGO_TARGET_DIR',str(root/'target/checked-integer-build'))
    storage_path,storage,storage_sha=selected_storage(root,env)
    chosen=Path(env['ANKA_NATIVE_EVENTS_CONFIG'])
    if not chosen.is_absolute():chosen=root/chosen
    p,names=preflight(root,chosen)
    print(f'NE147 selected policy {chosen}: {json.dumps(p,sort_keys=True)}',flush=True)
    print(f'NE147 selected compiler storage {storage_path}: {json.dumps(storage,sort_keys=True)}',flush=True)
    print(f'NE147 registered {len(names)} focused tests; source checks only.',flush=True)
    if not commands:
        print('NE147 native preflight passed; Rust compilation and tests not run.',flush=True)
        return 0
    env['ANKA_NATIVE_EVENTS_CONFIG']=str(chosen)
    directory=root/'target/native-event-acceptance';directory.mkdir(parents=True,exist_ok=True)
    manifest={}
    for folder in ('src','userspace','config','scripts','theories'):
        for file in sorted((root/folder).rglob('*')):
            if file.is_file() and file.suffix in ('.rs','.c','.h','.conf','.json','.py','.sh','.aom','.kleis'):
                manifest[str(file.relative_to(root))]=sha(file)
    for name in ('Cargo.toml','Cargo.lock','build.rs'):
        if (root/name).is_file():manifest[name]=sha(root/name)
    evidence={'task':'NE147','selection':mode,'policy_path':str(chosen),'policy_sha256':sha(chosen),
              'policy':p,'compiler_storage_policy_path':str(storage_path),
              'compiler_storage_policy_sha256':storage_sha,'compiler_storage_policy':storage,
              'source_sha256':manifest,'tests':names,'checks':[],'selected_checks_passed':False}
    report=directory/('result-'+mode[2:]+'.json')
    def save():report.write_text(json.dumps(evidence,indent=2)+'\n')
    save()
    for label,cmd in commands:
        print('NE147 '+label+': '+' '.join(cmd),flush=True)
        log=directory/(label+'.log');log.unlink(missing_ok=True)
        result=runner([sys.executable,str(root/'scripts/run-anka-debug.py'),'--log',str(log),'--']+cmd,cwd=str(root),env=env)
        output=log.read_text(errors='replace') if log.exists() else ''
        passed=result.returncode==0 and bool(output)
        if label=='focused':passed=passed and focused_pass(output,names)
        if label=='storage-preflight':passed=passed and storage_pass(output)
        if label=='regression':passed=passed and bool(re.search(r'^test result: ok\. [1-9][0-9]* passed; 0 failed;',output,re.M))
        evidence['checks'].append({'phase':label,'command':cmd,'exit':result.returncode,'passed':bool(passed),
                                  'log':str(log.relative_to(root)),'sha256':sha(log) if log.exists() else None})
        save()
        if not passed:return 1
    evidence['selected_checks_passed']=True;save()
    print('Selected NE147 runtime checks passed:',mode,report,flush=True)
    return 0

def main():
    p=argparse.ArgumentParser(description=__doc__)
    a=sys.argv[1:]
    if len(a)>1 or (a and a[0] not in MODES):p.error('select one of '+', '.join(MODES))
    try:return run(a[0] if a else '--native')
    except (OSError,ValueError) as e:print('NE147 preflight refused: '+str(e),file=sys.stderr);return 2
if __name__=='__main__':raise SystemExit(main())
