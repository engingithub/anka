#!/usr/bin/env python3
"""SA148 trusted-terminal acceptance. Default/native never invokes Rust."""
from __future__ import annotations
import codecs, json, os, re, subprocess, sys, threading
from pathlib import Path
import anka_session_authority_runtime as sm
from anka_static_storage_regressions import exact_pass
from anka_stdio_runtime import refresh_build_inputs
from anka_regex_audit import limits
from anka_unions_locale_runtime import guest_environment

ROOT=Path(__file__).resolve().parents[1]
MOD='anka64::os::native_events::session_authority::terminal::tests::'
TESTS=tuple(MOD+n for n in (
    'sa148_terminal_latest_exact_route_and_receive_only',
    'sa148_terminal_detach_reattach_and_revocation_exact',
    'sa148_terminal_real_protected_guest_wait_and_interrupt',
    'sa148_terminal_commit_wins_and_stale_ticket_never_retargets',
    'sa148_terminal_unarmed_and_independent_native_cancel',
    'sa148_terminal_completion_prepaid_despite_exhausted_native_work',
    'sa148_terminal_death_no_implicit_session_close_and_cleanup',
    'sa148_terminal_shutdown_is_independent_and_wakes',
    'sa148_terminal_admission_refusal_atomic'))
GUEST=MOD+'sa148_terminal_native_c_protected_callback'
MODES=('--native','--focused','--guest-only','--full-regression')

def focused_pass(log):
    passed=re.findall(r'^test (\S+) \.\.\. ok$',log,re.M)
    ignored=re.findall(r'^test (\S+) \.\.\. ignored(?:,.*)?$',log,re.M)
    names=re.findall(r'^test (\S+) \.\.\.',log,re.M)
    summaries=re.findall(r'^test result: .*$',log,re.M)
    return (len(passed)==len(TESTS) and set(passed)==set(TESTS) and
            ignored==[GUEST] and len(names)==len(TESTS)+1 and
            len(summaries)==1 and summaries[0].startswith(
                f'test result: ok. {len(TESTS)} passed; 0 failed; 1 ignored;'))

def run_mirrored(command, *, log, cwd, env, runner=subprocess.run, mirror=None, **kwargs):
    """Keep the exact on-disk output while mirroring progress as it arrives.

    The existing subprocess.run/watchdog still owns deadlines and cleanup.
    Reading the regular log file in bounded chunks never backpressures the
    child on a second pipe, and incremental decoding handles split UTF-8.
    """
    mirror=sys.stdout if mirror is None else mirror
    done=threading.Event()
    errors=[]
    with log.open('w') as out, log.open('rb') as view:
        def follow():
            decoder=codecs.getincrementaldecoder('utf-8')(errors='replace')
            try:
                while True:
                    data=view.read(65536)
                    if data:
                        mirror.write(decoder.decode(data))
                        mirror.flush()
                    elif done.is_set():
                        mirror.write(decoder.decode(b'',final=True))
                        mirror.flush()
                        break
                    else:
                        done.wait(0.1)
            except Exception as exc:
                errors.append(exc)
        follower=threading.Thread(target=follow,name='sa148-log-mirror')
        follower.start()
        try:
            proc=runner(command,cwd=cwd,env={**env,'PYTHONUNBUFFERED':'1'},
                        stdout=out,stderr=subprocess.STDOUT,**kwargs)
        finally:
            done.set()
            follower.join()
    if errors:raise errors[0]
    return proc

