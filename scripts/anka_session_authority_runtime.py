#!/usr/bin/env python3
"""SM149 source preflight; Rust and guest selections explicitly laptop only."""
from __future__ import annotations
import argparse, hashlib, json, os, re, subprocess, sys
from pathlib import Path
from anka_native_events_runtime import (selected_storage, preflight as ne_preflight,
    focused_pass as ne_pass, storage_pass as tc145_pass, STORAGE_TEST)
from anka_signal_adapter_runtime import POLICIES as SA_POLICIES, FOCUSED as SA_STORAGE, GUEST
from anka_static_storage_regressions import exact_pass
from anka_stdio_runtime import refresh_build_inputs
from anka_unions_locale_runtime import guest_environment
ROOT=Path(__file__).resolve().parents[1]
MODULE='anka64::os::native_events::session_authority::tests::'
NE_MODULE='anka64::os::native_events::tests::'
MODES=('--native','--focused','--guest','--guest-only','--full-regression')
POLICIES={**SA_POLICIES,'ANKA_NATIVE_EVENTS_CONFIG':'native-events.conf',
          'ANKA_SESSION_AUTHORITY_CONFIG':'session-authority.conf'}
PREFIXES=('global','owner','session','global_control','owner_control','session_control')
KEYS={p+'_'+k for p in PREFIXES for k in ('records','bytes','work')}|{'subjects','actors','actors_per_subject','max_lineage','arena_bytes'}
TESTS=(
 'sm149_configurable_policy_and_atomic_install',
 'sm149_exact_membership_delegation_revocation_and_isolation',
 'sm149_lineage_limit_and_invalid_direct_takeover',
 'sm149_receipts_order_exact_policy_and_sealed_native_namespace',
 'sm149_native_channel_capacity_refusal_is_atomic',
 'sm149_sm_capacity_refusal_does_not_publish_native_event',
 'sm149_control_and_collection_survive_exhausted_data_work',
 'sm149_operation_cancel_commit_and_closed_session_custody',
 'sm149_exact_incarnation_death_reconnect_and_orphan_settlement',
 'sm149_actual_cleanup_exact_once_and_no_implicit_process_control',
 'sm149_generation_and_identity_overflow_refuse_without_publication',
 'sm149_subject_actor_ceiling_and_owner_work_persists_across_reuse',
 'sm149_historical_origin_death_and_receiver_replacement',
 'sm149_settle_and_collect_with_exhausted_ordinary_work',
 'sm149_reserved_control_capacity_is_independent_and_reusable',
)
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def policy(path):
    vals={}
    for line in path.read_text().splitlines():
        line=line.split('#',1)[0].strip()
        if not line:continue
        key,sep,value=line.partition('=');key,value=key.strip(),value.strip()
        if not sep or key not in KEYS or key in vals or not re.fullmatch('[0-9]+',value):raise ValueError('invalid/duplicate SM149 setting: '+line)
        n=int(value)
        if not 0<n<2**64:raise ValueError('SM149 outside representation: '+key)
        vals[key]=n
    if set(vals)!=KEYS:raise ValueError('missing SM149 settings: '+str(sorted(KEYS-vals.keys())))
    for child,parent in (('owner','global'),('session','global'),('owner_control','global_control'),('session_control','global_control')):
        for unit in ('records','bytes','work'):
            if vals[child+'_'+unit]>vals[parent+'_'+unit]:raise ValueError(child+' exceeds '+parent+' '+unit)
    if min(vals['owner_records'],vals['session_records'])<2 or vals['actors_per_subject']>vals['actors'] or vals['max_lineage']>vals['global_records']:raise ValueError('incompatible SM149 record policy')
    for scope in ('global','owner','session'):
        for unit in ('records','bytes','work'):
            if vals[scope+'_'+unit]+vals[scope+'_control_'+unit]>=2**64:raise ValueError('SM149 combined budget overflows: '+scope+' '+unit)
    return vals
