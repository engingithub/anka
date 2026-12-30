"""Portable table checks, plus an independent GNU oracle on glibc."""
import json
import os
import platform
import random
import shlex
import shutil
import subprocess
import tempfile
from test_anka110_getopt import nano_header, FIXTURE, LIB, PROBE, ROOT, Path, require


def run():
    data=json.loads(FIXTURE.read_text())
    cc=shlex.split(os.environ.get('CC','cc'))+['-std=c11','-Wall','-Wextra','-Werror']
    names=['optarg','optind','optopt','getopt_long']
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        (d/'anka').mkdir()
        for h in ['getopt.h','anka/argv.h']:
            shutil.copyfile(ROOT/'userspace/include'/h,d/h)
        (d/'nano_options.h').write_bytes(nano_header())
        (d/'getopt_probe.c').write_bytes(PROBE.read_bytes())
        base=cc+['-I'+tmp]+['-D'+n+'=tc188_'+n for n in names]+[LIB/'getopt.c']
        subprocess.run(base+shlex.split(os.getenv('TC188_HOST_FLAGS',''))+
                       [FIXTURE.parent/'host.c','-o',d/'probe'],check=True)
        rc=subprocess.run([d/'probe'],timeout=15).returncode
        require(rc==42,('host probe',rc))
        print('TC188 host probe exit 42')
        driver=FIXTURE.parent/'driver.c'
        subprocess.run(base+[driver,'-o',d/'target'],check=True)
        oracle=platform.libc_ver()[0]=='glibc'
        if oracle:
            subprocess.run(cc+['-iquote',tmp,'-DORACLE',driver,'-o',d/'oracle'],check=True)
        env=dict(os.environ,LC_ALL='C')
        env.pop('POSIXLY_CORRECT',None)
        def check(args,expected=None):
            got=subprocess.check_output([d/'target',*args],env=env,timeout=5)
            if expected is not None:
                require(got==expected.encode(),(args,got,expected))
            if oracle:
                ref=subprocess.check_output([d/'oracle',*args],env=env,timeout=5)
                require(got==ref,(args,got,ref))
        count=0
        for i,row in enumerate(data['long']):
            code=row['value']
            arg='arg' if row['required'] else '<none>'
            check(['--'+row['name']+('=arg' if row['required'] else '')],
                  f'{ord(code) if isinstance(code,str) else code} {i} 0 {arg}\nend 2\n')
            count+=1
        for c in data['short'].replace(':',''):
            arg='arg' if c in data['required'] else '<none>'
            check(['-'+c+('arg' if c in data['required'] else '')],
                  f'{ord(c)} -1 0 {arg}\nend 2\n')
            count+=1
        pool=['-','+2,3','file','--','--tab','--tabsize','--syntax=','--vi','--newbuffer',
              '--magic','--version=a','--whitespacedisplay','-vBT','-Cdir','-?','-r','-T','-0/','']
        rng=random.Random(188)
        for _ in range(256):
            check(rng.choices(pool,k=rng.randrange(1,13)))
        print('TC188',count,'individual options and 256 mixed vectors, GNU comparison',oracle)


if __name__=='__main__':
    run()
