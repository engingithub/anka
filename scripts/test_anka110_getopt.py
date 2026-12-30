"""Stage3 and ABI2 compilation of the actual TC188 providers and guest probe."""
import sys
import json
from anka_nano_getopt import FIXTURE
from pathlib import Path
from anka_preprocessing_native import Engine
from anka_regex_audit import ROOT, Compilers, limits, make_bundle, sha
from test_anka110_c32_runtime import compile_pair, require
from test_anka110_main_entry import EntryChecks, RUN_POLICY, symbols, word
from test_anka110_goto_runtime import reject
from anka_linker_memory import selected, geometry

LIB = ROOT/'userspace/lib'
PROBE = ROOT/'userspace/bin/getopt_probe.c'


def nano_header():
    data=json.loads(FIXTURE.read_text())
    entries=[]
    for opt in data['long']:
        v=opt['value']
        entries.append('{"%s",%d,NULL,%s}'%(opt['name'],opt['required'],repr(v) if isinstance(v,str) else hex(v)))
    entries.append('{NULL,0,NULL,0}')
    short=data['short'].replace('Za','Z" "a')
    return ('#include <stddef.h>\n#define NANO_SHORT "'+short+'"\n#define NANO_LONG {'+','.join(entries)+'}\n').encode()


def build(out, pp, cc, linker):
    files = [LIB/'getopt.c', PROBE]
    def emit(path):
        name = path.name
        members, edges, _ = make_bundle({name:path.read_bytes(),'nano_options.h':nano_header()}, name,
                                        dict(include_directories=[], package='tc188'))
        members_source=members.pop(name)
        r = pp.run(members_source, members.items(), root=name, bindings=edges)
        require(r.status==0, (name,r.member,r.offset,r.status))
        try:
            image, _ = compile_pair(cc, r.output, name)
        except AssertionError:
            i=cc.compile(r.output)['stage3']['cursor']
            print(name, i, r.output[i-100:i+100])
            raise
        if path==PROBE:
            for delta in (0,1):
                trial=pp.run(members_source, members.items(), root=name, bindings=edges,
                             capacity=len(r.output)-delta)
                require((trial.status==7 and not trial.output) if delta else
                        (not trial.status and trial.output==r.output),'PP136 capacity')
            print('TC188 PP136 exact bytes',len(r.output),'one short refused')
        return image

    base=b'struct item { const char *name; int n; }; int main(){const struct item a[]={{"x",3},{0,0}};'
    compile_pair(cc,base+b'return a[0].n;}\n','automatic const array')
    reject(cc,base+b'a[0].n=1;return 0;}\n','assignment through const array',{9})
    reject(cc,base+b'a[0].name[0]=1;return 0;}\n','assignment through const pointee',{9})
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
    expected = set('getopt_long anka_argv_decode optarg optind optopt'.split())
    for image, binding in [(images[0],1), (images[-1],2)]:
        keys = {k for k, v in symbols(image).items() if word(image, v+72)==binding}
        require(expected <= keys, ('missing getopt symbol', binding, sorted(expected-keys)))
    print('TC188 probe imports and provider exports all', len(expected), 'symbols')
    service = emit(FIXTURE.parent/'rebuild.c')
    for modules in ([images[0],service],[service,images[0]]):
        status,entry,code,linked=linker.link(modules,3)
        require(status==0 and 0<=entry<code<len(linked), ('guest case',status))
    status,entry,code,linked = linker.link(images,3)
    require(status==0 and 0<=entry<code<len(linked), (status,entry,code))
    require(linker.link(images[1:],3)[0]==4, 'missing getopt provider')
    print('TC188 placement', geometry(selected(large=True)['application'],
        RUN_POLICY['bootstrap_output_bytes'], [len(m) for m in images],
        publication_limit=RUN_POLICY['large_application_output_bytes'], label='large application'))
    for i,m in enumerate(images):
        (out/f'{i}.aom').write_bytes(m)
    (out/'order.txt').write_text(''.join(p.stem+'\n' for p in files))
    (out/'reference.bin').write_bytes(linked)
    (out/'inputs.sha256').write_text(''.join(f'{sha(p.read_bytes())}  {p.name}\n' for p in sorted(out.iterdir())))
    print('TC188', len(images), 'modules, linked',len(linked), 'bytes',sha(linked))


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