def run(mode,root=ROOT,environment=None,runner=subprocess.run):
    if mode not in MODES:raise ValueError('select exactly one SA148 terminal mode')
    env=dict(os.environ if environment is None else environment)
    env.setdefault('CARGO_TARGET_DIR',str(root/'target/signal-adapter-build'))
    chosen,p,n,ne_names,cost,pins=sm.preflight(root,env)
    deadline=guest_environment(env,json.loads(Path(env['ANKA_SA148_ACCEPTANCE_CONFIG']).read_text()))
    source=(root/'src/anka64/os/native_events/session_authority/terminal/tests.rs').read_text()
    names=re.findall(r'^fn (sa148_terminal_\w+)\(',source,re.M)
    if tuple(MOD+x for x in names)!=TESTS+(GUEST,):raise ValueError('terminal witness inventory changed')
    sources={}
    for folder in ('src','userspace','config','scripts','theories'):
        for f in sorted((root/folder).rglob('*')):
            if f.is_file() and f.suffix in ('.rs','.c','.h','.conf','.json','.py','.sh','.aom','.kleis'):
                sources[str(f.relative_to(root))]=sm.sha(f)
    for name in ('Cargo.toml','Cargo.lock','build.rs'):
        if (root/name).is_file():sources[name]=sm.sha(root/name)
    directory=root/'target/terminal-acceptance';directory.mkdir(parents=True,exist_ok=True)
    report=directory/('result-'+mode[2:]+'.json')
    evidence={'task':'SA148 trusted terminal','selection':mode,'selected_policies':chosen,
              'native_policy':n,'session_policy':p,'predecessor_pins':len(pins),
              'source_sha256':sources,'focused_tests':TESTS,'protected_c_test':GUEST,
              'checks':[],'selected_checks_passed':False,'guest_fixed_point_passed':False}
    def save():report.write_text(json.dumps(evidence,indent=2)+'\n')
    def record(label,cmd,valid,rc,log):
        evidence['checks'].append({'phase':label,'command':cmd,'exit':rc,'passed':bool(valid),
                'log':str(log.relative_to(root)),'sha256':sm.sha(log) if log.is_file() else None})
        save()
    save()
    print(f'SA148 terminal: {len(pins)} exact predecessor pins; {len(TESTS)} focused + one protected C witness',flush=True)
    if mode in ('--native','--focused'):
        fixture=directory/'terminal-native.bin';fixture.unlink(missing_ok=True)
        env['ANKA_TERMINAL_NATIVE_FIXTURE']=str(fixture)
        deadline['ANKA_TERMINAL_NATIVE_FIXTURE']=str(fixture)
        log=directory/'native.log';cmd=[sys.executable,'scripts/test_anka110_terminal_native.py']
        proc=run_mirrored(cmd,log=log,cwd=str(root),env=env,runner=runner,
                          timeout=limits()['worker_timeout_seconds'])
        output=log.read_text(errors='replace')
        valid=(proc.returncode==0 and fixture.is_file() and fixture.stat().st_size>32 and
               'SA148 terminal: four byte-identical AOMs and exact selected module link' in output)
        if valid:evidence['native_fixture_sha256']=sm.sha(fixture)
        record('native',cmd,valid,proc.returncode,log)
        if not valid:return 1
    if mode!='--native':
        evidence['future_build_input_timestamps_refreshed']=refresh_build_inputs(root,sources)
        save()
        if mode=='--focused':
            jobs=(('build',['cargo','test','--release','--lib','--no-run'],None),
                  ('terminal',['cargo','test','--release','--lib',MOD,'--','--nocapture','--test-threads=1'],focused_pass),
                  ('protected-c',['cargo','test','--release','--lib',GUEST,'--','--exact','--ignored','--nocapture','--test-threads=1'],lambda out:exact_pass(out,GUEST)))
            for label,cmd,check in jobs:
                log=directory/(label+'.log');log.unlink(missing_ok=True)
                proc=runner([sys.executable,str(root/'scripts/run-anka-debug.py'),'--log',str(log),'--']+cmd,
                            cwd=str(root),env=deadline if label=='protected-c' else env)
                output=log.read_text(errors='replace') if log.is_file() else ''
                valid=proc.returncode==0 and bool(output) and (check is None or check(output))
                record(label,cmd,valid,proc.returncode,log)
                if not valid:return 1
        # Reuse the predecessor acceptance, including its exact guest image
        # size/byte comparison and its fail-closed focused inventory.
        cmd=[sys.executable,'scripts/anka_session_authority_runtime.py',mode]
        log=directory/('predecessor-'+mode[2:]+'.log')
        predecessor=root/'target/session-authority-acceptance'/('result-'+mode[2:]+'.json')
        predecessor.unlink(missing_ok=True)
        print('SA148 predecessor log: '+str(log),flush=True)
        proc=run_mirrored(cmd,log=log,cwd=str(root),env=env,runner=runner)
        prior=json.loads(predecessor.read_text()) if predecessor.is_file() else {}
        valid=proc.returncode==0 and prior.get('selection')==mode and prior.get('selected_checks_passed') is True
        if mode=='--guest-only':
            valid=valid and prior.get('guest_fixed_point_passed') is True
            evidence['guest_fixed_point_passed']=bool(valid)
        if mode=='--full-regression':valid=valid and prior.get('full_regression_passed') is True
        if predecessor.is_file():evidence['predecessor_result_sha256']=sm.sha(predecessor)
        record('predecessor',cmd,valid,proc.returncode,log)
        if not valid:return 1
    evidence['selected_checks_passed']=True;save()
    print('Selected SA148 trusted terminal checks passed:',mode,report,flush=True)
    return 0

if __name__=='__main__':
    try:
        if len(sys.argv)>2:raise ValueError('select exactly one mode')
        raise SystemExit(run(sys.argv[1] if len(sys.argv)==2 else '--native'))
    except (OSError,ValueError,subprocess.TimeoutExpired) as exc:
        print('SA148 terminal acceptance refused: '+str(exc),file=sys.stderr);raise SystemExit(2)
