"""Stage3 and ABI2 compilation of the actual TC193 providers and guest probe."""
import sys
import struct
from pathlib import Path
from anka_preprocessing_native import Engine
from anka_regex_audit import ROOT, Compilers, limits, make_bundle, sha
from test_anka110_c32_runtime import compile_pair, require
from test_anka110_main_entry import EntryChecks, RUN_POLICY, symbols, word
from test_anka110_goto_runtime import reject
from anka_linker_memory import selected, geometry

LIB = ROOT/'userspace/lib'
PROBE = ROOT/'userspace/bin/nano_signals_probe.c'


def build(out, pp, cc, linker):
    files = [LIB/(k+'.c') for k in 'nano_signals signal errno'.split()]
    files += [PROBE]
    def emit(path):
        name = path.name
        members, edges, _ = make_bundle({name:path.read_bytes()}, name,
                                        dict(include_directories=[], package='tc193'))
        r = pp.run(members.pop(name), members.items(), root=name, bindings=edges)
        require(r.status==0, (name,r.member,r.offset,r.status))
        try:
            image, _ = compile_pair(cc, r.output, name)
        except AssertionError:
            i=cc.compile(r.output)['stage3']['cursor']
            print(name, i, r.output[i-100:i+100])
            raise
        if name=='nano_signals_probe.c':
            for expr in (b'SIGSEGV', b'SIGABRT', b'SA_RESETHAND'):
                bad = r.output.replace(b'return 42;', b'return '+expr+b';')
                require(bad!=r.output,'probe return')
                reject(cc,bad,expr.decode(),{9})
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

    expected = {'anka_nano_interrupt_begin','anka_nano_interrupt_end','anka_nano_resize_block'}
    for image, binding in [(images[0],1), (images[-1],2)]:
        keys = {k for k, v in symbols(image).items() if word(image, v+72)==binding}
        require(expected <= keys, ('missing nano_signals symbol', binding, sorted(expected-keys)))
    print('TC193 nano_signals import and export verified')
    status,entry,code,linked = linker.link(images,3)
    require(status==0 and 0<=entry<code<len(linked), (status,entry,code))
    require(linker.link(images[1:],3)[0]==4, 'missing nano_signals provider')
    terminal = [emit(LIB/'terminal.c'), emit(LIB/'nano_terminal.c')]
    terminal += [emit(ROOT/'userspace/bin/nano_terminal_probe.c')]
    status,tentry,tcode,tlinked = linker.link(images[:-1]+terminal,3)
    require(status==0 and 0<=tentry<tcode<len(tlinked), 'terminal bridge link')
    require(linker.link(images[:-1]+terminal[1:],3)[0]==4, 'missing terminal service')
    (out/'terminal.bin').write_bytes(struct.pack('<QQQQ',0x5341313438544552,
        len(tlinked),tcode,tentry)+tlinked)
    print('TC193 terminal image',len(tlinked),sha(tlinked))
    print('TC193 placement', geometry(selected(large=True)['application'],
        RUN_POLICY['bootstrap_output_bytes'], [len(m) for m in images],
        publication_limit=RUN_POLICY['large_application_output_bytes'], label='large application'))
    for i,m in enumerate(images):
        (out/f'{i}.aom').write_bytes(m)
    (out/'order.txt').write_text(''.join(p.stem+'\n' for p in files))
    (out/'reference.bin').write_bytes(linked)
    (out/'inputs.sha256').write_text(''.join(f'{sha(p.read_bytes())}  {p.name}\n' for p in sorted(out.iterdir())))
    print('TC193', len(images), 'modules, linked',len(linked), 'bytes',sha(linked))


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
