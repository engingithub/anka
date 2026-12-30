"""Run the screen probe on the host, then build its real protected inputs."""
import struct
from anka_nano_curses import FUNCTIONS
import os
import shlex
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from anka_preprocessing_native import Engine
from anka_regex_audit import ROOT, Compilers, limits, make_bundle, sha
from test_anka110_c32_runtime import compile_pair, require
from test_anka110_main_entry import EntryChecks, RUN_POLICY, symbols, word
from anka_linker_memory import selected, geometry

LIB = ROOT/'userspace/lib'
PROBE = ROOT/'userspace/bin/curses_probe.c'


def host():
    with tempfile.TemporaryDirectory() as d:
        # Only these two headers are shared with the host algorithm check.
        # Host libc supplies allocation, UTF-8 locale and formatting here.
        tmp = Path(d)
        (tmp/'anka').mkdir()
        for name in ('curses.h', 'anka/screen.h'):
            shutil.copyfile(ROOT/'userspace/include'/name, tmp/name)
        opts = shlex.split(os.environ.get('TC186_HOST_FLAGS', ''))
        if sys.platform == 'darwin':
            opts.append('-DTC186_DARWIN_HOST')
        subprocess.run(shlex.split(os.environ.get('CC', 'cc')) +
                       ['-std=c11', '-D_XOPEN_SOURCE=700', '-Wall', '-Wextra', '-Werror',
                        *opts, '-I'+d, str(LIB/'curses.c'), str(PROBE), '-o', str(tmp/'probe')], check=True)
        result = subprocess.run([str(tmp/'probe')], timeout=30)
        require(result.returncode == 42, ('host screen probe', result.returncode))
        print('TC186 host algorithms exited 42')


def build(out, pp, cc, linker):
    files = [LIB/(k+'.c') for k in 'curses errno stdio format dirent locale multibyte ctype wctype string'.split()]
    files += sorted((LIB/'unicode').glob('*.c')) + [PROBE]
    def emit(path):
        name = path.name
        members, edges, _ = make_bundle({name:path.read_bytes()}, name,
                                        dict(include_directories=[], package='tc186'))
        r = pp.run(members.pop(name), members.items(), root=name, bindings=edges)
        require(r.status==0, (name,r.member,r.offset,r.status))
        try:
            image, _ = compile_pair(cc, r.output, name)
        except AssertionError:
            i=cc.compile(r.output)['stage3']['cursor']
            print(name, i, r.output[i-100:i+100])
            raise
        return image

    terminal = [emit(LIB/(k+'.c')) for k in ('signal','terminal','errno','screen_terminal')]
    terminal.append(emit(ROOT/'scripts/fixtures/curses/terminal.c'))
    status, entry, code, data = linker.link(terminal, 3)
    require(status == 0 and entry < code < len(data), ('terminal link', status))
    out.mkdir()
    (out/'terminal.bin').write_bytes(struct.pack('<4Q',0x5341313438544552,len(data),code,entry)+data)
    print('TC186 SM149 terminal adapter', len(data), sha(data))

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
    expected = FUNCTIONS - {'define_key','key_defined','set_escdelay','tgetstr','tigetstr','use_default_colors'}
    for image, binding in [(images[0],1), (images[-1],2)]:
        keys = {k for k, v in symbols(image).items() if word(image, v+72)==binding}
        require(expected <= keys, ('missing curses symbol', binding, sorted(expected-keys)))
    print('TC186 probe imports and provider exports all', len(expected), 'functions')
    status,entry,code,linked = linker.link(images,3)
    require(status==0 and 0<=entry<code<len(linked), (status,entry,code))
    require(linker.link(images[1:],3)[0]==4, 'missing curses provider')
    print('TC186 placement', geometry(selected(large=True)['application'],
        RUN_POLICY['bootstrap_output_bytes'], [len(m) for m in images],
        publication_limit=RUN_POLICY['large_application_output_bytes'], label='large application'))
    for i,m in enumerate(images):
        (out/f'{i}.aom').write_bytes(m)
    (out/'order.txt').write_text(''.join(p.stem+'\n' for p in files))
    (out/'reference.bin').write_bytes(linked)
    (out/'inputs.sha256').write_text(''.join(f'{sha(p.read_bytes())}  {p.name}\n' for p in sorted(out.iterdir())))
    print('TC186', len(images), 'modules, linked',len(linked), 'bytes',sha(linked))


if __name__ == '__main__':
    host()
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
