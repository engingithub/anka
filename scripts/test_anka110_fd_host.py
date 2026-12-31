"""Run the real target C algorithms on a tiny, host-only receipt double."""
import os
import re
import shlex
import subprocess
import tempfile
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]


def run(*, access=False):
    probe='access_probe.c' if access else 'fd_probe.c'
    tag='TC203' if access else 'TC187'
    cc=shlex.split(os.getenv('CC','cc'))
    unit=''.join((ROOT/'userspace'/path).read_text() for path in
                 ('lib/stdio.c','bin/'+probe,'lib/fd.c'))
    code=subprocess.check_output(cc+['-E','-P','-nostdinc','-Iuserspace/include','-x','c','-'],
                                 text=True,input=unit,cwd=ROOT)
    # Match TC145's host adapter. Keep application symbols off the host ABI.
    names=set(re.findall(r'\b(?:int|long|size_t|ssize_t|void|FILE|char)\s*\**\s*(\w+)\s*\(',code))
    names.update('stdin stdout stderr syscall anka_file_io anka_file_ref anka_stdio_io anka_stdio_ref anka_byte_pair pid_t getpid mode_t dev_t ino_t off_t timespec stat'.split())
    code=re.sub(r'\b[A-Za-z_]\w*\b',lambda m:'tc_'+m[0] if m[0] in names else m[0],code)
    code=re.sub(r'\bunsigned int\b','uint64_t',code)
    code=re.sub(r'\bint\b','int64_t',code)
    code=code.replace('tc_anka_stdio_io(p,0,9+', 'tc_anka_stdio_io((void *)p,0,9+')
    # Exercise the Darwin collision on every host, even when stdlib.h
    # does not transitively declare the host process API.
    prefix='#include <sys/types.h>\n#include <unistd.h>\n'
    prefix+=(ROOT/'scripts/stdio-native-prefix.c').read_text()
    suffix=(ROOT/'scripts/stdio-native-suffix.c').read_text().split('static void *tc_anka_file_ref')[0]
    # Read-only host literals have no Anka registration. This diagnostic
    # checks algorithms only. The guest runner checks real pointer spans.
    suffix=suffix.replace('if(op==9||op==12)', 'if(op==9 && p)return 0;if(op==9||op==12)')
    transport=(ROOT/'scripts/fixtures/fd/transport.c').read_text()
    if access:
        hook=(ROOT/'scripts/fixtures/access/receipts.c').read_text()
        transport=hook+transport.replace('if(p==&root){',
            'if(p==&root){if(op>=32 && op<=39)return access_receipt(op,b,n);')
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/'host.c'
        path.write_text('\n'.join([prefix,code,suffix,transport]))
        subprocess.run(cc+['-std=c11','-fno-builtin','-O1',*shlex.split(os.getenv('TC187_HOST_FLAGS','')),
                           str(path),'-o',str(path.with_suffix(''))],check=True)
        proc=subprocess.run([str(path.with_suffix(''))],timeout=20)
        if proc.returncode!=42:
            raise SystemExit(f'{tag} host exit {proc.returncode}, see {probe}')
        print(f'{tag} host exit 42, no retained streams, leases or allocations')


if __name__=='__main__':
    run()
