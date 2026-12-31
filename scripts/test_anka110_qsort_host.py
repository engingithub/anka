"""Algorithm checks only. The mock selects a path, never models Fabric."""
import ctypes as c
import itertools
import random
import subprocess
import tempfile
from pathlib import Path

adapter = r"""
static int typed;
static int anka_byte_check(const void *p, unsigned long n, int mode) {
    if (!p) __builtin_trap();
    if (mode == 6) return typed;
    if (typed) __builtin_trap();
    if (mode == 2) return *(const unsigned char *)p;
    if (mode == 3) *(unsigned char *)p = n;
    return 0;
}
#define qsort tc_sort
#include "qsort.c"
static int first(const void *a,const void *b) {
    return (int)*(const unsigned char *)a - (int)*(const unsigned char *)b;
}
static int pointer_order(const void *a,const void *b) {
    const void *x=*(void *const *)a, *y=*(void *const *)b;
    if (!x) return y ? -1 : 0;
    return y ? first(x,y) : 1;
}
void run(void *base, size_t n, size_t w, int cells) {
    typed=cells;
    tc_sort(base,n,w,cells ? pointer_order : first);
}
"""
with tempfile.TemporaryDirectory() as tmp:
    out = Path(tmp)/'sort.so'
    subprocess.run(['cc','-std=c11','-O2','-fno-builtin','-fPIC','-shared',
                    '-nostdinc','-Iuserspace/include','-Iuserspace/lib',
                    '-x','c','-','-o',str(out)],input=adapter.encode(),check=True)
    run = c.CDLL(str(out)).run
    run.argtypes = [c.c_void_p, c.c_size_t, c.c_size_t, c.c_int]
    run.restype = None
    cases = 0
    for n in range(9):
        for keys in itertools.product(range(3), repeat=n):
            raw = (c.c_ubyte*n)(*keys)
            run(raw,n,1,0)
            assert list(raw)==sorted(keys)
            cases += 1
    rng = random.Random(206)
    for width in [2,3,7,8,16,23,257,4097]:
        for n in [0,1,2,3,17,64,129,513]:
            rows = [rng.randbytes(width) for _ in range(n)]
            buf = c.create_string_buffer(b'!'+b''.join(rows)+b'#')
            run(c.byref(buf,1),n,width,0)
            assert buf.raw[:1]==b'!' and buf.raw[-2:]==b'#\0'
            data = buf.raw[1:-2]
            result = [data[i:i+width] for i in range(0,len(data),width)]
            assert sorted(rows)==sorted(result)
            assert [r[0] for r in result]==sorted(r[0] for r in rows)
            cases += 1
    for n in [2,3,17,256,257,1025]:
        items = [c.c_ubyte(rng.randrange(256)) for _ in range(n)]
        values = [None if i%13==0 else c.addressof(x) for i,x in enumerate(items)]
        cells = (c.c_void_p*n)(*values)
        run(cells,n,c.sizeof(c.c_void_p),1)
        assert sorted(v or 0 for v in cells)==sorted(v or 0 for v in values)
        keys = [c.c_ubyte.from_address(v).value if v else -1 for v in cells]
        assert keys==sorted(keys)
        cases += 1
    print('TC206 host passed',cases,'arrays')
