"""TC193 isolated guest algorithm and terminal double. No host signal API."""
import os
from pathlib import Path
import re
import shlex
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def run():
    cc = shlex.split(os.environ.get('CC','cc'))
    unit = '\n'.join((ROOT/'userspace'/name).read_text() for name in
        ('lib/errno.c','lib/signal.c','lib/terminal.c','lib/nano_signals.c',
         'lib/nano_terminal.c','bin/nano_signals_probe.c'))
    code = subprocess.check_output(cc+['-E','-P','-nostdinc','-Iuserspace/include','-x','c','-'],
                                   input=unit,cwd=ROOT,text=True)
    code = re.sub(r'\b(main|sigaction|sigemptyset|sigfillset|sigaddset|sigprocmask)\b',r'tc_\1',code)
    code = re.sub(r'\bint\b','long',code)
    harness = (ROOT/'scripts/fixtures/signals/host.c').read_text()
    harness = re.sub(r'\bsigaction\b','tc_sigaction',harness)
    with tempfile.TemporaryDirectory() as d:
        exe = Path(d)/'host'
        subprocess.run(cc+['-std=c11','-fno-builtin','-O1','-x','c','-','-o',str(exe)],
                       input=harness.replace('/* GUEST */',code),text=True,check=True)
        for mode in ('Regular','Budget','Short','Duplicate','PeekDenied','XSource','Terminal'):
            subprocess.run([str(exe),mode],check=True,timeout=20)
            print('TC193 host passed',mode)


if __name__=='__main__':
    run()