def check_pins(root):
    pinned=json.loads((root/'config/session-authority-runtime-pins.json').read_text())
    if pinned.get('schema')!=1 or not pinned.get('sha256'):raise ValueError('empty/unknown SM149 baseline manifest')
    bad=[name for name,expected in pinned['sha256'].items() if sha(root/name)!=expected]
    if bad:raise ValueError('preservation check failed: '+', '.join(bad))
    return pinned['sha256']
def selection(mode):
    if mode not in MODES:raise ValueError('select exactly one SM149 mode')
    if mode=='--native':return []
    work=[('build',['cargo','test','--release','--lib','--no-run'],None)]
    if mode in ('--focused','--guest'):
        for label,module in (('sm149',MODULE),('ne147',NE_MODULE)):
            work.append((label,['cargo','test','--release','--lib',module,'--','--nocapture','--test-threads=1'],label))
    if mode in ('--focused','--guest','--guest-only'):
        for label,test in (('tc145-storage',STORAGE_TEST),('sa148-storage',SA_STORAGE)):
            work.append((label,['cargo','test','--release','--lib',test,'--','--exact','--nocapture','--test-threads=1'],test))
    if mode in ('--guest','--guest-only'):
        work.append(('fixed-point',['cargo','test','--release','--lib',GUEST,'--','--exact','--ignored','--nocapture','--test-threads=1'],GUEST))
    if mode=='--full-regression':
        work.append(('regression',['cargo','test','--release','--lib','--','--nocapture','--test-threads=1'],'FULL'))
    return work
def focused_pass(log):
    expected={MODULE+n for n in TESTS}
    found=re.findall(r'^test (\S+) \.\.\.',log,re.M)
    summaries=re.findall(r'^test result: .*$',log,re.M)
    return set(found)==expected and len(found)==len(expected) and len(summaries)==1 and summaries[0].startswith(f'test result: ok. {len(expected)} passed; 0 failed; 0 ignored;')
def fixed_point_pass(log):
    return (exact_pass(log,GUEST)
            and 'SA148 guest acceptance passed: exact complete fixed point, Stage-3=42, ABI-2=42' in log
            and re.search(r'SA148 exact fixed point: AOM=770520 image=500208 bytes',log) is not None)
def preflight(root,env):
    chosen={}
    for key,name in POLICIES.items():
        env.setdefault(key,str(root/'config'/name))
        if not env[key]:raise ValueError(key+' must name a file')
        path=Path(env[key])
        if not path.is_absolute():path=root/path
        env[key]=str(path)
        chosen[key]={'path':str(path),'sha256':sha(path)}
    selected_storage(root,env)
    p=policy(Path(env['ANKA_SESSION_AUTHORITY_CONFIG']))
    n,ne_names=ne_preflight(root,Path(env['ANKA_NATIVE_EVENTS_CONFIG']))
    # Representation/schedule preflight. Actual arena layout, allocation and
    # every reservation depend on Rust and are deliberately laptop checks.
    cost=(p['global_records']+p['global_control_records']+p['subjects']+p['actors']+n['records']+n['control_records'])*(p['max_lineage']*4+64)+1
    if cost>=2**64 or min(p['owner_work'],p['session_work'])<cost or min(p['global_control_work'],p['owner_control_work'],p['session_control_work'])<5*cost:raise ValueError('selected SM149 work policy cannot provision minimum cut')
    pins=check_pins(root)
    tests=(root/'src/anka64/os/native_events/session_authority/tests.rs').read_text()
    names=re.findall(r'^#\[test\]\s*\nfn (sm149_\w+)\(',tests,re.M)
    if tuple(names)!=TESTS or len(set(names))!=len(names):raise ValueError('SM149 focused inventory changed')
    native=(root/'src/anka64/os/native_events.rs').read_text()
    osrs=(root/'src/anka64/os.rs').read_text()
    syscall=(root/'src/anka64/os/native_events/syscall.rs').read_text()
    if ('pub mod session_authority;' not in native or 'r.actor_death(key)' not in native
        or 'Item::SessionOperation{service,status}' not in native or 'session_authority: None' not in osrs
        or 'session_authority' in syscall):raise ValueError('SM149 lifecycle or sealed dispatcher boundary missing')
    return chosen,p,n,ne_names,cost,pins
