"""TC201. Run the target algorithm with Anka integer widths, isolated from host libc."""
import ctypes as c
import os
from pathlib import Path
import re
import shlex
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def digits(n, base):
    result = ''
    while n:
        n,r = divmod(n,base)
        result = '0123456789abcdefghijklmnopqrstuvwxyz'[r]+result
    return result or '0'


def run(lib):
    convert = lib.tc_strtol
    convert.argtypes = [c.c_void_p,c.POINTER(c.c_void_p),c.c_int64]
    convert.restype = c.c_int64
    lib.tc___anka_errno_location.restype = c.POINTER(c.c_int64)
    errno = lib.tc___anka_errno_location()
    count = 0

    def check(text,base,value,used,error=7):
        nonlocal count
        buf = c.create_string_buffer(text.encode('latin1'))
        for publish in (True,False):
            end = c.c_void_p(1)
            errno[0] = 7
            result = convert(buf,c.byref(end) if publish else None,base)
            if (result,errno[0],end.value)!=(value,error,c.addressof(buf)+used if publish else 1):
                raise AssertionError((text,base,value,used,error,result,errno[0],end.value))
            count += 1

    for base in range(2,37):
        for sign in ('','-'):
            limit = 2**63 if sign else 2**63-1
            for n in (0,1,base-1,base,42,limit-1,limit,limit+1,limit*base+1):
                s = ' \t\r\n\v\f'+sign+digits(n,base).upper()
                check(s+'!',base,(-1 if sign else 1)*min(n,limit),len(s),3 if n>limit else 7)
    for s in ('',' ', ' +', '-', '++1', ' - 1', '\xff42'):
        check(s,10,0,0)
    for b in (-1,1,37,2**63-1):
        check('42',b,0,0,4)
    for row in [('0',0,0,1),('08',0,0,1),('0x',0,0,1),('0b2',0,0,1),
                ('-0X2a!',0,-42,5),('+0B101010',0,42,9),('0B',2,0,1),
                ('0xF',16,15,3),('0b1',16,177,3),('010',10,10,3),
                ('123\x004',10,123,3),('zZ',36,1295,2)]:
        check(*row)
    check('9'*4096+'?',10,2**63-1,4096,3)
    if lib.tc_main()!=42:
        raise AssertionError('guest probe read path')
    print('TC201 host algorithm passed',count,'conversions and probe')


if __name__=='__main__':
    cc = shlex.split(os.getenv('CC','cc'))
    source = '\n'.join((ROOT/'userspace'/p).read_text() for p in
                       ('lib/errno.c','lib/strtol.c','bin/strtol_probe.c'))
    source = subprocess.check_output(cc+['-E','-P','-nostdinc','-Iuserspace/include','-x','c','-'],
                                     cwd=ROOT,input=source,text=True)
    source = re.sub(r'\b(main|strtol|atoi|__anka_errno_location|malloc|free|realloc|calloc|abort|exit|getenv|putenv)\b',
                    r'tc_\1',source)
    source = "int read_bytes(char *s,int n){*s='R';return n;}\n"+source
    source = re.sub(r'\bint\b','long',source)
    with tempfile.TemporaryDirectory() as d:
        lib = Path(d)/'tc201.so'
        subprocess.run(cc+['-std=c11','-O2','-fno-builtin','-funsigned-char','-fPIC','-shared',
                           '-x','c','-','-o',str(lib)],input='_Static_assert(sizeof(long)==8,"long");\n'+source,
                       text=True,check=True)
        run(c.CDLL(str(lib)))
