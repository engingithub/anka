"""Disposable EP110 acceptance fixtures; never imported by the embedded adapter."""
import copy
import hashlib
import os
from pathlib import Path
import signal
import ssl
import struct
import subprocess
import sys
import time
from common import *

ROOT=Path(__file__).resolve().parents[2]
SOURCE_NAMES=('common','client','enrollment','readiness','preflight','verifier','integration')
SOURCE_PATHS=('scripts/enrollment_provider/common.py','scripts/enrollment_provider/client.py','scripts/boot/enrollment.py',
              'scripts/boot/readiness.py','scripts/keycloak/preflight.py','scripts/enrollment_provider/verifier.py','scripts/enrollment_provider/integration.py')


def put(path,value):
    data=value if isinstance(value,bytes) else canonical(value)
    fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
    with os.fdopen(fd,'wb') as f:f.write(data);f.flush();os.fsync(f.fileno())
    return hashlib.sha256(data).hexdigest()


def wire(manifest,pin,runtime):
    raw=b'EP110Q2\0'+os.urandom(32)+bytes.fromhex(pin)
    for path in (manifest,runtime):
        b=os.fsencode(path);raw+=struct.pack('<I',len(b))+b
    return raw


def collect(argv,data=None,seconds=35):
    child=subprocess.Popen(argv,stdin=subprocess.PIPE if data is not None else subprocess.DEVNULL,
        stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,start_new_session=True,
        env={'PATH':'/usr/bin:/bin:/usr/sbin:/sbin'},close_fds=True)
    try:
        out,_=child.communicate(data,timeout=seconds)
        need(len(out)<=65536,'reply_size');return child.returncode,out
    except subprocess.TimeoutExpired:
        child.terminate()
        try:child.communicate(timeout=3)
        except subprocess.TimeoutExpired:pass
        raise Refused('supervisor_timeout') from None
    finally:
        try:os.killpg(child.pid,signal.SIGKILL)
        except ProcessLookupError:pass
        child.communicate()


def python_call(manifest,pin,runtime):
    """Tests only: exercises the exact embedded Python without claiming Rust coverage."""
    q=wire(manifest,pin,runtime)
    argv=[sys.executable,'-I','-B','-c',(ROOT/'scripts/enrollment_provider/bootstrap.py').read_text(),'run']
    argv.extend((ROOT/p).read_bytes().hex() for p in SOURCE_PATHS)
    code,out=collect(argv,q)
    need(code==0 and len(out)==8+len(q)+296 and out[:8]==b'EP110R2\0' and out[8:8+len(q)]==q,'worker_reply')
    status,serial,version,revision=struct.unpack('<4Q',out[8+len(q):8+len(q)+32])
    return dict(status={0:'rejected_or_unknown',1:'committed',2:'uncommitted',3:'unknown'}[status],serial=serial,version=version,revision=revision)


def rust_call(binary,manifest,pin):
    code,out=collect([str(binary),'enrollment-provider-lab','--manifest',str(manifest),'--manifest-sha256',pin,'--python',str(Path(sys.executable).resolve())])
    import json
    need(len(out)<=1024,'command_reply')
    value=json.loads(out)
    exact(value,{'schema','status','serial','version','revision','lab_only','independent_retention','production_registered','boot_authorized','attempt_consumed','live_admission'})
    need(type(value['schema']) is int and value['schema']==1 and value['lab_only'] is True)
    for k in ('independent_retention','production_registered','boot_authorized','attempt_consumed','live_admission'):need(value[k] is False)
    for k in ('serial','version','revision'):uint(value[k])
    need(value['status'] in ('committed','uncommitted','unknown','rejected_or_unknown'))
    need(code==(1 if value['status']=='rejected_or_unknown' else 0),'command_exit')
    return value


def connection(root,name):
    return dict(cert=str((root/(name+'.pem')).resolve()),key=str((root/(name+'.key')).resolve()),ca=str((root/'ca.pem').resolve()))


def pin(root,name):
    return hashlib.sha256(ssl.PEM_cert_to_DER_cert((root/(name+'.pem')).read_text())).hexdigest()


def manifest(config_path,cfg,address,runtime,parameters,action='publish'):
    return dict(schema=1,profile='ep110-local-acceptance-v1',action=action,runtime=str(runtime),python=str(Path(sys.executable).resolve()),
        provider_config=str(config_path),provider_sha256=hash_value(cfg),address=address[0],port=address[1],hostname='localhost',parameters=parameters)
