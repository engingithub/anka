"""Stage3 and ABI2 compilation of the actual TC190 providers and guest probe."""
import sys
from pathlib import Path
from anka_preprocessing_native import Engine
from anka_regex_audit import ROOT, Compilers, limits, make_bundle, sha
from test_anka110_c32_runtime import compile_pair, require
from test_anka110_main_entry import EntryChecks, RUN_POLICY, symbols, word
from test_anka110_goto_runtime import reject
from anka_linker_memory import selected, geometry

LIB = ROOT/'userspace/lib'
PROBE = ROOT/'userspace/bin/getpid_probe.c'


def check_provider(image):
    """Trace the leaf provider only. Guest admission and tags need the Rust tests."""
    import struct
    from anka_stdio_native import Native, Arg
    offset, size = struct.unpack_from('<QQ', image, 32)
    code = struct.unpack_from(f'<{size//4}I', image, offset)
    native = Native()
    values = [0, 1, 2, 42, 2**32-1, 2**32, 2**63-1, 2**63, 2**64-2]
    try:
        for pid in values:
            regs = [None]*16
            slots = {}
            traps = 0
            for word in code:
                op, dst, src = word>>26, (word>>22)&15, (word>>18)&15
                if op in (44,46):  # frame entry/exit
                    continue
                if op == 22:
                    regs[dst] = word & 0x3ffff
                elif op == 45:
                    regs[dst] = ('local',word & 0x3ffff)
                elif op in (42,43):
                    require(word & 0x3ffff == 3 and isinstance(regs[src],tuple), 'local access')
                    if op == 43:
                        slots[regs[src]] = regs[dst]
                    else:
                        regs[dst] = slots[regs[src]]
                elif op == 57:
                    require(word == 57<<26 and regs[:4]==[42,0,0,0], ('trap',regs))
                    regs[0] = pid
                    traps += 1
                elif op == 10:
                    require(word & 0x3ffff == 0, 'scalar move')
                    regs[dst] = regs[src]
                elif op == 56:
                    break
                else:
                    raise AssertionError(('review provider opcode', op))
            else:
                raise AssertionError('missing return')
            require(traps==1 and regs[0]==pid, ('scalar return',pid))
            expected = f'nano.{pid}'.encode()
            length, out = native.format(b'nano.%u',[Arg(10,pid)],capacity=28)
            require(length==len(expected) and out[:length+1]==expected+b'\0', ('format',pid,out))
        print('TC190 provider and TC145 format checks passed for',values)
    finally:
        native.close()


def build(out, pp, cc, linker):
    files = [LIB/(k+'.c') for k in 'getpid errno stdio format dirent locale'.split()]
    files += [PROBE]
    def emit(path):
        name = path.name
        members, edges, _ = make_bundle({name:path.read_bytes()}, name,
                                        dict(include_directories=[], package='tc190'))
        r = pp.run(members.pop(name), members.items(), root=name, bindings=edges)
        require(r.status==0, (name,r.member,r.offset,r.status))
        try:
            image, _ = compile_pair(cc, r.output, name)
        except AssertionError:
            i=cc.compile(r.output)['stage3']['cursor']
            print(name, i, r.output[i-100:i+100])
            raise
        return image

    # Check the two active file-scope declarations even though files.c
    # still lacks other headers. Check the public arity with the same headers.
    name = 'pid_types.c'
    body = (b'#include <sys/types.h>\n#include <unistd.h>\n'
            b'static pid_t pid_of_command = -1;\nstatic pid_t pid_of_sender = -1;\n'
            b'int main(void){return getpid();}\n')
    members, edges, _ = make_bundle({name:body}, name, dict(include_directories=[], package='tc190'))
    r = pp.run(members.pop(name), members.items(), root=name, bindings=edges)
    require(r.status==0, (name,r.member,r.offset,r.status))
    compile_pair(cc, r.output, name)
    import re
    bad, count = re.subn(rb'getpid\s*\(\s*\)',b'getpid(1)',r.output)
    require(count==1, 'expected one empty call')
    reject(cc, bad, 'getpid with a process selector', {12})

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
    check_provider(images[0])
    expected = {'getpid'}
    for image, binding in [(images[0],1), (images[-1],2)]:
        keys = {k for k, v in symbols(image).items() if word(image, v+72)==binding}
        require(expected <= keys, ('missing getpid symbol', binding, sorted(expected-keys)))
    print('TC190 getpid import and export verified')
    status,entry,code,linked = linker.link(images,3)
    require(status==0 and 0<=entry<code<len(linked), (status,entry,code))
    require(linker.link(images[1:],3)[0]==4, 'missing getpid provider')
    print('TC190 placement', geometry(selected(large=True)['application'],
        RUN_POLICY['bootstrap_output_bytes'], [len(m) for m in images],
        publication_limit=RUN_POLICY['large_application_output_bytes'], label='large application'))
    for i,m in enumerate(images):
        (out/f'{i}.aom').write_bytes(m)
    (out/'order.txt').write_text(''.join(p.stem+'\n' for p in files))
    (out/'reference.bin').write_bytes(linked)
    (out/'inputs.sha256').write_text(''.join(f'{sha(p.read_bytes())}  {p.name}\n' for p in sorted(out.iterdir())))
    print('TC190', len(images), 'modules, linked',len(linked), 'bytes',sha(linked))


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
