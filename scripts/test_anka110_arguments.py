"""Build paired TC213 protected modules and the native link reference."""
import sys
from anka_arguments import PREDEFINE, STARTUP
from pathlib import Path
from anka_preprocessing_native import Engine
from anka_regex_audit import ROOT, Compilers, limits, make_bundle, sha
from test_anka110_c32_runtime import compile_pair, require
from test_anka110_main_entry import EntryChecks, RUN_POLICY, symbols, word
from anka_linker_memory import selected, geometry

LIB = ROOT/'userspace/lib'
PROBE = ROOT/'userspace/bin/arguments_probe.c'


def build(out, pp, cc, linker):
    files = [LIB/'getopt.c', PROBE, ROOT/STARTUP]
    def emit(path, pre=b'', source=None):
        name = path.name
        members, edges, _ = make_bundle({name:source if source else path.read_bytes()}, name,
                                        dict(include_directories=[], package='tc213'))
        r = pp.run(members.pop(name), members.items(), root=name, bindings=edges, predefines=pre)
        require(r.status==0, (name,r.member,r.offset,r.status))
        try:
            image, _ = compile_pair(cc, r.output, name)
        except AssertionError:
            i=cc.compile(r.output)['stage3']['cursor']
            print(name, i, r.output[i-100:i+100])
            raise
        return image

    out.mkdir()
    images = []
    exports = set()
    imports = set()
    for path in files:
        image = emit(path, PREDEFINE if path==PROBE else b"")
        for k,v in symbols(image).items():
            if word(image,v+72)==1:
                exports.add(k)
            if word(image,v+72)==2 and word(image,v+80)!=3:
                imports.add(k)
        images.append(image)
    require(not imports-exports, sorted(imports-exports))
    for image, symbol, binding, arity in [(images[1],'anka_application_main',1,2),
            (images[2],'anka_application_main',2,2),(images[2],'main',1,0)]:
        at = symbols(image)[symbol]
        require([word(image,at+i) for i in (72,104,112,120)]==[binding,0,1,arity],symbol)
    require('main' not in symbols(images[1]),'application name collision')
    raw = emit(PROBE)
    require(linker.link([images[0],raw],3)[0]==8,'raw argument entry must fail closed')
    require(linker.link(images[:2],3)[0]==8,'missing startup')
    require(linker.link(images[1:],3)[0]==4,'missing decoder')
    for params in ('void','int n,char *v','int n,int **v','char **v,int n'):
        bad = emit(PROBE,PREDEFINE,('int main('+params+'){return 9;}\n').encode())
        require(linker.link([images[0],bad,images[2]],3)[0]==5,params)
    status,entry,code,linked = linker.link(images,3)
    require(status==0 and 0<=entry<code<len(linked), (status,entry,code))
    require(entry==sum(word(m,40) for m in images[:2])+word(images[2],symbols(images[2])['main']+96),
            'launcher must enter the protected startup module')
    print('TC213 placement', geometry(selected(large=True)['application'],
        RUN_POLICY['bootstrap_output_bytes'], [len(m) for m in images],
        publication_limit=RUN_POLICY['large_application_output_bytes'], label='large application'))
    for i,m in enumerate(images):
        (out/f'{i}.aom').write_bytes(m)
    (out/'order.txt').write_text(''.join(p.stem+'\n' for p in files))
    (out/'reference.bin').write_bytes(linked)
    (out/'inputs.sha256').write_text(''.join(f'{sha(p.read_bytes())}  {p.name}\n' for p in sorted(out.iterdir())))
    print('TC213', len(images), 'modules, linked',len(linked), 'bytes',sha(linked))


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
