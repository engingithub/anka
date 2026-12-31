"""Native value diagnostics only. Object access is tested in the guest."""
import ctypes as c
from pathlib import Path
import subprocess
import tempfile

# Prefix all public conversion names so dynamic binding cannot select libc.
adapter = """
#include <wchar.h>
int profile;
int budget;
int __anka_locale_profile(locale_t locale) { return profile; }
int anka_locale_value(int h,int key,int ignored) { return key==4 ? budget : key; }
void anka_byte_check(const void *p,int n,int op) { if(!p) __builtin_trap(); }
#include "errno.c"
#include "multibyte.c"
#include "mbconv.c"
"""


def check(lib):
    profile = c.c_int.in_dll(lib, 'profile')
    budget = c.c_int.in_dll(lib, 'budget')
    budget.value = 32
    lib.__anka_errno_location.restype = c.POINTER(c.c_int)
    err = lib.__anka_errno_location()
    encode = lib.tc_wctomb
    decode = lib.tc_mbstowcs
    encode.argtypes = [c.c_void_p, c.c_int]
    decode.argtypes = [c.POINTER(c.c_int), c.c_char_p, c.c_size_t]
    decode.restype = c.c_size_t
    fail = c.c_size_t(-1).value
    wide = (c.c_int * 4)()
    count = 0
    for profile.value in (0, 1):
        err[0] = 1
        assert encode(None, -1) == 0 and err[0] == 1
        for value in [*range(-1, 65537), *range(65537, 1114112, 127), 1114111, 1114112]:
            buf = c.create_string_buffer(b'!!!!!', 5)
            err[0] = 1
            n = encode(buf, value)
            if not 0 <= value <= (1114111 if profile.value else 127) or 55296 <= value <= 57343:
                assert n == -1 and err[0] == 2 and buf.raw == b'!!!!!', value
            else:
                raw = chr(value).encode()
                assert n == len(raw) and buf.raw == raw.ljust(5, b'!'), value
                wide[0:3] = [77]*3
                assert decode(None, raw, 0) == decode(wide, raw, 3) == int(value != 0)
                assert wide[:3] == [value, 0 if value else 77, 77] and err[0] == 1
            count += 1
        for bad in (b'\x80', b'\xc0\x80', b'\xe0\x80\x80', b'\xed\xa0\x80',
                    b'\xf4\x90\x80\x80', b'\xf0\x9f', b'\xc2', b'\xff'):
            wide[:] = [77]*4
            err[0] = 1
            assert decode(wide, b'a'+bad, 1) == 1 and err[0] == 1
            assert decode(None, b'a'+bad, 1) == fail and err[0] == 2
            err[0] = 1
            assert decode(wide, b'a'+bad, 4) == fail and err[0] == 2
            assert wide[:] == [97, 77, 77, 77]
    budget.value = 2
    assert decode(wide, b'\xc2\xa2', 1) == 1 and wide[0] == 162
    assert decode(None, b'\xc2\xa2', 0) == fail and err[0] == 6
    budget.value = 3
    assert decode(None, b'\xc2\xa2', 0) == 1
    print('TC205 host passed', count, 'scalar/profile cases plus malformed and budget checks')


with tempfile.TemporaryDirectory() as tmp:
    out = Path(tmp)/'mbconv.so'
    names = 'wctomb mbstowcs wcrtomb mbrtowc mbrlen mbsinit mbsrtowcs wcsrtombs'.split()
    subprocess.run(['cc','-std=c11','-fno-builtin','-O2','-fPIC','-shared','-funsigned-char',
                    '-nostdinc','-Iuserspace/include','-Iuserspace/lib',
                    *['-D'+n+'=tc_'+n for n in names],'-x','c','-','-o',str(out)],
                   input=adapter.encode(), check=True)
    check(c.CDLL(str(out)))
