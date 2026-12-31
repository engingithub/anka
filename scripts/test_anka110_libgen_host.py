"""Compare target path slicing with a byte-string oracle, without host libgen."""
import ctypes as c
from itertools import product
from pathlib import Path
import subprocess
import tempfile


def components(raw):
    if not raw:
        return b'.', b'.'
    clean = raw.rstrip(b'/')
    if not clean:
        return b'/', b'/'
    head, sep, leaf = clean.rpartition(b'/')
    parent = (head.rstrip(b'/') or b'/') if sep else b'.'
    return parent, leaf


def main():
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp)/'libgen.so'
        subprocess.run(['cc','-std=c11','-fno-builtin','-O2','-fPIC','-shared',
                        '-nostdinc','-Iuserspace/include','-Ddirname=tc_dirname',
                        '-Dbasename=tc_basename','userspace/lib/libgen.c','-o',str(out)],
                       check=True)
        lib = c.CDLL(str(out))
        functions = [lib.tc_dirname, lib.tc_basename]
        for fn in functions:
            fn.argtypes = [c.c_void_p]
            fn.restype = c.c_void_p
            assert c.string_at(fn(None)) == b'.'
        cases = [bytes(t) for n in range(9) for t in product(b'/a.',repeat=n)]
        cases.extend([b'//home///me/note///',b'//a//b',b'/\xff\x80/z',b'x'*8192+b'/y',
                      b'/'*4096,b'./../d/.',b'\xc3\xa9/\xe6\x96\x87'])
        for path in cases:
            expected = components(path)
            buffers = [c.create_string_buffer(b'!'+path+b'\0#') for _ in functions]
            starts = [c.addressof(b)+1 for b in buffers]
            results = [fn(ptr) for fn,ptr in zip(functions,starts)]
            for i,(b,ptr,result,want) in enumerate(zip(buffers,starts,results,expected)):
                assert c.string_at(result)==want, (path,i,want)
                assert b.raw[0:1]==b'!' and b.raw[-3:]==b'\0#\0'
                if path and (i or b'/' in path.rstrip(b'/') or not path.rstrip(b'/')):
                    assert ptr<=result and result+len(want)<=ptr+len(path)
        print('TC204 passed',len(cases),'paired paths and two null inputs')


if __name__=='__main__':
    main()
