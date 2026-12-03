"""Supervised IE110/KC110 observation adapter; no public positive-verdict CLI.

The verifier mTLS credential belongs exclusively to this trusted deployment
adapter. The provider independently requires an exact local action grant.
"""
import importlib.util
import signal
import subprocess
import sys
from pathlib import Path
from common import *


def module(path,name):
    spec=importlib.util.spec_from_file_location(name,path)
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m


def observe(q):
    exact(q,{'candidate','pin','runtime','intent','binding','caller','version','journal_path','selection'})
    digest(q['pin']);digest(q['caller']);uint(q['version'],1);binding(q['binding'])
    journal_raw=private(q['journal_path']);j=parse(journal_raw)
    exact(j,{'schema','selection','body'})
    need(type(j['schema']) is int and j['schema']==1 and canonical(j['selection'])==canonical(q['selection']))
    exact(j['body'],{'intent','binding','serial','version'})
    intent(j['body']['intent'],q['selection']);binding(j['body']['binding'])
    uint(j['body']['serial'],1);uint(j['body']['version'],1)
    need(j['body']['intent']==q['intent'] and j['body']['binding']==q['binding'] and j['body']['version']==q['version'],'journal_binding')
    # Flush the selected local intent before attesting it. Never publish a record.
    fd=os.open(q['journal_path'],os.O_RDONLY|os.O_NOFOLLOW)
    try:os.fsync(fd)
    finally:os.close(fd)
    fd=os.open(Path(q['journal_path']).parent,os.O_RDONLY)
    try:os.fsync(fd)
    finally:os.close(fd)
    base=Path(__file__).resolve().parents[1]
    ie=module(base/'boot/enrollment.py','ep_ie')
    br=module(base/'boot/readiness.py','ep_br')
    kc=module(base/'keycloak/preflight.py','ep_kc')
    raw=b'IE110Q1\0'+bytes(64)+bytes.fromhex(q['pin'])+bytes(32)
    for path in (q['candidate'],q['runtime']):
        b=path.encode('utf-8');raw+=len(b).to_bytes(4,'little')+b
    request=ie.request(raw);value=ie.load(request,br,kc);m=value[0]
    proposed={k:m[k] for k in ('operation','transaction','provider','baseline','candidate')}
    need(proposed==q['intent'] and q['caller']==m['candidate']['credential'],'identity_binding')
    need(ie.observe(value,br,kc)==(2,3),'identity_or_custody_denied')
    need(ie.load(dict(request,binding=value[2]),br,kc)==value,'changed_input')
    need(private(q['journal_path'])==journal_raw,'changed_journal')
    return dict(input_binding=value[2].hex(),journal=hash_value(j),serial=j['body']['serial'],request_sha256=hash_value(q))


def worker():
    # Internal private pipe entrypoint, never a file-based accepted verdict.
    try:
        result=observe(parse(sys.stdin.buffer.read(LIMIT+1)))
        sys.stdout.buffer.write(canonical(result));return 0
    except Exception:return 1


def supervised(q,deadline):
    child=None
    try:
        raw=canonical(q);need(len(raw)<=LIMIT)
        entry='import sys;sys.path.insert(0,sys.argv[1]);import verifier;raise SystemExit(verifier.worker())'
        child=subprocess.Popen([sys.executable,'-I','-c',entry,str(Path(__file__).resolve().parent)],
            stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,
            start_new_session=True,env={'PATH':'/usr/bin:/bin:/usr/sbin:/sbin'})
        # The trusted worker has a fixed <1KiB reply; no input/exception/token is echoed.
        output,_=child.communicate(raw,timeout=deadline.left());deadline.left()
        need(child.returncode==0 and len(output)<=1024,'observation_refused')
        result=parse(output);exact(result,{'input_binding','journal','serial','request_sha256'})
        for k in ('input_binding','journal','request_sha256'):digest(result[k])
        uint(result['serial'],1);need(result['request_sha256']==hash_value(q),'observation_binding')
        return result
    finally:
        if child is not None:
            # Always terminate the dedicated group, including leftover crypto children.
            try:os.killpg(child.pid,signal.SIGKILL)
            except ProcessLookupError:pass
            child.communicate()


def publish(client,candidate,pin,runtime,intent_value,binding_value,caller,version,until,journal_path,deadline=None):
    try:
        observed=int(time.time());d=Deadline(min(5,deadline.left()) if deadline else 5)
        q=dict(candidate=str(candidate),pin=pin,runtime=str(runtime),intent=intent_value,binding=binding_value,
               caller=caller,version=version,journal_path=str(journal_path),selection=client.selection)
        evidence=supervised(q,d)
        result=client.request('observe',dict(intent=intent_value,binding=binding_value,peer=caller,version=version,
            observed=observed,until=min(until,observed+5),input_binding=evidence['input_binding'],
            journal=evidence['journal'],serial=evidence['serial']),d)
        need(result=={'status':'observed'},'observation_refused');return result
    except Exception:raise Refused('observation_refused') from None


def run(owner,verifier_client,candidate,pin,runtime,until):
    """Journal -> supervised observation -> reserve -> reobservation -> commit.

    Failure closes the owner. Only a different reader may reconcile afterward;
    this function never retries or installs a local record or boot authority.
    """
    need(owner.phase=='open','owner_closed')
    try:
        for action in ('reserve','commit'):
            owner.deadline.left()
            publish(verifier_client,candidate,pin,runtime,owner.body['intent'],owner.body['binding'],
                    owner.client.peer,owner.body['version'],until,owner.journal_path,owner.deadline)
            owner.deadline.left();result=owner.step(action)
        return result
    except Exception:
        owner.phase='closed';raise Refused('enrollment_unknown') from None
