"""TC210. Execute the target scanner with TC145's typed host receipt double."""
import ctypes as c
from anka_stdio_native import Native, Arg

native = Native(scanning=True)
api = native.lib
api.native_scan.argtypes = [c.c_void_p,c.c_void_p,c.POINTER(Arg),c.c_uint64]
api.native_scan.restype = c.c_int64
cases = 0


def check(text, fmt, dest, result, error=0, policy=()):
    global cases
    native.reset()
    for key,value in policy:
        api.native_limit(key,value)
    src = text if not isinstance(text,bytes) else c.create_string_buffer(text)
    form = c.create_string_buffer(fmt)
    native.register(src,False)
    native.register(form,False)
    args = (Arg*len(dest))()
    for i,(tag,obj) in enumerate(dest):
        args[i] = Arg(256+tag,0,native.register(obj,tag<1024) if obj is not None else None)
    got = api.native_scan(src,form,args,len(args)),api.native_line_errno()
    assert got == (result,error), (text,fmt,got,result,error)
    cases += 1


try:
    fmt = b'#%1hX%1hX%1hX'
    for rgb in range(4096):
        spelling = f'#{rgb:03x}' if rgb%2 else f'#{rgb:03X}'
        dest = [(9,c.c_uint16(71)) for _ in range(3)]
        check(spelling.encode(),fmt,dest,3)
        assert [x.value for _,x in dest] == [rgb>>8,(rgb>>4)&15,rgb&15]
    for prefix in (b'',b'0',b'0x',b'#',b'#1',b'#12',b'#123'):
        for suffix in (b'',b'!',b'G',b'Z'):
            n = len(prefix)-1 if prefix.startswith(b'#') else 0
            dest = [(9,c.c_uint16(71)) for _ in range(3)]
            check(prefix+suffix,fmt,dest,-1 if not suffix and prefix in (b'',b'#') else n)
            assert [x.value for _,x in dest] == [1,2,3][:n]+[71]*(3-n)
    for length,tag,bits in [('hh',6,8),('h',8,16),('',1,64),('l',11,64),('ll',13,64)]:
        for code in 'diuoxX':
            unsigned = code not in 'di'
            kind = (10 if tag==1 else tag+1) if unsigned else tag
            ty = getattr(c,'c_'+('u' if unsigned else '')+f'int{bits}')
            hi = (1<<(bits if unsigned else bits-1))-1
            low = 0 if unsigned else -hi-1
            form = ('%'+length+code).encode()
            for value in (low,0,1,hi-1,hi,hi+1,low-1):
                obj = ty(37)
                text = format(value,code if code in 'oxX' else 'd').encode()
                bad = value>hi or (value<low and not unsigned)
                check(text,form,[(kind,obj)],-1 if bad else 1,3 if bad else 0)
                assert obj.value == (37 if bad else ty(value).value), (value,form,obj.value)
    for text,form,value in [(b' -0Xf',b'%i',-15),(b'077',b'%i',63),
                            (b'12%34',b'%*d%%%2d',34),(b'\t-123',b'%3d',-12),
                            (b'08',b'%i',0),(b'123',b'%d',123)]:
        n = c.c_int64()
        check(text,form,[(1,n)],1)
        assert n.value==value
    n = c.c_int64(32)
    for form in (b'%n',b'%f',b'%p',b'%0d',b'%',b'%lls',b'%[a]',b'%z'):
        check(b'1',form,[(1,n)],-1,4)
        assert n.value==32
    for dest in ([],[(1,n)],[(1033,n)],[(9,None)],[(9,c.c_uint8(9))]):
        check(b'f',b'%hx',dest,-1,4)
        assert n.value==32
    check(b'1',b'%9223372036854775808d',[(1,n)],-1,6)
    check(b'1',b'%d',[(1,n)],-1,6,[(2,2)])
    check(b'1',b'%d',[(1,n)],-1,6,[(6,3)])
    check(c.create_string_buffer(b'1',1),b'%d',[(1,n)],-1,4)
    assert n.value==32
    for policy in [[(4,1)],[(5,1)]]:
        m = c.c_int64(23)
        check(b'1 2',b'%d%d',[(1,n),(1,m)],1,6,policy)
        assert n.value==1 and m.value==23
    buf = c.create_string_buffer(b'xyz')
    check(b'abcd',b'%s',[(2,buf)],-1,4)
    check(b'a',b'%2c',[(2,buf)],-1)
    assert buf.raw==b'xyz\0'
    check(b'abcd',b'%3s',[(2,buf)],1)
    assert buf.raw==b'abc\0'
    check(b'  ',b'%2c',[(2,buf)],1)
    assert buf.raw==b'  c\0'
    print('TC210 host passed',cases,'checks including all 4096 RGB colors')
finally:
    native.close()