def run(mode,root=ROOT,environment=None,runner=subprocess.run):
    commands=selection(mode)
    env=dict(os.environ if environment is None else environment)
    root=root.resolve()
    env.setdefault('CARGO_TARGET_DIR',str(root/'target/signal-adapter-build'))
    chosen,p,n,ne_names,cost,pins=preflight(root,env)
    print('SM149 policy:',json.dumps(p,sort_keys=True),'selected attempt charge:',cost,flush=True)
    print('NE147 policy:',json.dumps(n,sort_keys=True),flush=True)
    print(f'SM149 source preflight: {len(pins)} exact predecessor/compilation files; {len(TESTS)} focused tests registered; {len(ne_names)} NE147 focused tests registered.',flush=True)
    if not commands:
        print('SM149 structural preflight passed; no Rust compilation, tests or guest execution.',flush=True)
        return 0
    deadline=guest_environment(env,json.loads(Path(env['ANKA_SA148_ACCEPTANCE_CONFIG']).read_text()))
    sources={}
    for folder in ('src','userspace','config','scripts','theories'):
        for path in sorted((root/folder).rglob('*')):
            if path.is_file() and path.suffix in ('.rs','.c','.h','.conf','.json','.py','.sh','.aom','.kleis'):sources[str(path.relative_to(root))]=sha(path)
    for name in ('Cargo.toml','Cargo.lock','build.rs'):
        if (root/name).is_file():sources[name]=sha(root/name)
    directory=root/'target/session-authority-acceptance';directory.mkdir(parents=True,exist_ok=True)
    result={'task':'SM149','selection':mode,'policy':p,'native_policy':n,'selected_policies':chosen,
            'source_sha256':sources,'sm149_tests':TESTS,'ne147_tests':ne_names,'checks':[],
            'selected_checks_passed':False,'guest_fixed_point_passed':False,'full_regression_passed':False}
    report=directory/('result-'+mode[2:]+'.json')
    def save():report.write_text(json.dumps(result,indent=2)+'\n')
    result['future_build_input_timestamps_refreshed']=refresh_build_inputs(root,sources)
    save()
    for label,cmd,expected in commands:
        log=directory/(label+'.log');log.unlink(missing_ok=True)
        print('SM149 '+label+': '+' '.join(cmd),flush=True)
        proc=runner([sys.executable,str(root/'scripts/run-anka-debug.py'),'--log',str(log),'--']+cmd,
                    cwd=str(root),env=deadline if label=='fixed-point' else env)
        output=log.read_text(errors='replace') if log.exists() else ''
        valid=proc.returncode==0 and bool(output)
        if expected=='sm149':valid=valid and focused_pass(output)
        elif expected=='ne147':valid=valid and ne_pass(output,ne_names)
        elif expected==STORAGE_TEST:valid=valid and tc145_pass(output)
        elif expected==GUEST:
            valid=valid and fixed_point_pass(output);result['guest_fixed_point_passed']=bool(valid)
        elif expected=='FULL':
            valid=valid and bool(re.search(r'^test result: ok\. [1-9][0-9]* passed; 0 failed;',output,re.M))
            result['full_regression_passed']=bool(valid)
        elif expected:valid=valid and exact_pass(output,expected)
        result['checks'].append({'phase':label,'command':cmd,'exit':proc.returncode,'passed':bool(valid),'log':str(log.relative_to(root)),'sha256':sha(log) if log.exists() else None})
        save()
        if not valid:return 1
    result['selected_checks_passed']=True;save()
    print('Selected SM149 runtime checks passed:',mode,report,flush=True)
    return 0
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    a=sys.argv[1:]
    if len(a)>1 or (a and a[0] not in MODES):parser.error('select one of '+', '.join(MODES))
    try:return run(a[0] if a else '--native')
    except (OSError,ValueError,subprocess.TimeoutExpired) as exc:print('SM149 preflight refused: '+str(exc),file=sys.stderr);return 2
if __name__=='__main__':raise SystemExit(main())
