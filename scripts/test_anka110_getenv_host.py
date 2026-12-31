"""TC192. Isolated guest C algorithm tests with explicit transport doubles."""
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
                     ('lib/getenv.c','lib/errno.c','bin/getenv_probe.c'))
    code = subprocess.check_output(cc+['-E','-P','-nostdinc','-Iuserspace/include','-x','c','-'],
                                   input=unit,cwd=ROOT,text=True)
    # Prefix the target interface before introducing any host declarations.
    code = re.sub(r'\b(main|strtol|atoi|getenv|putenv|malloc|free|realloc|calloc|abort|exit|__anka_errno_location)\b',
                  r'tc_\1',code)
    code = re.sub(r'\bint\b','int64_t',code)
    harness = (ROOT/'scripts/fixtures/getenv/host.c').read_text()
    with tempfile.TemporaryDirectory() as d:
        exe = Path(d)/'host'
        subprocess.run(cc+['-std=c11','-fno-builtin','-O1','-x','c','-','-o',str(exe)],
                       input=harness.replace('/* GUEST */',code),text=True,check=True)
        for mode in ('empty','loaded','failure'):
            subprocess.run([str(exe),mode],check=True,timeout=20,
                           env=dict(os.environ,HOME='/host',TERM='host',NO_COLOR='host'))
            print('TC192 host',mode,'passed')


if __name__=='__main__':
    run()
