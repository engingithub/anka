"""Stage3 and ABI2 compilation of the actual TC191 providers and guest probe."""
import sys
from pathlib import Path
from anka_preprocessing_native import Engine
from anka_regex_audit import ROOT, Compilers, limits, make_bundle, sha
from test_anka110_c32_runtime import compile_pair, require
from test_anka110_main_entry import EntryChecks, RUN_POLICY, symbols, word
from test_anka110_goto_runtime import reject
from anka_linker_memory import selected, geometry

LIB = ROOT/'userspace/lib'
PROBE = ROOT/'userspace/bin/strerror_probe.c'


# Index is the target errno number. The last entry is the fallback.
MESSAGES = [
    ('0','Success'),
    ('EDOM','Numerical argument out of domain'),
    ('EILSEQ','Invalid byte sequence'),
    ('ERANGE','Result out of range'),
    ('EINVAL','Invalid argument'),
    ('ENOMEM','Cannot allocate memory'),
    ('E2BIG','Argument list too long'),
    ('ENOENT','No such file or directory'),
    ('EACCES','Permission denied'),
    ('ENOTSUP','Operation not supported'),
    ('EIO','Input/output error'),
    ('EAGAIN','Resource temporarily unavailable'),
    ('EOVERFLOW','Value too large for data type'),
    ('EBADF','Bad file descriptor'),
    ('EEXIST','File exists'),
    ('ENOTTY','Inappropriate ioctl for device'),
    ('EINTR','Interrupted system call'),
    ('ENOSPC','No space left on device'),
    ('unknown','Unknown error'),
]


def check_provider(source, image):
    from test_anka110_strings_compiler import manifest, sections
    import ctypes as C
    import os
    import re
    import shlex
    import subprocess
    import tempfile

    header = (ROOT/'userspace/include/errno.h').read_text()
    definitions = re.findall(r'^#define (E[A-Z0-9]+) (\d+)$',header,re.M)
    require(sorted(definitions)==sorted((name,str(i)) for i,(name,_) in
            enumerate(MESSAGES) if 0<i<len(MESSAGES)-1), 'review target errno namespace')
    _, literals = manifest(*sections(image))
    require(sorted(x[1] for x in literals)==sorted(msg.encode()+b'\0' for _,msg in MESSAGES),
            'review protected literal extents')
    require(not any(word(image,v+72)==2 for v in symbols(image).values()), 'provider imports')

    # Execute the PP136 output in isolation. Model target int width and keep
    # the host strerror and errno symbols out of this diagnostic.
    unit = source.decode() + '\n' + (LIB/'errno.c').read_text()
    unit = re.sub(r'\bint\b','long long',unit)
    unit = re.sub(r'\b(strerror|__anka_errno_location)\b',r'tc_\1',unit)
    with tempfile.TemporaryDirectory() as tmp:
        binary = Path(tmp)/'messages.so'
        subprocess.run(shlex.split(os.getenv('CC','cc'))+
                       ['-std=c11','-fno-builtin','-nostdinc','-shared','-fPIC',
                        '-x','c','-','-o',str(binary)],input=unit,text=True,check=True)
        lib = C.CDLL(str(binary))
        call = lib.tc_strerror
        call.argtypes = [C.c_int64]
        call.restype = C.c_void_p
        lib.tc___anka_errno_location.restype = C.POINTER(C.c_int64)
        cell = lib.tc___anka_errno_location()
        saved = []
        cases = list(range(len(MESSAGES)-1))+[-1,18,2**32+7,-2**63,2**63-1]
        for i in cases:
            cell[0] = i ^ 123
            addr = call(i)
            require(addr and cell[0]==i ^ 123, ('errno or null',i))
            expected = MESSAGES[i if 0<=i<18 else -1][1].encode()+b'\0'
            saved.append((addr,expected))
            for previous,text in saved:
                require(C.string_at(previous,len(text))==text, ('message or lifetime',i))
        print('TC191 protected literal manifest and',len(cases),'native message cases passed')


def build(out, pp, cc, linker):
    files = [LIB/(k+'.c') for k in 'strerror errno stdio format dirent locale'.split()]
    files += [PROBE]
    def emit(path):
        name = path.name
        members, edges, _ = make_bundle({name:path.read_bytes()}, name,
                                        dict(include_directories=[], package='tc191'))
        r = pp.run(members.pop(name), members.items(), root=name, bindings=edges)
        require(r.status==0, (name,r.member,r.offset,r.status))
        try:
            image, _ = compile_pair(cc, r.output, name)
        except AssertionError:
            i=cc.compile(r.output)['stage3']['cursor']
            print(name, i, r.output[i-100:i+100])
            raise
        if name=='strerror.c':
            check_provider(r.output,image)
        if name=='strerror_probe.c':
            import re
            for args in (b'',b'1,2'):
                bad,n = re.subn(rb'strerror\s*\(\s*errnumber\s*\)',b'strerror('+args+b')',r.output,count=1)
                require(n==1,'probe call')
                reject(cc,bad,'strerror('+args.decode()+')',{12})
        return image

    out.mkdir()
    images = []
    exports = set()
    imports = set()
    for path in files:
        image = emit(path)
        for k,v in symbols(image).items():
            if word(image,v+72)==1:
                exports.add(k)
            if word(image,v+72)==2 and word(image,v+80)!=3:
                imports.add(k)
        images.append(image)
    require(not imports-exports, sorted(imports-exports))

    expected = {'strerror'}
    for image, binding in [(images[0],1), (images[-1],2)]:
        keys = {k for k, v in symbols(image).items() if word(image, v+72)==binding}
        require(expected <= keys, ('missing strerror symbol', binding, sorted(expected-keys)))
    print('TC191 strerror import and export verified')
    status,entry,code,linked = linker.link(images,3)
    require(status==0 and 0<=entry<code<len(linked), (status,entry,code))
    require(linker.link(images[1:],3)[0]==4, 'missing strerror provider')
    print('TC191 placement', geometry(selected(large=True)['application'],
        RUN_POLICY['bootstrap_output_bytes'], [len(m) for m in images],
        publication_limit=RUN_POLICY['large_application_output_bytes'], label='large application'))
    for i,m in enumerate(images):
        (out/f'{i}.aom').write_bytes(m)
    (out/'order.txt').write_text(''.join(p.stem+'\n' for p in files))
    (out/'reference.bin').write_bytes(linked)
    (out/'inputs.sha256').write_text(''.join(f'{sha(p.read_bytes())}  {p.name}\n' for p in sorted(out.iterdir())))
    print('TC191', len(images), 'modules, linked',len(linked), 'bytes',sha(linked))


if __name__ == '__main__':
    pp = Engine()
    try:
        cc = Compilers(limits())
        try:
            EntryChecks.setUpClass()
            try:
                build(Path(sys.argv[1]), pp, cc, EntryChecks('test_output_capacity_and_unresolved_import_fail_before_output'))
            finally:
                EntryChecks.doClassCleanups()
        finally:
            cc.close()
    finally:
        pp.close()
